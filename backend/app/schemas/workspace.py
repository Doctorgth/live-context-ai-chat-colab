from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field
from app.schemas.common import MemoryItem


class WorkspaceBase(BaseModel):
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
    thinking_level: str = Field("auto")
    memory_enabled: bool = False
    optimize_enabled: bool = False
    auto_interpret_fs: bool = True
    ignore_pinned_messages: bool = False
    ignore_user_messages: bool = False
    ignore_ai_messages: bool = False
    global_goal: str = ""
    next_memory_id: int = 1
    memory: List[MemoryItem] = Field(default_factory=list)


class WorkspaceCreate(BaseModel):
    name: str = Field(..., max_length=120)
    base_workspace_id: Optional[str] = None


class WorkspaceUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=120)
    system_prompt: Optional[str] = None
    always_append_message: Optional[str] = None
    context_depth: Optional[int] = Field(None, ge=1, le=100)
    max_output_tokens: Optional[int] = Field(None, ge=64, le=131072)
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0)
    top_p: Optional[float] = Field(None, ge=0.0, le=1.0)
    top_k: Optional[int] = Field(None, ge=0, le=200)
    min_p: Optional[float] = Field(None, ge=0.0, le=1.0)
    presence_penalty: Optional[float] = Field(None, ge=0.0, le=2.0)
    repeat_penalty: Optional[float] = Field(None, ge=0.5, le=2.0)
    thinking_level: Optional[str] = None
    memory_enabled: Optional[bool] = None
    optimize_enabled: Optional[bool] = None
    auto_interpret_fs: Optional[bool] = None
    ignore_pinned_messages: Optional[bool] = None
    ignore_user_messages: Optional[bool] = None
    ignore_ai_messages: Optional[bool] = None
    global_goal: Optional[str] = None


class WorkspaceListResponse(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: str
    name: str
    memory_enabled: bool = False
    optimize_enabled: bool = False
    messages_count: int = 0
    memory_count: int = 0


class WorkspaceResponse(WorkspaceBase):
    model_config = ConfigDict(extra="ignore")

    id: str