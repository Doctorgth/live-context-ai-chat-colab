from datetime import datetime
from typing import List
from app.services.storage_service import StorageService, storage_service


class LogRepository:
    """
    Репозиторий системных логов, сохраняемых в JSON в активном хранилище
    (локальная папка data/ или папка Google Диска live-chat-colab/).
    """

    def __init__(self, storage: StorageService = storage_service) -> None:
        self.storage = storage

    async def get_logs(self) -> List[str]:
        logs = self.storage.load_logs()
        return logs[-100:]

    async def add_log(self, message: str) -> str:
        ts = datetime.now().strftime("%H:%M:%S")
        formatted = f"[{ts}] {message}"
        self.storage.append_log(formatted)
        return formatted

    async def clear_logs(self) -> bool:
        self.storage.clear_logs()
        return True