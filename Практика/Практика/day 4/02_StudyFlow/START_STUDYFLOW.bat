@echo off
chcp 65001 >nul
setlocal
title StudyFlow - Launcher

REM Always work from the project root (the folder containing this BAT file)
cd /d "%~dp0"

set "APP_DIR=%~dp0app"
set "VENV_DIR=%APP_DIR%\.venv312"
set "PYTHON=%VENV_DIR%\Scripts\python.exe"
set "REQ=%~dp0requirements.txt"

echo ========================================
echo              STUDYFLOW
echo ========================================
echo.

if not exist "%APP_DIR%\main.py" (
    echo ERROR: app\main.py was not found.
    echo Expected location: %APP_DIR%\main.py
    pause
    exit /b 1
)

if not exist "%REQ%" (
    echo ERROR: requirements.txt was not found in the project root.
    echo Expected location: %REQ%
    pause
    exit /b 1
)

REM Use Python 3.12 to avoid the reported pydantic-core build issue on Python 3.14.
py -3.12 --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python 3.12 is not installed or the py launcher cannot find it.
    echo Install Python 3.12 x64 from https://www.python.org/downloads/
    echo During installation, enable "Add python.exe to PATH".
    pause
    exit /b 1
)

if not exist "%PYTHON%" (
    echo Creating a separate Python 3.12 environment...
    py -3.12 -m venv "%VENV_DIR%"
    if errorlevel 1 (
        echo ERROR: Could not create the virtual environment.
        pause
        exit /b 1
    )
)

echo Checking pip...
"%PYTHON%" -m ensurepip --upgrade
if errorlevel 1 (
    echo ERROR: Could not initialize pip.
    pause
    exit /b 1
)

"%PYTHON%" -m pip install --upgrade pip
if errorlevel 1 (
    echo ERROR: pip upgrade failed. Check your internet connection.
    pause
    exit /b 1
)

echo.
echo Installing project dependencies...
"%PYTHON%" -m pip install -r "%REQ%"
if errorlevel 1 (
    echo.
    echo ERROR: Dependency installation failed.
    echo The full pip error is shown above. Do not delete the old .venv.
    pause
    exit /b 1
)

echo.
echo Starting StudyFlow...
cd /d "%APP_DIR%"

REM If Uvicorn is installed, assume the FastAPI/ASGI entry point is main:app.
"%PYTHON%" -c "import uvicorn" >nul 2>&1
if not errorlevel 1 (
    "%PYTHON%" -m uvicorn main:app --host 127.0.0.1 --port 8001
) else (
    echo Uvicorn is not listed as a dependency; trying the Python entry point.
    "%PYTHON%" main.py
)

echo.
echo StudyFlow has stopped.
pause
