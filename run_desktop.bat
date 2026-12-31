@echo off
chcp 65001 >nul
rem classic Tk window (Bangla conjuncts may be drawn badly by Windows Tk)
python main.py --desktop
if errorlevel 1 pause
