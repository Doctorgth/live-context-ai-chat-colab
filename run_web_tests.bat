@echo off
setlocal
cd /d "%~dp0"

echo ========================================================
echo   Running Frontend Tests (Vue 3 / Vitest)
echo ========================================================
echo.

if not exist "frontend\node_modules" (
    echo [ERROR] frontend\node_modules not found!
    echo Run install.bat first.
    pause
    exit /b 1
)

pushd frontend
call npx vitest run
set "TEST_RC=%errorlevel%"
popd

echo.
echo ========================================================
if "%TEST_RC%"=="0" (
    echo   Frontend tests PASSED!
) else (
    echo   Frontend tests FAILED (exit code %TEST_RC%)!
)
echo ========================================================
echo.
pause
exit /b %TEST_RC%