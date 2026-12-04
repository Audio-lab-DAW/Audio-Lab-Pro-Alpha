// task NB N1 part 1 (the user, 3 Dec 22:51: "when you have a VST open and you press the window of the VST, the QWERTY
// keyboard doesn't respond anymore to play"): the keys pressed while a plug-in's window has the keyboard go to the page
// as {"ev":"key"} lines, and the page plays them as if they were typed into it. This file is the plain part: the Mac's
// key numbers (the hardware key, like KeyboardEvent.code) to the browser's code and key names. No Cocoa here, so the
// Linux build checks it (alengine selftest).
#pragma once
#include <string>

namespace al {

// One key as the page will see it. mods: 1 Shift, 2 Control, 4 Option (Alt), 8 Command (Meta), 16 Caps Lock.
struct PlugKey {
    bool down = true;
    int vk = -1;            // the Mac's virtual key number (kVK_*)
    std::string chars;      // the typed text without Command, Control and Option (Shift and the layout applied)
    unsigned mods = 0;
    bool rep = false;       // a repeat of a held key
};

// The browser's KeyboardEvent.code for a Mac virtual key number ("" when unknown).
inline const char* plugKeyCode(int vk) {
    switch (vk) {
        case 0x00: return "KeyA"; case 0x01: return "KeyS"; case 0x02: return "KeyD"; case 0x03: return "KeyF";
        case 0x04: return "KeyH"; case 0x05: return "KeyG"; case 0x06: return "KeyZ"; case 0x07: return "KeyX";
        case 0x08: return "KeyC"; case 0x09: return "KeyV"; case 0x0A: return "IntlBackslash"; case 0x0B: return "KeyB";
        case 0x0C: return "KeyQ"; case 0x0D: return "KeyW"; case 0x0E: return "KeyE"; case 0x0F: return "KeyR";
        case 0x10: return "KeyY"; case 0x11: return "KeyT"; case 0x12: return "Digit1"; case 0x13: return "Digit2";
        case 0x14: return "Digit3"; case 0x15: return "Digit4"; case 0x16: return "Digit6"; case 0x17: return "Digit5";
        case 0x18: return "Equal"; case 0x19: return "Digit9"; case 0x1A: return "Digit7"; case 0x1B: return "Minus";
        case 0x1C: return "Digit8"; case 0x1D: return "Digit0"; case 0x1E: return "BracketRight"; case 0x1F: return "KeyO";
        case 0x20: return "KeyU"; case 0x21: return "BracketLeft"; case 0x22: return "KeyI"; case 0x23: return "KeyP";
        case 0x24: return "Enter"; case 0x25: return "KeyL"; case 0x26: return "KeyJ"; case 0x27: return "Quote";
        case 0x28: return "KeyK"; case 0x29: return "Semicolon"; case 0x2A: return "Backslash"; case 0x2B: return "Comma";
        case 0x2C: return "Slash"; case 0x2D: return "KeyN"; case 0x2E: return "KeyM"; case 0x2F: return "Period";
        case 0x30: return "Tab"; case 0x31: return "Space"; case 0x32: return "Backquote"; case 0x33: return "Backspace";
        case 0x35: return "Escape"; case 0x36: return "MetaRight"; case 0x37: return "MetaLeft"; case 0x38: return "ShiftLeft";
        case 0x39: return "CapsLock"; case 0x3A: return "AltLeft"; case 0x3B: return "ControlLeft"; case 0x3C: return "ShiftRight";
        case 0x3D: return "AltRight"; case 0x3E: return "ControlRight"; case 0x41: return "NumpadDecimal";
        case 0x43: return "NumpadMultiply"; case 0x45: return "NumpadAdd"; case 0x47: return "NumLock"; case 0x4B: return "NumpadDivide";
        case 0x4C: return "NumpadEnter"; case 0x4E: return "NumpadSubtract"; case 0x51: return "NumpadEqual";
        case 0x52: return "Numpad0"; case 0x53: return "Numpad1"; case 0x54: return "Numpad2"; case 0x55: return "Numpad3";
        case 0x56: return "Numpad4"; case 0x57: return "Numpad5"; case 0x58: return "Numpad6"; case 0x59: return "Numpad7";
        case 0x5B: return "Numpad8"; case 0x5C: return "Numpad9";
        case 0x60: return "F5"; case 0x61: return "F6"; case 0x62: return "F7"; case 0x63: return "F3"; case 0x64: return "F8";
        case 0x65: return "F9"; case 0x67: return "F11"; case 0x6D: return "F10"; case 0x6F: return "F12"; case 0x76: return "F4";
        case 0x78: return "F2"; case 0x7A: return "F1";
        case 0x73: return "Home"; case 0x74: return "PageUp"; case 0x75: return "Delete"; case 0x77: return "End";
        case 0x79: return "PageDown"; case 0x7B: return "ArrowLeft"; case 0x7C: return "ArrowRight"; case 0x7D: return "ArrowDown";
        case 0x7E: return "ArrowUp";
        default: return "";
    }
}

// The browser's KeyboardEvent.key: the name for keys that type nothing, else the typed character.
inline std::string plugKeyName(int vk, const std::string& chars) {
    const std::string c = plugKeyCode(vk);
    if (c == "Enter" || c == "NumpadEnter") return "Enter";
    if (c == "Space") return " ";
    if (c == "Tab" || c == "Backspace" || c == "Escape" || c == "Delete" || c == "Home" || c == "End" || c == "PageUp" ||
        c == "PageDown" || c == "CapsLock" || c.compare(0, 5, "Arrow") == 0 || (c.size() <= 3 && c[0] == 'F' && c.size() > 1)) return c;
    if (c.compare(0, 5, "Shift") == 0) return "Shift";
    if (c.compare(0, 4, "Meta") == 0) return "Meta";
    if (c.compare(0, 3, "Alt") == 0) return "Alt";
    if (c.compare(0, 7, "Control") == 0) return "Control";
    if (!chars.empty() && (unsigned char)chars[0] >= 0x20 && chars[0] != 0x7f) return chars;   // the layout's character
    return c.empty() ? "Unidentified" : c;
}

// task NB N3 W4 part 2: a Windows key (its scan code, set 1, and the extended-key bit of WM_KEYDOWN's lParam) to the Mac's
// virtual key number above, so the page gets the same KeyboardEvent.code on both systems. Scan codes are the key's place
// on the keyboard, not its letter, so an AZERTY 'A' sends "KeyQ" exactly as the browser does. -1: a key the page has no use for.
inline int plugKeyFromWinScan(int scan, bool ext) {
    if (ext) {
        switch (scan) {
            case 0x1C: return 0x4C; case 0x1D: return 0x3E; case 0x35: return 0x4B; case 0x38: return 0x3D;
            case 0x47: return 0x73; case 0x48: return 0x7E; case 0x49: return 0x74; case 0x4B: return 0x7B;
            case 0x4D: return 0x7C; case 0x4F: return 0x77; case 0x50: return 0x7D; case 0x51: return 0x79;
            case 0x53: return 0x75; case 0x5B: return 0x37; case 0x5C: return 0x36;
            default: return -1;
        }
    }
    static const int t[0x59] = {
        -1,   0x35, 0x12, 0x13, 0x14, 0x15, 0x17, 0x16, 0x1A, 0x1C, 0x19, 0x1D, 0x1B, 0x18, 0x33, 0x30,   // 00-0F
        0x0C, 0x0D, 0x0E, 0x0F, 0x11, 0x10, 0x20, 0x22, 0x1F, 0x23, 0x21, 0x1E, 0x24, 0x3B, 0x00, 0x01,   // 10-1F
        0x02, 0x03, 0x05, 0x04, 0x26, 0x28, 0x25, 0x29, 0x27, 0x32, 0x38, 0x2A, 0x06, 0x07, 0x08, 0x09,   // 20-2F
        0x0B, 0x2D, 0x2E, 0x2B, 0x2F, 0x2C, 0x3C, 0x43, 0x3A, 0x31, 0x39, 0x7A, 0x78, 0x63, 0x76, 0x60,   // 30-3F
        0x61, 0x62, 0x64, 0x65, 0x6D, 0x47, -1,   0x59, 0x5B, 0x5C, 0x4E, 0x56, 0x57, 0x58, 0x45, 0x53,   // 40-4F
        0x54, 0x55, 0x52, 0x41, -1,   -1,   0x0A, 0x67, 0x6F };                                         // 50-58
    return scan >= 0 && scan < 0x59 ? t[scan] : -1;
}

}  // namespace al
