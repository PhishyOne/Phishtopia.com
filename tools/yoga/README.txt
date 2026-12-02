YOGA 0.5 - OFFLINE C++ ASSISTANT FOR WINDOWS X64

Extract the entire Yoga.zip to a writable folder on the Windows PC.
Allow about 3 GB free space for both ZIP and extracted files. An SSD is faster than a USB drive.

1. Open the Yoga folder, then double-click Start AI.cmd.
2. Keep its console open. When it says the server is listening, open Open Yoga.url.
   The address is http://127.0.0.1:8080 . No account, API key or Internet is needed.
3. Ask a C++ question. The C++ prompt and conservative sampling are preconfigured.
4. C++ Reference.cmd opens the independent offline cppreference HTML reference.
5. Ctrl+C in the server console stops the AI.

This is an offline coding assistant, not a yoga exercise program.
It explains code and compiler errors. It does not compile programs, run commands,
automatically read files, or automatically search the bundled documentation.
Paste relevant code or reference text into chat when needed.

The model is Qwen2.5-Coder-1.5B-Instruct, Q4_K_M. It is small enough for a typical
8 GB Windows x64 PC but can make factual and coding errors. Verify code by compiling
and testing it. Use short questions; start a new chat when a conversation gets long.
The context limit is 4096 tokens, including instructions, messages and the answer.

The CPU runtime is built from llama.cpp b12864 with static C/C++ libraries and
automatic CPU selection: AVX2 acceleration where supported, and an SSE2 x64 fallback. It requires no Visual C++ runtime installer, GPU,
Python or separate application installation. Windows 10/11 x64 is the target.
Windows ARM, 32-bit Windows and the specific work PC remain untested.
Managed Windows policies can still prevent permitted programs or loopback URLs.
Use only where USB transfer and executable use are authorized.

The server uses offline mode and listens only on 127.0.0.1:8080. Inference stays
on that PC. The embedded upstream web interface includes optional online features;
these are not needed for chat. Chat history may be retained in browser storage.
This package does not erase browsing history or disguise its purpose.

If the page cannot connect, wait for model loading and refresh. If port 8080 is
already in use, close the other instance. If the console reports an error, retain
its message. Do not enable network listening or agent tools to troubleshoot it.

SHA256SUMS.txt records each packaged file. Verify files.ps1 checks those hashes
using Windows PowerShell if your device permits PowerShell scripts. Do not change
managed-device execution policies to run it. The source ZIP hash is published
beside the download, and BUILD.json records exact upstream sources.

Licenses and source: THIRD-PARTY-NOTICES.txt, Qwen-LICENSE.txt and runtime/notices.
The cppreference pages retain their original attribution and licensing footers.

The reference snapshot has analytics scripts removed and a local-only Content Security Policy.
