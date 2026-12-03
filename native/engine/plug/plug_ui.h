// The plug-ins' own windows in alengine (task NB, VST3 part 3).
// On the Mac the engine's main thread runs the system's window loop (NSApplication, no Dock icon, no menu bar) and the
// command loop runs on a thread of its own. Everything a VST3 plug-in expects on its UI thread goes through plugUiSync:
// creating and starting an instance, its state in and out, its window, letting it go. Elsewhere (the Linux build of
// the core) there are no windows and plugUiSync simply runs the call.
// Set AL_ENGINE_NO_UI=1 to run without the window loop (as before 0.9).
#pragma once
#include <functional>
#include <memory>
#include <string>
#include <vector>
#include "plug_keys.h"

namespace al {
class PluginInstance;

int plugUiMain(const std::function<int()>& body);   // returns only where there is no window loop; otherwise ends the process with body's code
void plugUiSync(const std::function<void()>& f);    // runs f on the main thread and waits (directly when that is this thread, or no loop runs)
bool plugUiWindows();                               // true when windows can open (the Mac, with the loop running)

// These run on the main thread (call them through plugUiSync).
// Opens the instance's window, or brings it to the front when open. onClosed: the user closed it (main thread).
bool plugUiOpen(const std::string& key, const std::string& title, std::shared_ptr<PluginInstance> p, std::function<void()> onClosed,
                int& width, int& height, std::string& err);
bool plugUiClose(const std::string& key);           // false when it was not open
void plugUiCloseAll();
std::vector<std::string> plugUiOpenKeys();
// task NB, nothing covers Settings (the user, 30 Nov 17:46): behind=true hides the open windows (they stay open), false
// shows them again where they were. A window opened while hidden waits hidden too. Returns how many it changed.
int plugUiBehind(bool behind);
// task NB N1 part 1: keys pressed while a plug-in window has the keyboard (not while the plug-in edits text) go to sink,
// on the main thread; every key sent down is sent up too (also when the window loses the keyboard or closes). Set it
// before plugUiMain. Command-W closes the plug-in window itself.
void plugUiKeySink(std::function<void(const PlugKey&)> sink);
}  // namespace al
