"""
Запуск Live-Chat Colab Edition прямо внутри окна Google Colab без туннелирования.
Тянет/использует только backend/ и уже собранный frontend/dist/.
Открывает интерфейс максимально широко (~90% высоты окна Colab, без fullscreen API).
"""
import subprocess
import sys
import time
import urllib.request
from pathlib import Path


def wait_for_server(url: str, timeout: float = 25.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=1.0) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.25)
    return False


def _inject_frameless_css() -> None:
    """Максимально убирает поля/рамки вокруг output-ячейки Colab (без полноэкранного режима)."""
    try:
        from IPython.display import HTML, display

        display(
            HTML(
                """
                <style>
                  div.output_subarea,
                  div.output_area,
                  .output_scroll {
                    padding: 0 !important;
                    margin: 0 !important;
                    max-width: 100% !important;
                    max-height: none !important;
                    overflow: hidden !important;
                  }
                  iframe[src*="colab.research.google.com"],
                  iframe[id^="output-iframe"] {
                    width: 100% !important;
                    height: 88vh !important;
                    min-height: 700px !important;
                    border: 1px solid rgba(148, 163, 184, 0.2) !important;
                    border-radius: 8px !important;
                    display: block !important;
                  }
                </style>
                """
            )
        )
    except Exception:
        pass


def start_in_colab(port: int = 8000, height: str = "88vh", width: str = "100%"):
    root_dir = Path(__file__).resolve().parent
    backend_dir = root_dir / "backend"
    dist_index = root_dir / "frontend" / "dist" / "index.html"

    # Если Google Диск смонтирован — автоматически подхватываем live-chat-colab/
    drive_root = Path("/content/drive/MyDrive")
    if drive_root.is_dir():
        try:
            sys.path.insert(0, str(backend_dir))
            from app.services.storage_service import storage_service
            colab_folder = drive_root / "live-chat-colab"
            if colab_folder.is_dir() or not storage_service.drive_connected:
                storage_service.connect_drive(str(drive_root), migrate_local=True)
                print(f"[STORAGE] Автоматически подключен Google Диск: {storage_service.active_root}")
        except Exception as e:
            print(f"[STORAGE] Ошибка автоподключения Google Диска: {e}")

    if not dist_index.exists():
        raise FileNotFoundError(
            f"Не найден собранный фронтенд: {dist_index}. "
            "Убедитесь, что папка frontend/dist подтянута из репозитория."
        )

    proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
        ],
        cwd=backend_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )

    if not wait_for_server(f"http://127.0.0.1:{port}/healthcheck"):
        print("[ERROR] Сервер FastAPI не ответил вовремя.")
        try:
            if proc.stdout:
                print(proc.stdout.read().decode("utf-8", errors="replace"))
        except Exception:
            pass
        return proc

    try:
        from google.colab import output

        _inject_frameless_css()
        output.serve_kernel_port_as_iframe(port, width=width, height=height)
    except ImportError:
        print(f"[INFO] google.colab не обнаружен. Откройте: http://127.0.0.1:{port}")

    return proc


if __name__ == "__main__":
    start_in_colab()