import asyncio
import os
from pathlib import Path
from typing import Any, Dict, List
import aiofiles


class FileService:
    """
    Сервис для просмотра директорий (выбор модели на диске) и чтения текстовых вложений в чат.
    """

    def __init__(self, allowed_extensions: List[str] = None):
        self.allowed_extensions = allowed_extensions or [
            ".py", ".js", ".ts", ".vue", ".json", ".txt", ".md", ".html", ".css",
            ".gitignore", ".yaml", ".yml", ".env", ".sql", ".sh", ".csv", ".tsv",
        ]
        self.model_extensions = {".gguf", ".bin", ".safetensors"}

    def _is_safe_path(self, path: str) -> bool:
        return os.path.exists(path) and any(path.lower().endswith(ext) for ext in self.allowed_extensions)

    async def list_directory(self, target_path: str) -> List[Dict[str, Any]]:
        expanded_path = os.path.expanduser(target_path)
        path_obj = Path(expanded_path)

        if not path_obj.exists() or not path_obj.is_dir():
            raise FileNotFoundError(f"Путь не найден или не является директорией: {target_path}")

        items = []
        try:
            with os.scandir(expanded_path) as it:
                for entry in it:
                    is_dir = entry.is_dir()
                    file_ext = os.path.splitext(entry.name)[1].lower()
                    items.append({
                        "name": entry.name,
                        "path": entry.path,
                        "is_dir": is_dir,
                        "is_model": (not is_dir) and (file_ext in self.model_extensions),
                        "is_readable": is_dir or file_ext in self.allowed_extensions or file_ext in self.model_extensions,
                        "size": entry.stat().st_size if not is_dir else 0,
                    })
        except PermissionError:
            raise PermissionError(f"Нет доступа к директории: {target_path}")

        items.sort(key=lambda x: (not x["is_dir"], x["name"].lower()))
        return items

    async def read_file(self, file_path: str) -> str:
        if not self._is_safe_path(file_path):
            return f"\n[FILE ERROR: Cannot access or unsupported format: {file_path}]\n"
        try:
            abs_path = os.path.abspath(file_path)
            async with aiofiles.open(file_path, mode="r", encoding="utf-8", errors="replace") as f:
                content = await f.read()
                return f"\n--- ATTACHED FILE: {os.path.basename(abs_path)} ---\n{content}\n"
        except Exception as e:
            return f"\n[FILE READ ERROR ({file_path}): {str(e)}]\n"

    async def read_multiple_files(self, file_paths: List[str]) -> str:
        actual_files = [
            os.path.abspath(os.path.expanduser(p))
            for p in file_paths
            if os.path.isfile(os.path.abspath(os.path.expanduser(p)))
        ]
        if not actual_files:
            return ""
        results = await asyncio.gather(*[self.read_file(f) for f in actual_files])
        return "".join(results)