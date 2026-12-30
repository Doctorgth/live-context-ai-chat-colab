import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parent.parent
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.services.model_service import model_service
from app.services.storage_service import storage_service
from main import app


@pytest.fixture(autouse=True)
def isolated_storage(tmp_path):
    data_dir = tmp_path / "data"
    models_dir = tmp_path / "models"
    data_dir.mkdir(parents=True, exist_ok=True)
    models_dir.mkdir(parents=True, exist_ok=True)

    storage_service.local_data_dir = data_dir
    storage_service.drive_state_file = data_dir / "drive_state.json"
    storage_service.drive_connected = False
    storage_service.drive_root = str(tmp_path / "mock_drive")
    storage_service._ensure_active_dirs()

    model_service.storage = storage_service
    model_service.models_dir = models_dir
    model_service._llm = None
    model_service._loaded_model_path = None
    model_service._download_state = {
        "status": "idle",
        "url": "",
        "filename": "",
        "target_path": "",
        "downloaded_bytes": 0,
        "total_bytes": 0,
        "percent": 0.0,
        "speed_mb_s": 0.0,
        "error": None,
    }
    yield tmp_path


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac