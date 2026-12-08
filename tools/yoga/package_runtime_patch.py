#!/usr/bin/env python3
"""Small runtime repair; extract directly into an existing Yoga directory."""
from pathlib import Path
import zipfile,sys,hashlib,json
runtime=Path(sys.argv[1]);tools=Path(__file__).resolve().parent;out=Path(sys.argv[2])
files={p.relative_to(runtime).as_posix():p.read_bytes() for p in runtime.rglob("*") if p.is_file()}
files={"runtime/"+k:v for k,v in files.items()}
ui=(tools/"legacy-ui/index.html").read_bytes()
files["legacy-ui/index.html"]=ui
files["legacy-coder-ui/index.html"]=ui.replace(b"You are a helpful general-purpose offline assistant.",b"You are a helpful offline C++ programming assistant. Prefer portable modern C++. Explain assumptions, include required headers, and admit uncertainty.")
files["Start General AI.cmd"]=(tools/"Start General AI.cmd").read_bytes()
coding=(tools/"Start General AI.cmd").read_text().replace("qwen2.5-1.5b-instruct-q4_k_m.gguf","qwen2.5-coder-1.5b-instruct-q4_k_m.gguf").replace('Yoga General Chat','Yoga Coding Assistant').replace('"legacy-ui"','"legacy-coder-ui"').replace('Yoga-General','Yoga-Coder')
files["Start AI.cmd"]=coding.replace("\n","\r\n").encode()
files["Win7 Runtime README.txt"]=b"""Yoga Windows 7 x64 runtime repair 0.6
Extract this ZIP directly into your existing Yoga folder, replacing runtime files.
Keep all models and the C++ reference. No model is included in this small repair.
Start AI.cmd starts your coding model; Start General AI.cmd needs the optional
general model already installed. Only run one server at a time.
Keep its window open, then open Open Yoga.url in Internet Explorer 11 or another
installed browser. Stop the server with Ctrl+C.
Built for Windows 7 SP1 x64 and later with SSE2/AVX2 automatic selection.
PE imports are audited; execution passed on current Windows.
Native Windows 7 execution still needs checking on the destination PC.
Never replace system DLLs or install a compatibility layer for this package.
"""
manifest="".join(hashlib.sha256(v).hexdigest()+"  "+k+"\n" for k,v in sorted(files.items()))
files["Win7-Runtime-SHA256SUMS.txt"]=manifest.encode()
with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
 for k,v in files.items():z.writestr(k,v)
digest=hashlib.sha256(out.read_bytes()).hexdigest()
out.with_suffix(".zip.sha256").write_text(digest+"  "+out.name+"\n")
print(json.dumps({"name":out.name,"bytes":out.stat().st_size,"sha256":digest}))
