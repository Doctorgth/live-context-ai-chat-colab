from typing import Optional
from fastapi import APIRouter, Query

from app.repositories.workspace_repo import WorkspaceRepository

router = APIRouter()


@router.get("")
async def search_messages(
    q: str = Query(..., description="Текст поискового запроса"),
    workspace_id: Optional[str] = Query(None, description="Ограничить поиск конкретным диалогом"),
    exact_match: bool = Query(False),
    case_sensitive: bool = Query(False),
):
    if not q.strip():
        return {"results": []}
    repo = WorkspaceRepository()
    results = await repo.search_messages(
        query=q.strip(),
        workspace_id=workspace_id,
        exact_match=exact_match,
        case_sensitive=case_sensitive,
    )
    return {"results": results}