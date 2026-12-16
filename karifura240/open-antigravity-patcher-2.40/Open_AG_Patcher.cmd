@echo off
rem Open AG Patcher launcher (Antigravity 2.40.0 gate fix build)
setlocal
cd /d "%~dp0source"
python "%~dp0source\main.py" %*
if errorlevel 1 (
    echo.
    echo   [!] Patcher exited with an error. Press any key to close.
    pause >nul
)
endlocal
