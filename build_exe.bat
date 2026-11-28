@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Creating a Python virtual environment...
  where py >nul 2>&1
  if not errorlevel 1 (
    py -3 -m venv .venv
  ) else (
    python -m venv .venv
  )
  if errorlevel 1 (
    echo [ERROR] Python 3 is required on this build PC. The app users do not need Python.
    pause
    exit /b 1
  )
)
".venv\Scripts\python.exe" "build_windows.py"
if errorlevel 1 (
  echo.
  echo [ERROR] Build or frozen-EXE PDF test failed. Do not distribute the ZIP.
) else (
  echo.
  echo [OK] The EXE and release ZIP are in the dist folder.
)
pause
