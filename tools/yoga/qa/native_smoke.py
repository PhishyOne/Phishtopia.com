"""One-token runtime check for the independently identified Win7 WinPE QA guest."""
import json,time,urllib.request,sys
from pathlib import Path
root=Path(sys.argv[1]).resolve()
def call(path,data=None):
 req=urllib.request.Request("http://127.0.0.1:18080"+path,data=None if data is None else json.dumps(data).encode(),headers={"Content-Type":"application/json"})
 with urllib.request.urlopen(req,timeout=300) as r:return json.load(r)
deadline=time.monotonic()+240
while True:
 try:
  models=call("/v1/models");assert {"General","Coding"}<={m["id"] for m in models["data"]};break
 except Exception:
  if time.monotonic()>deadline:raise
  time.sleep(3)
results=[]
for name in ["General","Coding","General"]:
 start=time.monotonic()
 answer=call("/v1/chat/completions",{"model":name,"messages":[{"role":"user","content":"Hi"}],"max_tokens":1,"temperature":0,"stream":False})
 content=answer["choices"][0]["message"]["content"]
 assert content,answer
 statuses=call("/v1/models")["data"];loaded=[m["id"] for m in statuses if m.get("status",{}).get("value")=="loaded"]
 assert loaded==[name],statuses
 row={"model":name,"reply":content,"loaded":loaded,"seconds":round(time.monotonic()-start,2)}
 results.append(row);print(json.dumps(row),flush=True)
 (root/"native-win7-result.json").write_text(json.dumps({"environment":"Microsoft Windows PE x64, kernel 6.1.7601 SP1 from official Windows Embedded Standard 7 evaluation media","cpu":"QEMU qemu64 software emulation, SSE2","memory_mb":4096,"native_version_and_router":True,"results":results,"pass":len(results)==3,"limits":"WinPE kernel/runtime test; not a full Windows 7 desktop or destination browser test."},indent=2))
