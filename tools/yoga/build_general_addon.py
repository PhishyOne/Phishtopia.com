#!/usr/bin/env python3
"""Build an optional offline general-chat model add-on for Yoga 0.5+."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import zipfile
from build import download, sha

MODEL = "qwen2.5-1.5b-instruct-q4_k_m.gguf"
REV = "dd26da4"
ROOT = "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/" + REV
LICENSE_URL = "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/resolve/989aa7980e4cf806f80c7fef2b1adb7bc71aa306/LICENSE"
DIGEST = "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e"
LAUNCH = r"""@echo off
setlocal
cd /d "%~dp0"
if not exist "runtime\yoga-server.exe" (
  echo Missing Yoga runtime. Extract this add-on into the existing Yoga folder.
  pause
  exit /b 1
)
if not exist "models\qwen2.5-1.5b-instruct-q4_k_m.gguf" (
  echo Missing general chat model.
  pause
  exit /b 1
)
echo Close the coding AI before starting general chat.
echo Open Open Yoga.url when the server is ready. Stop with Ctrl+C.
"runtime\yoga-server.exe" --model "models\qwen2.5-1.5b-instruct-q4_k_m.gguf" --host 127.0.0.1 --port 8080 --ctx-size 4096 --parallel 1 --n-gpu-layers 0 --offline --ui-config-file "general-ui-defaults.json" --alias Yoga-General
if errorlevel 1 pause
"""
CONFIG = {"systemMessage": "You are a helpful general-purpose offline assistant. Answer clearly and concisely. Admit uncertainty. Do not claim to browse the internet, execute code, or read local files.", "temperature": 0.5, "max_tokens": 768, "pasteLongTextToFileLen": 0}
README = """Yoga General Chat add-on
Extract into the existing Yoga folder so the models directory merges.
Close any running coding AI. Open Start General AI.cmd, then Open Yoga.url.
This add-on does not replace the runtime or the coding model.
It will not repair the Windows 7 CreateFile2 startup error.
The model is Qwen2.5-1.5B-Instruct Q4_K_M, Apache 2.0.
Verify important answers independently. No internet is needed after extraction.
Use only where portable software is authorized.
"""

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    a.cache.mkdir(parents=True, exist_ok=True)
    a.output.mkdir(parents=True, exist_ok=True)
    final = a.output / "Yoga-General-Addon.zip"
    partial = final.with_suffix(".zip.part")
    if final.exists() or partial.exists():
        raise SystemExit("Output already exists; use a new directory.")
    model = download((MODEL, ROOT + "/" + MODEL, DIGEST), a.cache)
    license_path = a.cache / "Qwen-General-LICENSE.txt"
    subprocess.run(["curl", "--fail", "--location", "--retry", "3", "--max-time", "120", "--output", str(license_path), LICENSE_URL], check=True)
    if "Apache License" not in license_path.read_text(encoding="utf-8"):
        raise ValueError("Unexpected upstream license")
    files = {
        "Start General AI.cmd": LAUNCH.replace("\n", "\r\n").encode("ascii"),
        "general-ui-defaults.json": json.dumps(CONFIG, indent=2).encode(),
        "General Chat README.txt": README.encode(),
        "Qwen-General-LICENSE.txt": license_path.read_bytes(),
        "General Model Source.json": json.dumps({"model": MODEL, "url": ROOT + "/" + MODEL, "sha256": DIGEST, "license_url": LICENSE_URL, "license_sha256": sha(license_path)}, indent=2).encode(),
    }
    with zipfile.ZipFile(partial, "w", allowZip64=True) as z:
        z.write(model, "models/" + MODEL, compress_type=zipfile.ZIP_STORED)
        for name, data in files.items():
            z.writestr(name, data, compress_type=zipfile.ZIP_DEFLATED)
        manifest = DIGEST + "  models/" + MODEL + "\n" + "".join(hashlib.sha256(data).hexdigest() + "  " + name + "\n" for name, data in files.items())
        z.writestr("General-SHA256SUMS.txt", manifest)
    with zipfile.ZipFile(partial) as z:
        if z.testzip():
            raise ValueError("ZIP integrity failure")
    partial.replace(final)
    final.with_suffix(".zip.sha256").write_text(sha(final) + "  " + final.name + "\n", encoding="ascii")
    print(final)

if __name__ == "__main__":
    main()
