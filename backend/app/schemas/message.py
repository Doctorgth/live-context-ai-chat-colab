from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class MessageRole(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"


class MessageBase(BaseModel):
    role: MessageRole
    content: str
    is_important: bool = False
    images: List[str] = Field(default_factory=list)
    files: List[str] = Field(default_factory=list)
    fs_events: List[Dict[str, Any]] = Field(default_factory=list)


class MessageCreate(MessageBase):
    pass


class MessageUpdate(BaseModel):
    content: Optional[str] = None
    is_important: Optional[bool] = None
    images: Optional[List[str]] = None
    files: Optional[List[str]] = None


class ChatMessage(MessageBase):
    id: int