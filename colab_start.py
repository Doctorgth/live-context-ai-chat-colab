"""
Запуск Live-Chat Colab Edition прямо внутри окна Google Colab без туннелирования.
Тянет/использует только backend/ и уже собранный frontend/dist/.
Открывает интерфейс в большом iframe (высота в пикселях, т.к. Colab не понимает 'vh' в serve_kernel_port_as_iframe)
и дополнительно даёт встроенную ссылку Colab на отдельную вкладку.
"""
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from typing import Union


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


def start_in_colab(port: int = 8000, height: Union[int, str] = 820, width: str = "100%"):
    root_dir = Path(__file__).resolve().parent
    backend_dir = root_dir / "backend"
    dist_index = root_dir / "frontend" / "dist" / "index.html"

    if not dist_index.exists():
        raise FileNotFoundError(
            f"Не найден собранный фронтенд: {dist_index}. "
            "Убедитесь, что папка frontend/dist подтянута из репозитория."
        )

    # Colab ожидает высоту iframe числом пикселей (например 820), иначе сбрасывает на ~150px
    try:
        height_px = int(str(height).replace("px", "").strip())
    except ValueError:
        height_px = 820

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
        from IPython.display import Javascript, display
        from google.colab import output

        # Официальная встроенная ссылка Colab на открытие в отдельной вкладке (без сторонних туннелей)
        output.serve_kernel_port_as_window(port, anchor_text="Открыть Live-Chat в отдельной вкладке (100% экрана)")
        # Большой встроенный iframe с фиксированной высотой в пикселях
        output.serve_kernel_port_as_iframe(port, width=width, height=str(height_px))
        display(Javascript(f"google.colab.output.setIframeHeight({height_px + 48}, true);"))
    except ImportError:
        print(f"[INFO] google.colab не обнаружен. Откройте: http://127.0.0.1:{port}")

    return proc


if __name__ == "__main__":
    start_in_colab()