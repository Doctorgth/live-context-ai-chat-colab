import uuid
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class MemoryItem(BaseModel):
    id: int
    content: str
    created_at: str = ""
    updated_at: str = ""


class ChatMessage(BaseModel):
    id: int = Field(..., description="Уникальный инкрементный ID сообщения внутри диалога")
    role: str = Field(..., description="Роль отправителя: 'user' или 'assistant'")
    content: str = Field(..., description="Текстовое содержимое сообщения")
    is_important: bool = Field(False, description="Флаг закрепленного сообщения (📌)")
    images: List[str] = Field(default_factory=list)
    files: List[str] = Field(default_factory=list)
    fs_events: List[Dict[str, Any]] = Field(default_factory=list)


class Workspace(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str = Field(..., max_length=120)
    created_at: str = ""
    updated_at: str = ""
    system_prompt: str = "Ты — полезный ИИ-ассистент. Отвечай кратко, точно и по существу."
    always_append_message: str = ""
    context_depth: int = Field(10, ge=1, le=100)
    max_output_tokens: int = Field(65536, ge=64, le=131072)
    temperature: float = Field(0.7, ge=0.0, le=2.0)
    top_p: float = Field(0.95, ge=0.0, le=1.0)
    top_k: int = Field(20, ge=0, le=200)
    min_p: float = Field(0.0, ge=0.0, le=1.0)
    presence_penalty: float = Field(1.5, ge=0.0, le=2.0)
    repeat_penalty: float = Field(1.0, ge=0.5, le=2.0)
    thinking_level: str = Field("auto", description="Уровень размышлений: auto, off, low, medium, high")
    memory_enabled: bool = False
    optimize_enabled: bool = False
    auto_interpret_fs: bool = True
    ignore_pinned_messages: bool = False
    ignore_user_messages: bool = False
    ignore_ai_messages: bool = False
    global_goal: str = ""
    next_memory_id: int = 1
    memory: List[MemoryItem] = Field(default_factory=list)
    next_message_id: int = 1
    chat_history: List[ChatMessage] = Field(default_factory=list)