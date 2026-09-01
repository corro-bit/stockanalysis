@echo off
setlocal EnableExtensions
cd /d "%~dp0"

REM Window 1: Backend API (http://127.0.0.1:8765)
REM Title must be quoted; use ASCII-only to avoid CMD encoding issues.
REM IMPORTANT: pin backend to Python 3.10.11 (avoid Python 3.14 reload/spawn issues)
REM Use an explicit absolute path so it works even if USERPROFILE differs.
set "PY310=C:\Users\sjw52\.pyenv\pyenv-win\versions\3.10.11\python.exe"
if not exist "%PY310%" (
  echo [ERROR] Python 3.10.11 not found at "%PY310%"
  echo         Install it ^(pyenv-win^) or update PY310 in start.bat.
  pause
  goto :EOF
)

REM Install backend deps (3.10.11) then launch backend in a new window
pushd "%~dp0backend"
"%PY310%" -m pip install -r requirements.txt
if errorlevel 1 (
  echo [ERROR] Backend dependency install failed.
  popd
  pause
  goto :EOF
)
popd

REM Launch backend in a separate window (keep it open on crash).
REM NOTE: keep quoting minimal; complex quoting can break cmd path parsing.
start "StockLens-Backend" cmd.exe /k "cd /d ""%~dp0backend"" && ""%PY310%"" -m uvicorn main:app --host 127.0.0.1 --port 8765 --reload"

timeout /t 2 /nobreak >nul

REM Window 2: This console runs Vite; browser opens after server is up
powershell -NoProfile -Command "Start-Process 'http://localhost:5173/'" >nul 2>&1
call npm run dev

pause
endlocal
