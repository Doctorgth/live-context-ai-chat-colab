@echo off
setlocal
cd /d "%~dp0"

echo ========================================================
echo   Rebuilding Frontend (frontend\dist)
echo ========================================================
echo.

if not exist "frontend\node_modules" (
    echo [ERROR] frontend\node_modules not found!
    echo Run install.bat once first.
    pause
    exit /b 1
)

pushd frontend
call npm run build
if errorlevel 1 (
    popd
    echo.
    echo [ERROR] Frontend build FAILED!
    pause
    exit /b 1
)
popd

echo.
echo [+] Frontend rebuilt successfully! Refresh browser with Ctrl+F5.
echo.
pause
