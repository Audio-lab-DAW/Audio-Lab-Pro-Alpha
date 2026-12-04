// task NB P1F: a plug-in's parameter for pitch bend or the mod wheel found by its title, for plug-ins whose IMidiMapping gives
// none (P1F's 'NB needs': Serum 2 did not bend from the Push's touch strip). No VST3 SDK here, so the engine's selftest checks it.
//   ctlTitleScore(ctrl, title)  ctrl 129 pitch bend, 1 mod wheel, 128 channel pressure; 0 = not that controller, higher = surer
//   JUCE plug-ins name their hidden controller parameters "MIDI CC <channel>|<controller>" (129 pitch bend): those count most.
#pragma once
#include <cctype>
#include <string>

namespace al {

inline std::string ctlNorm(const std::string& s) {   // lower case letters and digits only, '|' kept (JUCE's names)
    std::string o; for (unsigned char c : s) if (std::isalnum(c)) o += (char)std::tolower(c); else if (c == '|') o += '|';
    return o;
}

inline int ctlTitleScore(int ctrl, const std::string& title) {
    const std::string t = ctlNorm(title);
    if (t.empty()) return 0;
    // JUCE: "MIDI CC 1|129" (channel 1), any channel counts, channel 1 most
    if (t.rfind("midicc", 0) == 0) {
        size_t bar = t.find('|'); if (bar == std::string::npos) return 0;
        const std::string ch = t.substr(6, bar - 6), num = t.substr(bar + 1);
        if (num != std::to_string(ctrl)) return 0;
        return ch == "1" ? 100 : 90;
    }
    auto has = [&](const char* w) { return t.find(w) != std::string::npos; };
    // a range, an amount or a direction is a setting of the controller, not the controller itself
    if (has("range") || has("amount") || has("amt") || has("depth") || has("semi") || has("up") || has("down") || has("dest") || has("target") || has("smooth")) return 0;
    if (ctrl == 129) {
        if (t == "pitchbend" || t == "pitchwheel" || t == "pitchbendwheel" || t == "bend" || t == "pb" || t == "pitchbender") return 80;
        if (has("pitchbend") || has("pitchwheel")) return 60;
        return 0;
    }
    if (ctrl == 1) {
        if (t == "modwheel" || t == "modulationwheel" || t == "modulation" || t == "mw" || t == "cc1" || t == "mod") return 80;
        if (has("modwheel") || has("modulationwheel")) return 60;
        return 0;
    }
    if (ctrl == 128) {
        if (t == "aftertouch" || t == "channelpressure" || t == "channelaftertouch" || t == "pressure" || t == "at") return 80;
        if (has("aftertouch") || has("channelpressure")) return 60;
        return 0;
    }
    return 0;
}

}  // namespace al
