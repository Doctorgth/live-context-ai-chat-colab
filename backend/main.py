import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.router import api_router
from app.core.config import settings
from app.services.storage_service import storage_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    os.makedirs(settings.DATA_DIR, exist_ok=True)
    os.makedirs(settings.MODELS_DIR, exist_ok=True)
    os.makedirs(storage_service.dialogs_dir, exist_ok=True)
    os.makedirs(storage_service.temp_paste_dir, exist_ok=True)
    print(f"[STORAGE] Активное хранилище: {storage_service.active_root}")
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    lifespan=lifespan,
    description="Backend API for Live-Chat Colab Edition",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def disable_html_cache(request, call_next):
    response = await call_next(request)
    path = request.url.path
    # Не кэшируем index.html, чтобы после пересборки фронта браузер не искал старые хэши CSS/JS
    if path == "/" or path.endswith(".html"):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
    return response


@app.get("/images/{file_path:path}", tags=["System"])
async def serve_dynamic_image(file_path: str):
    root = os.path.realpath(storage_service.temp_paste_dir)
    target = os.path.realpath(os.path.join(root, file_path))
    if not (target == root or target.startswith(root + os.sep)):
        raise HTTPException(status_code=403, detail="Access denied")
    if not os.path.isfile(target):
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(target)


app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/healthcheck", tags=["System"])
async def healthcheck():
    return {
        "status": "ok",
        "project": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "storage": str(storage_service.active_root),
    }


# Для Google Colab и продакшн-режима: раздаем собранный фронтенд
if settings.FRONTEND_DIST_DIR.is_dir():
    app.mount("/", StaticFiles(directory=str(settings.FRONTEND_DIST_DIR), html=True), name="frontend")