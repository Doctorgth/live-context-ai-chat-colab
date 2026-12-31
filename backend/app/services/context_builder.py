from typing import Any, Dict, List, Optional

from app.core.constants import DEFAULT_MEMORY_PROMPT, DEFAULT_OPTIMIZE_PROMPT
from app.core.fs_engine import FsEngine
from app.services.file_service import FileService
from app.services.storage_service import StorageService, storage_service


class ContextBuilder:
    def __init__(self, storage: StorageService = storage_service) -> None:
        self.file_service = FileService()
        self.storage = storage

    def _resolve_attachment_path(self, f_path: str) -> str:
        if f_path.startswith("/images/"):
            rel = f_path.replace("/images/", "", 1)
            return str(self.storage.temp_paste_dir / rel)
        return f_path

    async def build(
        self,
        dialog: Dict[str, Any],
        user_message: str,
        user_files: Optional[List[str]] = None,
        current_msg_id: Optional[int] = None,
        exclude_message_id: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Собирает финальный system_instruction, историю диалога и текущий запрос:
        - Базовый system_prompt
        - Если memory_enabled: инструкция FS-MEMORY + GLOBAL GOAL + PROJECT MEMORY
        - Если optimize_enabled: инструкция FS-OPTIMIZE + префикс <fs_num id=N> к каждому сообщению
        - Фильтрация истории (pinned + последние N сообщений с учетом ignore-флагов)
        """
        cfg = self.storage.load_config()

        system_prompt = dialog.get("system_prompt") or ""
        raw_history = list(dialog.get("chat_history") or [])
        if exclude_message_id is not None:
            raw_history = [m for m in raw_history if int(m["id"]) != int(exclude_message_id)]

        context_depth = dialog.get("context_depth", 10)
        always_append = dialog.get("always_append_message") or ""
        ignore_pinned = bool(dialog.get("ignore_pinned_messages", False))
        ignore_user = bool(dialog.get("ignore_user_messages", False))
        ignore_ai = bool(dialog.get("ignore_ai_messages", False))
        memory_enabled = bool(dialog.get("memory_enabled", False))
        optimize_enabled = bool(dialog.get("optimize_enabled", False))
        thinking_level = (dialog.get("thinking_level") or "auto").strip().lower()

        # 1. Системная инструкция
        system_parts: List[str] = []
        if system_prompt.strip():
            system_parts.append(system_prompt.strip())

        if thinking_level == "off":
            system_parts.append("/no_think\nОтвечай сразу без рассуждений и без блока <think>.")
        elif thinking_level == "low":
            system_parts.append("Размышляй максимально кратко (2–4 строки в <think>) и сразу переходи к ответу.")
        elif thinking_level == "medium":
            system_parts.append("Проводи умеренные, лаконичные размышления перед ответом.")
        elif thinking_level == "high":
            system_parts.append("/think\nПроводи глубокий, подробный пошаговый анализ перед финальным ответом.")

        if memory_enabled:
            mem_prompt = cfg.get("memory_system_prompt") or DEFAULT_MEMORY_PROMPT
            system_parts.append(mem_prompt.strip())

            goal_text = (dialog.get("global_goal") or "").strip()
            goal_block = f"=== GLOBAL GOAL ===\n{goal_text if goal_text else '(не задана — при необходимости установите через <fs_goal>)'}"
            system_parts.append(goal_block)

            mem_items = sorted(dialog.get("memory") or [], key=lambda x: int(x["id"]))
            if mem_items:
                lines = [f"=== PROJECT MEMORY ({len(mem_items)}) ==="]
                for item in mem_items:
                    lines.append(f"[MEMORY ID: {item['id']}]\n{item['content']}\n[/MEMORY ID: {item['id']}]")
                system_parts.append("\n".join(lines))
            else:
                system_parts.append("=== PROJECT MEMORY (0) ===\n(память пока пуста)")

        if optimize_enabled:
            opt_prompt = cfg.get("optimize_system_prompt") or DEFAULT_OPTIMIZE_PROMPT
            system_parts.append(opt_prompt.strip())

        system_instruction = "\n\n".join(system_parts)

        # 2. Фильтрация истории (Pinned + Recent N)
        pinned_messages = [] if ignore_pinned else [m for m in raw_history if m.get("is_important")]
        normal_messages = [m for m in raw_history if not m.get("is_important")]

        if ignore_user:
            normal_messages = [m for m in normal_messages if m.get("role") != "user"]
        if ignore_ai:
            normal_messages = [m for m in normal_messages if m.get("role") != "assistant"]

        if context_depth >= 100:
            recent_normals = normal_messages
        else:
            recent_normals = normal_messages[-context_depth:] if context_depth > 0 else []

        seen_ids = set()
        combined_raw = sorted(pinned_messages + recent_normals, key=lambda x: int(x["id"]))
        final_history: List[Dict[str, Any]] = []

        for msg in combined_raw:
            msg_id = int(msg["id"])
            if msg_id in seen_ids:
                continue
            seen_ids.add(msg_id)

            role = msg.get("role", "user")
            content = msg.get("content", "")
            msg_files = msg.get("files") or []

            # Из прошлых ответов модели вырезаем блоки размышлений и управляющие FS-теги
            # (цель, память, удаление сообщений), чтобы не засорять контекст.
            # Остальные теги и оригинал на диске не затрагиваются.
            if role == "assistant":
                content = FsEngine.strip_thinking_tags(content)
                content = FsEngine.strip_fs_control_tags(content)
                if not content and not msg_files and not (msg.get("images") or []):
                    continue

            if msg_files:
                actual_paths = [self._resolve_attachment_path(fp) for fp in msg_files]
                files_text = await self.file_service.read_multiple_files(actual_paths)
                if files_text:
                    content = f"{files_text}\n\n[USER MESSAGE]:\n{content}"

            if optimize_enabled:
                content = f"<fs_num id={msg_id}>\n{content}"

            final_history.append({
                "id": msg_id,
                "role": msg.get("role", "user"),
                "content": content,
                "is_important": bool(msg.get("is_important", False)),
                "images": msg.get("images") or [],
            })

        # 3. Текущее сообщение пользователя
        current_files_content = ""
        if user_files:
            actual_paths = [self._resolve_attachment_path(fp) for fp in user_files]
            current_files_content = await self.file_service.read_multiple_files(actual_paths)

        final_user_message = ""
        if current_files_content:
            final_user_message += f"{current_files_content}\n\n[USER MESSAGE]:\n"
        final_user_message += user_message

        if always_append:
            final_user_message += f"\n\n---\n{always_append}"

        if optimize_enabled and current_msg_id is not None:
            final_user_message = f"<fs_num id={current_msg_id}>\n{final_user_message}"

        if thinking_level == "off" and "/no_think" not in final_user_message:
            final_user_message = f"{final_user_message}\n/no_think"

        return {
            "system_instruction": system_instruction,
            "chat_history": final_history,
            "current_text": final_user_message,
            "current_images": [],
            "thinking_level": thinking_level,
        }