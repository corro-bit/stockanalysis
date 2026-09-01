@echo off
setlocal EnableExtensions

cd /d "%~dp0"

REM Repomix: pack repository into a single AI-friendly file,
REM excluding caches, artifacts, logs, DBs, build outputs.

set "OUT=repomix-output.md"
set "STYLE=markdown"

REM Comma-separated ignore patterns for repomix (-i/--ignore)
set "IGNORE=node_modules/**,dist/**,build/**,.vite/**,.next/**,coverage/**,__pycache__/**,**/__pycache__/**,*.pyc,.venv/**,venv/**,**/.pytest_cache/**,**/.mypy_cache/**,**/.ruff_cache/**,.env,backend/.env,**/*.cache,**/*.zip.cache,backend/corp_map_cache.json,backend/corpCode.xml.zip.cache,**/*.db,**/*.sqlite,**/*.sqlite3,**/*.csv,**/*.parquet,**/*.feather,backend/ml/artifacts/**,**/backend/ml/artifacts/**,**/artifacts/**,**/logs_*/**,**/latest_model_*.zip,**/best_model_*.zip,**/*.zip,**/*.tar,**/*.gz,**/*.7z,**/*.bin,**/*.onnx,**/*.pt,**/*.pth,repomix-output.*,**/repomix-output.*,.cursor/**,**/.cursor/**,.vscode/**,**/.vscode/**,start_run*.txt,tsc_output.txt"
set "IGNORE=node_modules/**,dist/**,build/**,.vite/**,.next/**,coverage/**,__pycache__/**,**/__pycache__/**,*.pyc,.venv/**,venv/**,**/.pytest_cache/**,**/.mypy_cache/**,**/.ruff_cache/**,.env,backend/.env,**/*.cache,**/*.zip.cache,backend/corp_map_cache.json,backend/corpCode.xml.zip.cache,**/*.db,**/*.sqlite,**/*.sqlite3,**/*.csv,**/*.parquet,**/*.feather,backend/ml/artifacts/**,**/backend/ml/artifacts/**,**/artifacts/**,**/logs_*/**,**/latest_model_*.zip,**/best_model_*.zip,**/*.zip,**/*.tar,**/*.gz,**/*.7z,**/*.bin,**/*.onnx,**/*.pt,**/*.pth,repomix-output.*,**/repomix-output.*,.cursor/**,**/.cursor/**,.vscode/**,**/.vscode/**,start_run*.txt,tsc_output.txt,backend/ml/rl_harness/test_results.txt"

echo [repo.bat] Running repomix...
echo   output: "%OUT%"
echo   style : %STYLE%

npx --yes repomix --style %STYLE% --output "%OUT%" --parsable-style --compress -i "%IGNORE%"
if errorlevel 1 (
  echo [repo.bat] ERROR: repomix failed.
  exit /b 1
)

echo [repo.bat] Done: "%OUT%"
endlocal

