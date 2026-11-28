// Kick designer (preset "kick"), native (task NB2). The hit itself is NB-N3j's port of the app's kickRender
// (engine/core/inst_kick.h), kept as it is; this file plays it: one hit per note at velocity x Level, the hit
// before it choked in 4 ms, key tracking (Key track on: the hit follows the note, C1 = 36 is the set pitch).
#include <map>
#include "hits.h"
#include "instrument.h"

namespace al {
namespace inst {

class Kick : public Instrument {
public:
    const std::vector<ParamInfo>& params() const override {
        static const std::vector<ParamInfo> P = {
            {"tune", "Pitch", "note", 21, 45, 30}, {"start", "Punch", "Hz", 80, 4000, 900}, {"sweep", "Sweep", "s", .008, .3, .045},
            {"bend", "Curve", "%", 0, 100, 55}, {"len", "Length", "s", .08, 2, .32}, {"tail", "Body", "%", 0, 100, 35},
            {"click", "Click", "%", 0, 100, 40}, {"drive", "Drive", "%", 0, 100, 20}, {"gain", "Level", "x%", 0, 1, .9},
            {"kt", "Key track", "on", 0, 1, 0, false}};
        return P;
    }
    void setText(const std::string& key, const std::string& v) override {
        if (key == "ctype") { ctype_ = v; dirty_ = true; }
    }
    void setJson(const JValue& o) override { Instrument::setJson(o); rebuild(); }   // control side: render the hit now

protected:
    void reset() override { hp_.clear(); rebuild(); }
    void changed(const std::string& key) override { if (key != "gain") dirty_ = true; }
    void onNoteOn(int pitch, double vel) override {
        const double tr = p("kt") >= .5 ? pitch - 36 : 0;
        const double g = vel * p("gain");
        hp_.start(hitFor(tr), g, g, (int)(.004 * sr_));
    }
    void onNoteOff(int) override {}   // a hit plays to its end
    void onAllOff() override { for (auto& x : hp_.v) if (x.on && !x.fade) { x.fade = x.fadeN = (int)(.005 * sr_); } }
    void renderSpan(float* L, float* R, int n) override {
        for (int i = 0; i < n; i++) L[i] = R[i] = 0;
        hp_.add(L, R, n);
    }

private:
    kick::KickParams kp() const {
        kick::KickParams k;
        k.tune = p("tune"); k.start = p("start"); k.sweep = p("sweep"); k.bend = p("bend"); k.len = p("len");
        k.tail = p("tail"); k.click = p("click"); k.drive = p("drive"); k.ctype = ctype_; k.kt = p("kt") >= .5; k.gain = p("gain");
        return k;
    }
    void rebuild() { cache_.clear(); cache_[0] = renderKickHit(kp(), sr_, 0); dirty_ = false; }
    Hit hitFor(double tr) {
        if (dirty_) { cache_.clear(); dirty_ = false; }   // settings moved one by one (automation): render on the next note
        const int k = (int)tr;
        auto it = cache_.find(k);
        if (it != cache_.end()) return it->second;
        if (cache_.size() > 48) cache_.clear();
        return cache_[k] = renderKickHit(kp(), sr_, tr);
    }
    std::string ctype_ = "tick";
    std::map<int, Hit> cache_;
    bool dirty_ = true;
    HitPlayer hp_;
};

REGISTER_AL_INSTRUMENT("kick", Kick);

}  // namespace inst
}  // namespace al
