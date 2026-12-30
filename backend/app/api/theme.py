import os
import shutil
from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel

from app.services.storage_service import storage_service

router = APIRouter()


class ThemeConfig(BaseModel):
    active_theme: str = "light"
    color_scheme: str
    colors: dict
    background_image: str = ""
    sidebar_blur: int = 0
    sidebar_opacity: float = 1.0
    bg_contrast: int = 0
    chat_bg_enabled: bool = False
    chat_bg_opacity: float = 0.5
    message_bg_enabled: bool = False
    message_bg_opacity: float = 0.5


@router.get("")
async def get_theme():
    return storage_service.load_theme()


@router.post("")
async def save_theme(payload: ThemeConfig):
    try:
        storage_service.save_theme(payload.model_dump())
        return {"status": "ok"}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Ошибка сохранения темы: {exc}")


@router.post("/background")
async def upload_background(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in [".png", ".jpg", ".jpeg", ".webp"]:
        raise HTTPException(status_code=400, detail="Формат не поддерживается (png, jpg, jpeg, webp).")

    temp_dir = storage_service.temp_paste_dir
    temp_dir.mkdir(parents=True, exist_ok=True)
    for existing in temp_dir.glob("custom_theme_bg.*"):
        try:
            os.remove(existing)
        except Exception:
            pass

    filename = f"custom_theme_bg{ext}"
    target_path = temp_dir / filename
    with open(target_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    theme_data = storage_service.load_theme()
    theme_data["background_image"] = f"/images/{filename}"
    storage_service.save_theme(theme_data)
    return {"background_image": f"/images/{filename}"}


@router.delete("/background")
async def delete_background():
    temp_dir = storage_service.temp_paste_dir
    if temp_dir.exists():
        for existing in temp_dir.glob("custom_theme_bg.*"):
            try:
                os.remove(existing)
            except Exception:
                pass
    theme_data = storage_service.load_theme()
    theme_data["background_image"] = ""
    storage_service.save_theme(theme_data)
    return {"status": "ok"}