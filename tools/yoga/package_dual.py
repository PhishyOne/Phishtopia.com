#!/usr/bin/env python3
"""Package both pinned offline models, shared prompt, Win7 runtime and C++ reference."""
from pathlib import Path
import sys,json,zipfile,shutil
from build import sha,MODEL as CODER,ASSETS
from build_general_addon import MODEL as GENERAL,DIGEST
source=Path(__file__).resolve().parent
base=Path(sys.argv[1]);out=Path(sys.argv[2])
assert sha(base/"models"/CODER)==ASSETS[0][2],"Coder model mismatch"
assert sha(base/"models"/GENERAL)==DIGEST,"General model mismatch"
for n in ["yoga-server.exe","llama-server.exe","llama-server-avx2.exe"]:
 assert (base/"runtime"/n).is_file(),"Missing runtime "+n
for n in ["models.ini","Start Yoga.cmd","Start AI.cmd","Start General AI.cmd","Open Yoga.url"]:
 shutil.copyfile(source/n,base/n)
shutil.copytree(source/"legacy-ui",base/"legacy-ui",dirs_exist_ok=True)
readme="""Yoga 0.7 - General chat and Coding in one prompt
Requires Windows 7 SP1 64-bit or later, approximately 8 GB RAM.
Extract the entire ZIP to a writable folder. Open Start Yoga.cmd.
Keep its window open, then open Open Yoga.url (http://127.0.0.1:8080).
Use Reply using to choose General chat or Coding. Both use the same conversation.
One model loads at a time to save RAM. Switching can take a moment.
Only recent conversation that fits the 4096-token context is available to the model.
New chat clears the conversation. Conversations are kept in this browser tab only.
Stop the server with Ctrl+C. Run only one Yoga server at a time.
No installation, Python, Visual C++ installer, login, Internet or GPU is needed.
The runtime automatically selects SSE2 or AVX2 CPU code.
The simple interface uses older-browser JavaScript and XMLHttpRequest.
C++ reference is included locally; use C++ Reference.cmd.
See VERIFICATION.json for the test environment and its limits.
A Windows 7 WinPE test covers native OS APIs and inference, not every desktop,
browser, security policy or CPU. 32-bit Windows is not supported.
If startup fails, record the exact error. Do not replace Windows system DLLs.
The small models can give wrong answers. Verify important information.
Models: Qwen2.5 1.5B Instruct and Qwen2.5 Coder 1.5B Instruct, Q4_K_M, Apache 2.0.
Runtime: llama.cpp b12864, MIT. License and source notices are included.
"""
(base/"README.txt").write_text(readme,encoding="utf-8")
for n in ["General Chat README.txt","General-SHA256SUMS.txt"]:
 (base/n).unlink(missing_ok=True)
assert (base/"VERIFICATION.json").is_file(),"Add the verified test receipt before packaging"
manifest="".join(sha(p)+"  "+p.relative_to(base).as_posix()+"\n" for p in sorted(base.rglob("*")) if p.is_file() and p.name!="SHA256SUMS.txt")
(base/"SHA256SUMS.txt").write_text(manifest,encoding="utf-8")
if out.exists():raise SystemExit("Output exists; preserve immutable releases")
with zipfile.ZipFile(out,"w",allowZip64=True) as z:
 for p in sorted(base.rglob("*")):
  if p.is_file():z.write(p,"Yoga/"+p.relative_to(base).as_posix(),compress_type=zipfile.ZIP_STORED if p.suffix==".gguf" else zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(out) as z:assert z.testzip() is None
result={"name":out.name,"bytes":out.stat().st_size,"sha256":sha(out)}
out.with_suffix(".zip.sha256").write_text(result["sha256"]+"  "+out.name+"\n")
out.with_suffix(".json").write_text(json.dumps(result,indent=2))
print(json.dumps(result),flush=True)
