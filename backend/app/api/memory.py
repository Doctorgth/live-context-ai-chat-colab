from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.repositories.workspace_repo import WorkspaceRepository

router = APIRouter()


class GoalUpdateRequest(BaseModel):
    global_goal: str


class MemoryEntryRequest(BaseModel):
    content: str


def get_repo() -> WorkspaceRepository:
    return WorkspaceRepository()


@router.get("")
async def get_memory(workspace_id: str):
    repo = get_repo()
    state = await repo.get_memory_state(workspace_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Диалог не найден.")
    return state


@router.put("/goal")
async def set_goal(workspace_id: str, payload: GoalUpdateRequest):
    repo = get_repo()
    state = await repo.set_global_goal(workspace_id, payload.global_goal.strip())
    if state is None:
        raise HTTPException(status_code=404, detail="Диалог не найден.")
    return state


@router.post("")
async def add_memory_item(workspace_id: str, payload: MemoryEntryRequest):
    if not payload.content.strip():
        raise HTTPException(status_code=400, detail="Текст заметки не может быть пустым.")
    repo = get_repo()
    item = await repo.add_memory_item(workspace_id, payload.content)
    if item is None:
        raise HTTPException(status_code=404, detail="Диалог не найден.")
    return item


@router.put("/{memory_id}")
async def update_memory_item(workspace_id: str, memory_id: int, payload: MemoryEntryRequest):
    if not payload.content.strip():
        raise HTTPException(status_code=400, detail="Текст заметки не может быть пустым.")
    repo = get_repo()
    item = await repo.update_memory_item(workspace_id, memory_id, payload.content)
    if item is None:
        raise HTTPException(status_code=404, detail=f"Запись памяти #{memory_id} не найдена.")
    return item


@router.delete("/{memory_id}", status_code=204)
async def delete_memory_item(workspace_id: str, memory_id: int):
    repo = get_repo()
    ok = await repo.delete_memory_item(workspace_id, memory_id)
    if not ok:
        raise HTTPException(status_code=404, detail=f"Запись памяти #{memory_id} не найдена.")


@router.delete("", status_code=204)
async def clear_all_memory(workspace_id: str):
    repo = get_repo()
    ok = await repo.clear_memory(workspace_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Диалог не найден.")
