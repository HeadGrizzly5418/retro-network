@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

if not exist "venv\Scripts\python.exe" (
    python -m venv venv
    if errorlevel 1 goto :failed
)

"venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :failed

echo Откройте http://127.0.0.1:5000
echo Для остановки нажмите Ctrl+C.
"venv\Scripts\python.exe" app.py
exit /b %errorlevel%

:failed
echo Проверьте, что Python установлен и доступен в PATH, а зависимости можно скачать.
pause
exit /b 1
