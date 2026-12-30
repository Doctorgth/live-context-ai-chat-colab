from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.storage_service import storage_service

router = APIRouter()


class DriveConnectRequest(BaseModel):
    drive_root: Optional[str] = None
    migrate_local: bool = False


@router.get("/status")
async def get_drive_status():
    return storage_service.get_drive_status()


@router.post("/connect")
async def connect_drive(payload: DriveConnectRequest):
    try:
        return storage_service.connect_drive(
            drive_root=payload.drive_root,
            migrate_local=payload.migrate_local,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/disconnect")
async def disconnect_drive():
    return storage_service.disconnect_drive()
