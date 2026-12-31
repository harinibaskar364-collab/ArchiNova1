@echo off
title ANXSHOP — Where Materials Meet Intelligence with Public URL
echo ========================================================
echo Starting ANXSHOP AI-Assisted Marketplace + Public Link
echo ========================================================

set "PATH=C:\Users\HARINIBASKAR\tools\node\node-v24.19.0-win-x64;C:\Users\HARINIBASKAR\tools\venv\Scripts;%PATH%"

echo Starting FastAPI Backend on http://127.0.0.1:8000 ...
start "ANXSHOP Backend" /D "%~dp0" "C:\Users\HARINIBASKAR\tools\venv\Scripts\python.exe" -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000

timeout /t 2 /nobreak >nul

echo Starting Vite React Frontend on http://localhost:5173 ...
start "ANXSHOP Frontend" /D "%~dp0frontend" "C:\Users\HARINIBASKAR\tools\node\node-v24.19.0-win-x64\npm.cmd" run dev

timeout /t 3 /nobreak >nul

echo Starting Cloudflare Tunnel for Shareable Public Link ...
start "ANXSHOP Public Tunnel" "C:\Users\HARINIBASKAR\tools\cloudflared.exe" tunnel --url http://127.0.0.1:5173 --http-host-header="localhost:5173"

echo.
echo ========================================================
echo ANXSHOP is running!
echo Access the Web UI: http://localhost:5173
echo Backend API Docs:  http://127.0.0.1:8000/docs
echo Check the 'ANXSHOP Public Tunnel' window for your live HTTPS URL!
echo ========================================================
pause
