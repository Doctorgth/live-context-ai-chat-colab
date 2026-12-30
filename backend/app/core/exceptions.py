class AppBaseException(Exception):
    """Базовое исключение приложения."""
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class WorkspaceNotFoundError(AppBaseException):
    def __init__(self, workspace_id: str):
        super().__init__(f"Диалог с ID '{workspace_id}' не найден.")


class MessageNotFoundError(AppBaseException):
    def __init__(self, message_id: int):
        super().__init__(f"Сообщение с ID '{message_id}' не найдено.")


class FileAccessError(AppBaseException):
    def __init__(self, filepath: str, reason: str):
        super().__init__(f"Не удалось получить доступ к файлу '{filepath}': {reason}")


class ProviderError(AppBaseException):
    """Ошибка локального инференса LLM."""
    pass


class ModelNotLoadedError(ProviderError):
    def __init__(self):
        super().__init__("Модель не загружена. Скачайте модель с HuggingFace или укажите путь к локальному файлу в настройках.")