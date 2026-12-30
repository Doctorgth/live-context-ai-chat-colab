from typing import List, Optional
from fastapi import APIRouter, HTTPException, Query, status

from app.core.fs_engine import FsEngine, FsExecutionEvent
from app.repositories.log_repo import LogRepository
from app.repositories.workspace_repo import WorkspaceRepository
from app.schemas.message import ChatMessage, MessageUpdate

router = APIRouter()


def get_workspace_repo() -> WorkspaceRepository:
    return WorkspaceRepository()


@router.get("", response_model=List[ChatMessage])
async def get_workspace_messages(
    workspace_id: str,
    before_id: Optional[int] = Query(None),
    around_id: Optional[int] = Query(None),
    limit: int = Query(50),
):
    repo = get_workspace_repo()
    if around_id is not None:
        return await repo.get_messages_around_id(workspace_id, around_id, limit)
    return await repo.get_messages_paginated(workspace_id, before_id, limit)


@router.put("/{message_id}", response_model=ChatMessage)
async def update_message(workspace_id: str, message_id: int, payload: MessageUpdate):
    repo = get_workspace_repo()
    update_fields = payload.model_dump(exclude_unset=True)
    updated = await repo.update_message(workspace_id, message_id, update_fields)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Сообщение {message_id} в диалоге {workspace_id} не найдено.",
        )
    return updated


@router.delete("/{message_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_message(workspace_id: str, message_id: int):
    repo = get_workspace_repo()
    deleted = await repo.delete_message(workspace_id, message_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Сообщение {message_id} не найдено.",
        )


@router.post("/{message_id}/execute-fs")
async def execute_message_fs_tags(workspace_id: str, message_id: int):
    repo = get_workspace_repo()
    log_repo = LogRepository()

    dialog = await repo.get_by_id(workspace_id)
    if not dialog:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Диалог {workspace_id} не найден.",
        )

    history = dialog.get("chat_history", [])
    target_msg = next((m for m in history if int(m["id"]) == message_id), None)
    if not target_msg:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Сообщение {message_id} не найдено.",
        )

    allow_memory = bool(dialog.get("memory_enabled", False))
    allow_optimize = bool(dialog.get("optimize_enabled", False))

    if not allow_memory and not allow_optimize:
        event = FsExecutionEvent(
            tag="fs",
            action="manual",
            success=False,
            message="Нет активных FS-режимов (включите «Память» или «Оптимизацию»).",
        )
        await log_repo.add_log(f"[FS][вручную] [Ошибка] {event.message}")
        return {
            "message_id": message_id,
            "events": [event.to_dict()],
            "global_goal": dialog.get("global_goal", ""),
            "memory": dialog.get("memory", []),
            "next_memory_id": dialog.get("next_memory_id", 1),
            "deleted_message_ids": [],
        }

    fs_engine = FsEngine()
    summary = fs_engine.execute_on_dialog(
        raw_text=target_msg.get("content", ""),
        dialog=dialog,
        allow_memory=allow_memory,
        allow_optimize=allow_optimize,
    )

    events_dicts = [ev.to_dict() for ev in summary.events]
    if not events_dicts:
        empty_ev = FsExecutionEvent(
            tag="fs",
            action="manual",
            success=False,
            message="В сообщении не найдено активных FS-тегов.",
        )
        events_dicts = [empty_ev.to_dict()]
    else:
        for entry in FsEngine.events_to_log_entries(summary.events, source="вручную"):
            await log_repo.add_log(entry)

    # Если само сообщение не было удалено командой <fs_delete_message>,
    # записываем сводку выполненных событий, НЕ изменяя оригинальный content.
    updated_target = next(
        (m for m in dialog.get("chat_history", []) if int(m["id"]) == message_id),
        None,
    )
    if updated_target is not None:
        updated_target["fs_events"] = events_dicts

    await repo.save_full(dialog)

    return {
        "message_id": message_id,
        "events": events_dicts,
        "global_goal": dialog.get("global_goal", ""),
        "memory": dialog.get("memory", []),
        "next_memory_id": dialog.get("next_memory_id", 1),
        "deleted_message_ids": summary.deleted_message_ids,
    }