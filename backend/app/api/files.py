import os
import uuid
from typing import List, Optional
from fastapi import APIRouter, File, HTTPException, Query, UploadFile, status

from app.services.file_service import FileService
from app.services.storage_service import storage_service

router = APIRouter()
file_service = FileService()


@router.get("/ls")
async def list_files(path: Optional[str] = Query(None)):
    target_path = path if path else os.getcwd()
    try:
        items = await file_service.list_directory(target_path)
        return {
            "current_path": os.path.abspath(os.path.expanduser(target_path)),
            "items": items,
        }
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except PermissionError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/upload/{workspace_id}")
async def upload_files(workspace_id: str, files: List[UploadFile] = File(...)):
    ws_dir = storage_service.temp_paste_dir / workspace_id
    try:
        os.makedirs(ws_dir, exist_ok=True)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Не удалось подготовить папку проекта для файлов: {str(e)}",
        )

    saved_paths = []
    img_exts = {".png", ".jpg", ".jpeg", ".webp"}
    text_exts = set(file_service.allowed_extensions)
    all_allowed = img_exts | text_exts

    for file in files:
        file_ext = os.path.splitext(file.filename)[1].lower()
        if file_ext not in all_allowed:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Формат '{file_ext}' не поддерживается для загрузки в чат.",
            )

        prefix = "img" if file_ext in img_exts else "file"
        unique_name = f"{prefix}_{uuid.uuid4().hex[:8]}_{file.filename}"
        target_path = ws_dir / unique_name

        content = await file.read()
        with open(target_path, "wb") as f:
            f.write(content)
        saved_paths.append(f"/images/{workspace_id}/{unique_name}")

    return {"uploaded_files": saved_paths}