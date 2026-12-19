@echo off
cd /d "%~dp0"
python -m vox serve --open
if errorlevel 1 pause
