#!/usr/bin/env python3
"""Stage verified runtime and two pinned models for the focused Windows check."""
from pathlib import Path
import sys,shutil
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from build import ASSETS,download
from build_general_addon import MODEL,ROOT,DIGEST
base=Path(sys.argv[1]);cache=Path(sys.argv[2]);source=Path(__file__).resolve().parents[1]
cache.mkdir(parents=True,exist_ok=True);(base/"models").mkdir(parents=True,exist_ok=True)
for asset in [ASSETS[0],(MODEL,ROOT+"/"+MODEL,DIGEST)]:
 path=download(asset,cache);shutil.copyfile(path,base/"models"/path.name)
for name in ["models.ini","Start Yoga.cmd","Start AI.cmd","Start General AI.cmd","Open Yoga.url"]:
 shutil.copyfile(source/name,base/name)
shutil.copytree(source/"legacy-ui",base/"legacy-ui",dirs_exist_ok=True)
