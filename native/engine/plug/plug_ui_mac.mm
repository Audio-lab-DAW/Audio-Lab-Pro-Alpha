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
    bool panel = false;      // task NB N1 part 2: an in-app panel (borderless, non-activating), placed by the page's frame
    bool wantShow = false;   // panel: the page's frame is showing (it hides while the app is in the background or Settings is open)
    bool placed = false;     // panel: it has had a frame
};
std::map<std::string, OpenWin> gOpen;   // main thread only
std::atomic<bool> gLoop{false};
bool gBehind = false;   // task NB: Settings is open, the windows wait hidden (main thread only)
int gCascade = 0;
// task NB N1 part 1: the keys a plug-in window passes on to the page (main thread only)
std::function<void(const al::PlugKey&)> gKeySink;
std::set<int> gHeld;   // virtual key numbers sent down and not yet up
id gKeyMon = nil;
// task NB N1 part 2: the app (Electron) is in front and shown; a plug-in resized its own view
bool gAppShown = true;
std::function<void(const std::string&, int, int)> gSizeSink;

// an in-app panel shows when the page's frame shows, the app is in front and Settings is not open
void panelShow(OpenWin& o) {
    if (!o.panel || !o.win) return;
    if (o.wantShow && o.placed && gAppShown && !gBehind) [o.win orderFrontRegardless];
    else if (o.win.visible) [o.win orderOut:nil];
}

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

// task NB N1 part 2: the plug-in inside the app. Borderless (the page draws the grab tab and the X), non-activating (a click
// on a knob leaves the app in front with the keyboard, so the QWERTY piano keeps playing), key only when the plug-in's view
// needs typing (a text field), above the app's windows while the app is in front, hidden with it otherwise.
@interface ALPlugPanel : NSPanel
@end
@implementation ALPlugPanel
- (BOOL)canBecomeKeyWindow { return YES; }
- (BOOL)canBecomeMainWindow { return NO; }
- (void)keyDown:(NSEvent*)e { (void)e; }
- (void)keyUp:(NSEvent*)e { (void)e; }
@end

namespace {
NSWindow* makePanel(NSRect content) {
    ALPlugPanel* p = [[ALPlugPanel alloc] initWithContentRect:content styleMask:NSWindowStyleMaskBorderless | NSWindowStyleMaskNonactivatingPanel
                                                      backing:NSBackingStoreBuffered defer:NO];
    p.releasedWhenClosed = NO;
    p.floatingPanel = YES;              // above the app's windows (hidden whenever the app is not in front, plugUiApp)
    p.becomesKeyOnlyIfNeeded = YES;     // key only for typing into the plug-in; a knob click leaves the keyboard with the app
    p.hidesOnDeactivate = NO;           // the engine is never the active app: the shell says when to hide
    p.hasShadow = NO;                   // the page's frame draws the edge
    p.backgroundColor = NSColor.blackColor;
    p.collectionBehavior = NSWindowCollectionBehaviorFullScreenAuxiliary | NSWindowCollectionBehaviorMoveToActiveSpace;
    return p;
}
}  // namespace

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
- (void)windowDidResize:(NSNotification*)n {   // task NB N1 part 2: the page's hole follows a plug-in that resized itself
    (void)n;
    auto it = gOpen.find(key);
    if (it == gOpen.end() || !it->second.panel || !gSizeSink) return;
    NSSize s = it->second.win.contentView.frame.size;
    gSizeSink(key, (int)s.width, (int)s.height);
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
        if ((k.mods & 8u) && k.vk == 0x0D && !(k.mods & 7u)) {   // Command-W: close this plug-in window
            if ([w.delegate respondsToSelector:@selector(windowShouldClose:)]) [(id<NSWindowDelegate>)w.delegate windowShouldClose:w];   // a borderless panel has no close button for performClose
            return nil;
        }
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
        // task RN (5 Dec 2026): the plug-in host belongs to "Fortuan 4:2:1 Alpha": its name and the Fortuan icon (bin/fortuan-icon.png,
        // next to this executable) wherever macOS shows it (Force Quit, a plug-in window's switcher); still no Dock icon (accessory).
        @try {
            [[NSProcessInfo processInfo] setProcessName:@"Fortuan 4:2:1 Alpha Plug-in Host"];
            NSString* exe = [[NSBundle mainBundle] executablePath];
            NSString* png = exe ? [[exe stringByDeletingLastPathComponent] stringByAppendingPathComponent:@"fortuan-icon.png"] : nil;
            NSImage* icon = png ? [[NSImage alloc] initWithContentsOfFile:png] : nil;
            if (icon) [NSApp setApplicationIconImage:icon];
        } @catch (NSException* e) { /* the name and the icon are a nicety */ }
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
                int& w, int& h, std::string& err, bool inApp) {
    if (!gLoop.load()) { err = "the engine runs without windows (AL_ENGINE_NO_UI)"; return false; }
    if (!p) { err = "no such plug-in"; return false; }
    auto it = gOpen.find(key);
    if (it != gOpen.end() && it->second.panel) {   // task NB N1 part 2: an in-app panel comes to the front where its frame is
        panelShow(it->second);
        NSSize s = it->second.win.contentView.frame.size; w = (int)s.width; h = (int)s.height;
        return true;
    }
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
    NSWindow* win = inApp ? makePanel(fr) : [[ALPlugWindow alloc] initWithContentRect:fr styleMask:NSWindowStyleMaskTitled | NSWindowStyleMaskClosable | NSWindowStyleMaskMiniaturizable
                                                  backing:NSBackingStoreBuffered defer:NO];
    win.releasedWhenClosed = NO;
    win.title = [NSString stringWithUTF8String:title.c_str()] ?: @"Plug-in";
    if (!inApp) {
        win.level = NSFloatingWindowLevel;
        win.collectionBehavior = NSWindowCollectionBehaviorFullScreenAuxiliary | NSWindowCollectionBehaviorMoveToActiveSpace;
    }
    NSView* host = [[NSView alloc] initWithFrame:fr];
    win.contentView = host;
    w = 0; h = 0;
    // the plug-in resized its view: the window it is in now (a floating window may have become a panel) takes that size;
    // a panel keeps its top-left corner where the page's hole is
    const std::string k0 = key;
    const bool ok = p->openEditor((__bridge void*)host, w, h, [k0](int nw, int nh) {
        if (nw <= 0 || nh <= 0) return;
        auto i = gOpen.find(k0);
        if (i == gOpen.end() || !i->second.win) return;
        NSWindow* s = i->second.win;
        const NSRect f0 = s.frame;
        [s setContentSize:NSMakeSize(nw, nh)];
        if (i->second.panel) [s setFrameTopLeftPoint:NSMakePoint(f0.origin.x, NSMaxY(f0))];
    }, err);
    if (!ok) { [win close]; if (err.empty()) err = "the plug-in did not open its window"; return false; }
    if (w > 0 && h > 0) [win setContentSize:NSMakeSize(w, h)];
    if (inApp) {   // task NB N1 part 2: hidden until the page sends where its hole is
        ALPlugWinDelegate* d = [ALPlugWinDelegate new];
        d->key = key;
        win.delegate = d;
        OpenWin o; o.win = win; o.delegate = d; o.p = p; o.onClosed = std::move(onClosed); o.panel = true;
        gOpen[key] = o;
        return true;
    }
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
        if (kv.second.panel) { const bool was = w.visible; panelShow(kv.second); n += was != (bool)w.visible; continue; }
        if (behind) { if (w.visible) { [w orderOut:nil]; n++; } }
        else if (!w.visible && !w.miniaturized) { [w orderFrontRegardless]; n++; }
    }
    return n;
}

void plugUiKeySink(std::function<void(const PlugKey&)> sink) {
    plugUiSync([&] { gKeySink = std::move(sink); });
}

void plugUiSizeSink(std::function<void(const std::string&, int, int)> sink) {
    plugUiSync([&] { gSizeSink = std::move(sink); });
}

// task NB N1 part 2: a floating window moves into an in-app panel (the plug-in's view goes with it, still open)
static void toPanel(OpenWin& o) {
    NSWindow* old = o.win;
    NSView* host = old.contentView;
    const NSSize s = host.frame.size;
    NSWindow* p = makePanel(NSMakeRect(0, 0, s.width, s.height));
    p.title = old.title;
    if (old.isKeyWindow) releaseHeld();
    old.delegate = nil;
    [old orderOut:nil];
    old.contentView = [[NSView alloc] initWithFrame:NSMakeRect(0, 0, s.width, s.height)];
    p.contentView = host;
    p.delegate = o.delegate;
    [old close];
    o.win = p; o.panel = true; o.placed = false; o.wantShow = false;
}

bool plugUiFrame(const std::string& key, const PlugFrame& f, int& w, int& h, std::string& err) {
    if (!plugFrameOk(f, err)) return false;
    auto it = gOpen.find(key);
    if (it == gOpen.end()) { err = "this plug-in's window is not open"; return false; }
    OpenWin& o = it->second;
    if (!o.panel) toPanel(o);
    NSScreen* prim = NSScreen.screens.firstObject;   // the screen with the menu bar: the origin of both coordinate systems
    const double H = prim ? prim.frame.size.height : 0;
    [o.win setFrameTopLeftPoint:NSMakePoint(f.x, plugFrameTopMac(f.y, H))];
    o.placed = true; o.wantShow = f.show;
    panelShow(o);
    NSSize s = o.win.contentView.frame.size; w = (int)s.width; h = (int)s.height;
    return true;
}

// task VF: the page's corner grip resizes a plug-in that allows it; the panel's top-left corner stays on the page's hole
bool plugUiResize(const std::string& key, int& w, int& h, std::string& err) {
    auto it = gOpen.find(key);
    if (it == gOpen.end() || !it->second.win) { err = "this plug-in's window is not open"; return false; }
    OpenWin& o = it->second;
    if (!o.p || !o.p->editorCanResize()) { err = "this plug-in keeps its own size"; return false; }
    int nw = w, nh = h;
    if (!o.p->resizeEditor(nw, nh)) { err = "the plug-in did not take that size"; return false; }
    NSWindow* s = o.win;
    const NSRect f0 = s.frame;
    [s setContentSize:NSMakeSize(nw, nh)];
    [s setFrameTopLeftPoint:NSMakePoint(f0.origin.x, NSMaxY(f0))];
    for (NSView* v in s.contentView.subviews) [v setFrame:NSMakeRect(0, 0, nw, nh)];
    NSSize sz = s.contentView.frame.size; w = (int)sz.width; h = (int)sz.height;
    return true;
}

bool plugUiCanResize(const std::string& key) {
    auto it = gOpen.find(key);
    return it != gOpen.end() && it->second.p && it->second.p->editorCanResize();
}

int plugUiApp(bool shown) {
    gAppShown = shown; int n = 0;
    for (auto& kv : gOpen) {
        if (!kv.second.panel || !kv.second.win) continue;
        const bool was = kv.second.win.visible; panelShow(kv.second); n += was != (bool)kv.second.win.visible;
    }
    return n;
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
