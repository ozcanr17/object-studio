@echo off
setlocal
if exist "%~dp0.venv\Scripts\python.exe" (
    "%~dp0.venv\Scripts\python.exe" "%~dp0main.py" %*
    exit /b
)
where py >nul 2>nul
if not errorlevel 1 (
    py -3.11 "%~dp0main.py" %*
    exit /b
)
python "%~dp0main.py" %*
exit /b
