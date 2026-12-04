// Mouth Kit (preset "vxkit"), native (task VX-5, lane V): the drum kit of the app's Mouth Kit (task VX-3) in 421Brain.
// The app's Mouth Kit plays seven pads with the Drum kit's pad voices: kick, snare, closed hat, open hat, clap, rim and
// tom on the General MIDI notes 36, 38, 42, 46, 39, 37 and 45. Here the same: the native Drum kit ("drums") plays them,
// with the seven pads of the project ("vp": type, kick preset kp, tune, dec, tone, lvl, pan, mute) placed on those
// notes and every other note silent; a closed hat chokes a ringing open hat, as in the app (the page sends a nearly
// silent closed hat when a hit it played as open turns out to be closed).
// The beatbox detector and classifier stay in the page (the al-vxk worklet and the k-nearest-neighbour vote), because
// 421Brain does not yet hand input blocks to instruments: the page sends each classified hit as a live note on the
// track (the engine's 'live' command), so the hits play here; notes in clips play here too.
// Knobs: Level ("gain") and per pad (v0 .. v6 in the pad order above) Tune, Decay, Tone, Level, Pan.
// Written for Fortuan 4:2:1; no third-party code.
#include <cstdio>
#include "instrument.h"

namespace al {
namespace inst {

namespace {
const char* kCls[7] = {"kick", "snare", "chat", "ohat", "clap", "rim", "tom"};
const int kNote[7] = {36, 38, 42, 46, 39, 37, 45};
const char* kPk[5] = {"tune", "dec", "tone", "lvl", "pan"};
}  // namespace

class VxKit : public Instrument {
public:
    VxKit() : in_(makeInstrument("drums")) { if (in_) in_->setJson(padsJson(nullptr, true)); }
    const std::vector<ParamInfo>& params() const override {
        static const std::vector<ParamInfo> P = [] {
            std::vector<ParamInfo> v = {{"gain", "Level", "x%", 0, 1, .9}};
            for (int i = 0; i < 7; i++) {
                const std::string b = "v" + std::to_string(i) + ".", n = std::string(kCls[i]) + " ";
                v.push_back({b + "tune", n + "Tune", "st", -24, 24, 0});
                v.push_back({b + "dec", n + "Decay", "x", .2, 4, 1});
                v.push_back({b + "tone", n + "Tone", "tone", 0, 1, .5, false});
                v.push_back({b + "lvl", n + "Level", "x%", 0, 1, i == 3 ? .7 : .8});
                v.push_back({b + "pan", n + "Pan", "pan", -1, 1, 0, false});
            }
            return v;
        }();
        return P;
    }
    void prepare(double sampleRate) override { Instrument::prepare(sampleRate); if (in_) in_->prepare(sampleRate); }
    void setJson(const JValue& o) override {
        if (!in_) return;
        const JValue& vp = o["vp"];
        if (vp.t == JValue::Array) in_->setJson(padsJson(&vp, false));
        if (o["gain"].t == JValue::Number) { vals_["gain"] = o["gain"].n; in_->set("gain", o["gain"].n); }
    }
    void songPos(long frame, double beat0) override { if (in_) in_->songPos(frame, beat0); }

protected:
    void changed(const std::string& key) override {
        if (!in_) return;
        if (key == "gain") { in_->set("gain", get(key)); return; }
        int i; char f[16];
        if (std::sscanf(key.c_str(), "v%d.%15s", &i, f) == 2 && i >= 0 && i < 7) in_->set("p" + std::to_string(kNote[i] - 36) + "." + f, get(key));
    }
    void onNoteOn(int pitch, double vel) override { if (in_) in_->noteOn(0, pitch, vel); }
    void onNoteOff(int pitch) override { if (in_) in_->noteOff(0, pitch); }
    void onAllOff() override { if (in_) in_->allNotesOff(0); }
    void renderSpan(float* L, float* R, int n) override {
        if (!in_) { for (int i = 0; i < n; i++) L[i] = R[i] = 0; return; }
        in_->setTempo(bpm_);
        in_->process(L, R, n);
    }

private:
    // the 16 pads of the Drum kit: the seven of the Mouth Kit on their notes, the rest off
    JValue padsJson(const JValue* vp, bool defaults) {
        JValue o; o.t = JValue::Object;
        JValue pads; pads.t = JValue::Array; pads.a.resize(16);
        for (int k = 0; k < 16; k++) { JValue& q = pads.a[k]; q.t = JValue::Object; q.o.push_back({"type", str("off")}); }
        for (int i = 0; i < 7; i++) {
            JValue& q = pads.a[kNote[i] - 36];
            const JValue* src = vp && i < (int)vp->a.size() && vp->a[i].t == JValue::Object ? &vp->a[i] : nullptr;
            q.o.clear();
            q.o.push_back({"type", str(src ? (*src)["type"].str(kCls[i]) : kCls[i])});
            q.o.push_back({"kp", str(src ? (*src)["kp"].str("psyzap") : "psyzap")});
            const std::string b = "v" + std::to_string(i) + ".";
            for (const char* k : kPk) {
                double v = get(b + k);
                if (src && (*src)[k].t == JValue::Number) v = (*src)[k].n;
                vals_[b + k] = v;
                q.o.push_back({k, num(v)});
            }
            if (src && (*src)["mute"].t == JValue::Bool) { JValue m; m.t = JValue::Bool; m.b = (*src)["mute"].b; q.o.push_back({"mute", m}); }
        }
        o.o.push_back({"pads", pads});
        if (defaults) o.o.push_back({"gain", num(.9)});
        return o;
    }
    static JValue str(const std::string& s) { JValue v; v.t = JValue::String; v.s = s; return v; }
    static JValue num(double n) { JValue v; v.t = JValue::Number; v.n = n; return v; }

    std::unique_ptr<Instrument> in_;
};

REGISTER_AL_INSTRUMENT("vxkit", VxKit);

}  // namespace inst
}  // namespace al
