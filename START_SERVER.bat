@echo off
title Fitness Master - Django Server
color 0B
cd /d "%~dp0"

echo ============================================================
echo         FITNESS MASTER - DJANGO LOCAL SERVER LAUNCHER
echo ============================================================
echo.
echo [*] Checking Python environment...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not detected in your PATH!
    echo Please install Python or add it to system environment variables.
    pause
    exit /b
)

echo [*] Starting Django Development Server at http://127.0.0.1:8000/ ...
echo [*] Opening Fitness Master in your web browser...
start "" "http://127.0.0.1:8000/"

echo.
echo [SUCCESS] Server is live! Keep this window open while using the website.
echo [NOTE] Press CTRL+C to stop the server anytime.
echo ============================================================
echo.
python manage.py runserver 127.0.0.1:8000
pause
