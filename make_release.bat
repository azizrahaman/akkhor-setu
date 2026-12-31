@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"
echo ==========================================================
echo   AkkhorSetu - one-click Windows release build
echo   Output: release\AkkhorSetu_Portable.exe  (+ Setup.exe if Inno Setup is installed)
echo ==========================================================

rem ---- 1. find Python 3.8, 64-bit (the exe runs on 64-bit Windows 7 / 10 / 11)
set "PY="
py -3.8-64 -c "import sys" >nul 2>&1 && set "PY=py -3.8-64"
if not defined PY (
  python -c "import sys,struct; sys.exit(0 if (sys.version_info[:2]==(3,8) and struct.calcsize('P')==8) else 1)" >nul 2>&1 && set "PY=python"
)
if not defined PY goto :nopy
echo Using:
%PY% -c "import sys,struct; print('  Python', sys.version.split()[0], str(struct.calcsize('P')*8)+'-bit')"

rem ---- 2. clean virtual environment + pinned packages
if exist ".venv-build" rmdir /s /q ".venv-build"
%PY% -m venv .venv-build || goto :err
call ".venv-build\Scripts\activate.bat" || goto :err
python -m pip install -r requirements-win7.txt || goto :err

rem ---- 3. self-tests (stop if anything fails)
python run_tests.py || goto :err

rem ---- 4. single-file portable exe
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
pyinstaller --noconfirm --clean --onefile --windowed --name AkkhorSetu ^
  --add-data "bijoy_tool\words_bn.txt;bijoy_tool" ^
  --add-data "bijoy_tool\english_words.txt;bijoy_tool" ^
  --add-data "bijoy_tool\english_big.txt;bijoy_tool" ^
  --add-data "bijoy_tool\about.json;bijoy_tool" ^
  main.py || goto :err

if not exist release mkdir release
copy /y dist\AkkhorSetu.exe release\AkkhorSetu_Portable.exe >nul || goto :err

rem ---- 5. installer (only if Inno Setup is installed)
set "ISCC="
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if exist "%LocalAppData%\Programs\Inno Setup 6\ISCC.exe" set "ISCC=%LocalAppData%\Programs\Inno Setup 6\ISCC.exe"
if defined ISCC (
  "%ISCC%" /Qp installer.iss || goto :err
  move /y Output\AkkhorSetu_Setup.exe release\AkkhorSetu_Setup.exe >nul
) else (
  echo.
  echo [note] Inno Setup not found - installer skipped. Install it from https://jrsoftware.org/isdl.php and run this file again.
)

rem ---- 6. checksums
if exist release\SHA256.txt del release\SHA256.txt
for %%F in (release\*.exe) do (
  echo %%~nxF>>release\SHA256.txt
  certutil -hashfile "%%F" SHA256 | findstr /v ":" >>release\SHA256.txt
)
echo.
echo ================= DONE =================
dir /b release
echo.
echo Test them on a clean PC before sharing (see BUILD_WINDOWS_bn.md).
pause
exit /b 0

:nopy
echo.
echo *** Python 3.8 (64-bit) was not found. ***
echo Install "Windows installer (64-bit)" from https://www.python.org/downloads/release/python-3810/
echo (tick "Add Python to PATH"), then run this file again.
pause
exit /b 1

:err
echo.
echo *** FAILED - read the messages above ***
pause
exit /b 1
