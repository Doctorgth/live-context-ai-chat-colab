import os
import subprocess
import sys
import time
import webbrowser
from pathlib import Path


def run():
    root_dir = Path(__file__).resolve().parent
    env = os.environ.copy()

    node_paths = [
        r"C:\Program Files\nodejs",
        os.path.expandvars(r"%APPDATA%\npm"),
        os.path.expandvars(r"%USERPROFILE%\AppData\Roaming\npm"),
    ]
    current_paths = env.get("PATH", "").split(os.pathsep)
    for p in node_paths:
        if os.path.exists(p) and p not in current_paths:
            current_paths.insert(0, p)
    env["PATH"] = os.pathsep.join(current_paths)

    dev_frontend = "--dev" in sys.argv or not (root_dir / "frontend" / "dist" / "index.html").exists()

    print("Запуск бэкенда FastAPI (http://127.0.0.1:8000)...")
    backend_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "main:app", "--reload", "--reload-dir", "app", "--host", "127.0.0.1", "--port", "8000"],
        cwd=root_dir / "backend",
        env=env,
    )

    frontend_proc = None
    target_url = "http://127.0.0.1:8000"

    if dev_frontend:
        print("Запуск фронтенда Vite Dev Server (http://127.0.0.1:5173)...")
        frontend_proc = subprocess.Popen(
            "npm run dev",
            shell=True,
            cwd=root_dir / "frontend",
            env=env,
        )
        target_url = "http://127.0.0.1:5173"

    time.sleep(1.8)
    try:
        webbrowser.open(target_url)
    except Exception:
        pass

    print(f"\nИнтерфейс доступен по адресу: {target_url}")
    print("Нажмите Ctrl+C для остановки.\n")

    try:
        backend_proc.wait()
        if frontend_proc:
            frontend_proc.wait()
    except KeyboardInterrupt:
        print("\nОстановка процессов...")
        backend_proc.terminate()
        if frontend_proc:
            frontend_proc.terminate()


if __name__ == "__main__":
    run()