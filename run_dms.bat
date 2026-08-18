@echo off
title Document Management System
cd /d "%~dp0"

echo ===================================================
echo     Starting Document Management System (DMS)
echo ===================================================
echo.

if exist "DMS_Server\.venv\Scripts\python.exe" (
    "DMS_Server\.venv\Scripts\python.exe" startdms.py
) else if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" startdms.py
) else (
    python startdms.py
)

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Application stopped or encountered an error.
    pause
)
