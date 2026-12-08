# Yoga 0.6 friend edition and Windows 7 runtime repair

Published at https://phishtopia.com/yoga on December 7, 2026 (US Eastern).

The friend ZIP contains Qwen2.5-1.5B-Instruct Q4_K_M, the repaired static Windows x64
runtime, and a plain JavaScript/XHR chat page for older browsers. Extract it, start
`Start General AI.cmd`, keep that window open, then open `Open Yoga.url`.

The small runtime ZIP is extracted directly into an existing Yoga directory.
It retains the coding model and offline reference. `Start AI.cmd` then uses the
legacy coding UI. The general launcher requires the general model to be installed.
Only one server should run at a time. Both launchers bind to 127.0.0.1:8080.

## Compatibility and validation

- Source remains llama.cpp b12864, 2924a0e26b10f75e3f970443d5fca204cea4cae1.
- `patch_win7.py` replaces the four newer Windows file/mapping API call sites,
  preserving directory canonicalization flags, UTF-16 paths and 64-bit mapping size.
  It fails if the pinned upstream text changes.
- Both CPU variants target _WIN32_WINNT/WINVER 0x0601, statically link MinGW
  runtimes, and preserve CPUID/XGETBV-based AVX2 selection with SSE2 fallback.
- `audit_win7_imports.py` records every import and rejects known newer APIs and
  unexpected runtime DLL dependencies. Review PE-imports.json for all symbols.
- Runtime build and import audit passed in Actions run 47984903755. Its first
  package attempt failed only because the GGUF repository had no LICENSE file.
  The fixed builder pins the canonical model license at base revision
  989aa7980e4cf806f80c7fef2b1adb7bc71aa306, SHA-256
  832dd9e00a68dd83b3c3fb9f5588dad7dcf337a0db50f7d9483f310cd292e92e.
- Actions run 47986130786 passed model SHA verification, Windows startup, local UI
  HTTP response and real chat through launcher, SSE2 and AVX2 executables.
- Native Windows 7 execution has NOT been performed. First launch on the
  destination Win7 SP1 x64 PC remains the compatibility acceptance check.
- Five existing builder tests and nine v0.6 download tests pass.
- Both final public downloads were streamed completely and matched local SHA-256.
- No model accuracy certification is implied. No automatic reference retrieval.

The final friend ZIP adds the existing GCC/MinGW and launcher license notices to
the tested artifact, recomputes its file manifest and repackages it. Executables
and model bytes remain identical to the Windows-tested files. Fresh runtime builds
now collect their compiler/vendor notices automatically.

## Build and package

Use `build_win7_runtime.sh` with the exact source checkout and a MinGW cross
compiler. The existing build workflow is manual; the packaging workflow can reuse
the verified runtime artifact. To assemble locally:

```sh
python3 tools/yoga/build_general_addon.py --cache cache --output addon
# Extract add-on into stage/Yoga; copy verified runtime into stage/Yoga/runtime.
# Copy legacy-ui, Start General AI.cmd and Open Yoga.url from tools/yoga.
python3 tools/yoga/package_friend.py stage/Yoga Yoga-Friend-Win7-x64.zip
python3 tools/yoga/package_runtime_patch.py runtime Yoga-Win7-Runtime.zip
```

## Download deployment and rollback

`download-worker-v06.mjs` is the current read-only Worker source. Bind FILES to the
existing phishtopia-yoga-downloads R2 bucket and RELEASES to the JSON array in
`release-v06.json`. Only the existing /yoga and /yoga/* routes are used.

The old /yoga/Yoga-v0.5.zip bytes, key, ETag and checksum are unchanged. New releases
have immutable version paths; never replace bytes underneath an existing path.
Temporary upload access was removed after publishing. Roll back the Worker to
`download-worker.mjs` if needed; retain versioned objects for resuming clients.
