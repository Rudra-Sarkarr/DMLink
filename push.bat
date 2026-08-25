@echo off
title DMLink - Push to GitHub
color 0b

echo =======================================================
echo          [+] DMLink - Git Push to GitHub [+]
echo =======================================================
echo.

set "PATH=%LOCALAPPDATA%\MinGit\cmd;%PATH%"

git status

echo.
echo [*] Adding all changes...
git add .

echo [*] Committing...
git commit -m "Update DMLink bot" >nul 2>&1

echo [*] Pushing to https://github.com/Rudra-Sarkarr/DMLink.git ...
git push -u origin main

if %errorlevel% equ 0 (
    echo.
    echo =======================================================
    echo          [OK] Successfully pushed to GitHub!
    echo =======================================================
) else (
    echo.
    echo [X] Push failed. Please authenticate with GitHub when prompted.
)

pause