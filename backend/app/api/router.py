from fastapi import APIRouter
from app.api import (
    chat,
    config_api,
    drive,
    files,
    logs,
    memory,
    messages,
    models,
    search,
    theme,
    tokens,
    workspaces,
)

api_router = APIRouter()

api_router.include_router(workspaces.router, prefix="/workspaces", tags=["Dialogs"])
api_router.include_router(messages.router, prefix="/workspaces/{workspace_id}/messages", tags=["Messages"])
api_router.include_router(memory.router, prefix="/workspaces/{workspace_id}/memory", tags=["Memory"])
api_router.include_router(chat.router, prefix="/chat", tags=["Chat"])
api_router.include_router(files.router, prefix="/files", tags=["Files"])
api_router.include_router(logs.router, prefix="/logs", tags=["Logs"])
api_router.include_router(tokens.router, prefix="/tokens", tags=["Tokens"])
api_router.include_router(theme.router, prefix="/theme", tags=["Theme"])
api_router.include_router(search.router, prefix="/search", tags=["Search"])
api_router.include_router(drive.router, prefix="/drive", tags=["Google Drive"])
api_router.include_router(models.router, prefix="/models", tags=["Models"])
api_router.include_router(config_api.router, prefix="/config", tags=["Config"])