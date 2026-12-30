import json
import os
import shutil
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.core.config import settings
from app.core.constants import (
    DEFAULT_MEMORY_PROMPT,
    DEFAULT_OPTIMIZE_PROMPT,
    DEFAULT_SYSTEM_PROMPT,
)


DEFAULT_THEME_DATA: Dict[str, Any] = {
    "active_theme": "light",
    "color_scheme": "dark",
    "colors": {
        "base": "22 16 38",
        "mantle": "30 22 52",
        "crust": "16 11 29",
        "text": "243 238 255",
        "subtext": "185 168 220",
        "accent": "168 85 247",
        "surface": "45 34 74",
        "border": "76 58 118",
        "code-bg": "14 9 26",
    },
    "background_image": "",
    "sidebar_blur": 0,
    "sidebar_opacity": 1.0,
    "bg_contrast": 0,
    "chat_bg_enabled": False,
    "chat_bg_opacity": 0.5,
    "message_bg_enabled": False,
    "message_bg_opacity": 0.5,
}


def default_system_prompt_presets() -> List[Dict[str, str]]:
    return [
        {
            "id": "default",
            "name": "Базовый ассистент",
            "content": DEFAULT_SYSTEM_PROMPT,
        },
        {
            "id": "developer",
            "name": "Разработчик / Архитектор",
            "content": (
                "Ты — опытный системный разработчик и архитектор. "
                "Давай точные, рабочие решения без воды, объясняй причины ошибок и предлагай чистый код."
            ),
        },
    ]


def default_app_config() -> Dict[str, Any]:
    return {
        "model_mode": "hf_url",  # "hf_url" | "disk_path"
        "hf_model_url": "",
        "disk_model_path": "",
        "n_ctx": 131072,  # Дефолт для 128k длинного контекста
        "n_gpu_layers": -1,
        "flash_attn": True,
        "cache_type": "q8_0",  # "f16" | "q8_0" | "q4_0" — q8_0 сохраняет точность ответов и экономит память
        "mock_mode": False,
        "default_system_prompt": DEFAULT_SYSTEM_PROMPT,
        "memory_system_prompt": DEFAULT_MEMORY_PROMPT,
        "optimize_system_prompt": DEFAULT_OPTIMIZE_PROMPT,
        "system_prompt_presets": default_system_prompt_presets(),
    }


class StorageService:
    """
    Управляет JSON-хранилищем диалогов и конфигурации.
    - Локальный режим (без Google Диска): backend/data/dialogs/*.json и backend/data/config.json
    - Режим Google Диска: <drive_root>/live-chat-colab/dialogs/*.json и config.json
    """

    def __init__(self, local_data_dir: Optional[Path] = None) -> None:
        self._lock = threading.RLock()
        self.local_data_dir = Path(local_data_dir) if local_data_dir else settings.DATA_DIR
        self.local_data_dir.mkdir(parents=True, exist_ok=True)
        self.drive_state_file = self.local_data_dir / "drive_state.json"

        self.drive_connected: bool = False
        self.drive_root: str = settings.DEFAULT_DRIVE_ROOT
        self._load_drive_state()
        self._ensure_active_dirs()

    def _load_drive_state(self) -> None:
        if self.drive_state_file.exists():
            try:
                data = json.loads(self.drive_state_file.read_text(encoding="utf-8"))
                connected = bool(data.get("drive_connected", False))
                d_root = str(data.get("drive_root") or settings.DEFAULT_DRIVE_ROOT)
                if connected and os.path.isdir(d_root):
                    self.drive_connected = True
                    self.drive_root = d_root
                else:
                    self.drive_connected = False
                    self.drive_root = d_root
            except Exception:
                self.drive_connected = False

    def _save_drive_state(self) -> None:
        self.local_data_dir.mkdir(parents=True, exist_ok=True)
        payload = {
            "drive_connected": self.drive_connected,
            "drive_root": self.drive_root,
        }
        self.drive_state_file.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    @property
    def active_root(self) -> Path:
        if self.drive_connected and self.drive_root:
            return Path(self.drive_root) / settings.DRIVE_FOLDER_NAME
        return self.local_data_dir

    @property
    def dialogs_dir(self) -> Path:
        return self.active_root / "dialogs"

    @property
    def config_file(self) -> Path:
        return self.active_root / "config.json"

    @property
    def theme_file(self) -> Path:
        return self.active_root / "theme.json"

    @property
    def logs_file(self) -> Path:
        return self.active_root / "logs.json"

    @property
    def temp_paste_dir(self) -> Path:
        return self.active_root / "temp_paste"

    def _ensure_active_dirs(self) -> None:
        self.active_root.mkdir(parents=True, exist_ok=True)
        self.dialogs_dir.mkdir(parents=True, exist_ok=True)
        self.temp_paste_dir.mkdir(parents=True, exist_ok=True)

    # ---------------- Google Drive Connect / Disconnect ----------------

    def get_drive_status(self) -> Dict[str, Any]:
        colab_env = False
        try:
            import google.colab  # noqa: F401
            colab_env = True
        except ImportError:
            colab_env = False

        return {
            "connected": self.drive_connected,
            "drive_root": self.drive_root,
            "active_storage_path": str(self.active_root),
            "dialogs_dir": str(self.dialogs_dir),
            "in_colab": colab_env,
        }

    def connect_drive(self, drive_root: Optional[str] = None, migrate_local: bool = False) -> Dict[str, Any]:
        with self._lock:
            target_root = (drive_root or self.drive_root or settings.DEFAULT_DRIVE_ROOT).strip()
            target_root = os.path.abspath(os.path.expanduser(target_root))

            # Если запущено в Colab и диск ещё не примонтирован — пробуем примонтировать
            if not os.path.isdir(target_root):
                try:
                    from google.colab import drive
                    mount_point = "/content/drive"
                    drive.mount(mount_point, force_remount=False)
                except ImportError:
                    pass
                except Exception as exc:
                    raise RuntimeError(f"Не удалось смонтировать Google Диск: {exc}")

            if not os.path.isdir(target_root):
                raise FileNotFoundError(
                    f"Директория Google Диска '{target_root}' не найдена. "
                    "В Google Colab убедитесь, что диск смонтирован, или укажите существующий путь для локальной проверки."
                )

            colab_dir = Path(target_root) / settings.DRIVE_FOLDER_NAME
            found_existing = (colab_dir / "config.json").exists() or (colab_dir / "dialogs").exists()

            local_cfg = self.load_config()
            local_dialogs_dir = self.local_data_dir / "dialogs"

            colab_dir.mkdir(parents=True, exist_ok=True)
            (colab_dir / "dialogs").mkdir(parents=True, exist_ok=True)
            (colab_dir / "temp_paste").mkdir(parents=True, exist_ok=True)

            # Если папки live-chat-colab ещё не было (или нет config.json), инициализируем конфиг
            drive_cfg_path = colab_dir / "config.json"
            if not drive_cfg_path.exists():
                drive_cfg_path.write_text(
                    json.dumps(local_cfg, ensure_ascii=False, indent=2), encoding="utf-8"
                )

            # Если на Диске ещё нет диалогов, при желании переносим локальные
            if migrate_local and local_dialogs_dir.exists() and not any((colab_dir / "dialogs").glob("*.json")):
                for f in local_dialogs_dir.glob("*.json"):
                    shutil.copy2(f, colab_dir / "dialogs" / f.name)

            self.drive_connected = True
            self.drive_root = target_root
            self._save_drive_state()
            self._ensure_active_dirs()

            dialogs_count = len(list(self.dialogs_dir.glob("*.json")))
            return {
                "connected": True,
                "found_existing": found_existing,
                "drive_root": self.drive_root,
                "active_storage_path": str(self.active_root),
                "dialogs_count": dialogs_count,
            }

    def disconnect_drive(self) -> Dict[str, Any]:
        with self._lock:
            self.drive_connected = False
            self._save_drive_state()
            self._ensure_active_dirs()
            return self.get_drive_status()

    # ---------------- Global App Config ----------------

    def load_config(self) -> Dict[str, Any]:
        with self._lock:
            self._ensure_active_dirs()
            base = default_app_config()
            if self.config_file.exists():
                try:
                    raw = json.loads(self.config_file.read_text(encoding="utf-8"))
                    if isinstance(raw, dict):
                        base.update(raw)
                except Exception:
                    pass
            else:
                self.save_config(base)
            return base

    def save_config(self, config_data: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            self._ensure_active_dirs()
            merged = default_app_config()
            if self.config_file.exists():
                try:
                    existing = json.loads(self.config_file.read_text(encoding="utf-8"))
                    if isinstance(existing, dict):
                        merged.update(existing)
                except Exception:
                    pass
            merged.update(config_data)
            self.config_file.write_text(
                json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            return merged

    # ---------------- Dialogs (JSON files in dialogs/) ----------------

    def _dialog_path(self, dialog_id: str) -> Path:
        safe_id = "".join(c for c in dialog_id if c.isalnum() or c in ("-", "_"))
        return self.dialogs_dir / f"{safe_id}.json"

    def list_dialogs(self) -> List[Dict[str, Any]]:
        with self._lock:
            self._ensure_active_dirs()
            items: List[Dict[str, Any]] = []
            for p in sorted(self.dialogs_dir.glob("*.json"), key=lambda x: x.stat().st_mtime):
                try:
                    data = json.loads(p.read_text(encoding="utf-8"))
                    items.append(data)
                except Exception:
                    continue
            return items

    def get_dialog(self, dialog_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            p = self._dialog_path(dialog_id)
            if not p.exists():
                return None
            try:
                return json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                return None

    def save_dialog(self, dialog: Dict[str, Any]) -> Dict[str, Any]:
        with self._lock:
            self._ensure_active_dirs()
            p = self._dialog_path(dialog["id"])
            p.write_text(json.dumps(dialog, ensure_ascii=False, indent=2), encoding="utf-8")
            return dialog

    def delete_dialog(self, dialog_id: str) -> bool:
        with self._lock:
            p = self._dialog_path(dialog_id)
            if p.exists():
                p.unlink()
                return True
            return False

    # ---------------- Theme ----------------

    def load_theme(self) -> Dict[str, Any]:
        with self._lock:
            self._ensure_active_dirs()
            if not self.theme_file.exists():
                return {
                    **DEFAULT_THEME_DATA,
                    "colors": dict(DEFAULT_THEME_DATA["colors"]),
                }
            try:
                raw = json.loads(self.theme_file.read_text(encoding="utf-8"))
                merged = {
                    **DEFAULT_THEME_DATA,
                    **raw,
                    "colors": {
                        **DEFAULT_THEME_DATA["colors"],
                        **(raw.get("colors") or {}),
                    },
                }
                return merged
            except Exception:
                return {
                    **DEFAULT_THEME_DATA,
                    "colors": dict(DEFAULT_THEME_DATA["colors"]),
                }

    def save_theme(self, data: Dict[str, Any]) -> None:
        with self._lock:
            self._ensure_active_dirs()
            self.theme_file.write_text(
                json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
            )

    # ---------------- Logs ----------------

    def load_logs(self) -> List[str]:
        with self._lock:
            self._ensure_active_dirs()
            if not self.logs_file.exists():
                return []
            try:
                data = json.loads(self.logs_file.read_text(encoding="utf-8"))
                return data if isinstance(data, list) else []
            except Exception:
                return []

    def append_log(self, entry: str) -> List[str]:
        with self._lock:
            logs = self.load_logs()
            logs.append(entry)
            if len(logs) > 200:
                logs = logs[-200:]
            self.logs_file.write_text(
                json.dumps(logs, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            return logs

    def clear_logs(self) -> None:
        with self._lock:
            self._ensure_active_dirs()
            self.logs_file.write_text("[]", encoding="utf-8")


# Глобальный синглтон хранилища
storage_service = StorageService()
