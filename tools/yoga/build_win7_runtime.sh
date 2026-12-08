#!/usr/bin/env bash
set -euo pipefail
src="$1"
out="$2"
mkdir -p "$out"
python3 tools/yoga/patch_win7.py "$src"
for mode in sse2 avx2; do
  build="build-win7-$mode"
  opts=(-DGGML_SSE42=OFF -DGGML_AVX=OFF -DGGML_AVX2=OFF -DGGML_BMI2=OFF -DGGML_FMA=OFF -DGGML_F16C=OFF)
  name=llama-server.exe
  if [[ "$mode" == avx2 ]]; then
    opts=(-DGGML_SSE42=ON -DGGML_AVX=ON -DGGML_AVX2=ON -DGGML_BMI2=ON -DGGML_FMA=ON -DGGML_F16C=ON)
    name=llama-server-avx2.exe
  fi
  cmake -S "$src" -B "$build" -G Ninja \
    -DCMAKE_SYSTEM_NAME=Windows -DCMAKE_SYSTEM_PROCESSOR=x86_64 \
    -DCMAKE_C_COMPILER=x86_64-w64-mingw32-gcc-posix \
    -DCMAKE_CXX_COMPILER=x86_64-w64-mingw32-g++-posix \
    -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF \
    -DCMAKE_C_FLAGS="-D_WIN32_WINNT=0x0601 -DWINVER=0x0601" \
    -DCMAKE_CXX_FLAGS="-D_WIN32_WINNT=0x0601 -DWINVER=0x0601" \
    -DCMAKE_EXE_LINKER_FLAGS="-static -static-libgcc -static-libstdc++" \
    -DGGML_NATIVE=OFF -DGGML_OPENMP=OFF -DLLAMA_OPENSSL=OFF \
    -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF "${opts[@]}"
  cmake --build "$build" --target llama-server -j 4
  cp "$build/bin/llama-server.exe" "$out/$name"
done
x86_64-w64-mingw32-gcc-posix -D_WIN32_WINNT=0x0601 -DWINVER=0x0601 \
  -static -municode -O2 tools/yoga/launcher.c -o "$out/yoga-server.exe"
cp "$src/LICENSE" "$out/llama-LICENSE.txt"
cp "$src/vendor/cpp-httplib/LICENSE" "$out/cpp-httplib-LICENSE.txt"
python3 tools/yoga/audit_win7_imports.py "$out" > "$out/PE-imports.json"

mkdir -p "$out/notices"
cp tools/yoga/launcher.c "$out/notices/yoga-launcher.c"
cp /usr/share/common-licenses/GPL-3 "$out/notices/GPL-3.txt"
cp /usr/share/common-licenses/LGPL-3 "$out/notices/LGPL-3.txt"
cp /usr/share/doc/gcc-mingw-w64-base/copyright "$out/notices/gcc-mingw-w64-base-copyright.txt"
cp /usr/share/doc/mingw-w64-common/copyright "$out/notices/mingw-w64-common-copyright.txt"
x86_64-w64-mingw32-g++-posix --version > "$out/notices/COMPILER.txt"
find "$src/vendor" -iname '*license*' -type f | while IFS= read -r file; do
  rel="${file#"$src/"}"
  mkdir -p "$out/notices/upstream/$(dirname "$rel")"
  cp "$file" "$out/notices/upstream/$rel"
done
