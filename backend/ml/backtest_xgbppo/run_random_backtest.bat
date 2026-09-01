@echo off
setlocal EnableExtensions EnableDelayedExpansion

set "SCRIPT_DIR=%~dp0"
for %%I in ("%SCRIPT_DIR%..\..\..") do set "REPO_ROOT=%%~fI"

pushd "%REPO_ROOT%" >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Failed to move to repo root: "%REPO_ROOT%"
    exit /b 1
)

set "PYTHON_CMD="
where py >nul 2>&1
if not errorlevel 1 (
    set "PYTHON_CMD=py -3"
) else (
    where python >nul 2>&1
    if not errorlevel 1 set "PYTHON_CMD=python"
)

if "%PYTHON_CMD%"=="" (
    echo [ERROR] Python executable not found. Install Python or add it to PATH.
    popd
    exit /b 1
)

echo.
echo ============================================
echo   XGB-PPO Random Backtesting CLI Launcher
echo ============================================
echo.

if not defined SAMPLES call :ReadPositiveInt "SAMPLES" "How many random combinations? [default: 50]" "50"
if not defined WINDOW_DAYS call :ReadPositiveInt "WINDOW_DAYS" "Window length (trading days) [default: 252]" "252"
if not defined SEED call :ReadInt "SEED" "Random seed [default: 42]" "42"

set "STATE_TABLE=state_daily_v2"

if not defined AUTO_PIPELINE set /p AUTO_PIPELINE=Enable auto pipeline fallback for missing tickers? (Y/N) [default: Y]: 
if "%AUTO_PIPELINE%"=="" set "AUTO_PIPELINE=Y"

if not defined SAVE_OUTPUT set /p SAVE_OUTPUT=Save outputs to JSON/CSV? (Y/N) [default: Y]: 
if "%SAVE_OUTPUT%"=="" set "SAVE_OUTPUT=Y"

set "ARGS=--samples %SAMPLES% --window-days %WINDOW_DAYS% --seed %SEED% --state-table %STATE_TABLE%"
if /I "%AUTO_PIPELINE%"=="N" set "ARGS=%ARGS% --no-auto-pipeline"
if /I "%SAVE_OUTPUT%"=="Y" set "ARGS=%ARGS% --output-json --output-csv"

echo.
echo [RUN] %PYTHON_CMD% -m backend.ml.backtest_xgbppo.random_backtest %ARGS%
echo.
%PYTHON_CMD% -m backend.ml.backtest_xgbppo.random_backtest %ARGS%
set "EXIT_CODE=%ERRORLEVEL%"

echo.
if "%EXIT_CODE%"=="0" (
    echo [DONE] Backtest completed successfully.
) else (
    echo [FAIL] Backtest failed with exit code %EXIT_CODE%.
)

popd
echo.
echo Press any key to close this window...
pause >nul
exit /b %EXIT_CODE%

:ReadPositiveInt
set "VAR_NAME=%~1"
set "PROMPT=%~2"
set "DEFAULT_VAL=%~3"
:ReadPositiveIntLoop
set "INPUT="
set /p INPUT=%PROMPT% 
if "%INPUT%"=="" set "INPUT=%DEFAULT_VAL%"
for /f "delims=0123456789" %%A in ("%INPUT%") do (
    echo [WARN] Please enter digits only.
    goto :ReadPositiveIntLoop
)
if "%INPUT%"=="0" (
    echo [WARN] Value must be greater than 0.
    goto :ReadPositiveIntLoop
)
set "%VAR_NAME%=%INPUT%"
goto :eof

:ReadInt
set "VAR_NAME=%~1"
set "PROMPT=%~2"
set "DEFAULT_VAL=%~3"
:ReadIntLoop
set "INPUT="
set /p INPUT=%PROMPT% 
if "%INPUT%"=="" set "INPUT=%DEFAULT_VAL%"
if "%INPUT:~0,1%"=="-" (
    set "NUM_BODY=%INPUT:~1%"
) else (
    set "NUM_BODY=%INPUT%"
)
for /f "delims=0123456789" %%A in ("%NUM_BODY%") do (
    echo [WARN] Please enter an integer.
    goto :ReadIntLoop
)
if "%NUM_BODY%"=="" (
    echo [WARN] Please enter an integer.
    goto :ReadIntLoop
)
set "%VAR_NAME%=%INPUT%"
goto :eof

