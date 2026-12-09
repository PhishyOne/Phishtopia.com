@echo off
setlocal
cd /d "%~dp0"
if not exist "runtime\yoga-server.exe" goto missing
if not exist "models\qwen2.5-1.5b-instruct-q4_k_m.gguf" goto missing
if not exist "models\qwen2.5-coder-1.5b-instruct-q4_k_m.gguf" goto missing
if not exist "models.ini" goto missing
echo Yoga Offline AI. General chat and coding share one chat window.
echo Keep this window open, then open Open Yoga.url. Stop with Ctrl+C.
"runtime\yoga-server.exe" --models-preset "models.ini" --models-max 1 --host 127.0.0.1 --port 8080 --ctx-size 4096 --parallel 1 --n-gpu-layers 0 --offline --path "legacy-ui"
if errorlevel 1 pause
exit /b
:missing
echo Missing Yoga files. Extract the entire complete package first.
echo Both general and coding model files are required by this launcher.
pause
exit /b 1
