@echo off
setlocal
cd /d "%~dp0"

echo ========================================================
echo   Running ALL Tests (Backend + Frontend)
echo ========================================================
echo.

if not exist ".venv\Scripts\activate.bat" (
    echo [ERROR] Virtual environment .venv not found!
    echo Run install.bat first.
    pause
    exit /b 1
)

call ".venv\Scripts\activate.bat"

echo [1/2] Backend tests (PyTest)...
python -m pytest backend\tests -v
if errorlevel 1 (
    echo.
    echo [ERROR] Backend tests FAILED!
    pause
    exit /b 1
)

echo.
echo [2/2] Frontend tests (Vitest)...
pushd frontend
call npx vitest run
if errorlevel 1 (
    popd
    echo.
    echo [ERROR] Frontend tests FAILED!
    pause
    exit /b 1
)
popd

echo.
echo ========================================================
echo   ALL TESTS PASSED (100%% GREEN)!
echo ========================================================
echo.
pause
exit /b 0