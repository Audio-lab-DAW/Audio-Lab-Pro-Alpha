// The plug-ins' own windows in alengine on the Mac (task NB, VST3 part 3): see plug_ui.h.
// alengine is a helper of the desktop app, so it runs as an accessory (no Dock icon, no menu bar). A plug-in window
// floats above other windows, so it stays in view when the user clicks back into AudioLab to play; it is brought to
// the front, with the keyboard, when it is opened. Closing it with its red button tells the engine (onClosed).
#import <Cocoa/Cocoa.h>
#include "plug_ui.h"
#include "../../host/plugin_api.h"
#include <atomic>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <set>
#include <thread>
#include <unistd.h>

namespace {
struct OpenWin {
    NSWindow* win = nil;
    id delegate = nil;
    std::shared_ptr<al::PluginInstance> p;
    std::function<void()> onClosed;
};
std::map<std::string, OpenWin> gOpen;   // main thread only
std::atomic<bool> gLoop{false};
bool gBehind = false;   // task NB: Settings is open, the windows wait hidden (main thread only)
int gCascade = 0;
// task NB N1 part 1: the keys a plug-in window passes on to the page (main thread only)
std::function<void(const al::PlugKey&)> gKeySink;
std::set<int> gHeld;   // virtual key numbers sent down and not yet up
id gKeyMon = nil;

void releaseHeld() {
    if (!gKeySink) { gHeld.clear(); return; }
    std::set<int> h; h.swap(gHeld);
    for (int vk : h) { al::PlugKey k; k.down = false; k.vk = vk; gKeySink(k); }
}

void closeOne(const std::string& key) {
    auto it = gOpen.find(key);
    if (it == gOpen.end()) return;
    OpenWin w = it->second;
    gOpen.erase(it);
    if (w.win && [w.win isKeyWindow]) releaseHeld();
    if (w.p) w.p->closeEditor();
    if (w.win) { w.win.delegate = nil; [w.win orderOut:nil]; [w.win close]; }
}
}  // namespace

// task NB N1 part 1: a key the plug-in does not use ends at its window without the system's beep (the page plays it)
@interface ALPlugWindow : NSWindow
@end
@implementation ALPlugWindow
- (void)keyDown:(NSEvent*)e { (void)e; }
- (void)keyUp:(NSEvent*)e { (void)e; }
@end

@interface ALPlugWinDelegate : NSObject <NSWindowDelegate> {
@public
    std::string key;
}
@end
@implementation ALPlugWinDelegate
- (BOOL)windowShouldClose:(NSWindow*)w {
    (void)w;
    auto it = gOpen.find(key);
    std::function<void()> cb = it != gOpen.end() ? it->second.onClosed : nullptr;
    closeOne(key);
    if (cb) cb();
    return NO;   // closeOne has already taken it off the screen
}
- (void)windowDidResignKey:(NSNotification*)n { (void)n; releaseHeld(); }
@end

namespace {
bool ourWindow(NSWindow* w) {
    if (!w) return false;
    for (auto& kv : gOpen) if (kv.second.win == w) return true;
    return false;
}
// the plug-in edits text (a name, a value typed in): its keys stay its own
bool pluginTypes(NSWindow* w) {
    NSResponder* r = w.firstResponder;
    if (!r) return false;
    if ([r isKindOfClass:[NSText class]]) return true;   // the field editor and every NSTextView
    if ([r isKindOfClass:[NSTextField class]]) return true;
    return false;
}
unsigned modsOf(NSEventModifierFlags f) {
    return ((f & NSEventModifierFlagShift) ? 1u : 0u) | ((f & NSEventModifierFlagControl) ? 2u : 0u) | ((f & NSEventModifierFlagOption) ? 4u : 0u) |
           ((f & NSEventModifierFlagCommand) ? 8u : 0u) | ((f & NSEventModifierFlagCapsLock) ? 16u : 0u);
}
NSEventModifierFlags flagOfModifierKey(int vk) {
    switch (vk) {
        case 0x38: case 0x3C: return NSEventModifierFlagShift;
        case 0x3B: case 0x3E: return NSEventModifierFlagControl;
        case 0x3A: case 0x3D: return NSEventModifierFlagOption;
        case 0x36: case 0x37: return NSEventModifierFlagCommand;
        case 0x39: return NSEventModifierFlagCapsLock;
        default: return 0;
    }
}
NSEvent* onKey(NSEvent* ev) {
    NSWindow* w = ev.window;
    if (!gKeySink || !ourWindow(w)) return ev;
    al::PlugKey k; k.vk = (int)ev.keyCode; k.mods = modsOf(ev.modifierFlags);
    if (ev.type == NSEventTypeFlagsChanged) {
        const NSEventModifierFlags f = flagOfModifierKey(k.vk);
        if (!f) return ev;
        k.down = (ev.modifierFlags & f) != 0;
        if (k.down) gHeld.insert(k.vk); else if (!gHeld.erase(k.vk)) return ev;
        gKeySink(k);
        return ev;
    }
    k.down = ev.type == NSEventTypeKeyDown;
    if (k.down) {
        if ((k.mods & 8u) && k.vk == 0x0D && !(k.mods & 7u)) { [w performClose:nil]; return nil; }   // Command-W: close this plug-in window
        if (pluginTypes(w)) return ev;
        k.rep = [ev isARepeat];
        NSString* c = ev.charactersIgnoringModifiers;   // Shift and the keyboard layout applied, Command, Control and Option not
        if (c) k.chars = c.UTF8String ?: "";
        gHeld.insert(k.vk);
    } else if (!gHeld.erase(k.vk)) return ev;
    gKeySink(k);
    return ev;   // the plug-in sees it too (its own shortcuts); one it does not use ends quietly at ALPlugWindow
}
}  // namespace

namespace al {

int plugUiMain(const std::function<int()>& body) {
    const char* no = getenv("AL_ENGINE_NO_UI");
    if (no && *no && *no != '0') return body();
    @autoreleasepool {
        [NSApplication sharedApplication];
        [NSApp setActivationPolicy:NSApplicationActivationPolicyAccessory];
        gLoop = true;
        gKeyMon = [NSEvent addLocalMonitorForEventsMatchingMask:(NSEventMaskKeyDown | NSEventMaskKeyUp | NSEventMaskFlagsChanged)
                                                       handler:^NSEvent*(NSEvent* ev) { return onKey(ev); }];
        std::function<int()> b = body;
        std::thread([b] {
            const int rc = b();
            fflush(stdout); fflush(stderr);
            _exit(rc);   // the command loop has shut everything down; the window loop never returns by itself
        }).detach();
        [NSApp run];
    }
    return 0;
}

void plugUiSync(const std::function<void()>& f) {
    if (!gLoop.load() || [NSThread isMainThread]) { f(); return; }
    dispatch_sync(dispatch_get_main_queue(), ^{ f(); });
}

bool plugUiWindows() { return gLoop.load(); }

bool plugUiOpen(const std::string& key, const std::string& title, std::shared_ptr<PluginInstance> p, std::function<void()> onClosed,
                int& w, int& h, std::string& err) {
    if (!gLoop.load()) { err = "the engine runs without windows (AL_ENGINE_NO_UI)"; return false; }
    if (!p) { err = "no such plug-in"; return false; }
    auto it = gOpen.find(key);
    if (it != gOpen.end()) {
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wdeprecated-declarations"
        [NSApp activateIgnoringOtherApps:YES];
#pragma clang diagnostic pop
        [it->second.win makeKeyAndOrderFront:nil];
        NSSize s = it->second.win.contentView.frame.size; w = (int)s.width; h = (int)s.height;
        return true;
    }
    NSRect fr = NSMakeRect(0, 0, 600, 400);
    NSWindow* win = [[ALPlugWindow alloc] initWithContentRect:fr styleMask:NSWindowStyleMaskTitled | NSWindowStyleMaskClosable | NSWindowStyleMaskMiniaturizable
                                                  backing:NSBackingStoreBuffered defer:NO];
    win.releasedWhenClosed = NO;
    win.title = [NSString stringWithUTF8String:title.c_str()] ?: @"Plug-in";
    win.level = NSFloatingWindowLevel;
    win.collectionBehavior = NSWindowCollectionBehaviorFullScreenAuxiliary | NSWindowCollectionBehaviorMoveToActiveSpace;
    NSView* host = [[NSView alloc] initWithFrame:fr];
    win.contentView = host;
    __weak NSWindow* pw = win;
    w = 0; h = 0;
    const bool ok = p->openEditor((__bridge void*)host, w, h, [pw](int nw, int nh) {
        if (nw > 0 && nh > 0) { NSWindow* s = pw; if (s) [s setContentSize:NSMakeSize(nw, nh)]; }
    }, err);
    if (!ok) { [win close]; if (err.empty()) err = "the plug-in did not open its window"; return false; }
    if (w > 0 && h > 0) [win setContentSize:NSMakeSize(w, h)];
    // centred on the screen with the pointer, each next one a little lower and to the right
    NSScreen* scr = NSScreen.mainScreen;
    for (NSScreen* s in NSScreen.screens) if (NSMouseInRect(NSEvent.mouseLocation, s.frame, NO)) { scr = s; break; }
    NSRect vis = scr.visibleFrame, pf = win.frame;
    const CGFloat off = (CGFloat)(24 * (gCascade++ % 8));
    CGFloat x = NSMidX(vis) - pf.size.width / 2 + off, y = NSMidY(vis) - pf.size.height / 2 - off;
    if (x + pf.size.width > NSMaxX(vis)) x = NSMaxX(vis) - pf.size.width;
    if (x < NSMinX(vis)) x = NSMinX(vis);
    if (y < NSMinY(vis)) y = NSMinY(vis);
    if (y + pf.size.height > NSMaxY(vis)) y = NSMaxY(vis) - pf.size.height;
    [win setFrameOrigin:NSMakePoint(x, y)];
    ALPlugWinDelegate* d = [ALPlugWinDelegate new];
    d->key = key;
    win.delegate = d;
    OpenWin o; o.win = win; o.delegate = d; o.p = p; o.onClosed = std::move(onClosed);
    gOpen[key] = o;
#pragma clang diagnostic push
#pragma clang diagnostic ignored "-Wdeprecated-declarations"
    if (!gBehind) [NSApp activateIgnoringOtherApps:YES];
#pragma clang diagnostic pop
    if (!gBehind) [win makeKeyAndOrderFront:nil];
    return true;
}

int plugUiBehind(bool behind) {
    gBehind = behind; int n = 0;
    for (auto& kv : gOpen) {
        NSWindow* w = kv.second.win; if (!w) continue;
        if (behind) { if (w.visible) { [w orderOut:nil]; n++; } }
        else if (!w.visible && !w.miniaturized) { [w orderFrontRegardless]; n++; }
    }
    return n;
}

void plugUiKeySink(std::function<void(const PlugKey&)> sink) {
    plugUiSync([&] { gKeySink = std::move(sink); });
}

bool plugUiClose(const std::string& key) {
    if (!gOpen.count(key)) return false;
    closeOne(key);
    return true;
}

void plugUiCloseAll() {
    std::vector<std::string> keys = plugUiOpenKeys();
    for (auto& k : keys) closeOne(k);
}

std::vector<std::string> plugUiOpenKeys() {
    std::vector<std::string> k;
    for (auto& kv : gOpen) k.push_back(kv.first);
    return k;
}

}  // namespace al
