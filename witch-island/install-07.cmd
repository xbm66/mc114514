@echo off
setlocal DisableDelayedExpansion
cd /d "%~dp0"
python -X utf8 dev\install07.py
if errorlevel 1 pause
