#!/usr/bin/env python3
"""Exercise model routing and optional real browser against the packaged Windows server."""
import argparse,json,subprocess,time,urllib.request,os
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument("--base",default="http://127.0.0.1:8080")
p.add_argument("--stage",type=Path)
p.add_argument("--exe",default="yoga-server.exe")
p.add_argument("--output",type=Path,default=Path("router-smoke.json"))
p.add_argument("--browser",type=Path)
a=p.parse_args()
def request(path,data=None):
 raw=None if data is None else json.dumps(data).encode()
 req=urllib.request.Request(a.base+path,data=raw,headers={"Content-Type":"application/json"})
 with urllib.request.urlopen(req,timeout=420) as r:return json.load(r)
proc=None;log=None;results=[]
try:
 if a.stage:
  log=open("router-"+a.exe+".log","w")
  proc=subprocess.Popen([str((a.stage/"runtime"/a.exe).resolve()),"--models-preset","models.ini","--models-max","1","--host","127.0.0.1","--port","8080","--ctx-size","4096","--parallel","1","--n-gpu-layers","0","--offline","--path","legacy-ui","--threads","2"],cwd=a.stage,stdout=log,stderr=subprocess.STDOUT)
 end=time.monotonic()+300
 while True:
  try:
   models=request("/v1/models")
   assert {"General","Coding"} <= {m["id"] for m in models["data"]}
   break
  except Exception:
   if time.monotonic()>end:raise
   if proc and proc.poll() is not None:raise RuntimeError("Server exited")
   time.sleep(2)
 history=[{"role":"system","content":"Answer briefly."}]
 for name,text in [("General","Reply with only READY."),("Coding","Reply with only CODE."),("General","What was the first word I asked you to reply with? Reply with that word only.")]:
  history.append({"role":"user","content":text})
  start=time.monotonic()
  answer=request("/v1/chat/completions",{"model":name,"messages":history,"max_tokens":8,"temperature":0,"stream":False})
  content=answer["choices"][0]["message"]["content"]
  assert isinstance(content,str) and content.strip(),answer
  history.append({"role":"assistant","content":content})
  statuses=request("/v1/models")["data"]
  loaded=[m["id"] for m in statuses if m.get("status",{}).get("value")=="loaded"]
  assert loaded==[name],statuses
  result={"requested":name,"reply":content,"seconds":round(time.monotonic()-start,2),"loaded":loaded}
  results.append(result);print(json.dumps(result),flush=True)
 if a.browser:subprocess.run(["node",str(a.browser.resolve()),a.base],check=True,timeout=420)
 a.output.write_text(json.dumps({"executable":a.exe,"base":a.base,"results":results,"pass":True},indent=2))
finally:
 if proc:
  if os.name=="nt":subprocess.run(["taskkill","/PID",str(proc.pid),"/T","/F"],check=False,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  else:proc.terminate()
  try:proc.wait(timeout=15)
  except subprocess.TimeoutExpired:proc.kill()
 if log:log.close()
