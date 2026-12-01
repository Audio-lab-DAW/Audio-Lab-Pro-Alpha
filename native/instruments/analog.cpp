// Analog (the app's basic synth: the presets "saw", "square", "sub", "bass", "reese", "pad", "strings", "pluck",
// "keys"; "analog" as a name of its own), native (task NB2). Written fresh: per note one band-limited oscillator,
// or two detuned by +/- Detune cents, into a resonant low pass whose cutoff starts at 2.5 x Cutoff and settles on
// Cutoff (time 0.06 s + 0.3 x Decay), then an ADSR (linear attack, exponential decay and release, as the app's
// setTargetAtTime). 16 voices; a 17th note takes the oldest voice after a 3 ms fade. Cutoff, Resonance, Detune,
// Sustain and Level glide on the sounding voices (task NB, lane L's H20 list: one-pole, 6 to 10 ms, no click; Detune
// from 0 brings the second oscillator in on a held note); Attack, Decay, Release and the wave reach the next note.
#include <cmath>
#include "inst_dsp.h"
#include "instrument.h"

namespace al {
namespace inst {

class Analog : public Instrument {
public:
    const std::vector<ParamInfo>& params() const override {
        static const std::vector<ParamInfo> P = {
            {"cutoff", "Cutoff", "Hz", 60, 18000, 3000}, {"res", "Resonance", "", .1, 18, 1}, {"a", "Attack", "s", .001, 2, .01},
            {"d", "Decay", "s", .01, 2, .2}, {"s", "Sustain", "", 0, 1, .6}, {"r", "Release", "s", .01, 4, .3},
            {"det", "Detune", "ct", 0, 40, 7}, {"gain", "Level", "", 0, 1, .5}};
        return P;
    }
    void setText(const std::string& key, const std::string& v) override {
        if (key != "wave") return;
        wave_ = v == "sine" ? dsp::Osc::Sine : v == "square" ? dsp::Osc::Square : v == "triangle" ? dsp::Osc::Triangle : dsp::Osc::Saw;
    }

protected:
    void reset() override {
        for (V& v : v_) v.on = false;
        cut_.init(10, sr_); cut_.snap(p("cutoff")); q_.init(10, sr_); q_.snap(p("res"));
        gS_.init(6, sr_); gS_.snap(p("gain")); detS_.init(8, sr_); detS_.snap(p("det")); susS_.init(6, sr_); susS_.snap(p("s"));
        twoS_.init(6, sr_); twoS_.snap(p("det") > 0 ? 1 : 0);
        age_ = 0;
    }
    void settle() override {
        cut_.snap(p("cutoff")); q_.snap(p("res")); gS_.snap(p("gain")); detS_.snap(p("det")); susS_.snap(p("s")); twoS_.snap(p("det") > 0 ? 1 : 0);
    }
    void changed(const std::string& key) override {
        if (key == "cutoff") cut_.t = p("cutoff");
        if (key == "res") q_.t = p("res");
        if (key == "gain") gS_.t = p("gain");
        if (key == "det") { detS_.t = p("det"); twoS_.t = p("det") > 0 ? 1 : 0; }
        if (key == "s") susS_.t = p("s");
    }
    void onNoteOn(int pitch, double vel) override {
        V* slot = nullptr; int live = 0;
        for (V& v : v_) if (v.on && !v.fade) live++;
        for (V& v : v_) if (!v.on) { slot = &v; break; }
        if (live >= kPoly || !slot) {   // too many: the oldest fades in 3 ms
            V* old = nullptr;
            for (V& v : v_) if (v.on && !v.fade && (!old || v.born < old->born)) old = &v;
            if (old) { old->fade = old->fadeN = std::max(1, (int)(.003 * sr_)); }
            if (!slot) { slot = old; slot->on = false; }
        }
        V& v = *slot;
        v = V();
        v.on = true; v.pitch = pitch; v.born = ++age_;
        const double f = dsp::mtof(pitch), det = detS_.v;
        v.f0 = f; v.det = det;
        v.o[0].setFreq(f * std::pow(2.0, -det / 1200.0), sr_);
        v.o[1].setFreq(f * std::pow(2.0, det / 1200.0), sr_);
        v.o[1].ph = .37;
        v.pk = vel;   // Level, the two oscillators' blend and Sustain are applied while it sounds (they glide)
        v.nA = std::max(1L, (long)std::lround(p("a") * sr_));
        v.cD = std::exp(-1.0 / ((p("d") / 3 + .001) * sr_));
        v.cR = std::exp(-1.0 / ((p("r") / 3 + .001) * sr_));
        v.fenv = 2.5; v.cF = std::exp(-1.0 / ((.06 + p("d") * .3) * sr_));
        v.relLeft = -1;
    }
    void onNoteOff(int pitch) override {
        for (V& v : v_) if (v.on && v.pitch == pitch && !v.rel) { v.rel = true; v.relLeft = (long)((p("r") * 3 + .02) * sr_); }
    }
    void onAllOff() override { for (V& v : v_) if (v.on && !v.fade) v.fade = v.fadeN = (int)(.005 * sr_); }
    void renderSpan(float* L, float* R, int n) override {
        for (int i = 0; i < n; i++) L[i] = R[i] = 0;
        for (int i = 0; i < n; i++) {
            const double cut = cut_.tick(), q = q_.tick(), g = gS_.tick(), det = detS_.tick(), sus = susS_.tick(), two = twoS_.tick();
            const bool coef = (k_++ & 15) == 0;
            const double pm = pitchMod(sr_);   // bend and vibrato (alengine 0.19), on the coefficient grid
            const double w0 = 1 - .4 * two, w1 = .6 * two;   // one oscillator at 1, or two at .6 each
            double s = 0;
            for (V& v : v_) {
                if (!v.on) continue;
                if (coef || v.n == 0) {
                    v.f.set(cut * v.fenv, std::pow(10.0, q / 20.0) * .7071, sr_);
                    if (std::fabs(det - v.det) > 1e-6 || pm != v.pm) { v.det = det; v.pm = pm; v.o[0].setFreq(v.f0 * pm * std::pow(2.0, -det / 1200.0), sr_); v.o[1].setFreq(v.f0 * pm * std::pow(2.0, det / 1200.0), sr_); }
                }
                v.fenv = 1 + (v.fenv - 1) * v.cF;
                // amp: attack line, then decay to sustain, release to zero
                if (v.n < v.nA && !v.rel) v.e += v.pk / v.nA;
                else if (!v.rel) v.e = v.pk * sus + (v.e - v.pk * sus) * v.cD;
                else v.e *= v.cR;
                double x = w0 * v.o[0].tick(wave_);
                const double x1 = v.o[1].tick(wave_);   // runs always: Detune from 0 brings it in on a held note
                if (w1 > 0) x += w1 * x1;
                double y = v.f.tick(x) * v.e;
                if (v.rel && --v.relLeft <= 0) { v.on = false; continue; }
                if (v.rel && v.relLeft < 64) y *= v.relLeft / 64.0;   // the last of the release to exactly zero
                if (v.fade) { y *= (double)v.fade / v.fadeN; if (--v.fade == 0) v.on = false; }
                v.n++;
                s += y;
            }
            L[i] = R[i] = (float)(s * g);
        }
    }

private:
    struct V {
        bool on = false, rel = false; int pitch = 0, fade = 0, fadeN = 0; long n = 0, nA = 1, relLeft = -1; unsigned long born = 0;
        double pk = 0, e = 0, f0 = 440, det = 0, pm = 1, cD = 0, cR = 0, fenv = 2.5, cF = 0;
        dsp::Osc o[2]; dsp::Svf f;
    };
    static constexpr int kPoly = 16;
    V v_[kPoly + 4];
    dsp::Osc::Wave wave_ = dsp::Osc::Saw;
    dsp::Smooth cut_, q_, gS_, detS_, susS_, twoS_;
    unsigned long age_ = 0;
    unsigned k_ = 0;
};

REGISTER_AL_INSTRUMENT("analog", Analog);
REGISTER_AL_INSTRUMENT("saw", Analog);
REGISTER_AL_INSTRUMENT("square", Analog);
REGISTER_AL_INSTRUMENT("sub", Analog);
REGISTER_AL_INSTRUMENT("bass", Analog);
REGISTER_AL_INSTRUMENT("reese", Analog);
REGISTER_AL_INSTRUMENT("pad", Analog);
REGISTER_AL_INSTRUMENT("strings", Analog);
REGISTER_AL_INSTRUMENT("pluck", Analog);
REGISTER_AL_INSTRUMENT("keys", Analog);

}  // namespace inst
}  // namespace al
