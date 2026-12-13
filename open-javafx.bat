@echo off
setlocal
if /I "%~1"=="--preloader" (
  set "OBJECT_STUDIO_JAVAFX_PRELOADER=1"
  set "OBJECT_STUDIO_JAVAFX_NATIVE=0"
)
call "%~dp0start.bat" --fixture javafx
