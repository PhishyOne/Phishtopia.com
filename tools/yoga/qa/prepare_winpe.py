#!/usr/bin/env python3
"""Create a private Win7 SP1 WinPE kernel test; no Windows installation or activation."""
import os,shutil,subprocess,sys
from pathlib import Path
root=Path(sys.argv[1]).resolve();tools=root/"tools/extracted/usr/bin";env=dict(os.environ)
env["LD_LIBRARY_PATH"]=str(root/"tools/extracted/usr/lib/x86_64-linux-gnu")
boot=root/"boot-qa";(boot/"sources").mkdir(parents=True,exist_ok=True)
shutil.copytree(root/"boot-source/boot",boot/"boot",dirs_exist_ok=True)
shutil.copyfile(root/"boot-source/bootmgr",boot/"bootmgr")
(boot/"boot/bootfix.bin").unlink(missing_ok=True)
wim=tools/"wimlib-imagex"
(boot/"sources/boot.wim").unlink(missing_ok=True)
subprocess.run([str(wim),"export",str(root/"boot-source/sources/boot.wim"),"2",str(boot/"sources/boot.wim"),"--boot","--check","--threads=2"],env=env,check=True)
ini="[LaunchApps]\r\n%SYSTEMROOT%\\system32\\cmd.exe, /c %SYSTEMROOT%\\system32\\yoga-start.cmd\r\n"
(root/"winpeshl.ini").write_bytes(ini.encode())
cmd=r"""@echo off
setlocal EnableDelayedExpansion
mode COM1: BAUD=115200 PARITY=n DATA=8 STOP=1
echo YOGA_NATIVE_START >COM1
ver >>COM1
echo ARCH=%PROCESSOR_ARCHITECTURE% >>COM1
echo INITIALIZING_NETWORK >>COM1
wpeinit
ipconfig >>COM1
set PAYLOAD=
for %%D in (C D E F G H I J K L M N) do if exist %%D:\Yoga\runtime\llama-server.exe set PAYLOAD=%%D:\Yoga
if not defined PAYLOAD (
 echo ERROR_NO_PAYLOAD >>COM1
 goto wait
)
cd /d "%PAYLOAD%"
echo PAYLOAD=%PAYLOAD% >>COM1
echo SSE2_VERSION_BEGIN >>COM1
runtime\llama-server.exe --version >COM1 2>&1
echo SSE2_VERSION_EXIT=!ERRORLEVEL! >>COM1
echo ROUTER_START >>COM1
start "" /b runtime\llama-server.exe --models-preset models.ini --models-max 1 --host 0.0.0.0 --port 8080 --ctx-size 4096 --parallel 1 --n-gpu-layers 0 --offline --path legacy-ui --threads 2 >COM1 2>&1
:wait
ping -n 30 127.0.0.1 >nul
goto wait
"""
(root/"yoga-start.cmd").write_bytes(cmd.replace("\n","\r\n").encode())
commands="add \""+str(root/"winpeshl.ini")+"\" /Windows/System32/winpeshl.ini\nadd \""+str(root/"yoga-start.cmd")+"\" /Windows/System32/yoga-start.cmd\n"
subprocess.run([str(wim),"update",str(boot/"sources/boot.wim"),"1","--check","--threads=2"],input=commands.encode(),env=env,check=True)
geniso=tools/"genisoimage"
subprocess.run([str(geniso),"-quiet","-iso-level","3","-J","-joliet-long","-udf","-V","YOGAW7PE","-b","boot/etfsboot.com","-no-emul-boot","-boot-load-size","8","-o",str(root/"win7-native-qa.iso"),str(boot)],check=True)
payload=root/"payload/Yoga";payload.mkdir(parents=True,exist_ok=True)
stage=root/"stage/Yoga"
for directory in ["runtime","models","legacy-ui"]:
 for src in (stage/directory).rglob("*"):
  if src.is_file():
   dest=payload/src.relative_to(stage);dest.parent.mkdir(parents=True,exist_ok=True)
   if not dest.exists():os.link(src,dest)
shutil.copyfile(stage/"models.ini",payload/"models.ini")
subprocess.run([str(geniso),"-quiet","-iso-level","3","-J","-joliet-long","-udf","-V","YOGAPAYLOAD","-o",str(root/"yoga-payload.iso"),str(root/"payload")],check=True)
print("WinPE kernel test ISOs ready",flush=True)
