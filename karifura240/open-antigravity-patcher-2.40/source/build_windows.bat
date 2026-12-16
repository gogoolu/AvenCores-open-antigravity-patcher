@echo off
REM Build Open AG Patcher for Windows (onefile, UAC manifest).
REM Requirements: Python 3.10+ and PyInstaller (pip install pyinstaller).
setlocal
cd /d "%~dp0"

python -m PyInstaller ^
  --onefile ^
  --uac-admin ^
  --clean ^
  --noupx ^
  --icon=icon.ico ^
  --name=Open_AG_Patcher_Windows ^
  --version-file=version.txt ^
  --paths=vendor ^
  --hidden-import=packaging ^
  --hidden-import=packaging.version ^
  main.py

if errorlevel 1 (
  echo.
  echo [ERROR] Build failed.
  exit /b 1
)

echo.
echo [OK] dist\Open_AG_Patcher_Windows.exe
endlocal
