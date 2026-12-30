import uuid
from typing import List
from fastapi import APIRouter, HTTPException, status

from app.repositories.workspace_repo import WorkspaceRepository
from app.schemas.workspace import (
    WorkspaceCreate,
    WorkspaceListResponse,
    WorkspaceResponse,
    WorkspaceUpdate,
)

router = APIRouter()


def get_workspace_repo() -> WorkspaceRepository:
    return WorkspaceRepository()


@router.get("", response_model=List[WorkspaceListResponse])
async def list_workspaces():
    repo = get_workspace_repo()
    items = await repo.list_all()
    if not items:
        default_id = str(uuid.uuid4())
        created = await repo.create(default_id, {"name": "Основной диалог"})
        return [
            {
                "id": created["id"],
                "name": created["name"],
                "memory_enabled": bool(created.get("memory_enabled", False)),
                "optimize_enabled": bool(created.get("optimize_enabled", False)),
                "messages_count": len(created.get("chat_history", [])),
                "memory_count": len(created.get("memory", [])),
            }
        ]
    return items


@router.get("/{workspace_id}", response_model=WorkspaceResponse)
async def get_workspace(workspace_id: str):
    repo = get_workspace_repo()
    ws = await repo.get_by_id(workspace_id)
    if not ws:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Диалог {workspace_id} не найден.")
    return ws


@router.post("", response_model=WorkspaceResponse, status_code=status.HTTP_201_CREATED)
async def create_workspace(payload: WorkspaceCreate):
    repo = get_workspace_repo()
    new_id = str(uuid.uuid4())
    if payload.base_workspace_id:
        cloned = await repo.clone(payload.base_workspace_id, new_id, new_name=payload.name)
        if not cloned:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Диалог-донор {payload.base_workspace_id} не найден.",
            )
        return cloned
    return await repo.create(new_id, {"name": payload.name})


@router.put("/{workspace_id}", response_model=WorkspaceResponse)
async def update_workspace(workspace_id: str, payload: WorkspaceUpdate):
    repo = get_workspace_repo()
    update_data = payload.model_dump(exclude_unset=True)
    updated = await repo.update(workspace_id, update_data)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Диалог {workspace_id} не найден.")
    return updated


@router.delete("/{workspace_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_workspace(workspace_id: str):
    repo = get_workspace_repo()
    deleted = await repo.delete(workspace_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Диалог {workspace_id} не найден.")