# Yoga 0.4

Portable offline C++ chat/reference assistant for Windows 10/11 x64 and an estimated 8 GB RAM. The release is one ZIP at https://phishtopia.com/yoga with anonymous HTTP range downloads. Actual CPU speed and Windows policy compatibility on the destination PC need a local check.

## Assemble

On an online personal machine with Python 3.9+, curl and 6 GB free disk:

1. Obtain `Yoga_Runtime_b12864_Static_x64.zip`; check `runtime-lock.json` before using it.
2. Run `python build.py --runtime /path/to/Yoga_Runtime_b12864_Static_x64.zip --output /path/to/output`.
3. The builder downloads pinned inputs, resumes partial transfers, verifies SHA-256, checks archive paths, builds `Yoga.zip` and records individual file hashes.

The cppreference archive digest is measured from the upstream download, not separately certified by its publisher. The model digest is from Qwen's LFS metadata. Model/license URLs pin their Hugging Face revision.

## Runtime build

Source: llama.cpp b12864, commit `2924a0e26b10f75e3f970443d5fca204cea4cae1`. Built with MinGW-w64 GCC 14.2 on Debian, CPU only, `BUILD_SHARED_LIBS=OFF`, `GGML_NATIVE=OFF`, `GGML_SSE42=OFF`, `GGML_AVX=OFF`, `GGML_AVX2=OFF`, `GGML_BMI2=OFF`, `GGML_FMA=OFF`, `GGML_F16C=OFF`, `GGML_OPENMP=OFF`, `LLAMA_OPENSSL=OFF`; executable linker flags `-static -static-libgcc -static-libstdc++`. CMake cross system is Windows, with `CMAKE_SYSTEM_PROCESSOR=x86_64`, using x86 kernels. Build target `llama-server` includes the pinned b12864 prebuilt upstream UI. Build a second executable with SSE4.2/AVX/AVX2/BMI2/FMA/F16C enabled, and compile launcher.c with MinGW `-static -municode`. The launcher checks CPU features and Windows XMM/YMM state support before selecting AVX2; other x64 PCs use SSE2. Package both executables and the launcher with the llama.cpp/vendored licenses and GCC/MinGW runtime license notices.

PE imports were checked: ADVAPI32.dll, KERNEL32.dll, msvcrt.dll, WS2_32.dll. No separately installed MSVC runtime DLL is required.

## Validate

- `python -m unittest discover -s tools/yoga -p test_build.py`
- `node --test tools/yoga/test-download-worker.mjs`
- `python tools/yoga/smoke.py /path/to/extracted/Yoga`
- Windows CI downloads the exact release ZIP, checks its SHA-256 and all file hashes, blocks outbound connections from the runtime with Windows Firewall, checks the embedded UI and system defaults, and generates answers to three C++ questions.

These are functionality checks. They do not certify answer correctness. A native Linux run with no external network successfully generated and compiled an optional<int> example, but manual review found incorrect explanations of vector invalidation and destructor dispatch. Keep the documentation independent and verify model answers. No automatic documentation retrieval is included.

## Download service

Cloudflare Worker `phishtopia-yoga-downloads`, R2 bucket `phishtopia-yoga-downloads`, object `yoga-v0.4/Yoga.zip`. The production Worker is read only and implements GET/HEAD, strong ETags, conditional requests, single byte ranges and If-Range. `/yoga` redirects to the immutable versioned ZIP; no session or login is required. Only `/yoga` and `/yoga/*` are routed to the Worker. The main application is otherwise unchanged.

Rollback: remove those Worker routes to return handling to the existing origin. Retain the versioned ZIP while interrupted clients may still be resuming it. Rotate versions by publishing a new object/path and updating the redirect/checksum; do not replace the bytes at an immutable download path.

The offline reference is sanitized during assembly: Google tracking scripts are removed and each HTML page receives a local-only Content Security Policy. The browser check requires zero attempted external requests.
