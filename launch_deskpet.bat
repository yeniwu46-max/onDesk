@echo off
cd /d "%~dp0"
if exist "dist\DeskPet.exe" (
    start "" "dist\DeskPet.exe"
    exit /b 0
)
if exist ".venv\Scripts\pythonw.exe" (
    start "" ".venv\Scripts\pythonw.exe" main.py
    exit /b 0
)
if exist ".venv\Scripts\python.exe" (
    start "" ".venv\Scripts\python.exe" main.py
    exit /b 0
)
start "" pythonw main.py 2>nul || start "" python main.py
