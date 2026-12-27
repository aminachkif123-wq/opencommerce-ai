@echo off
cd /d "%~dp0"
echo Starting OpenCommerce AI at http://127.0.0.1:8765
start "" "http://127.0.0.1:8765"
py app.py
if errorlevel 1 pause
