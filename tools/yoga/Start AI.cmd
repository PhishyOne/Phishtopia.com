@echo off
if exist "%~dp0Start Yoga.cmd" (
  call "%~dp0Start Yoga.cmd"
  exit /b
)
setlocal
cd /d "%~dp0"
if not exist "models\qwen2.5-coder-1.5b-instruct-q4_k_m.gguf" (
  echo Missing model. Extract the complete Yoga.zip first.
  pause
  exit /b 1
)
if not exist "runtime\yoga-server.exe" (
  echo Missing runtime. Extract the complete Yoga.zip first.
  pause
  exit /b 1
)
echo Yoga - offline C++ assistant
echo Wait for the server to load, then open Open Yoga.url.
echo Address: http://127.0.0.1:8080
echo Stop with Ctrl+C.
"runtime\yoga-server.exe" --model "models\qwen2.5-coder-1.5b-instruct-q4_k_m.gguf" --host 127.0.0.1 --port 8080 --ctx-size 4096 --parallel 1 --n-gpu-layers 0 --offline --ui-config-file "ui-defaults.json" --alias Yoga
if errorlevel 1 pause
