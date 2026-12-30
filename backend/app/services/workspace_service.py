import uuid
from typing import Any, Dict, List, Optional

from app.repositories.workspace_repo import WorkspaceRepository
from app.schemas.workspace import WorkspaceCreate, WorkspaceUpdate


class WorkspaceService:
    def __init__(self) -> None:
        self.repo = WorkspaceRepository()

    async def get_all_workspaces(self) -> List[Dict[str, Any]]:
        return await self.repo.list_all()

    async def get_workspace(self, workspace_id: str) -> Optional[Dict[str, Any]]:
        return await self.repo.get_by_id(workspace_id)

    async def create_workspace(self, data: WorkspaceCreate) -> Optional[Dict[str, Any]]:
        new_id = str(uuid.uuid4())
        if data.base_workspace_id:
            return await self.repo.clone(data.base_workspace_id, new_id, new_name=data.name)
        return await self.repo.create(new_id, {"name": data.name})

    async def update_workspace(self, workspace_id: str, data: WorkspaceUpdate) -> Optional[Dict[str, Any]]:
        update_data = data.model_dump(exclude_unset=True)
        return await self.repo.update(workspace_id, update_data)

    async def delete_workspace(self, workspace_id: str) -> bool:
        return await self.repo.delete(workspace_id)