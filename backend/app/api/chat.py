import asyncio
import json
from fastapi import APIRouter, HTTPException, Request
from sse_starlette.sse import EventSourceResponse

from app.core.fs_engine import FsEngine
from app.repositories.log_repo import LogRepository
from app.repositories.workspace_repo import WorkspaceRepository
from app.schemas.chat import ChatStreamRequest
from app.services.context_builder import ContextBuilder
from app.services.model_service import model_service

router = APIRouter()
active_tasks = {}


@router.post("/abort/{workspace_id}")
async def abort_stream(workspace_id: str):
    task = active_tasks.get(workspace_id)
    if task:
        task.cancel()
        return {"status": "aborted"}
    return {"status": "not_running"}


@router.post("/stream")
async def stream_response(payload: ChatStreamRequest, request: Request):
    ws_repo = WorkspaceRepository()
    log_repo = LogRepository()

    dialog = await ws_repo.get_by_id(payload.workspace_id)
    if not dialog:
        raise HTTPException(status_code=404, detail="Диалог не найден.")

    # 1. Сохраняем сообщение пользователя в JSON, чтобы получить его точный числовой ID
    user_msg = await ws_repo.add_message(
        payload.workspace_id,
        {
            "role": "user",
            "content": payload.message,
            "is_important": False,
            "images": payload.images,
            "files": payload.files,
        },
    )

    # 2. Собираем контекст с учетом памяти, глобальной цели и <fs_num id=N>
    context_builder = ContextBuilder()
    built = await context_builder.build(
        dialog=dialog,
        user_message=payload.message,
        user_files=payload.files,
        current_msg_id=user_msg["id"],
        exclude_message_id=user_msg["id"],
    )

    client_disconnected = False

    async def watch_disconnect():
        nonlocal client_disconnected
        try:
            while True:
                if await request.is_disconnected():
                    client_disconnected = True
                    break
                await asyncio.sleep(0.1)
        except asyncio.CancelledError:
            pass

    disconnect_task = asyncio.create_task(watch_disconnect())

    async def response_generator():
        nonlocal client_disconnected
        current_task = asyncio.current_task()
        active_tasks[payload.workspace_id] = current_task

        assistant_content = ""
        try:
            stream = model_service.stream_chat(
                system_instruction=built["system_instruction"],
                chat_history=built["chat_history"],
                current_text=built["current_text"],
                temperature=float(dialog.get("temperature", 0.7)),
                max_tokens=int(dialog.get("max_output_tokens", 65536)),
                top_p=float(dialog.get("top_p", 0.95)),
                top_k=int(dialog.get("top_k", 20)),
                min_p=float(dialog.get("min_p", 0.0)),
                presence_penalty=float(dialog.get("presence_penalty", 1.5)),
                repeat_penalty=float(dialog.get("repeat_penalty", 1.0)),
                thinking_level=built.get("thinking_level", "auto"),
            )

            async for chunk in stream:
                if client_disconnected:
                    if assistant_content.strip():
                        await ws_repo.add_message(
                            payload.workspace_id,
                            {
                                "role": "assistant",
                                "content": assistant_content + " *[Генерация прервана]*",
                                "is_important": False,
                                "images": [],
                                "files": [],
                            },
                        )
                    return

                assistant_content += chunk
                yield {
                    "event": "chunk",
                    "data": json.dumps({"chunk": chunk}, ensure_ascii=False),
                }

            # 3. Загружаем свежий диалог, сохраняем оригинальный ответ модели на диск.
            #    Если включена auto_interpret_fs — сразу исполняем FS-команды и пишем в логи.
            latest_dialog = await ws_repo.get_by_id(payload.workspace_id)
            if latest_dialog:
                auto_interpret = bool(latest_dialog.get("auto_interpret_fs", True))
                events_dicts = []
                deleted_ids = []

                if auto_interpret:
                    fs_engine = FsEngine()
                    summary = fs_engine.execute_on_dialog(
                        raw_text=assistant_content,
                        dialog=latest_dialog,
                        allow_memory=bool(latest_dialog.get("memory_enabled", False)),
                        allow_optimize=bool(latest_dialog.get("optimize_enabled", False)),
                    )
                    events_dicts = [ev.to_dict() for ev in summary.events]
                    deleted_ids = summary.deleted_message_ids

                    for entry in FsEngine.events_to_log_entries(summary.events, source="авто"):
                        await log_repo.add_log(entry)

                history = latest_dialog.setdefault("chat_history", [])
                next_id = int(latest_dialog.get("next_message_id") or 1)
                if history:
                    next_id = max(next_id, max(int(m["id"]) for m in history) + 1)

                assistant_msg = {
                    "id": next_id,
                    "role": "assistant",
                    "content": assistant_content,
                    "is_important": False,
                    "images": [],
                    "files": [],
                    "fs_events": events_dicts,
                }
                history.append(assistant_msg)
                latest_dialog["next_message_id"] = next_id + 1
                await ws_repo.save_full(latest_dialog)

                yield {
                    "event": "fs_events",
                    "data": json.dumps(
                        {
                            "user_message_id": user_msg["id"],
                            "assistant_message_id": assistant_msg["id"],
                            "events": events_dicts,
                            "global_goal": latest_dialog.get("global_goal", ""),
                            "memory": latest_dialog.get("memory", []),
                            "next_memory_id": latest_dialog.get("next_memory_id", 1),
                            "deleted_message_ids": deleted_ids,
                        },
                        ensure_ascii=False,
                    ),
                }

            yield {"event": "done", "data": json.dumps({"status": "completed"})}

        except asyncio.CancelledError:
            if assistant_content.strip():
                await ws_repo.add_message(
                    payload.workspace_id,
                    {
                        "role": "assistant",
                        "content": assistant_content + " *[Генерация прервана]*",
                        "is_important": False,
                        "images": [],
                        "files": [],
                    },
                )
            raise
        except Exception as err:
            await log_repo.add_log(f"[LLM Error] {str(err)}")
            yield {"event": "error", "data": json.dumps({"detail": str(err)}, ensure_ascii=False)}
        finally:
            active_tasks.pop(payload.workspace_id, None)
            disconnect_task.cancel()

    return EventSourceResponse(response_generator())