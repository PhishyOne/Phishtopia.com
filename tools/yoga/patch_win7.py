#!/usr/bin/env python3
"""Apply reviewed Win7 API substitutions to pinned llama.cpp b12864 only."""
from pathlib import Path
import sys

root=Path(sys.argv[1])
def replace(path, old, new):
    s=path.read_text()
    if s.count(old)!=1:
        raise SystemExit("Pinned source mismatch: "+str(path)+" "+repr(old[:60]))
    path.write_text(s.replace(old,new))

h=root/"vendor/cpp-httplib/httplib.h"
replace(h, '#if defined(_WIN32_WINNT) && _WIN32_WINNT < 0x0A00\n#error                                                                         \\\n    "cpp-httplib doesn\'t support Windows 8 or lower. Please use Windows 10 or later."',
'#if defined(_WIN32_WINNT) && _WIN32_WINNT < 0x0601\n#error "Yoga requires Windows 7 or later."')
c=root/"vendor/cpp-httplib/httplib.cpp"
replace(c, """  CREATEFILE2_EXTENDED_PARAMETERS params{};
  params.dwSize = sizeof(params);
  params.dwFileFlags = FILE_FLAG_BACKUP_SEMANTICS; // Needed to open a directory
  auto h = ::CreateFile2(wpath.c_str(), 0,
                         FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
                         OPEN_EXISTING, &params);""",
"""  // Preserve directory/junction canonicalization on Windows 7.
  auto h = ::CreateFileW(wpath.c_str(), 0,
                        FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE,
                        NULL, OPEN_EXISTING, FILE_FLAG_BACKUP_SEMANTICS, NULL);""")
replace(c, """      ::CreateFile2(wpath.c_str(), GENERIC_READ,
                    FILE_SHARE_READ | FILE_SHARE_WRITE, OPEN_EXISTING, NULL);""",
"""      ::CreateFileW(wpath.c_str(), GENERIC_READ,
                    FILE_SHARE_READ | FILE_SHARE_WRITE, NULL, OPEN_EXISTING,
                    FILE_ATTRIBUTE_NORMAL, NULL);""")
replace(c, "::CreateFileMappingFromApp(hFile_, NULL, PAGE_READONLY, size_, NULL);",
"::CreateFileMappingW(hFile_, NULL, PAGE_READONLY,\n                           static_cast<DWORD>(static_cast<uint64_t>(size_) >> 32),\n                           static_cast<DWORD>(size_), NULL);")
replace(c, "::MapViewOfFileFromApp(hMapping_, FILE_MAP_READ, 0, 0);",
"::MapViewOfFile(hMapping_, FILE_MAP_READ, 0, 0, 0);")
print("Applied pinned Win7 file/mapping API repair")
