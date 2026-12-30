from typing import List
from pydantic import BaseModel, ConfigDict, Field


class ChatStreamRequest(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "workspace_id": "e4b3c2a1-d9e8-4a7b-8c9d-0e1f2a3b4c5d",
                "message": "Объясни код в этих файлах?",
                "images": ["./data/temp_paste/e4b3c2a1-d9e8/img.png"],
                "files": ["./data/temp_paste/e4b3c2a1-d9e8/main.py"],
            }
        }
    )

    workspace_id: str = Field(..., description="Уникальный UUID диалога")
    message: str = Field(..., description="Текст нового сообщения от пользователя")
    images: List[str] = Field(default_factory=list)
    files: List[str] = Field(default_factory=list)


class ChatStreamChunk(BaseModel):
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "chunk": "В первую очередь, здесь изображена архитектура..."
            }
        }
    )

    chunk: str = Field(..., description="Очередной сгенерированный фрагмент текста от LLM")