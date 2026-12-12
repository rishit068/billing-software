@echo off
TITLE Shree Vishwakarma Industry - Billing Software
color 0b

echo =========================================================
echo       SHREE VISHWAKARMA INDUSTRY - BILLING SOFTWARE
echo =========================================================
echo.

:: Check for Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not found on your system!
    echo Please install Python 3.11 or newer from https://www.python.org/
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

:: Check and install dependencies
echo [INFO] Verifying dependencies...
pip install -r requirements.txt --quiet

:: Launch web browser after a brief delay
start "" http://127.0.0.1:8000

:: Start server
echo.
echo [INFO] Starting local billing server on http://127.0.0.1:8000
echo [INFO] Keep this window open while using the software.
echo [INFO] Close this window to safely stop the application.
echo.

python -m uvicorn main:app --host 127.0.0.1 --port 8000

pause
