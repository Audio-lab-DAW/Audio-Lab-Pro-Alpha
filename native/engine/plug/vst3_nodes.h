// VST3 plug-ins in alengine (task NB, N4): see vst3_nodes.cpp and plug_hooks.h. Only with AL_WITH_VST3.
#pragma once
#include <string>
#include <vector>

namespace al {
void vst3Install();                 // fills plugHooks()
void vst3BeginLoad();               // before a project load: marks every cached instance unused
int vst3Sweep();                    // after the swap: lets go of instances the new project does not use
std::string vst3TakeLog();          // JSON array: what was loaded, states not taken
std::string vst3StateJson(const std::string& key);   // "states":{key:{state,latency}} (every instance when key is "")
std::string vst3ListJson();         // JSON array of the loaded instances
std::string vst3ScanJson(const std::string& selfExe, const std::vector<std::string>& folders, int timeoutS);
bool vst3ScannerChild(int argc, char** argv, int& code);
}  // namespace al
