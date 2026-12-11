@echo off
setlocal
if exist "%~dp0.venv\Scripts\python.exe" (
    "%~dp0.venv\Scripts\python.exe" "%~dp0main.py" %*
    goto finish
)
py -3.11 -c "import sys" >nul 2>nul
if not errorlevel 1 (
    py -3.11 "%~dp0main.py" %*
    goto finish
)
python "%~dp0main.py" %*

:finish
set "STUDIO_EXIT=%ERRORLEVEL%"
if not "%STUDIO_EXIT%"=="0" (
    echo Object Studio acilamadi. Kurulum icin docs\offline_setup.md dosyasina bakin.
    pause
)
exit /b %STUDIO_EXIT%
