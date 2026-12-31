import copy
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from app.core.constants import DEFAULT_SYSTEM_PROMPT
from app.services.storage_service import StorageService, storage_service


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class WorkspaceRepository:
    """
    JSON-репозиторий для управления проектами/диалогами в папке dialogs/.
    """

    def __init__(self, storage: StorageService = storage_service) -> None:
        self.storage = storage

    @staticmethod
    def _normalize_dialog(raw: Dict[str, Any]) -> Dict[str, Any]:
        raw.setdefault("system_prompt", DEFAULT_SYSTEM_PROMPT)
        raw.setdefault("always_append_message", "")
        raw.setdefault("context_depth", 10)
        raw.setdefault("max_output_tokens", 65536)
        raw.setdefault("temperature", 0.7)
        raw.setdefault("top_p", 0.95)
        raw.setdefault("top_k", 20)
        raw.setdefault("min_p", 0.0)
        raw.setdefault("presence_penalty", 1.5)
        raw.setdefault("repeat_penalty", 1.0)
        raw.setdefault("thinking_level", "auto")
        raw.setdefault("memory_enabled", False)
        raw.setdefault("optimize_enabled", False)
        raw.setdefault("auto_interpret_fs", True)
        raw.setdefault("ignore_pinned_messages", False)
        raw.setdefault("ignore_user_messages", False)
        raw.setdefault("ignore_ai_messages", False)
        raw.setdefault("global_goal", "")
        raw.setdefault("next_memory_id", 1)
        raw.setdefault("memory", [])
        raw.setdefault("next_message_id", 1)
        raw.setdefault("chat_history", [])
        raw.setdefault("created_at", _now_iso())
        raw.setdefault("updated_at", _now_iso())
        return raw

    async def list_all(self) -> List[Dict[str, Any]]:
        dialogs = self.storage.list_dialogs()
        result = []
        for d in dialogs:
            d = self._normalize_dialog(d)
            result.append({
                "id": d["id"],
                "name": d["name"],
                "memory_enabled": bool(d.get("memory_enabled", False)),
                "optimize_enabled": bool(d.get("optimize_enabled", False)),
                "messages_count": len(d.get("chat_history", [])),
                "memory_count": len(d.get("memory", [])),
            })
        return result

    async def get_by_id(self, workspace_id: str) -> Optional[Dict[str, Any]]:
        dialog = self.storage.get_dialog(workspace_id)
        if not dialog:
            return None
        return self._normalize_dialog(dialog)

    async def create(self, workspace_id: str, workspace_data: Dict[str, Any]) -> Dict[str, Any]:
        cfg = self.storage.load_config()
        now = _now_iso()
        dialog = self._normalize_dialog({
            "id": workspace_id,
            "name": workspace_data.get("name", "Новый диалог"),
            "created_at": now,
            "updated_at": now,
            "system_prompt": workspace_data.get("system_prompt") or cfg.get("default_system_prompt", DEFAULT_SYSTEM_PROMPT),
            "always_append_message": workspace_data.get("always_append_message", ""),
            "context_depth": workspace_data.get("context_depth", 10),
            "max_output_tokens": workspace_data.get("max_output_tokens", 65536),
            "temperature": workspace_data.get("temperature", 0.7),
            "top_p": workspace_data.get("top_p", 0.95),
            "top_k": workspace_data.get("top_k", 20),
            "min_p": workspace_data.get("min_p", 0.0),
            "presence_penalty": workspace_data.get("presence_penalty", 1.5),
            "repeat_penalty": workspace_data.get("repeat_penalty", 1.0),
            "thinking_level": workspace_data.get("thinking_level", "auto"),
            "memory_enabled": workspace_data.get("memory_enabled", False),
            "optimize_enabled": workspace_data.get("optimize_enabled", False),
            "auto_interpret_fs": workspace_data.get("auto_interpret_fs", True),
            "ignore_pinned_messages": workspace_data.get("ignore_pinned_messages", False),
            "ignore_user_messages": workspace_data.get("ignore_user_messages", False),
            "ignore_ai_messages": workspace_data.get("ignore_ai_messages", False),
            "global_goal": workspace_data.get("global_goal", ""),
            "next_memory_id": 1,
            "memory": [],
            "next_message_id": 1,
            "chat_history": [],
        })
        return self.storage.save_dialog(dialog)

    async def update(self, workspace_id: str, update_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        dialog = await self.get_by_id(workspace_id)
        if not dialog:
            return None
        for k, v in update_data.items():
            if v is not None and k in dialog:
                dialog[k] = v
        dialog["updated_at"] = _now_iso()
        return self.storage.save_dialog(dialog)

    async def save_full(self, dialog: Dict[str, Any]) -> Dict[str, Any]:
        dialog["updated_at"] = _now_iso()
        return self.storage.save_dialog(dialog)

    async def clone(self, workspace_id: str, new_id: str, new_name: Optional[str] = None) -> Optional[Dict[str, Any]]:
        source = await self.get_by_id(workspace_id)
        if not source:
            return None
        cloned = copy.deepcopy(source)
        now = _now_iso()
        cloned["id"] = new_id
        cloned["name"] = new_name or f"{source['name']} (Копия)"
        cloned["created_at"] = now
        cloned["updated_at"] = now
        return self.storage.save_dialog(cloned)

    async def delete(self, workspace_id: str) -> bool:
        return self.storage.delete_dialog(workspace_id)

    # ---------------- Messages ----------------

    async def add_message(self, workspace_id: str, message_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        dialog = await self.get_by_id(workspace_id)
        if not dialog:
            return None

        history: List[Dict[str, Any]] = dialog.setdefault("chat_history", [])
        next_id = int(dialog.get("next_message_id") or 1)
        if history:
            max_existing = max(int(m["id"]) for m in history)
            next_id = max(next_id, max_existing + 1)

        msg = {
            "id": next_id,
            "role": message_data["role"],
            "content": message_data["content"],
            "is_important": bool(message_data.get("is_important", False)),
            "images": list(message_data.get("images", [])),
            "files": list(message_data.get("files", [])),
            "fs_events": list(message_data.get("fs_events", [])),
        }
        history.append(msg)
        dialog["next_message_id"] = next_id + 1
        await self.save_full(dialog)
        return msg

    async def update_message(
        self, workspace_id: str, message_id: int, update_fields: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        dialog = await self.get_by_id(workspace_id)
        if not dialog:
            return None
        for msg in dialog.get("chat_history", []):
            if int(msg["id"]) == message_id:
                for key, val in update_fields.items():
                    if val is not None and key in msg:
                        msg[key] = val
                await self.save_full(dialog)
                return msg
        return None

    async def delete_message(self, workspace_id: str, message_id: int) -> bool:
        dialog = await self.get_by_id(workspace_id)
        if not dialog:
            return False
        history = dialog.get("chat_history", [])
        before = len(history)
        dialog["chat_history"] = [m for m in history if int(m["id"]) != message_id]
        if len(dialog["chat_history"]) < before:
            await self.save_full(dialog)
            return True
        return False

    async def get_messages_paginated(
        self, workspace_id: str, before_id: Optional[int] = None, limit: int = 50
    ) -> List[Dict[str, Any]]:
        dialog = await self.get_by_id(workspace_id)
        if not dialog:
            return []
        history = sorted(dialog.get("chat_history", []), key=lambda x: int(x["id"]))
        if before_id is not None:
            history = [m for m in history if int(m["id"]) < before_id]
        return history[-limit:] if limit > 0 else history

    async def get_messages_around_id(
        self, workspace_id: str, target_id: int, limit: int = 50
    ) -> List[Dict[str, Any]]:
        dialog = await self.get_by_id(workspace_id)
        if not dialog:
            return []
        history = sorted(dialog.get("chat_history", []), key=lambda x: int(x["id"]))
        filtered = [m for m in history if int(m["id"]) <= target_id + 10]
        return filtered[-limit:] if limit > 0 else filtered

    async def search_messages(
        self,
        query: str,
        workspace_id: Optional[str] = None,
        exact_match: bool = False,
        case_sensitive: bool = False,
    ) -> List[Dict[str, Any]]:
        flags = 0 if case_sensitive else re.IGNORECASE
        if exact_match:
            pattern = rf"(?<![a-zA-Z0-9а-яА-ЯёЁ]){re.escape(query)}(?![a-zA-Z0-9а-яА-ЯёЁ])"
        else:
            pattern = re.escape(query)
        regex = re.compile(pattern, flags)

        dialogs = []
        if workspace_id:
            d = await self.get_by_id(workspace_id)
            if d:
                dialogs.append(d)
        else:
            dialogs = [self._normalize_dialog(d) for d in self.storage.list_dialogs()]

        results: List[Dict[str, Any]] = []
        for d in dialogs:
            for msg in d.get("chat_history", []):
                content = msg.get("content", "")
                if regex.search(content):
                    results.append({
                        "id": msg["id"],
                        "workspace_id": d["id"],
                        "workspace_name": d["name"],
                        "role": msg["role"],
                        "content": content,
                    })
        return results

    # ---------------- Memory & Global Goal ----------------

    async def get_memory_state(self, workspace_id: str) -> Optional[Dict[str, Any]]:
        dialog = await self.get_by_id(workspace_id)
        if not dialog:
            return None
        return {
            "global_goal": dialog.get("global_goal", ""),
            "next_memory_id": int(dialog.get("next_memory_id") or 1),
            "memory": list(dialog.get("memory", [])),
        }

    async def set_global_goal(self, workspace_id: str, global_goal: str) -> Optional[Dict[str, Any]]:
        dialog = await self.get_by_id(workspace_id)
        if not dialog:
            return None
        dialog["global_goal"] = global_goal
        await self.save_full(dialog)
        return await self.get_memory_state(workspace_id)

    async def add_memory_item(self, workspace_id: str, content: str) -> Optional[Dict[str, Any]]:
        dialog = await self.get_by_id(workspace_id)
        if not dialog:
            return None
        memory_list = dialog.setdefault("memory", [])
        next_id = int(dialog.get("next_memory_id") or 1)
        if memory_list:
            next_id = max(next_id, max(int(i["id"]) for i in memory_list) + 1)
        now = _now_iso()
        item = {
            "id": next_id,
            "content": content.strip(),
            "created_at": now,
            "updated_at": now,
        }
        memory_list.append(item)
        dialog["next_memory_id"] = next_id + 1
        await self.save_full(dialog)
        return item

    async def update_memory_item(
        self, workspace_id: str, memory_id: int, content: str
    ) -> Optional[Dict[str, Any]]:
        dialog = await self.get_by_id(workspace_id)
        if not dialog:
            return None
        for item in dialog.get("memory", []):
            if int(item["id"]) == memory_id:
                item["content"] = content.strip()
                item["updated_at"] = _now_iso()
                await self.save_full(dialog)
                return item
        return None

    async def delete_memory_item(self, workspace_id: str, memory_id: int) -> bool:
        dialog = await self.get_by_id(workspace_id)
        if not dialog:
            return False
        memory_list = dialog.get("memory", [])
        before = len(memory_list)
        dialog["memory"] = [i for i in memory_list if int(i["id"]) != memory_id]
        if len(dialog["memory"]) < before:
            await self.save_full(dialog)
            return True
        return False

    async def clear_memory(self, workspace_id: str) -> bool:
        dialog = await self.get_by_id(workspace_id)
        if not dialog:
            return False
        dialog["memory"] = []
        await self.save_full(dialog)
        return True