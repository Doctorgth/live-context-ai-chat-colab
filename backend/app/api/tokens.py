from typing import List
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.repositories.workspace_repo import WorkspaceRepository
from app.services.context_builder import ContextBuilder
from app.services.token_service import TokenService

router = APIRouter()


class TokenCountRequest(BaseModel):
    workspace_id: str
    message: str
    images: List[str] = []


@router.post("/count")
async def count_tokens(payload: TokenCountRequest):
    repo = WorkspaceRepository()
    dialog = await repo.get_by_id(payload.workspace_id)
    if not dialog:
        raise HTTPException(status_code=404, detail="Диалог не найден.")

    builder = ContextBuilder()
    built = await builder.build(dialog, payload.message)
    token_service = TokenService()

    total_tokens = token_service.calculate_request_tokens(
        system_instruction=built["system_instruction"],
        chat_history=built["chat_history"],
        current_text=built["current_text"],
        current_images_count=len(payload.images),
    )

    return {
        "total_tokens": total_tokens,
        "parts": {
            "system_and_memory": token_service.count_tokens(built["system_instruction"]),
            "chat_history": sum(token_service.count_tokens(m.get("content", "")) for m in built["chat_history"]),
            "current_message": token_service.count_tokens(built["current_text"]),
            "images_weight": len(payload.images) * 258,
        },
    }