@echo off
REM ============================================================
REM  Build YTDownloader.exe  (run this in Windows, NOT in WSL)
REM ============================================================
setlocal EnableExtensions

REM --- Locate a real Windows Python ---------------------------
REM Prefer the "py" launcher; fall back to "python" on PATH.
set "PY="
py -3 --version >nul 2>&1 && set "PY=py -3"
if not defined PY (
    python --version >nul 2>&1 && set "PY=python"
)
if not defined PY (
    echo.
    echo [ERROR] Python was not found on this Windows machine.
    echo         Install it first, then re-run this script:
    echo             winget install -e --id Python.Python.3.12
    echo         or download from https://www.python.org/downloads/
    echo         ^(tick "Add python.exe to PATH" during install^).
    echo.
    goto :fail
)
echo Using Python: %PY%
%PY% --version

echo.
echo === [1/3] Creating virtual environment ===
REM A .venv created under WSL/Linux has a bin\ layout, not Scripts\, and is
REM unusable on Windows. If Scripts\activate.bat is missing, rebuild it.
if exist .venv if not exist .venv\Scripts\activate.bat (
    echo Found an incompatible .venv ^(likely from WSL^); recreating it...
    rmdir /s /q .venv
)
if not exist .venv\Scripts\activate.bat (
    %PY% -m venv .venv || goto :fail
)
call .venv\Scripts\activate.bat || goto :fail

echo.
echo === [2/3] Installing dependencies ===
python -m pip install --upgrade pip || goto :fail
pip install -r requirements.txt || goto :fail
pip install pyinstaller || goto :fail

echo.
echo === [3/3] Building with PyInstaller ===
pyinstaller --noconfirm YTDownloader.spec || goto :fail

if not exist "dist\YTDownloader\YTDownloader.exe" (
    echo [ERROR] Build finished but the exe is missing.
    goto :fail
)

echo.
echo ============================================================
echo  SUCCESS. App is in:  dist\YTDownloader\YTDownloader.exe
echo  Next: build the installer with Inno Setup (installer.iss).
echo ============================================================
endlocal
pause
exit /b 0

:fail
echo.
echo ************************************************************
echo  BUILD FAILED. See the error above.
echo ************************************************************
endlocal
pause
exit /b 1
