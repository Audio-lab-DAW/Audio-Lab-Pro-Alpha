// VST3 plug-ins as engine nodes (task NB, N4). Built into alengine only when the VST 3 SDK is there (AL_WITH_VST3).
// A plug-in instrument is an inst::Instrument (notes at their exact frames: Instrument::process splits the block at each
// note, so every note reaches the plug-in at offset 0 of a span); a plug-in effect is a Processor that is not a worklet
// (no silence rule, no tiny-value guard, its own float state). Both report the plug-in's latency, which the bus graph's
// delay compensation already reads (inst->latency(), maxAddedLatency()).
// The instances live in a cache keyed by the page's key, so loading the project again keeps them (see plug_hooks.h).
#include "vst3_nodes.h"
#include "plug_hooks.h"
#include "../../common/json.h"
#include "../../host/plugin_api.h"
#include <algorithm>
#include <cstring>
#include <map>
#include <mutex>
#include <set>

namespace al {
namespace {

std::string b64enc(const std::vector<uint8_t>& d) {
    static const char* T = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    std::string o; o.reserve((d.size() + 2) / 3 * 4);
    for (size_t i = 0; i < d.size(); i += 3) {
        uint32_t v = (uint32_t)d[i] << 16 | (i + 1 < d.size() ? (uint32_t)d[i + 1] << 8 : 0) | (i + 2 < d.size() ? d[i + 2] : 0);
        o += T[v >> 18 & 63]; o += T[v >> 12 & 63]; o += i + 1 < d.size() ? T[v >> 6 & 63] : '='; o += i + 2 < d.size() ? T[v & 63] : '=';
    }
    return o;
}
bool b64dec(const std::string& s, std::vector<uint8_t>& out) {
    out.clear(); uint32_t v = 0; int bits = 0;
    for (char c : s) {
        int x;
        if (c >= 'A' && c <= 'Z') x = c - 'A'; else if (c >= 'a' && c <= 'z') x = c - 'a' + 26; else if (c >= '0' && c <= '9') x = c - '0' + 52;
        else if (c == '+' || c == '-') x = 62; else if (c == '/' || c == '_') x = 63; else if (c == '=' || c == '\n' || c == '\r' || c == ' ') continue; else return false;
        v = v << 6 | (uint32_t)x; bits += 6;
        if (bits >= 8) { bits -= 8; out.push_back((uint8_t)(v >> bits & 255)); }
    }
    return true;
}

struct Entry {
    std::shared_ptr<PluginInstance> p;
    std::string path, uid, stateApplied;
    double sr = 0;
    bool instrument = false, used = false;
};
std::mutex gM;
std::map<std::string, Entry> gCache;
std::vector<std::string> gLog;

const int kMaxBlockPlug = 4096;

std::shared_ptr<PluginInstance> obtain(const JValue& spec, double sr, bool instrument, std::string& err) {
    const std::string path = spec["path"].str(), uid = spec["uid"].str();
    if (path.empty()) { err = "the plug-in has no path"; return nullptr; }
    std::string key = spec["key"].str(); if (key.empty()) key = path + "|" + uid + (instrument ? "|i" : "|e");
    const std::string st = spec["state"].str();
    std::lock_guard<std::mutex> g(gM);
    auto it = gCache.find(key);
    if (it != gCache.end() && (it->second.path != path || it->second.uid != uid || it->second.sr != sr)) { gCache.erase(it); it = gCache.end(); }
    if (it == gCache.end()) {
        PluginInfo info; info.format = "vst3"; info.path = path; info.uid = uid; info.name = spec["name"].str();
        std::unique_ptr<PluginInstance> p = vst3Format()->create(info, err);
        if (!p) { if (err.empty()) err = "could not load " + plugLabel(spec); return nullptr; }
        if (!p->prepare(sr, kMaxBlockPlug, false, err)) { if (err.empty()) err = "could not start " + plugLabel(spec); return nullptr; }
        Entry e; e.p = std::shared_ptr<PluginInstance>(p.release()); e.path = path; e.uid = uid; e.sr = sr; e.instrument = instrument;
        it = gCache.emplace(key, e).first;
        gLog.push_back("loaded " + plugLabel(spec) + " (" + key + ")");
    }
    Entry& e = it->second;
    if (!st.empty() && st != e.stateApplied) {
        std::vector<uint8_t> bytes;
        if (b64dec(st, bytes) && !bytes.empty() && e.p->setState(bytes)) e.stateApplied = st;
        else gLog.push_back("state not taken by " + plugLabel(spec));
    }
    e.used = true;
    return e.p;
}

class VstInstrument : public inst::Instrument {
public:
    explicit VstInstrument(std::shared_ptr<PluginInstance> p) : p_(std::move(p)) { notes_.reserve(kMaxEvents); }
    const std::vector<inst::ParamInfo>& params() const override { static const std::vector<inst::ParamInfo> none; return none; }
    void setJson(const JValue&) override {}
    int latency() const override { return p_->latencySamples(); }
protected:
    void onNoteOn(int pitch, double vel) override { note(true, pitch, vel); }
    void onNoteOff(int pitch) override { note(false, pitch, 0); }
    void onAllOff() override {
        for (int k = 0; k < 128; k++) if (held_[k]) { note(false, k, 0); }
    }
    void renderSpan(float* L, float* R, int n) override {
        float* out[2] = {L, R};
        ProcessContext c; c.sampleRate = sr_; c.tempo = bpm_; c.samplePos = pos_; c.playing = true;
        NodeFloatState fs;
        if (!p_->process(nullptr, 0, out, 2, n, notes_.data(), (int)notes_.size(), c)) { std::memset(L, 0, sizeof(float) * n); std::memset(R, 0, sizeof(float) * n); }
        notes_.clear(); pos_ += n;
    }
private:
    void note(bool on, int pitch, double vel) {
        if (pitch < 0 || pitch > 127 || notes_.size() >= kMaxEvents) return;
        if (!on && !held_[pitch]) return;
        held_[pitch] = on;
        NoteEvent e; e.offset = 0; e.on = on; e.pitch = pitch; e.velocity = (float)vel; notes_.push_back(e);
    }
    std::shared_ptr<PluginInstance> p_;
    std::vector<NoteEvent> notes_;
    bool held_[128] = {};
    int64_t pos_ = 0;
};

class VstFx : public Processor {
public:
    explicit VstFx(std::shared_ptr<PluginInstance> p) : p_(std::move(p)) {}
    bool worklet() const override { return false; }
    int addedLatency() const override { return p_->latencySamples(); }
    int maxAddedLatency() const override { return p_->latencySamples(); }
    void flushTiny() override {}
    void process(const float* L, const float* R, float* oL, float* oR, int n) override {
        monoOut = false;
        if (n > kMaxBlockPlug) n = kMaxBlockPlug;
        const float* in[2] = {L, monoIn ? L : R};
        float* out[2] = {oL, oR};
        ProcessContext c; c.sampleRate = sr; c.samplePos = pos_; c.playing = true;
        NodeFloatState fs;
        if (!p_->process(in, 2, out, 2, n, nullptr, 0, c)) { std::memcpy(oL, L, sizeof(float) * n); std::memcpy(oR, in[1], sizeof(float) * n); }
        pos_ += n;
    }
    double sr = 48000;
private:
    std::shared_ptr<PluginInstance> p_;
    int64_t pos_ = 0;
};

}  // namespace

void vst3Install() {
    plugHooks().makeInst = [](const JValue& spec, double sr, std::string& err) -> std::unique_ptr<inst::Instrument> {
        auto p = obtain(spec, sr, true, err);
        if (!p) return nullptr;
        return std::unique_ptr<inst::Instrument>(new VstInstrument(p));
    };
    plugHooks().makeFx = [](const JValue& spec, double sr, std::string& err) -> std::unique_ptr<Processor> {
        auto p = obtain(spec, sr, false, err);
        if (!p) return nullptr;
        VstFx* f = new VstFx(p); f->sr = sr;
        return std::unique_ptr<Processor>(f);
    };
}

void vst3BeginLoad() { std::lock_guard<std::mutex> g(gM); for (auto& kv : gCache) kv.second.used = false; }

// after the new graph is in and the old one deleted: instances no project node uses any more are let go
int vst3Sweep() {
    std::lock_guard<std::mutex> g(gM); int n = 0;
    for (auto it = gCache.begin(); it != gCache.end();) { if (!it->second.used) { it = gCache.erase(it); n++; } else ++it; }
    return n;
}

std::string vst3TakeLog() { std::lock_guard<std::mutex> g(gM); std::string s = "["; for (size_t i = 0; i < gLog.size(); i++) s += (i ? "," : "") + jstr(gLog[i]); gLog.clear(); return s + "]"; }

std::string vst3StateJson(const std::string& key) {
    std::lock_guard<std::mutex> g(gM);
    std::string s = "\"states\":{"; bool first = true;
    for (auto& kv : gCache) {
        if (!key.empty() && kv.first != key) continue;
        std::vector<uint8_t> b; if (!kv.second.p->getState(b)) continue;
        std::string enc = b64enc(b); kv.second.stateApplied = enc;   // the page will send this back: no need to set it again
        s += (first ? "" : ",") + jstr(kv.first) + ":{\"state\":" + jstr(enc) + ",\"latency\":" + std::to_string(kv.second.p->latencySamples()) + "}"; first = false;
    }
    return s + "}";
}

std::string vst3ListJson() {
    std::lock_guard<std::mutex> g(gM);
    std::string s = "["; bool first = true;
    for (auto& kv : gCache) {
        const PluginInfo& i = kv.second.p->info();
        s += (first ? "" : ",") + std::string("{\"key\":") + jstr(kv.first) + ",\"name\":" + jstr(i.name) + ",\"vendor\":" + jstr(i.vendor) + ",\"instrument\":" + (kv.second.instrument ? "true" : "false") +
             ",\"latency\":" + std::to_string(kv.second.p->latencySamples()) + ",\"params\":" + std::to_string(kv.second.p->params().size()) + "}";
        first = false;
    }
    return s + "]";
}

// the scan: every bundle in a separate process (this same program with --al-scan-one), so a bad plug-in cannot take the
// engine down; one JSON object per bundle
std::string vst3ScanJson(const std::string& selfExe, const std::vector<std::string>& folders0, int timeoutS) {
    PluginFormat* F = vst3Format();
    std::vector<std::string> folders = folders0.empty() ? F->defaultFolders() : folders0;
    auto bundles = F->findBundles(folders);
    std::string js = "\"hostArch\":" + jstr(hostArch()) + ",\"folders\":[";
    for (size_t i = 0; i < folders.size(); i++) js += (i ? "," : "") + jstr(folders[i]);
    js += "],\"bundles\":[";
    int plugs = 0;
    for (size_t i = 0; i < bundles.size(); i++) {
        ScanResult r = scanOutOfProcess(selfExe, bundles[i], timeoutS);
        js += (i ? "," : "") + scanResultJson(r);
        plugs += r.ok ? (int)r.plugins.size() : 0;
    }
    return js + "],\"plugins\":" + std::to_string(plugs);
}

bool vst3ScannerChild(int argc, char** argv, int& code) { return scannerChildMain(argc, argv, code); }

}  // namespace al
