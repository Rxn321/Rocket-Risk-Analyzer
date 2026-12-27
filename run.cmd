@echo off
cd /d "%~dp0"
.venv\Scripts\python.exe -m rocket_risk
if errorlevel 1 pause
