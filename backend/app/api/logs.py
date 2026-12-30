from fastapi import APIRouter
from app.repositories.log_repo import LogRepository

router = APIRouter()


@router.get("")
async def get_logs():
    repo = LogRepository()
    logs_list = await repo.get_logs()
    return {"logs": list(reversed(logs_list))}


@router.delete("", status_code=204)
async def clear_logs():
    repo = LogRepository()
    await repo.clear_logs()