#!/usr/bin/env python3
"""Record all PE imports; reject newer-Windows APIs and runtime dependencies."""
import json,re,subprocess,sys
from pathlib import Path
allowed={"kernel32.dll","msvcrt.dll","ws2_32.dll","advapi32.dll","shell32.dll","user32.dll","bcrypt.dll"}
forbidden={"CreateFile2","CreateFileMappingFromApp","MapViewOfFileFromApp","SetThreadDescription",
"GetSystemTimePreciseAsFileTime","GetSystemCpuSetInformation","SetThreadSelectedCpuSets",
"WaitOnAddress","WakeByAddressSingle","WakeByAddressAll","GetAddrInfoExCancel","GetAddrInfoExOverlappedResult",
"DiscardVirtualMemory","VirtualAllocFromApp","VirtualAlloc2","GetTempPath2W","GetTempPath2A",
"PrefetchVirtualMemory","GetCurrentPackageFullName"}
report={}
for exe in sorted(Path(sys.argv[1]).glob("*.exe")):
    raw=subprocess.check_output(["x86_64-w64-mingw32-objdump","-p",str(exe)],text=True)
    dlls=re.findall(r"DLL Name: (\S+)",raw)
    symbols=re.findall(r"^\s+[0-9a-f]+\s+\d+\s+([A-Za-z_][A-Za-z_0-9]*)\s*$",raw,re.M)
    bad=set(d.lower() for d in dlls)-allowed
    unavailable=set(symbols)&forbidden
    if bad or unavailable: raise SystemExit(str(exe)+": unsupported "+repr(sorted(bad|unavailable)))
    report[exe.name]={"dlls":dlls,"functions":sorted(set(symbols)),"minimum_target":"Windows 7 x64"}
print(json.dumps(report,indent=2))
