import uuid
from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.core.constants import (
    DEFAULT_MEMORY_PROMPT,
    DEFAULT_OPTIMIZE_PROMPT,
    DEFAULT_SYSTEM_PROMPT,
)
from app.services.storage_service import default_system_prompt_presets, storage_service

router = APIRouter()


class PromptsConfigUpdate(BaseModel):
    default_system_prompt: Optional[str] = None
    memory_system_prompt: Optional[str] = None
    optimize_system_prompt: Optional[str] = None


class SystemPromptPresetCreate(BaseModel):
    name: str
    content: str


class SystemPromptPresetUpdate(BaseModel):
    name: Optional[str] = None
    content: Optional[str] = None


@router.get("/prompts")
async def get_prompts():
    cfg = storage_service.load_config()
    return {
        "default_system_prompt": cfg.get("default_system_prompt", DEFAULT_SYSTEM_PROMPT),
        "memory_system_prompt": cfg.get("memory_system_prompt", DEFAULT_MEMORY_PROMPT),
        "optimize_system_prompt": cfg.get("optimize_system_prompt", DEFAULT_OPTIMIZE_PROMPT),
    }


@router.put("/prompts")
async def update_prompts(payload: PromptsConfigUpdate):
    update_data = {k: v for k, v in payload.model_dump(exclude_unset=True).items() if v is not None}
    cfg = storage_service.save_config(update_data)
    return {
        "default_system_prompt": cfg.get("default_system_prompt", DEFAULT_SYSTEM_PROMPT),
        "memory_system_prompt": cfg.get("memory_system_prompt", DEFAULT_MEMORY_PROMPT),
        "optimize_system_prompt": cfg.get("optimize_system_prompt", DEFAULT_OPTIMIZE_PROMPT),
    }


@router.post("/prompts/reset")
async def reset_prompts():
    cfg = storage_service.save_config({
        "default_system_prompt": DEFAULT_SYSTEM_PROMPT,
        "memory_system_prompt": DEFAULT_MEMORY_PROMPT,
        "optimize_system_prompt": DEFAULT_OPTIMIZE_PROMPT,
    })
    return {
        "default_system_prompt": cfg["default_system_prompt"],
        "memory_system_prompt": cfg["memory_system_prompt"],
        "optimize_system_prompt": cfg["optimize_system_prompt"],
    }


@router.get("/system-prompts")
async def list_system_prompt_presets():
    cfg = storage_service.load_config()
    presets = cfg.get("system_prompt_presets")
    if not isinstance(presets, list):
        presets = default_system_prompt_presets()
        storage_service.save_config({"system_prompt_presets": presets})
    return {"presets": presets}


@router.post("/system-prompts")
async def create_system_prompt_preset(payload: SystemPromptPresetCreate):
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Название пресета не может быть пустым.")
    cfg = storage_service.load_config()
    presets = list(cfg.get("system_prompt_presets") or [])
    new_preset = {
        "id": uuid.uuid4().hex[:10],
        "name": name,
        "content": payload.content,
    }
    presets.append(new_preset)
    storage_service.save_config({"system_prompt_presets": presets})
    return {"preset": new_preset, "presets": presets}


@router.put("/system-prompts/{preset_id}")
async def update_system_prompt_preset(preset_id: str, payload: SystemPromptPresetUpdate):
    cfg = storage_service.load_config()
    presets = list(cfg.get("system_prompt_presets") or [])
    target = next((p for p in presets if p.get("id") == preset_id), None)
    if not target:
        raise HTTPException(status_code=404, detail="Пресет не найден.")
    if payload.name is not None:
        clean_name = payload.name.strip()
        if not clean_name:
            raise HTTPException(status_code=400, detail="Название пресета не может быть пустым.")
        target["name"] = clean_name
    if payload.content is not None:
        target["content"] = payload.content
    storage_service.save_config({"system_prompt_presets": presets})
    return {"preset": target, "presets": presets}


@router.delete("/system-prompts/{preset_id}")
async def delete_system_prompt_preset(preset_id: str):
    cfg = storage_service.load_config()
    presets = list(cfg.get("system_prompt_presets") or [])
    filtered = [p for p in presets if p.get("id") != preset_id]
    if len(filtered) == len(presets):
        raise HTTPException(status_code=404, detail="Пресет не найден.")
    storage_service.save_config({"system_prompt_presets": filtered})
    return {"presets": filtered}
