@echo off
setlocal
cd /d "%~dp0"

where py >nul 2>nul
if not errorlevel 1 goto use_py
where python >nul 2>nul
if not errorlevel 1 goto use_python
echo Python 3.10 or newer was not found.
pause
exit /b 1

:use_py
set "PY=py -3"
goto install

:use_python
set "PY=python"
goto install

:install
%PY% --version
if errorlevel 1 goto failed
%PY% -m pip install --upgrade pip
%PY% -m pip install -r requirements.txt
%PY% main.py
if errorlevel 1 goto failed
exit /b 0

:failed
echo.
echo Startup failed.
pause
exit /b 1