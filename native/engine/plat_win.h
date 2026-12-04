// task NB W1b (421Brain on Windows, docs/native-windows-build.md): the few POSIX things alengine uses, for Windows.
// Kept narrow on purpose: <windows.h> stays in plat_win.cpp, so its macros never reach the engine's own code.
// The sound socket (the page's sound when 421Brain is not the one playing) is a local named pipe on Windows:
// "\\.\pipe\<name>"; any other path given by the shell is turned into one (alengine-<path with \ / : as _>).
#pragma once
#include <io.h>        // unlink, close
#include <process.h>   // getpid
#include <cstddef>
#include <string>

namespace alwin {
// the engine never outlives the app: ends the process (exit code 0) when the parent process is gone
void exitWithParent();
// the full path of this program, UTF-8
std::string selfPath();

class SoundPipe {
public:
    SoundPipe();
    ~SoundPipe();
    static std::string nameFor(const std::string& path);
    bool open(const std::string& path, std::string& err);   // the first instance: a sender can connect right away
    bool accept();                    // waits for a sender; false when stopped or broken
    long read(void* buf, size_t n);   // bytes read; 0 or less: the sender is gone, or stopped
    void endClient();                 // the sender went: disconnect and wait for the next one on the same name
    void stop();                      // from another thread: wakes accept() and read()
    void close();                     // after the thread using it has ended
    std::string name;
private:
    void* h = nullptr; void* stopEv = nullptr; void* ioEv = nullptr;
    bool make(std::string& err);
};
}  // namespace alwin
