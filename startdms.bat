@echo off
title Document Management System
cd /d "%~dp0"

if exist "DMS_Server\.venv\Scripts\python.exe" (
    "DMS_Server\.venv\Scripts\python.exe" startdms.py
) else if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" startdms.py
) else (
    python startdms.py
)
