@echo off
chcp 65001 >nul
rem same interface in a normal browser tab (stop with Ctrl+C)
python main.py --web
if errorlevel 1 pause
