@echo off
setlocal
cd /d "%~dp0"

echo ========================================================
echo   Install dependencies: Live-Chat Colab Edition
echo ========================================================
echo.

if not exist ".venv" (
    echo [1/3] Creating virtual environment .venv...
    python -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Failed to create .venv. Check that Python is installed and in PATH.
        pause
        exit /b 1
    )
) else (
    echo [1/3] Found existing .venv.
)

call ".venv\Scripts\activate.bat"

echo.
echo [2/3] Installing Python dependencies (backend\requirements.txt)...
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install Python dependencies!
    pause
    exit /b 1
)

echo.
echo [3/3] Installing Node.js dependencies and building frontend...
pushd frontend
call npm install
if errorlevel 1 (
    popd
    echo [ERROR] npm install failed! Check that Node.js is installed.
    pause
    exit /b 1
)
call npm run build
if errorlevel 1 (
    popd
    echo [ERROR] Frontend build failed!
    pause
    exit /b 1
)
popd

echo.
echo ========================================================
echo   Installation and build complete!
echo   Run run.bat to start the local preview server.
echo ========================================================
echo.
pause