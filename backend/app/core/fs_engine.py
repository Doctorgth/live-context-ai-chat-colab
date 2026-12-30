import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _strip_outer_newlines(text: str) -> str:
    if text.startswith("\r\n"):
        text = text[2:]
    elif text.startswith("\n"):
        text = text[1:]
    if text.endswith("\r\n"):
        text = text[:-2]
    elif text.endswith("\n"):
        text = text[:-1]
    return text


@dataclass
class FsExecutionEvent:
    tag: str
    action: str
    success: bool
    message: str
    memory_id: Optional[int] = None
    message_id: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "tag": self.tag,
            "action": self.action,
            "success": self.success,
            "message": self.message,
            "memory_id": self.memory_id,
            "message_id": self.message_id,
        }


@dataclass
class FsExecutionSummary:
    events: List[FsExecutionEvent] = field(default_factory=list)
    goal_updated: bool = False
    new_goal: Optional[str] = None
    memory_changed: bool = False
    deleted_message_ids: List[int] = field(default_factory=list)


class FsEngine:
    """
    Ядро исполнения FS-команд управления памятью (<fs_goal>, <fs_memory>)
    и оптимизации диалога (<fs_delete_message>).
    """

    ATTR_RE = re.compile(
        r'([a-zA-Z0-9_\-]+)\s*=\s*(?:"([^"]*)"|\'([^\']*)\'|([a-zA-Z0-9_\-]+))'
    )

    GOAL_RE = re.compile(
        r"<\s*fs_goal(?:\s+[^>]*)?\s*>(.*?)<\s*/\s*fs_goal\s*>",
        re.IGNORECASE | re.DOTALL,
    )

    MEMORY_PAIR_RE = re.compile(
        r"<\s*fs_memory(\s+[^>]*)?\s*>(.*?)<\s*/\s*fs_memory\s*>",
        re.IGNORECASE | re.DOTALL,
    )
    MEMORY_SELF_RE = re.compile(
        r"<\s*fs_memory(\s+[^>]*)?\s*/\s*>",
        re.IGNORECASE,
    )

    DELETE_MSG_RE = re.compile(
        r"<\s*fs_delete_message(\s+[^>]*)?\s*(?:/>|>\s*(?:<\s*/\s*fs_delete_message\s*>)?)",
        re.IGNORECASE,
    )

    THINK_PAIR_RE = re.compile(
        r"<\s*(think|thought|reasoning)\s*>[\s\S]*?<\s*/\s*\1\s*>",
        re.IGNORECASE,
    )
    THINK_CLOSE_ONLY_RE = re.compile(
        r"<\s*/\s*(think|thought|reasoning)\s*>",
        re.IGNORECASE,
    )
    THINK_OPEN_UNCLOSED_RE = re.compile(
        r"<\s*(think|thought|reasoning)\s*>[\s\S]*$",
        re.IGNORECASE,
    )

    @classmethod
    def strip_thinking_tags(cls, text: str) -> str:
        """
        Вырезает блоки размышлений модели (<think>...</think>, одиночный ...</think>,
        а также <thought> / <reasoning>). Оригинал на диске не затрагивается.
        """
        if not text:
            return ""
        cleaned = cls.THINK_PAIR_RE.sub("", text)
        close_match = cls.THINK_CLOSE_ONLY_RE.search(cleaned)
        if close_match:
            cleaned = cleaned[close_match.end():]
        cleaned = cls.THINK_OPEN_UNCLOSED_RE.sub("", cleaned)
        return cleaned.strip()

    @classmethod
    def strip_fs_control_tags(cls, text: str) -> str:
        """
        Вырезает ТОЛЬКО управляющие FS-теги (<fs_goal>, <fs_memory>, <fs_delete_message>)
        и их содержимое. Любые другие теги остаются нетронутыми.
        """
        if not text:
            return ""
        cleaned = cls.GOAL_RE.sub("", text)
        cleaned = cls.MEMORY_PAIR_RE.sub("", cleaned)
        cleaned = cls.MEMORY_SELF_RE.sub("", cleaned)
        cleaned = cls.DELETE_MSG_RE.sub("", cleaned)
        cleaned = re.sub(r"[ \t]+\n", "\n", cleaned)
        cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
        return cleaned.strip()

    @staticmethod
    def events_to_log_entries(events: List[FsExecutionEvent], source: str = "авто") -> List[str]:
        """
        Формирует человекочитаемые записи для системного лога о действиях модели.
        """
        entries: List[str] = []
        for ev in events:
            prefix = f"[FS-Optimize][{source}]" if ev.tag == "fs_delete_message" else f"[FS-Memory][{source}]"
            status_prefix = "" if ev.success else "[Ошибка] "
            entries.append(f"{prefix} {status_prefix}{ev.message}")
        return entries

    @classmethod
    def parse_attributes(cls, raw_attrs: str) -> Dict[str, str]:
        attrs: Dict[str, str] = {}
        if not raw_attrs:
            return attrs
        for m in cls.ATTR_RE.finditer(raw_attrs):
            val = m.group(2) if m.group(2) is not None else (m.group(3) if m.group(3) is not None else m.group(4))
            attrs[m.group(1).lower()] = (val or "").strip()
        return attrs

    def execute_on_dialog(
        self,
        raw_text: str,
        dialog: Dict[str, Any],
        allow_memory: bool = True,
        allow_optimize: bool = True,
    ) -> FsExecutionSummary:
        summary = FsExecutionSummary()
        if not raw_text:
            return summary

        # Исполняем FS-теги только из финального ответа (вне блока размышлений <think>...</think>)
        actionable_text = self.strip_thinking_tags(raw_text)
        if not actionable_text:
            return summary

        if allow_memory:
            self._process_goal_commands(actionable_text, dialog, summary)
            self._process_memory_commands(actionable_text, dialog, summary)

        if allow_optimize:
            self._process_delete_message_commands(actionable_text, dialog, summary)

        return summary

    def _process_goal_commands(
        self, raw_text: str, dialog: Dict[str, Any], summary: FsExecutionSummary
    ) -> None:
        for m in self.GOAL_RE.finditer(raw_text):
            goal_text = _strip_outer_newlines(m.group(1)).strip()
            if not goal_text:
                summary.events.append(
                    FsExecutionEvent(
                        tag="fs_goal",
                        action="set",
                        success=False,
                        message="Пустая глобальная цель пропущена.",
                    )
                )
                continue
            dialog["global_goal"] = goal_text
            summary.goal_updated = True
            summary.new_goal = goal_text
            short_goal = goal_text if len(goal_text) <= 80 else goal_text[:77] + "..."
            summary.events.append(
                FsExecutionEvent(
                    tag="fs_goal",
                    action="set",
                    success=True,
                    message=f"Глобальная цель диалога обновлена: «{short_goal}»",
                )
            )

    def _process_memory_commands(
        self, raw_text: str, dialog: Dict[str, Any], summary: FsExecutionSummary
    ) -> None:
        memory_list: List[Dict[str, Any]] = dialog.setdefault("memory", [])
        next_id = int(dialog.get("next_memory_id") or 1)
        if memory_list:
            max_existing = max(int(item["id"]) for item in memory_list)
            next_id = max(next_id, max_existing + 1)

        commands = []
        for m in self.MEMORY_PAIR_RE.finditer(raw_text):
            commands.append((m.start(), m.group(1) or "", _strip_outer_newlines(m.group(2)).strip()))
        for m in self.MEMORY_SELF_RE.finditer(raw_text):
            commands.append((m.start(), m.group(1) or "", ""))

        commands.sort(key=lambda x: x[0])

        for _, raw_attrs, content in commands:
            attrs = self.parse_attributes(raw_attrs)
            action = attrs.get("action", "").lower().strip()
            raw_id = attrs.get("id", "").strip()

            if not action:
                action = "edit" if raw_id else "add"

            if action == "add":
                if not content:
                    summary.events.append(
                        FsExecutionEvent(
                            tag="fs_memory",
                            action="add",
                            success=False,
                            message="Нельзя добавить пустую запись памяти.",
                        )
                    )
                    continue
                now = _now_iso()
                mem_id = next_id
                next_id += 1
                memory_list.append(
                    {
                        "id": mem_id,
                        "content": content,
                        "created_at": now,
                        "updated_at": now,
                    }
                )
                dialog["next_memory_id"] = next_id
                summary.memory_changed = True
                summary.events.append(
                    FsExecutionEvent(
                        tag="fs_memory",
                        action="add",
                        success=True,
                        memory_id=mem_id,
                        message=f"Добавлена запись памяти #{mem_id}.",
                    )
                )

            elif action == "edit":
                if not raw_id.isdigit():
                    summary.events.append(
                        FsExecutionEvent(
                            tag="fs_memory",
                            action="edit",
                            success=False,
                            message="Для редактирования памяти требуется числовой id.",
                        )
                    )
                    continue
                mem_id = int(raw_id)
                target = next((item for item in memory_list if int(item["id"]) == mem_id), None)
                if not target:
                    summary.events.append(
                        FsExecutionEvent(
                            tag="fs_memory",
                            action="edit",
                            success=False,
                            memory_id=mem_id,
                            message=f"Запись памяти #{mem_id} не найдена.",
                        )
                    )
                    continue
                if not content:
                    summary.events.append(
                        FsExecutionEvent(
                            tag="fs_memory",
                            action="edit",
                            success=False,
                            memory_id=mem_id,
                            message=f"Пустой текст для обновления памяти #{mem_id}.",
                        )
                    )
                    continue
                target["content"] = content
                target["updated_at"] = _now_iso()
                summary.memory_changed = True
                summary.events.append(
                    FsExecutionEvent(
                        tag="fs_memory",
                        action="edit",
                        success=True,
                        memory_id=mem_id,
                        message=f"Обновлена запись памяти #{mem_id}.",
                    )
                )

            elif action == "delete":
                if not raw_id.isdigit():
                    summary.events.append(
                        FsExecutionEvent(
                            tag="fs_memory",
                            action="delete",
                            success=False,
                            message="Для удаления памяти требуется числовой id.",
                        )
                    )
                    continue
                mem_id = int(raw_id)
                before_len = len(memory_list)
                memory_list[:] = [item for item in memory_list if int(item["id"]) != mem_id]
                if len(memory_list) < before_len:
                    summary.memory_changed = True
                    summary.events.append(
                        FsExecutionEvent(
                            tag="fs_memory",
                            action="delete",
                            success=True,
                            memory_id=mem_id,
                            message=f"Удалена запись памяти #{mem_id}.",
                        )
                    )
                else:
                    summary.events.append(
                        FsExecutionEvent(
                            tag="fs_memory",
                            action="delete",
                            success=False,
                            memory_id=mem_id,
                            message=f"Запись памяти #{mem_id} не найдена.",
                        )
                    )

            else:
                summary.events.append(
                    FsExecutionEvent(
                        tag="fs_memory",
                        action=action,
                        success=False,
                        message=f"Неизвестное действие '{action}' для fs_memory.",
                    )
                )

    def _process_delete_message_commands(
        self, raw_text: str, dialog: Dict[str, Any], summary: FsExecutionSummary
    ) -> None:
        chat_history: List[Dict[str, Any]] = dialog.setdefault("chat_history", [])
        seen_ids = set()

        for m in self.DELETE_MSG_RE.finditer(raw_text):
            attrs = self.parse_attributes(m.group(1) or "")
            raw_id = attrs.get("id", "").strip()
            if not raw_id.isdigit():
                summary.events.append(
                    FsExecutionEvent(
                        tag="fs_delete_message",
                        action="delete",
                        success=False,
                        message="Для <fs_delete_message> требуется числовой атрибут id.",
                    )
                )
                continue

            msg_id = int(raw_id)
            if msg_id in seen_ids:
                continue
            seen_ids.add(msg_id)

            before_len = len(chat_history)
            chat_history[:] = [msg for msg in chat_history if int(msg["id"]) != msg_id]
            if len(chat_history) < before_len:
                summary.deleted_message_ids.append(msg_id)
                summary.events.append(
                    FsExecutionEvent(
                        tag="fs_delete_message",
                        action="delete",
                        success=True,
                        message_id=msg_id,
                        message=f"Удалено сообщение #{msg_id} из истории диалога.",
                    )
                )
            else:
                summary.events.append(
                    FsExecutionEvent(
                        tag="fs_delete_message",
                        action="delete",
                        success=False,
                        message_id=msg_id,
                        message=f"Сообщение #{msg_id} не найдено в диалоге.",
                    )
                )
