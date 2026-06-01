@echo off
cd /d "%~dp0"

echo Iniciando FocusBoard...

start "Backend Flask" cmd /k ".venv\Scripts\python.exe backend\run.py"
timeout /t 2 /nobreak >nul

start "Frontend Flet" cmd /k ".venv\Scripts\python.exe frontend\main.py"
timeout /t 3 /nobreak >nul

start "" "http://127.0.0.1:8080"

echo Servidores iniciados.
echo   Landing page: http://127.0.0.1:8080
echo   Frontend:     http://127.0.0.1:8001
echo   Backend API:  http://127.0.0.1:5000/apidocs
