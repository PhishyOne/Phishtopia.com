@echo off
if exist "%~dp0Start Yoga.cmd" (
  call "%~dp0Start Yoga.cmd"
  exit /b
)
setlocal
cd /d "%~dp0"
if not exist "runtime\yoga-server.exe" goto missing
if not exist "models\qwen2.5-1.5b-instruct-q4_k_m.gguf" goto missing
echo Yoga General Chat. Keep this window open.
echo Open Open Yoga.url when the server is ready. Stop with Ctrl+C.
"runtime\yoga-server.exe" --model "models\qwen2.5-1.5b-instruct-q4_k_m.gguf" --host 127.0.0.1 --port 8080 --ctx-size 4096 --parallel 1 --n-gpu-layers 0 --offline --path "legacy-ui" --alias Yoga-General
if errorlevel 1 pause
exit /b
:missing
echo Missing runtime or model. Extract the entire ZIP first.
pause
exit /b 1
