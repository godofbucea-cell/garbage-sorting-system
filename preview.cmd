@echo off
cd /d "%~dp0"
for %%D in ("..\*") do rem local launcher
set "PY="
for /d %%D in ("..\*") do if exist "%%D\.venv26\Scripts\python.exe" set "PY=%%D\.venv26\Scripts\python.exe"
if not defined PY set "PY=python"
if "%~1"=="" (
 "%PY%" python\demo26.py --show
) else (
 "%PY%" python\demo26.py --image "%~1" --show
)
if errorlevel 1 pause
