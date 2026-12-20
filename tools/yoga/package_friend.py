#!/usr/bin/env python3
"""Assemble friend edition with one general model and complete file hashes."""
from pathlib import Path
import sys,json,hashlib,zipfile
base=Path(sys.argv[1]);out=Path(sys.argv[2])
def digest(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for block in iter(lambda:f.read(1024*1024),b""):h.update(block)
 return h.hexdigest()
readme="""Yoga Friend Edition 0.6 - Windows 7 SP1 x64 and later
Extract the entire ZIP to a writable folder, then open Start General AI.cmd.
Keep that window open. Open Open Yoga.url in your browser.
The local interface supports older browsers including Internet Explorer 11.
A Windows 7 x64-compatible runtime is included with automatic SSE2/AVX2 selection.
No Python, Visual C++ installer, account, Internet or GPU is needed.
Estimated 8 GB RAM; CPU speed determines response speed.
This package contains the general chat model, not the coding model.
Only run one Yoga server at a time. Stop with Ctrl+C.
The runtime targets Windows 7 and its PE imports are audited.
Execution was checked on current Windows; native Windows 7 testing is pending.
If launch fails, record the exact error. Do not replace Windows system DLLs.
Small models make mistakes. Verify important information independently.
Qwen2.5-1.5B-Instruct Q4_K_M: Apache 2.0; llama.cpp: MIT.
"""
(base/"README.txt").write_text(readme)
for n in ["General Chat README.txt","General-SHA256SUMS.txt"]:
 p=base/n
 if p.exists():p.unlink()
manifest="".join(digest(p)+"  "+p.relative_to(base).as_posix()+"\n" for p in sorted(base.rglob("*")) if p.is_file() and p.name!="SHA256SUMS.txt")
(base/"SHA256SUMS.txt").write_text(manifest)
with zipfile.ZipFile(out,"w",allowZip64=True) as z:
 for p in sorted(base.rglob("*")):
  if p.is_file():z.write(p,"Yoga/"+p.relative_to(base).as_posix(),compress_type=zipfile.ZIP_STORED if p.suffix==".gguf" else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(out) as z:assert z.testzip() is None
out.with_suffix(".zip.sha256").write_text(digest(out)+"  "+out.name+"\n")
print(json.dumps({"name":out.name,"bytes":out.stat().st_size,"sha256":digest(out)}))
