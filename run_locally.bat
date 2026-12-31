@echo off
title ArchiNova (ANXSHOP) — Local Server
echo ========================================================
echo Starting ArchiNova AI-Assisted Marketplace
echo ========================================================

:: Check if Python is available
where python >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Python is not installed or not in your PATH.
    echo Please install Python 3.10+ from https://python.org
    pause
    exit /b 1
)

:: Check if Node is available
where npm >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Node.js/npm is not installed or not in your PATH.
    echo Please install Node.js from https://nodejs.org
    pause
    exit /b 1
)

:: Create and activate venv if not present
if not exist "venv" (
    echo [*] Creating Python virtual environment...
    python -m venv venv
)

call venv\Scripts\activate.bat
echo [*] Installing / verifying backend dependencies...
pip install -r backend\requirements.txt --quiet

:: Install frontend dependencies if needed
if not exist "frontend\node_modules" (
    echo [*] Installing frontend packages...
    cd frontend
    call npm install
    cd ..
)

echo Starting FastAPI Backend on http://127.0.0.1:8000 ...
start "ArchiNova Backend" cmd /k "venv\Scripts\activate.bat && uvicorn backend.app.main:app --host 127.0.0.1 --port 8000"

timeout /t 2 /nobreak >nul

echo Starting Vite Frontend on http://localhost:5173 ...
start "ArchiNova Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ========================================================
echo ArchiNova is running!
echo Access the Web UI: http://localhost:5173
echo Backend API Docs:  http://127.0.0.1:8000/docs
echo ========================================================
pause
