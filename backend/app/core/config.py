from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

# Абсолютный путь к папке backend/
BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )

    PROJECT_NAME: str = "Live-Chat Colab Edition"
    VERSION: str = "3.0.0"
    API_V1_STR: str = "/api"

    # Локальные директории виртуальной машины
    DATA_DIR: Path = BASE_DIR / "data"
    MODELS_DIR: Path = BASE_DIR / "models"
    TEMP_PASTE_DIR: Path = DATA_DIR / "temp_paste"
    FRONTEND_DIST_DIR: Path = BASE_DIR.parent / "frontend" / "dist"

    # Настройки Google Диска по умолчанию
    DEFAULT_DRIVE_ROOT: str = "/content/drive/MyDrive"
    DRIVE_FOLDER_NAME: str = "live-chat-colab"

    # Лимиты
    MAX_IMAGE_MB: int = 20
    DEFAULT_MAX_TOKENS: int = 65536
    DEFAULT_CONTEXT_DEPTH: int = 10
    DEFAULT_TEMPERATURE: float = 0.7
    DEFAULT_REPEAT_PENALTY: float = 1.0


settings = Settings()