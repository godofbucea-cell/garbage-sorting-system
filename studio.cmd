@echo off
cd /d "%~dp0"
set "PY=python"
for /d %%D in ("..\*") do if exist "%%D\.venv26\Scripts\python.exe" set "PY=%%D\.venv26\Scripts\python.exe"
set YOLO_OFFLINE=true
"%PY%" python\studio.py
if errorlevel 1 pause
