// task NB W1b: see plat_win.h. Windows only (CMakeLists.txt adds it to alengine on WIN32).
#ifndef WIN32_LEAN_AND_MEAN
#define WIN32_LEAN_AND_MEAN
#endif
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#include <tlhelp32.h>
#include <cstdlib>
#include <thread>
#include "plat_win.h"

namespace alwin {

static std::wstring wide(const std::string& u) {
    if (u.empty()) return std::wstring();
    int n = MultiByteToWideChar(CP_UTF8, 0, u.data(), (int)u.size(), nullptr, 0);
    std::wstring w((size_t)(n > 0 ? n : 0), L'\0');
    if (n > 0) MultiByteToWideChar(CP_UTF8, 0, u.data(), (int)u.size(), &w[0], n);
    return w;
}
static std::string utf8(const std::wstring& w) {
    if (w.empty()) return std::string();
    int n = WideCharToMultiByte(CP_UTF8, 0, w.data(), (int)w.size(), nullptr, 0, nullptr, nullptr);
    std::string u((size_t)(n > 0 ? n : 0), '\0');
    if (n > 0) WideCharToMultiByte(CP_UTF8, 0, w.data(), (int)w.size(), &u[0], n, nullptr, nullptr);
    return u;
}

void exitWithParent() {
    const DWORD me = GetCurrentProcessId(); DWORD parent = 0;
    HANDLE snap = CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0);
    if (snap != INVALID_HANDLE_VALUE) {
        PROCESSENTRY32W e; e.dwSize = sizeof e;
        for (BOOL ok = Process32FirstW(snap, &e); ok; ok = Process32NextW(snap, &e)) if (e.th32ProcessID == me) { parent = e.th32ParentProcessID; break; }
        CloseHandle(snap);
    }
    if (!parent) return;
    HANDLE p = OpenProcess(SYNCHRONIZE, FALSE, parent);
    if (!p) return;   // the parent is already gone, or a pid reused by a process we may not watch: nothing to follow
    std::thread([p] { WaitForSingleObject(p, INFINITE); _exit(0); }).detach();
}

std::string selfPath() {
    std::wstring b(32768, L'\0');
    DWORD n = GetModuleFileNameW(nullptr, &b[0], (DWORD)b.size());
    b.resize(n);
    return utf8(b);
}

SoundPipe::SoundPipe() {
    stopEv = CreateEventW(nullptr, TRUE, FALSE, nullptr);
    ioEv = CreateEventW(nullptr, TRUE, FALSE, nullptr);
}
SoundPipe::~SoundPipe() { close(); if (stopEv) CloseHandle((HANDLE)stopEv); if (ioEv) CloseHandle((HANDLE)ioEv); }

std::string SoundPipe::nameFor(const std::string& path) {
    if (path.rfind("\\\\.\\pipe\\", 0) == 0) return path;
    std::string s = "\\\\.\\pipe\\alengine-";
    for (char c : path) s += (c == '\\' || c == '/' || c == ':') ? '_' : c;
    return s;
}
bool SoundPipe::make(std::string& err) {
    // inbound bytes only (an old sender still holding the previous instance does not block a new one), never reachable from another machine; 1 MB of room in the pipe
    HANDLE p = CreateNamedPipeW(wide(name).c_str(), PIPE_ACCESS_INBOUND | FILE_FLAG_OVERLAPPED,
                                PIPE_TYPE_BYTE | PIPE_READMODE_BYTE | PIPE_WAIT | PIPE_REJECT_REMOTE_CLIENTS, PIPE_UNLIMITED_INSTANCES, 0, 1 << 20, 0, nullptr);
    if (p == INVALID_HANDLE_VALUE) { err = "could not open the sound pipe " + name + " (Windows error " + std::to_string((unsigned long)GetLastError()) + ")"; return false; }
    h = p; return true;
}
bool SoundPipe::open(const std::string& path, std::string& err) {
    close();
    ResetEvent((HANDLE)stopEv);
    name = nameFor(path);
    return make(err);
}
// waits for the overlapped operation or stop(); false when stopped or failed
static bool waitIo(HANDLE h, HANDLE ioEv, HANDLE stopEv, OVERLAPPED& ov, DWORD& n) {
    HANDLE hs[2] = {ioEv, stopEv};
    DWORD w = WaitForMultipleObjects(2, hs, FALSE, INFINITE);
    if (w != WAIT_OBJECT_0) { CancelIo(h); GetOverlappedResult(h, &ov, &n, TRUE); return false; }
    return GetOverlappedResult(h, &ov, &n, FALSE) != 0;
}
bool SoundPipe::accept() {
    if (!h || WaitForSingleObject((HANDLE)stopEv, 0) == WAIT_OBJECT_0) return false;
    OVERLAPPED ov{}; ov.hEvent = (HANDLE)ioEv; ResetEvent((HANDLE)ioEv);
    if (ConnectNamedPipe((HANDLE)h, &ov)) return true;
    DWORD e = GetLastError(), n = 0;
    if (e == ERROR_PIPE_CONNECTED) return true;
    if (e != ERROR_IO_PENDING) return false;
    return waitIo((HANDLE)h, (HANDLE)ioEv, (HANDLE)stopEv, ov, n);
}
long SoundPipe::read(void* buf, size_t len) {
    if (!h) return -1;
    OVERLAPPED ov{}; ov.hEvent = (HANDLE)ioEv; ResetEvent((HANDLE)ioEv);
    DWORD n = 0, want = (DWORD)(len > (1u << 30) ? (1u << 30) : len);
    if (!ReadFile((HANDLE)h, buf, want, &n, &ov)) {
        if (GetLastError() != ERROR_IO_PENDING) return -1;   // ERROR_BROKEN_PIPE: the sender closed its end
        if (!waitIo((HANDLE)h, (HANDLE)ioEv, (HANDLE)stopEv, ov, n)) return -1;
    } else if (!GetOverlappedResult((HANDLE)h, &ov, &n, FALSE)) return -1;
    return (long)n;
}
void SoundPipe::endClient() { if (h) DisconnectNamedPipe((HANDLE)h); }
void SoundPipe::stop() { if (stopEv) SetEvent((HANDLE)stopEv); }
void SoundPipe::close() { if (h) { DisconnectNamedPipe((HANDLE)h); CloseHandle((HANDLE)h); h = nullptr; } }

}  // namespace alwin
