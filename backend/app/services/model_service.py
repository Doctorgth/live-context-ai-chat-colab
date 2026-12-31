import asyncio
import inspect
import os
import queue
import re
import shutil
import subprocess
import threading
import time
from pathlib import Path
from typing import Any, AsyncGenerator, Dict, List, Optional, Tuple
from urllib.parse import unquote, urlparse

import httpx

from app.core.config import settings
from app.core.exceptions import ModelNotLoadedError, ProviderError
from app.services.storage_service import StorageService, storage_service


class ModelService:
    """
    Сервис управления локальной LLM-моделью:
    - Скачивание модели по прямой ссылке с HuggingFace с отображением прогресса
    - Подключение модели с диска (Colab VM или Google Drive)
    - Загрузка в память через llama-cpp-python и потоковая генерация
    - Режим предпросмотра (Mock LLM) для тестирования UI без GPU/модели
    """

    def __init__(self, storage: StorageService = storage_service, models_dir: Optional[Path] = None) -> None:
        self.storage = storage
        self.models_dir = Path(models_dir) if models_dir else settings.MODELS_DIR
        self.models_dir.mkdir(parents=True, exist_ok=True)

        self._llm = None
        self._loaded_model_path: Optional[str] = None
        self._is_loading: bool = False
        self._load_error: Optional[str] = None
        self._model_lock = threading.Lock()

        # Информация о последней автоподстройке памяти
        self._last_fallback_info: Dict[str, Any] = {
            "applied": False,
            "message": "",
            "kqv_in_ram": False,
            "effective_layers": -1,
            "effective_n_ctx": 131072,
        }

        self._download_state: Dict[str, Any] = {
            "status": "idle",  # idle | downloading | completed | error | cancelled
            "url": "",
            "filename": "",
            "target_path": "",
            "downloaded_bytes": 0,
            "total_bytes": 0,
            "percent": 0.0,
            "speed_mb_s": 0.0,
            "error": None,
        }
        self._download_task: Optional[asyncio.Task] = None
        self._cancel_download_flag: bool = False
        self._aria2_proc: Optional[asyncio.subprocess.Process] = None

    @staticmethod
    def is_llama_cpp_available() -> bool:
        try:
            import llama_cpp  # noqa: F401
            return True
        except ImportError:
            return False

    def list_vm_models(self) -> List[Dict[str, Any]]:
        self.models_dir.mkdir(parents=True, exist_ok=True)
        items = []
        for p in sorted(self.models_dir.iterdir()):
            if not p.is_file() or p.name == ".gitkeep":
                continue
            if p.name.endswith((".part", ".aria2")):
                continue
            # Если есть .aria2 контрольный файл — загрузка ещё не завершена
            if (p.parent / f"{p.name}.aria2").exists():
                continue
            items.append({
                "name": p.name,
                "path": str(p.resolve()),
                "size_mb": round(p.stat().st_size / (1024 * 1024), 2),
            })
        return items

    def get_status(self) -> Dict[str, Any]:
        cfg = self.storage.load_config()
        return {
            "model_mode": cfg.get("model_mode", "hf_url"),
            "hf_model_url": cfg.get("hf_model_url", ""),
            "disk_model_path": cfg.get("disk_model_path", ""),
            "n_ctx": int(cfg.get("n_ctx", 131072)),
            "n_gpu_layers": int(cfg.get("n_gpu_layers", -1)),
            "flash_attn": bool(cfg.get("flash_attn", True)),
            "cache_type": cfg.get("cache_type", "q8_0"),
            "mock_mode": bool(cfg.get("mock_mode", False)),
            "loaded": self._llm is not None,
            "loaded_model_path": self._loaded_model_path,
            "loaded_model_name": os.path.basename(self._loaded_model_path) if self._loaded_model_path else None,
            "is_loading": self._is_loading,
            "load_error": self._load_error,
            "fallback_info": dict(self._last_fallback_info),
            "llama_cpp_installed": self.is_llama_cpp_available(),
            "download": dict(self._download_state),
            "vm_models": self.list_vm_models(),
        }

    @staticmethod
    def _extract_filename_from_url(url: str, headers: Optional[httpx.Headers] = None) -> str:
        if headers:
            cd = headers.get("content-disposition", "")
            m = re.search(r'filename\*?=(?:UTF-8\'\')?"?([^";]+)"?', cd, re.IGNORECASE)
            if m:
                return os.path.basename(unquote(m.group(1).strip()))
        parsed = urlparse(url)
        name = os.path.basename(unquote(parsed.path))
        if not name or name in ("resolve", "blob", "main"):
            name = "model.gguf"
        return name

    @staticmethod
    def _normalize_hf_url(url: str) -> str:
        clean = url.strip()
        # Преобразуем веб-ссылку /blob/ в прямую ссылку /resolve/
        if "huggingface.co/" in clean and "/blob/" in clean:
            clean = clean.replace("/blob/", "/resolve/", 1)
        return clean

    async def start_download(self, url: str) -> Dict[str, Any]:
        if self._download_task and not self._download_task.done():
            raise RuntimeError("Загрузка модели уже выполняется.")

        normalized_url = self._normalize_hf_url(url)
        if not normalized_url.startswith(("http://", "https://")):
            raise ValueError("Укажите корректную прямую HTTP/HTTPS ссылку (например, https://huggingface.co/.../resolve/main/model.gguf).")

        # Сохраняем ссылку в конфиг (в том числе на Google Диске, если он подключен)
        self.storage.save_config({
            "model_mode": "hf_url",
            "hf_model_url": url.strip(),
        })

        self._cancel_download_flag = False
        filename = self._extract_filename_from_url(normalized_url)
        target_path = self.models_dir / filename

        self._download_state = {
            "status": "downloading",
            "url": normalized_url,
            "filename": filename,
            "target_path": str(target_path.resolve()),
            "downloaded_bytes": 0,
            "total_bytes": 0,
            "percent": 0.0,
            "speed_mb_s": 0.0,
            "error": None,
        }

        self._download_task = asyncio.create_task(self._download_worker(normalized_url, filename))
        return dict(self._download_state)

    @staticmethod
    def _parse_hf_repo_and_file(url: str) -> Optional[Tuple[str, str, str]]:
        """
        Извлекает (repo_id, revision, filename_in_repo) из ссылки HuggingFace:
        https://huggingface.co/<owner>/<repo>/resolve/<rev>/<path/to/file.gguf>
        """
        parsed = urlparse(url)
        if "huggingface.co" not in parsed.netloc.lower():
            return None
        parts = [unquote(p) for p in parsed.path.strip("/").split("/") if p]
        if len(parts) >= 5 and parts[2] in ("resolve", "blob"):
            repo_id = f"{parts[0]}/{parts[1]}"
            revision = parts[3]
            file_in_repo = "/".join(parts[4:])
            return repo_id, revision, file_in_repo
        return None

    @staticmethod
    def _to_bytes(val: float, unit: str) -> int:
        mult = {
            "B": 1,
            "KiB": 1024,
            "MiB": 1024 ** 2,
            "GiB": 1024 ** 3,
            "KB": 1000,
            "MB": 1000 ** 2,
            "GB": 1000 ** 3,
        }
        return int(val * mult.get(unit, 1))

    async def _download_with_aria2(self, url: str, filename: str, target_path: Path) -> bool:
        """
        16-поточное скачивание с бесконечными ретраями и автовозобновлением (-c) через aria2c.
        """
        aria2_bin = shutil.which("aria2c")
        if not aria2_bin:
            return False

        cmd = [
            aria2_bin,
            "-c",
            "-x", "16",
            "-s", "16",
            "-k", "1M",
            "-m", "0",
            "--retry-wait=2",
            "--summary-interval=1",
            "--console-log-level=notice",
            "--allow-overwrite=true",
            "--auto-file-renaming=false",
            "-d", str(self.models_dir),
            "-o", filename,
            url,
        ]

        progress_re = re.compile(
            r"([\d.]+)(B|KiB|MiB|GiB)/([\d.]+)(B|KiB|MiB|GiB)\((\d+)%\).*?DL:([\d.]+)(B|KiB|MiB|GiB)"
        )

        self._aria2_proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )

        try:
            assert self._aria2_proc.stdout is not None
            while True:
                if self._cancel_download_flag:
                    self._aria2_proc.terminate()
                    raise asyncio.CancelledError("Загрузка отменена пользователем.")

                raw_line = await self._aria2_proc.stdout.readline()
                if not raw_line:
                    break
                line = raw_line.decode("utf-8", errors="replace").strip()
                m = progress_re.search(line)
                if m:
                    dl_bytes = self._to_bytes(float(m.group(1)), m.group(2))
                    total_bytes = self._to_bytes(float(m.group(3)), m.group(4))
                    pct = float(m.group(5))
                    speed_bytes = self._to_bytes(float(m.group(6)), m.group(7))
                    self._download_state["downloaded_bytes"] = dl_bytes
                    if total_bytes > 0:
                        self._download_state["total_bytes"] = total_bytes
                    self._download_state["percent"] = pct
                    self._download_state["speed_mb_s"] = round(speed_bytes / (1024 * 1024), 2)

            rc = await self._aria2_proc.wait()
            if rc == 0 and target_path.exists() and not (self.models_dir / f"{filename}.aria2").exists():
                self._download_state["downloaded_bytes"] = target_path.stat().st_size
                self._download_state["total_bytes"] = target_path.stat().st_size
                return True
            return False
        finally:
            self._aria2_proc = None

    async def _download_with_httpx_resume(self, url: str, part_path: Path, target_path: Path) -> None:
        """
        Отказоустойчивое скачивание через httpx с докачкой (Range) и ретраями при обрывах связи.
        """
        timeout = httpx.Timeout(30.0, read=120.0)
        max_retries = 20

        for attempt in range(max_retries):
            if self._cancel_download_flag:
                raise asyncio.CancelledError("Загрузка отменена пользователем.")

            downloaded = part_path.stat().st_size if part_path.exists() else 0
            headers = {"Range": f"bytes={downloaded}-"} if downloaded > 0 else {}

            try:
                async with httpx.AsyncClient(follow_redirects=True, timeout=timeout) as client:
                    async with client.stream("GET", url, headers=headers) as response:
                        if response.status_code == 416 and part_path.exists():
                            break
                        response.raise_for_status()

                        # Если сервер не поддержал Range и вернул 200 — начинаем запись заново
                        mode = "ab" if (downloaded > 0 and response.status_code == 206) else "wb"
                        if mode == "wb":
                            downloaded = 0

                        content_len = int(response.headers.get("content-length") or 0)
                        total = (downloaded + content_len) if (mode == "ab" and content_len > 0) else content_len
                        if total > 0:
                            self._download_state["total_bytes"] = total

                        last_speed_t = time.monotonic()
                        last_bytes = downloaded

                        with open(part_path, mode) as f:
                            async for chunk in response.aiter_bytes(chunk_size=1024 * 512):
                                if self._cancel_download_flag:
                                    raise asyncio.CancelledError("Загрузка отменена пользователем.")
                                f.write(chunk)
                                downloaded += len(chunk)
                                self._download_state["downloaded_bytes"] = downloaded
                                if self._download_state["total_bytes"] > 0:
                                    self._download_state["percent"] = round(
                                        (downloaded / self._download_state["total_bytes"]) * 100.0, 2
                                    )
                                now = time.monotonic()
                                dt = now - last_speed_t
                                if dt >= 0.4:
                                    self._download_state["speed_mb_s"] = round(
                                        ((downloaded - last_bytes) / (1024 * 1024)) / dt, 2
                                    )
                                    last_speed_t = now
                                    last_bytes = downloaded
                break
            except asyncio.CancelledError:
                raise
            except Exception:
                if attempt >= max_retries - 1:
                    raise
                await asyncio.sleep(2.0)

        if os.path.exists(target_path):
            os.remove(target_path)
        os.replace(part_path, target_path)

    async def _download_worker(self, url: str, initial_filename: str) -> None:
        filename = initial_filename
        target_path = self.models_dir / filename
        part_path = self.models_dir / f"{filename}.part"
        try:
            # 1. Пробуем aria2c (16 потоков + бесконечные ретраи + докачка -c)
            used_aria2 = await self._download_with_aria2(url, filename, target_path)

            # 2. Если aria2c отсутствует или не справился — качаем через httpx с Range-докачкой
            if not used_aria2:
                try:
                    await self._download_with_httpx_resume(url, part_path, target_path)
                except asyncio.CancelledError:
                    raise
                except Exception as http_err:
                    # 3. Запасной вариант через huggingface_hub (если это ссылка на HF)
                    hf_info = self._parse_hf_repo_and_file(url)
                    if not hf_info:
                        raise http_err
                    repo_id, revision, file_in_repo = hf_info
                    from huggingface_hub import hf_hub_download

                    downloaded_path = await asyncio.to_thread(
                        hf_hub_download,
                        repo_id=repo_id,
                        filename=file_in_repo,
                        revision=revision,
                        local_dir=str(self.models_dir),
                    )
                    dl_p = Path(downloaded_path)
                    if dl_p.resolve() != target_path.resolve() and dl_p.exists():
                        shutil.move(str(dl_p), str(target_path))

            self._download_state["target_path"] = str(target_path.resolve())
            self._download_state["status"] = "completed"
            self._download_state["percent"] = 100.0
            self._download_state["speed_mb_s"] = 0.0

        except asyncio.CancelledError:
            self._download_state["status"] = "cancelled"
            self._download_state["speed_mb_s"] = 0.0
            for cleanup in (part_path, self.models_dir / f"{filename}.aria2"):
                if cleanup.exists():
                    try:
                        cleanup.unlink()
                    except Exception:
                        pass
        except Exception as exc:
            self._download_state["status"] = "error"
            self._download_state["error"] = str(exc)
            self._download_state["speed_mb_s"] = 0.0

    def cancel_download(self) -> Dict[str, Any]:
        self._cancel_download_flag = True
        if self._aria2_proc and self._aria2_proc.returncode is None:
            try:
                self._aria2_proc.terminate()
            except Exception:
                pass
        if self._download_task and not self._download_task.done():
            self._download_task.cancel()
        self._download_state["status"] = "cancelled"
        return dict(self._download_state)

    def load_model(
        self,
        model_path: str,
        n_ctx: int = 131072,
        n_gpu_layers: int = -1,
        flash_attn: bool = True,
        cache_type: str = "q8_0",
        auto_fit_memory: bool = True,
    ) -> Dict[str, Any]:
        resolved = os.path.abspath(os.path.expanduser(model_path.strip()))
        if not os.path.isfile(resolved):
            raise FileNotFoundError(f"Файл модели не найден: {resolved}")

        if not self.is_llama_cpp_available():
            raise RuntimeError(
                "Библиотека llama-cpp-python не установлена в текущем окружении. "
                "В Google Colab установите requirements-colab.txt, либо включите «Режим предпросмотра (Mock LLM)» для локальной проверки UI."
            )

        self._is_loading = True
        self._load_error = None
        self._last_fallback_info = {
            "applied": False,
            "message": "",
            "kqv_in_ram": False,
            "effective_layers": n_gpu_layers,
            "effective_n_ctx": n_ctx,
        }

        try:
            import inspect
            import llama_cpp
            from llama_cpp import Llama

            sig = inspect.signature(Llama.__init__)
            params = sig.parameters

            stages: List[Dict[str, Any]] = [
                {
                    "n_ctx": n_ctx,
                    "n_gpu_layers": n_gpu_layers,
                    "offload_kqv": True,
                    "msg": "",
                }
            ]

            if auto_fit_memory:
                stages.append({
                    "n_ctx": n_ctx,
                    "n_gpu_layers": n_gpu_layers,
                    "offload_kqv": False,
                    "msg": (
                        f"Контекст {n_ctx} не поместился целиком в видеопамять (VRAM). "
                        "Контекст перенесён в оперативную память (ОЗУ/RAM), модель работает на видеокарте."
                    ),
                })
                for reduced_layers in (28, 20, 12):
                    if n_gpu_layers == -1 or n_gpu_layers > reduced_layers:
                        stages.append({
                            "n_ctx": n_ctx,
                            "n_gpu_layers": reduced_layers,
                            "offload_kqv": False,
                            "msg": (
                                f"Недостаточно VRAM: кэш контекста размещён в ОЗУ, "
                                f"а на видеокарте оставлено {reduced_layers} слоёв модели."
                            ),
                        })
                for reduced_ctx in (65536, 32768, 16384):
                    if n_ctx > reduced_ctx:
                        stages.append({
                            "n_ctx": reduced_ctx,
                            "n_gpu_layers": 20 if (n_gpu_layers == -1 or n_gpu_layers > 20) else n_gpu_layers,
                            "offload_kqv": False,
                            "msg": (
                                f"Недостаточно памяти для {n_ctx} токенов: окно контекста снижено до {reduced_ctx}, "
                                "кэш размещён в ОЗУ."
                            ),
                        })

            last_exc: Optional[Exception] = None
            oom_markers = ("out of memory", "cuda error", "failed to allocate", "cublas", "allocation failed")

            for stage_idx, stage in enumerate(stages):
                curr_ctx = stage["n_ctx"]
                curr_layers = stage["n_gpu_layers"]
                curr_offload_kqv = stage["offload_kqv"]

                llama_kwargs: Dict[str, Any] = {
                    "model_path": resolved,
                    "n_ctx": curr_ctx,
                    "n_gpu_layers": curr_layers,
                    "verbose": False,
                }

                if "flash_attn" in params:
                    llama_kwargs["flash_attn"] = bool(flash_attn)
                if "offload_kqv" in params:
                    llama_kwargs["offload_kqv"] = bool(curr_offload_kqv)

                # В llama.cpp квантованный KV-кэш (type_k/type_v) требует включённого Flash Attention.
                if flash_attn and cache_type and cache_type.lower() != "f16":
                    ct = cache_type.lower()
                    ggml_type_map = {
                        "f16": getattr(llama_cpp, "GGML_TYPE_F16", 1),
                        "q4_0": getattr(llama_cpp, "GGML_TYPE_Q4_0", 2),
                        "q8_0": getattr(llama_cpp, "GGML_TYPE_Q8_0", 8),
                    }
                    ggml_type = ggml_type_map.get(ct)
                    if ggml_type is not None:
                        if "type_k" in params:
                            llama_kwargs["type_k"] = ggml_type
                        if "type_v" in params:
                            llama_kwargs["type_v"] = ggml_type

                with self._model_lock:
                    self._llm = None
                    self._loaded_model_path = None
                    try:
                        self._llm = Llama(**llama_kwargs)
                        self._loaded_model_path = resolved
                        self._last_fallback_info = {
                            "applied": stage_idx > 0,
                            "message": stage["msg"],
                            "kqv_in_ram": not curr_offload_kqv,
                            "effective_layers": curr_layers,
                            "effective_n_ctx": curr_ctx,
                        }
                        self.storage.save_config({
                            "n_ctx": curr_ctx,
                            "n_gpu_layers": curr_layers,
                            "flash_attn": flash_attn,
                            "cache_type": cache_type,
                        })
                        return self.get_status()
                    except TypeError:
                        basic_kwargs = {
                            "model_path": resolved,
                            "n_ctx": curr_ctx,
                            "n_gpu_layers": curr_layers,
                            "verbose": False,
                        }
                        self._llm = Llama(**basic_kwargs)
                        self._loaded_model_path = resolved
                        self._last_fallback_info = {
                            "applied": stage_idx > 0,
                            "message": stage["msg"],
                            "kqv_in_ram": False,
                            "effective_layers": curr_layers,
                            "effective_n_ctx": curr_ctx,
                        }
                        self.storage.save_config({
                            "n_ctx": curr_ctx,
                            "n_gpu_layers": curr_layers,
                            "flash_attn": flash_attn,
                            "cache_type": cache_type,
                        })
                        return self.get_status()
                    except Exception as exc:
                        last_exc = exc
                        if not any(m in str(exc).lower() for m in oom_markers):
                            raise
                        self._llm = None
                        time.sleep(0.3)

            if last_exc:
                raise last_exc
            raise RuntimeError("Не удалось подобрать конфигурацию для загрузки модели.")
        except Exception as exc:
            self._load_error = str(exc)
            self._llm = None
            self._loaded_model_path = None
            raise RuntimeError(f"Ошибка загрузки модели: {exc}")
        finally:
            self._is_loading = False

    def unload_model(self) -> Dict[str, Any]:
        with self._model_lock:
            self._llm = None
            self._loaded_model_path = None
            self._load_error = None
        return self.get_status()

    @staticmethod
    def _detect_repetition_loop(text: str, min_block_len: int = 120, repeats: int = 4) -> bool:
        """
        Обнаруживает зацикливание модели, когда один и тот же длинный блок текста (>=120 симв.)
        повторяется подряд 4 и более раз в конце вывода.
        """
        tail_window = text[-4000:]
        n = len(tail_window)
        if n < min_block_len * repeats:
            return False
        max_unit = min(800, n // repeats)
        for unit_len in range(min_block_len, max_unit + 1):
            unit = tail_window[n - unit_len :]
            if tail_window.endswith(unit * repeats):
                return True
        return False

    async def stream_chat(
        self,
        system_instruction: str,
        chat_history: List[Dict[str, Any]],
        current_text: str,
        temperature: float = 0.7,
        max_tokens: int = 65536,
        top_p: float = 0.95,
        top_k: int = 20,
        min_p: float = 0.0,
        presence_penalty: float = 1.5,
        repeat_penalty: float = 1.0,
        thinking_level: str = "auto",
    ) -> AsyncGenerator[str, None]:
        cfg = self.storage.load_config()
        mock_mode = bool(cfg.get("mock_mode", False))

        if mock_mode and self._llm is None:
            async for chunk in self._stream_mock(system_instruction, chat_history, current_text):
                yield chunk
            return

        if self._llm is None:
            raise ModelNotLoadedError()

        messages = []
        if system_instruction.strip():
            messages.append({"role": "system", "content": system_instruction})
        for msg in chat_history:
            role = "assistant" if msg.get("role") == "assistant" else "user"
            messages.append({"role": role, "content": msg.get("content", "")})
        messages.append({"role": "user", "content": current_text})

        q: queue.Queue = queue.Queue()
        stop_flag = threading.Event()

        def _worker():
            try:
                comp_kwargs: Dict[str, Any] = {
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                    "top_p": top_p,
                    "repeat_penalty": repeat_penalty,
                    "stream": True,
                }
                sig = inspect.signature(self._llm.create_chat_completion)
                if "top_k" in sig.parameters and top_k >= 0:
                    comp_kwargs["top_k"] = top_k
                if "min_p" in sig.parameters:
                    comp_kwargs["min_p"] = min_p
                if "presence_penalty" in sig.parameters:
                    comp_kwargs["presence_penalty"] = presence_penalty
                if "reasoning_effort" in sig.parameters and thinking_level in ("low", "medium", "high"):
                    comp_kwargs["reasoning_effort"] = thinking_level

                stream = self._llm.create_chat_completion(**comp_kwargs)
                acc_text = ""
                for chunk in stream:
                    if stop_flag.is_set():
                        break
                    choices = chunk.get("choices") or []
                    if choices:
                        delta = choices[0].get("delta") or {}
                        text = delta.get("content")
                        if text:
                            acc_text += text
                            q.put(("chunk", text))
                            if len(acc_text) >= 480 and self._detect_repetition_loop(acc_text):
                                # Если цикл оборвался внутри незакрытого <think>, закрываем его,
                                # чтобы UI корректно свернул блок размышлений вместо вечного "Размышляет..."
                                open_th = len(re.findall(r"<\s*think\s*>", acc_text, re.IGNORECASE))
                                close_th = len(re.findall(r"<\s*/\s*think\s*>", acc_text, re.IGNORECASE))
                                suffix = "\n</think>\n\n" if open_th > close_th else "\n\n"
                                q.put(("chunk", f"{suffix}*[Авто-стоп: обнаружено зацикливание генерации]*"))
                                stop_flag.set()
                                break
                q.put(("done", None))
            except Exception as exc:
                q.put(("error", str(exc)))

        thread = threading.Thread(target=_worker, daemon=True)
        thread.start()

        try:
            while True:
                try:
                    kind, payload = await asyncio.to_thread(q.get, True, 0.2)
                except queue.Empty:
                    await asyncio.sleep(0.02)
                    continue

                if kind == "chunk":
                    yield payload
                elif kind == "done":
                    break
                elif kind == "error":
                    raise ProviderError(f"Ошибка локальной модели: {payload}")
        finally:
            stop_flag.set()

    @staticmethod
    async def _stream_mock(
        system_instruction: str,
        chat_history: List[Dict[str, Any]],
        current_text: str,
    ) -> AsyncGenerator[str, None]:
        """
        Умный режим предпросмотра для локальной отладки интерфейса до запуска в Colab.
        """
        demo_reply = (
            "### Ответ в режиме предпросмотра (Mock LLM)\n\n"
            f"Получено сообщение: `{current_text[:120]}`.\n"
            f"Сообщений в контексте: **{len(chat_history)}**.\n\n"
            "Для реального инференса скачайте `.gguf` модель в настройках или укажите путь к ней на диске."
        )
        if "FS-MEMORY" in system_instruction:
            demo_reply += (
                '\n\n<fs_goal>Локальное тестирование диалога с модулем памяти</fs_goal>'
                '\n<fs_memory action="add">Проверена запись заметки в режиме предпросмотра.</fs_memory>'
            )

        words = demo_reply.split(" ")
        for idx, word in enumerate(words):
            yield word + (" " if idx < len(words) - 1 else "")
            await asyncio.sleep(0.02)


model_service = ModelService()
