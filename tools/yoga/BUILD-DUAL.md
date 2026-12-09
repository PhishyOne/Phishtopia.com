# Yoga 0.7: general chat and coding in one prompt

Start Yoga.cmd runs the existing Win7-compatible b12864 CPU launcher as a model router. models.ini pins General and Coding to the two official local Qwen 1.5B Q4_K_M files. The router has models-max=1, CPU-only execution, 4096-token context, one parallel request, offline mode, and listens only on 127.0.0.1:8080.

The ES5/XHR interface selects the next answering model while retaining the same tab's conversation. Each request supplies the selected model and its system instructions. Failed requests restore the prompt without duplicating the user turn. Reloading the tab clears history; long conversations or large pastes can exceed the context limit.

## Verification

The finished receipt is qa/evidence/verification-v07.json and is also included in the complete ZIP as VERIFICATION.json.

- Four focused UI behavior tests cover switching/history, retry rollback, New chat, and missing models.
- Ten download tests cover byte ranges, immutable old paths, HTTP validators, release metadata and the verification route.
- Windows execution and real Chrome chat: https://github.com/PhishyOne/Phishtopia.com/actions/runs/48239318804 at feature commit 8b6fbf5c6b9a7e1ef2962737f2f75b496972c3dc. Both CPUID launcher and SSE2 executable perform General/Coding/General switches, with exactly one model loaded. A real browser checks the shared prompt, retained request history, clearing, page errors and external network requests.
- Native Win7 runtime checks use Microsoft's Windows Embedded Standard 7 SP1 evaluation WinPE x64, kernel 6.1.7601, in an isolated software-emulated QEMU VM. Original Windows DLLs are retained. Both executable version checks, native static UI HTTP bytes, and model load/generate/switch checks are recorded.
- Native inference requests one output token to bound software-emulation cost. This is a runtime check, not a model accuracy test or CPU benchmark.
- A complete installed Windows 7 desktop, its browser, the destination PC's CPU and managed policies remain untested.

Microsoft media: https://www.microsoft.com/en-us/download/details.aspx?id=11887 . Only the test boot configuration/scripts were customized; no Microsoft media is distributed in Yoga or this repository. Image 2 of the vendor boot.wim is used because image 1 expects a different deployment root. qa/prepare_winpe.py creates private boot/payload ISOs. If the minimal shell does not auto-run startnet.cmd, launch it from the WinPE command prompt. This environment has no COM1 driver, so use console output and HTTP checks rather than serial redirection. Wpeinit enables the virtual NIC. The guest firewall is disabled only inside this isolated QA VM so the host's loopback-only forwarded HTTP port can reach the test server. QEMU networking uses restrict=on; production Yoga remains loopback-only.

## Packaging

Stage the verified v0.6 friend edition, merge the original v0.5 coding model and sanitized C++ reference, and add VERIFICATION.json from completed checks. Runtime executable hashes must match the v0.6 SHA256SUMS receipt; no binary rebuild is required. package_dual.py validates both model hashes, copies launchers and UI, writes source/license notices and manifests, checks the completed ZIP's CRCs, and publishes a SHA-256 sidecar.

Run: python tools/yoga/package_dual.py /path/to/stage/Yoga /path/to/Yoga-Win7-x64-v0.7.zip

The complete ZIP contains both models, the runtime and offline C++ reference. Allow about 6 GB free for ZIP plus extraction. Windows 7 SP1 64-bit and approximately 8 GB RAM are the target. Only one model is resident at a time. No separate installer, Python, GPU, account or network is required.

download-worker-v07.mjs publishes the new immutable release through the existing /yoga-only Worker and R2 bucket, retains all older versioned download paths, and exposes the precise test receipt at /yoga/verification.json. The temporary authenticated multipart uploader is restricted to the new object key and removed after upload. It is not part of the public read-only download Worker.
