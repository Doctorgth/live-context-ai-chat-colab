@echo off
setlocal
cd /d "%~dp0"

echo ========================================================
echo   Running Backend Tests (Python / PyTest)
echo ========================================================
echo.

if not exist ".venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment .venv not found!
    echo Run install.bat first.
    pause
    exit /b 1
)

call ".venv\Scripts\activate.bat"

python -c "import pytest" 2>nul
if errorlevel 1 (
    echo [i] Installing pytest and pytest-asyncio...
    pip install pytest pytest-asyncio httpx
    echo.
)

python -m pytest backend\tests -v
set "TEST_RC=%errorlevel%"

echo.
echo ========================================================
if "%TEST_RC%"=="0" (
    echo   Backend tests PASSED!
) else (
    echo   Backend tests FAILED (exit code %TEST_RC%)!
)
echo ========================================================
echo.
pause
exit /b %TEST_RC%
