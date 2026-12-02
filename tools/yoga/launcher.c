/* SPDX-License-Identifier: GPL-3.0-or-later */
#ifndef UNICODE
#define UNICODE
#endif
#ifndef _UNICODE
#define _UNICODE
#endif
#include <windows.h>
#include <cpuid.h>
#include <stdio.h>
#include <wchar.h>
#include <stdlib.h>

/* These feature bits match the exact instructions enabled in the AVX2 build. */
static int fast_cpu(void) {
    unsigned int a, b, c, d;
    if (!__get_cpuid(1, &a, &b, &c, &d)) return 0;
    const unsigned required = (1u << 12) | (1u << 20) | (1u << 27) | (1u << 28) | (1u << 29);
    if ((c & required) != required) return 0;
    unsigned lo, hi;
    __asm__ volatile ("xgetbv" : "=a"(lo), "=d"(hi) : "c"(0));
    if ((lo & 6) != 6) return 0;
    if (!__get_cpuid_count(7, 0, &a, &b, &c, &d)) return 0;
    return (b & ((1u << 5) | (1u << 8))) == ((1u << 5) | (1u << 8));
}

int wmain(int argc, wchar_t **argv) {
    (void)argc; (void)argv;
    wchar_t executable[32768];
    DWORD n = GetModuleFileNameW(NULL, executable, 32768);
    if (!n || n >= 32768) { fputs("Cannot locate Yoga runtime.\n", stderr); return 1; }
    wchar_t *slash = wcsrchr(executable, L'\\');
    if (!slash) return 1;
    const int fast = fast_cpu();
    const wchar_t *name = fast ? L"llama-server-avx2.exe" : L"llama-server.exe";
    const size_t prefix = (size_t)(slash + 1 - executable);
    if (prefix + wcslen(name) + 1 >= 32768) return 1;
    wcscpy(slash + 1, name);
    if (GetFileAttributesW(executable) == INVALID_FILE_ATTRIBUTES) {
        fputs("Missing Yoga runtime. Extract the entire ZIP first.\n", stderr); return 1;
    }
    const wchar_t *arguments = GetCommandLineW();
    if (*arguments == L'"') {
        arguments = wcschr(arguments + 1, L'"');
        if (!arguments) return 1;
        arguments++;
    } else {
        while (*arguments && *arguments != L' ' && *arguments != L'\t') arguments++;
    }
    const size_t length = wcslen(executable) + wcslen(arguments) + 3;
    if (length >= 32767) return 1;
    wchar_t *command = calloc(length, sizeof(wchar_t));
    if (!command) return 1;
    swprintf(command, length, L"\"%ls\"%ls", executable, arguments);
    printf("Yoga CPU runtime: %s\n", fast ? "AVX2 optimized" : "x64 SSE2 compatibility");
    fflush(stdout);
    STARTUPINFOW start = {0};
    PROCESS_INFORMATION process = {0};
    start.cb = sizeof(start);
    start.dwFlags = STARTF_USESTDHANDLES;
    start.hStdInput = GetStdHandle(STD_INPUT_HANDLE);
    start.hStdOutput = GetStdHandle(STD_OUTPUT_HANDLE);
    start.hStdError = GetStdHandle(STD_ERROR_HANDLE);
    if (!CreateProcessW(executable, command, NULL, NULL, TRUE, 0, NULL, NULL, &start, &process)) {
        fprintf(stderr, "Cannot start Yoga runtime (Windows error %lu).\n", GetLastError());
        free(command); return 1;
    }
    free(command);
    CloseHandle(process.hThread);
    WaitForSingleObject(process.hProcess, INFINITE);
    DWORD result = 1;
    GetExitCodeProcess(process.hProcess, &result);
    CloseHandle(process.hProcess);
    return (int)result;
}
