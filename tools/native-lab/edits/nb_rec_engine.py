#!/usr/bin/env python3
# task NB, recording (alengine 0.12): inserts the recording code into native/engine/engine_main.cpp (run once).
import sys
p = sys.argv[1] if len(sys.argv) > 1 else 'native/engine/engine_main.cpp'
s = open(p).read()
if 'static void recWriter()' in s:
    print('already in'); sys.exit(0)
anchor = "static std::string statusJson() {"
assert s.count(anchor) == 1
code = r'''// ---- task NB, recording (alengine 0.12) ----------------------------------------------------------------
static int64_t steadyNs() { return (int64_t)std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
static void recPushEv(int kind, uint64_t at, double beat) {   // the input's thread (or the command thread once the input has stopped)
    const uint64_t w = E.evW.load(std::memory_order_relaxed);
    if (w - E.evR.load(std::memory_order_acquire) >= 64) return;
    E.recEv[w % 64].kind = kind; E.recEv[w % 64].at = at; E.recEv[w % 64].beat = beat;
    E.evW.store(w + 1, std::memory_order_release);
}
// the input's thread: a meter, and while armed and playing every frame into the ring
static void onInput(void*, const float* const* in, int ch, int frames) {
    float pk = E.inPeak.load(std::memory_order_relaxed);
    for (int c = 0; c < ch && c < 8; c++) for (int i = 0; i < frames; i++) { const float a = std::fabs(in[c][i]); if (a > pk) pk = a; }
    E.inPeak.store(pk, std::memory_order_relaxed);
    const long long pub = E.outPub.load();
    const bool want = E.recArmed.load() && E.playing.load() && E.source.load() == 4 && pub >= 0 && !E.bouncing.load() && E.inCap > 0;
    if (!want) { if (E.recOn.load()) { recPushEv(2, E.inW.load(std::memory_order_relaxed), 0); E.recOn = false; } return; }
    if (!E.recOn.load()) {
        // the graph frame the device takes now, less the way out (output latency) and the way in (input latency, this
        // buffer included): the frame that was heard when this buffer's first sample came in; less the lead: the beat
        const double nowFrame = (double)pub + (double)(steadyNs() - E.outPubNs.load()) * 1e-9 * E.rate.load();
        const double f0 = nowFrame - E.outLat.load() - (double)E.input.latencyFrames - E.graphLead.load();
        recPushEv(1, E.inW.load(std::memory_order_relaxed), f0 / E.outFpb.load());
        E.recOn = true;
    }
    const uint64_t w = E.inW.load(std::memory_order_relaxed), r = E.inR.load(std::memory_order_acquire);
    if (w - r + (uint64_t)frames > E.inCap) { E.inOverruns += (uint64_t)frames; return; }   // the writer fell 4 s behind
    const int C = E.inCh;
    for (int i = 0; i < frames; i++) { float* d = E.inRing.data() + ((w + (uint64_t)i) % E.inCap) * (size_t)C; for (int c = 0; c < C; c++) d[c] = c < ch ? in[c][i] : 0.f; }
    E.inW.store(w + (uint64_t)frames, std::memory_order_release);
}
// a 32-bit float stereo WAV written as it comes; the sizes are filled in when it closes
struct RecFile { FILE* f = nullptr; std::string path, id; int c0 = 0, c1 = 0; uint64_t frames = 0; double beat = 0; };
static void recHeader(FILE* f, uint32_t sr, uint64_t frames) {
    const uint32_t dl = (uint32_t)std::min<uint64_t>(frames * 8, 0xffffffffull - 36), riff = 36 + dl, fmtLen = 16, byteRate = sr * 8; const uint16_t fmt = 3, ch = 2, align = 8, bits = 32;
    fseek(f, 0, SEEK_SET);
    fwrite("RIFF", 1, 4, f); fwrite(&riff, 4, 1, f); fwrite("WAVEfmt ", 1, 8, f); fwrite(&fmtLen, 4, 1, f); fwrite(&fmt, 2, 1, f); fwrite(&ch, 2, 1, f);
    fwrite(&sr, 4, 1, f); fwrite(&byteRate, 4, 1, f); fwrite(&align, 2, 1, f); fwrite(&bits, 2, 1, f); fwrite("data", 1, 4, f); fwrite(&dl, 4, 1, f);
    fseek(f, 0, SEEK_END);
}
static void recWriter() {
    std::vector<RecFile> open; std::vector<float> st;
    const uint32_t sr = (uint32_t)std::llround(E.input.rate > 0 ? E.input.rate : E.rate.load());
    auto closeAll = [&] {
        for (auto& f : open) {
            if (!f.f) continue;
            recHeader(f.f, sr, f.frames); fclose(f.f);
            std::lock_guard<std::mutex> g(E.recM);
            E.takesJson += std::string(E.takesJson.empty() ? "" : ",") + "{\"id\":" + jstr(f.id) + ",\"path\":" + jstr(f.path) + ",\"beat\":" + jnum(f.beat) + ",\"frames\":" + std::to_string(f.frames) + ",\"rate\":" + std::to_string(sr) + "}";
            E.takesDone++;
        }
        open.clear();
    };
    for (;;) {
        const bool running = E.recRun.load();
        const uint64_t w = E.inW.load(std::memory_order_acquire);
        uint64_t r = E.inR.load(std::memory_order_relaxed);
        for (;;) {
            const bool hasEv = E.evR.load(std::memory_order_relaxed) < E.evW.load(std::memory_order_acquire);
            Eng::RecEv ev; if (hasEv) ev = E.recEv[E.evR.load(std::memory_order_relaxed) % 64];
            const uint64_t upto = hasEv && ev.at < w ? std::max(ev.at, r) : w;
            if (upto > r && !open.empty()) {
                const size_t n = (size_t)(upto - r); st.resize(n * 2);
                for (auto& f : open) {
                    for (size_t i = 0; i < n; i++) { const float* d = E.inRing.data() + ((r + i) % E.inCap) * (size_t)E.inCh; st[2 * i] = d[f.c0]; st[2 * i + 1] = d[f.c1]; }
                    if (f.f) fwrite(st.data(), sizeof(float), n * 2, f.f);
                    f.frames += n;
                }
                E.recFrames += n;
            }
            r = upto; E.inR.store(r, std::memory_order_release);
            if (!hasEv || ev.at > r) break;
            if (ev.kind == 1) {
                closeAll();
                std::vector<Eng::RecTrack> tr; std::string dir; int n;
                { std::lock_guard<std::mutex> g(E.recM); tr = E.recTracks; dir = E.recDir; n = ++E.takeN; }
                for (auto& t : tr) {
                    RecFile f; f.id = t.id; f.c0 = t.c0; f.c1 = t.c1; f.beat = ev.beat;
                    std::string safe; for (char c : t.id) safe += (isalnum((unsigned char)c) || c == '-' || c == '_') ? c : '_';
                    f.path = dir + "/take-" + std::to_string(n) + "-" + safe + ".wav";
                    f.f = fopen(f.path.c_str(), "wb");
                    if (f.f) recHeader(f.f, sr, 0);
                    open.push_back(f);
                }
            } else closeAll();
            E.evR.store(E.evR.load(std::memory_order_relaxed) + 1, std::memory_order_release);
        }
        if (!running && E.evR.load() >= E.evW.load() && E.inR.load() >= E.inW.load()) break;
        std::this_thread::sleep_for(std::chrono::milliseconds(5));
    }
    closeAll();
}
static std::string inputCmd(const Msg& m) {
    if (!m.flag("on")) {
        if (E.recArmed.load() || E.recRun.load()) return "\"ok\":false,\"error\":\"recording: send record off first\"";
        E.input.stop(); E.inOn = false; return "\"ok\":true,\"on\":false";
    }
    if (E.recRun.load()) return "\"ok\":false,\"error\":\"recording: send record off first\"";
    uint32_t dev = m.has("uid") && !m.str("uid").empty() ? deviceByUid(m.str("uid")) : defaultInputDevice();
    if (!dev) return "\"ok\":false,\"error\":\"no such input device\"";
    std::string err;
    if (!E.input.start(dev, onInput, nullptr, err)) { E.inOn = false; return "\"ok\":false,\"error\":" + jstr(err); }
    E.inOn = true;
    const DeviceInfo d = deviceInfo(dev);
    std::string warn = "";
    if (E.isOpen.load() && std::fabs(E.input.rate - E.rate.load()) > 0.5) warn = "the input runs at " + jnum(E.input.rate) + " Hz and the output at " + jnum(E.rate.load()) + " Hz: set both to the same rate to record";
    return "\"ok\":true,\"on\":true,\"device\":" + jstr(d.name) + ",\"uid\":" + jstr(d.uid) + ",\"channels\":" + std::to_string(E.input.channels) + ",\"rate\":" + jnum(E.input.rate) + ",\"latencyFrames\":" + std::to_string(E.input.latencyFrames) + ",\"warning\":" + jstr(warn);
}
static std::string recordCmd(const Msg& m) {
    if (m.flag("off")) {
        E.recArmed = false;
        for (int i = 0; i < 200 && E.recOn.load() && E.inOn.load(); i++) std::this_thread::sleep_for(std::chrono::milliseconds(2));   // the input's thread ends the take
        if (E.recOn.load()) { recPushEv(2, E.inW.load(), 0); E.recOn = false; }   // the input stopped calling: end it here
        E.recRun = false; if (E.recThread.joinable()) E.recThread.join();
        std::string t; { std::lock_guard<std::mutex> g(E.recM); t = E.takesJson; E.takesJson.clear(); }
        return "\"ok\":true,\"takes\":[" + t + "],\"overruns\":" + std::to_string(E.inOverruns.load()) + ",\"frames\":" + std::to_string(E.recFrames.load());
    }
    if (E.bouncing.load()) return "\"ok\":false,\"exporting\":true,\"error\":\"exporting\"";
    if (E.recRun.load()) return "\"ok\":false,\"error\":\"already recording: send record off first\"";
    if (!E.inOn.load()) { Msg on; on.v["on"] = "true"; if (m.has("uid")) on.v["uid"] = m.str("uid"); const std::string r = inputCmd(on); if (r.compare(0, 9, "\"ok\":true") != 0) return r; }
    if (std::fabs(E.input.rate - E.rate.load()) > 0.5) return "\"ok\":false,\"error\":" + jstr("the input runs at " + jnum(E.input.rate) + " Hz and the output at " + jnum(E.rate.load()) + " Hz: set both to the same rate to record");
    const std::string dir = m.str("dir");
    if (dir.empty()) return "\"ok\":false,\"error\":\"no folder for the takes (dir)\"";
    JValue a; std::string err;
    if (!parseJson(m.str("tracks"), a, err) || a.t != JValue::Array || a.a.empty()) return "\"ok\":false,\"error\":\"tracks: a list of {id, ch}\"";
    std::vector<Eng::RecTrack> tr;
    for (auto& t : a.a) {
        Eng::RecTrack x; x.id = t["id"].str(); const JValue& ch = t["ch"];
        if (x.id.empty()) return "\"ok\":false,\"error\":\"a track without id\"";
        int c0 = 0, c1 = -1;
        if (ch.t == JValue::Array && !ch.a.empty()) { c0 = (int)ch.a[0].num(0); c1 = ch.a.size() > 1 ? (int)ch.a[1].num(0) : -1; } else if (ch.t == JValue::Number) c0 = (int)ch.n;
        if (c1 < 0) c1 = c0;   // mono: the same channel on both sides
        if (c0 < 0 || c1 < 0 || c0 >= E.input.channels || c1 >= E.input.channels) return "\"ok\":false,\"error\":" + jstr("track " + x.id + ": the input has " + std::to_string(E.input.channels) + " channels");
        x.c0 = c0; x.c1 = c1; tr.push_back(x);
    }
    { const DeviceInfo d = E.dev ? deviceInfo(E.dev) : DeviceInfo(); E.outLat = (double)(d.latency + d.safetyOffset + d.streamLatency + d.buffer); }
    E.inCap = 0;   // the input's thread writes nothing while the ring is replaced
    E.inCh = std::max(1, E.input.channels);
    std::vector<float> ring((size_t)std::max(48000.0, E.input.rate) * 4 * (size_t)E.inCh, 0.f);   // 4 s of every input channel
    E.inRing.swap(ring); E.inW = 0; E.inR = 0; E.evW = 0; E.evR = 0; E.inOverruns = 0; E.recFrames = 0; E.recOn = false;
    { std::lock_guard<std::mutex> g(E.recM); E.recTracks = tr; E.recDir = dir; E.takesJson.clear(); }
    E.inCap = E.inRing.size() / (size_t)E.inCh;
    E.recRun = true; E.recThread = std::thread(recWriter);
    E.recArmed = true;
    return "\"ok\":true,\"armed\":" + std::to_string(tr.size()) + ",\"channels\":" + std::to_string(E.input.channels) + ",\"rate\":" + jnum(E.input.rate) + ",\"inputLatencyFrames\":" + std::to_string(E.input.latencyFrames) + ",\"outputLatencyFrames\":" + jnum(E.outLat.load());
}
'''
s = s.replace(anchor, code + anchor)
a = '",\\"exporting\\":" + tf(E.bouncing.load())'
assert s.count(a) == 1
s = s.replace(a, '",\\"inputOn\\":" + tf(E.inOn.load()) + ",\\"recording\\":" + tf(E.recOn.load()) + ",\\"recArmed\\":" + tf(E.recArmed.load()) + ",\\"recFrames\\":" + std::to_string(E.recFrames.load()) + ",\\"inPeak\\":" + jnum(E.inPeak.exchange(0)) + ",\\"takes\\":" + std::to_string(E.takesDone.load()) + ' + a)
a = '        else if (c == "auto") say(re + setAuto(m.str("list")) + "}");'
assert s.count(a) == 1
s = s.replace(a, a + '\n        else if (c == "input") say(re + inputCmd(m) + "}");   // task NB, recording\n        else if (c == "record") say(re + recordCmd(m) + "}");')
a = '    E.bounceCancel = true; if (E.bounceThread.joinable()) E.bounceThread.join();   // task NB, export: a running export stops\n'
assert s.count(a) == 1
s = s.replace(a, a + '    if (E.recRun.load()) { Msg off; off.v["off"] = "true"; recordCmd(off); }   // task NB, recording: the takes are closed\n    E.input.stop();\n')
open(p, 'w').write(s)
print('ok')
