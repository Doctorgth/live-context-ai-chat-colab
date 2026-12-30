@echo off
title Live-Chat Colab Edition (Local Preview)
setlocal
cd /d "%~dp0"

set "VENV_PATH=%~dp0.venv"
if not exist "%VENV_PATH%\Scripts\activate.bat" (
    if exist "%~dp0..\.venv\Scripts\activate.bat" (
        set "VENV_PATH=%~dp0..\.venv"
    ) else (
        echo [ERROR] Virtual environment .venv not found!
        echo Run install.bat once to install Python and Node dependencies.
        pause
        exit /b 1
    )
)

set "SKIP_BUILD=0"
if /I "%~1"=="--no-build" set "SKIP_BUILD=1"

if "%SKIP_BUILD%"=="0" (
    echo [1/3] Rebuilding frontend ^(no pip^)...
    pushd frontend
    call npm run build
    if errorlevel 1 (
        popd
        echo.
        echo [ERROR] Frontend build failed!
        pause
        exit /b 1
    )
    popd
) else (
    echo [1/3] Skipping frontend build ^(--no-build^)...
)

echo [2/3] Activating environment %VENV_PATH%...
call "%VENV_PATH%\Scripts\activate.bat"

echo [3/3] Starting server and UI ^(run.py^)...
echo.
python run.py

if errorlevel 1 (
    echo.
    echo [ERROR] Server exited with an error.
    pause
)