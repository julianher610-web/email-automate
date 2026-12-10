@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe python -m venv .venv
if errorlevel 1 goto error
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto error
echo Abra http://127.0.0.1:5050 en su navegador
.venv\Scripts\python.exe app.py
:error
pause
