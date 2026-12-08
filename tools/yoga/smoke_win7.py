#!/usr/bin/env python3
"""Exercise exact Windows executables and bundled browser UI; not a Win7 VM."""
import json,subprocess,time,urllib.request,urllib.error
from pathlib import Path
import sys
base=Path(sys.argv[1]).resolve()
model=base/"models/qwen2.5-1.5b-instruct-q4_k_m.gguf"
def get(url,data=None):
    return urllib.request.urlopen(urllib.request.Request(url,data=data,headers={"Content-Type":"application/json"}),timeout=180)
report={"native_os":sys.platform,"native_win7_tested":False,"executables":{}}
for i,name in enumerate(["yoga-server.exe","llama-server.exe","llama-server-avx2.exe"]):
    port=8080+i
    log=Path("win7-"+name+".log")
    with log.open("w") as f:
        p=subprocess.Popen([str(base/"runtime"/name),"-m",str(model),"--host","127.0.0.1","--port",str(port),"-c","4096","-np","1","-ngl","0","--offline","--path",str(base/"legacy-ui")],stdout=f,stderr=subprocess.STDOUT)
        try:
            url="http://127.0.0.1:"+str(port)
            for _ in range(120):
                if p.poll() is not None: raise RuntimeError(name+" exited: "+log.read_text())
                try:
                    with get(url+"/health") as r:
                        if r.status==200:break
                except Exception:time.sleep(1)
            else: raise RuntimeError("Startup timed out")
            with get(url+"/") as r:
                page=r.read().decode();assert "Yoga Offline Chat" in page
            start=time.monotonic()
            with get(url+"/v1/chat/completions",json.dumps({"messages":[{"role":"user","content":"Reply with the word ready."}],"max_tokens":12,"temperature":0}).encode()) as r:
                answer=json.load(r)["choices"][0]["message"]["content"]
            assert answer.strip()
            report["executables"][name]={"health":200,"ui":True,"chat":answer,"seconds":round(time.monotonic()-start,2)}
        finally:
            p.terminate()
            try:p.wait(timeout=15)
            except subprocess.TimeoutExpired:p.kill();p.wait()
Path("win7-smoke.json").write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
