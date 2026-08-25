@echo off
title DMLink - One-Click Installer
color 0b

echo =======================================================
echo          [+] DMLink Discord Bot - Setup [+]
echo       Developed by Rudra Sarkar (@Rudra-Sarkarr)
echo =======================================================
echo.

:: 1. Check for Python installation
python --version >nul 2>&1
if %errorlevel% neq 0 (
    py --version >nul 2>&1
    if %errorlevel% neq 0 (
        color 0c
        echo [!] Python is NOT installed or not added to PATH.
        echo [*] Attempting to install Python via winget...
        winget install --id Python.Python.3.11 -e --source winget --accept-source-agreements --accept-package-agreements
        if %errorlevel% neq 0 (
            echo.
            echo [X] Automated Python installation failed.
            echo [>] Please install Python 3 manually from: https://www.python.org/downloads/
            echo [>] IMPORTANT: Check "Add Python to PATH" during installation.
            echo.
            pause
            exit /b 1
        )
    )
)

:: Set python command alias
set PY_CMD=python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    set PY_CMD=py
)

echo [*] Python detected:
%PY_CMD% --version
echo.

:: 2. Setup Virtual Environment
if not exist "venv" (
    echo [*] Creating Python virtual environment...
    %PY_CMD% -m venv venv
)

if exist "venv\Scripts\activate.bat" (
    echo [*] Activating virtual environment...
    call venv\Scripts\activate.bat
    set RUN_PY=python
) else (
    set RUN_PY=%PY_CMD%
)

:: 3. Install required packages
echo [*] Installing / Updating dependencies from requirements.txt...
%RUN_PY% -m pip install --upgrade pip --quiet
%RUN_PY% -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    color 0c
    echo.
    echo [X] Failed to install dependencies.
    pause
    exit /b 1
)

:: 4. Check .env configuration
if not exist ".env" (
    if exist ".env.example" (
        echo [*] Creating .env file from template...
        copy ".env.example" ".env" >nul
    )
)

echo.
echo =======================================================
echo          [OK] Setup Complete! Launching DMLink...
echo =======================================================
echo.

%RUN_PY% bot.py

if %errorlevel% neq 0 (
    color 0c
    echo.
    echo [X] Bot stopped with an error code: %errorlevel%
    pause
)