@echo off
setlocal EnableDelayedExpansion

set "ROOT=%~dp0"
set "VENV=%ROOT%.venv"
set "PYTHON=%VENV%\Scripts\python.exe"
set "PIP=%VENV%\Scripts\pip.exe"

echo.
echo  RMM - Revanth Multi-Model Orchestration
echo  =========================================
echo.

if exist "%PYTHON%" goto :launch

echo  First run detected. Starting setup...
echo.

:: Use for /f to capture python path from where command
set "SYS_PYTHON="
for /f "usebackq delims=" %%P in (`where python`) do (
    if "!SYS_PYTHON!"=="" set "SYS_PYTHON=%%P"
)

if "!SYS_PYTHON!"=="" (
    echo  ERROR: Python not found. Install Python 3.9+ from https://python.org
    echo  Make sure to check "Add Python to PATH" during install.
    pause
    exit /b 1
)

echo  Found: !SYS_PYTHON!
echo.

echo  Creating virtual environment...
"!SYS_PYTHON!" -m venv "%VENV%"
if errorlevel 1 (
    echo  ERROR: Failed to create virtual environment.
    pause
    exit /b 1
)

echo  Installing dependencies...
"%PIP%" install --upgrade pip -q
"%PIP%" install -r "%ROOT%requirements.txt" -q
if errorlevel 1 (
    echo  ERROR: Failed to install dependencies.
    pause
    exit /b 1
)

echo.
"%PYTHON%" "%ROOT%installer\setup_wizard.py"
if errorlevel 1 (
    echo  Setup failed.
    pause
    exit /b 1
)

:launch
"%PYTHON%" -m rmm_cli.main %*
endlocal
