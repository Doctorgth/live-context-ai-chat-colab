from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.model_service import model_service
from app.services.storage_service import storage_service

router = APIRouter()


class ModelConfigUpdate(BaseModel):
    model_mode: Optional[str] = None  # "hf_url" | "disk_path"
    hf_model_url: Optional[str] = None
    disk_model_path: Optional[str] = None
    n_ctx: Optional[int] = None
    n_gpu_layers: Optional[int] = None
    flash_attn: Optional[bool] = None
    cache_type: Optional[str] = None
    mock_mode: Optional[bool] = None


class ModelDownloadRequest(BaseModel):
    url: str


class ModelLoadRequest(BaseModel):
    model_path: str
    n_ctx: int = 131072
    n_gpu_layers: int = -1
    flash_attn: bool = True
    cache_type: str = "q8_0"
    auto_fit_memory: bool = True


@router.get("/status")
async def get_model_status():
    return model_service.get_status()


@router.put("/config")
async def update_model_config(payload: ModelConfigUpdate):
    update_data = {k: v for k, v in payload.model_dump(exclude_unset=True).items() if v is not None}
    storage_service.save_config(update_data)
    return model_service.get_status()


@router.post("/download")
async def download_model(payload: ModelDownloadRequest):
    try:
        state = await model_service.start_download(payload.url)
        return state
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(status_code=409, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/download/cancel")
async def cancel_download():
    return model_service.cancel_download()


@router.post("/load")
async def load_model(payload: ModelLoadRequest):
    try:
        # Сохраняем выбранный путь в зависимости от режима
        cfg = storage_service.load_config()
        if cfg.get("model_mode") == "disk_path":
            storage_service.save_config({"disk_model_path": payload.model_path})
        return model_service.load_model(
            model_path=payload.model_path,
            n_ctx=payload.n_ctx,
            n_gpu_layers=payload.n_gpu_layers,
            flash_attn=payload.flash_attn,
            cache_type=payload.cache_type,
            auto_fit_memory=payload.auto_fit_memory,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/unload")
async def unload_model():
    return model_service.unload_model()
