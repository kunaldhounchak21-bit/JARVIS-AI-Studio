
@echo off
title JARVIS AI - Launcher

echo Starting JARVIS AI...

start "JARVIS Backend" cmd /k "cd /d C:\coding && backend\venv\Scripts\python.exe -m uvicorn backend.api:app --host 127.0.0.1 --port 8000"

timeout /t 3 /nobreak >nul

start "JARVIS Frontend" cmd /k "cd /d C:\coding && npm.cmd run dev"

timeout /t 5 /nobreak >nul

start http://localhost:5173

echo JARVIS AI started!
