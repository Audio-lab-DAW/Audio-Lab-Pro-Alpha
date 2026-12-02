// Percussion (preset "perc"), native (task NI): the app's modal model (percModes / percPlay). Written fresh in C++ on
// native/dsp. A hit rings a set of modes, the partials of a struck body (Beam, Marimba, String, Membrane, Plate,
// Pipe, Tube: the app's ratio tables); Inharmonic stretches them. Each mode's level comes from the Hit point (a sine
// of the mode's shape at that point) and the Mallet (soft mallets lose the upper modes); each mode rings for
// Decay x ratio^-damp (Material: wood dies fast in the top, metal rings), a 1.5 ms ramp in, an exponential fall
// (Decay is the time to -60 dB for the lowest mode) and a smooth fade to nothing at 1.2 x its time. A short burst of
// band-passed noise (Noise, its colour from the Mallet) is the strike. All of it through Bright (a low pass).
// 16 voices (a 17th hit takes the oldest after a 3 ms fade); a hit rings out by itself (note off does nothing).
//
// Every knob glides on ringing voices (H20, about 5 ms): Tune and Inharmonic (the modes' pitch), Decay and Material
// (how fast they fall from now on), Hit point and Mallet (the modes' levels), Bright and Level. Noise and the body
// (rt) reach the next hit. Pitch bend and the mod wheel as the other built-in instruments; velocity scales the level.
#include <cmath>
#include <cstring>
#include "../dsp/al_dsp.h"
#include "instrument.h"

namespace al {
namespace inst {

namespace {
constexpr int kModes = 9, kGrid = 16;
struct Body { const char* key; int n; double r[kModes]; };
const Body kBodies[] = {
    {"beam", 6, {1, 2.756, 5.404, 8.933, 13.344, 18.64}},
    {"marimba", 6, {1, 3.99, 9.14, 14.8, 20.3, 26.4}},
    {"string", 9, {1, 2, 3, 4, 5, 6, 7, 8, 9}},
    {"membrane", 8, {1, 1.594, 2.136, 2.296, 2.653, 2.918, 3.156, 3.501}},
    {"plate", 8, {1, 1.69, 2.51, 3.27, 4.22, 4.97, 6.03, 7.2}},
    {"pipe", 6, {1, 3, 5, 7, 9, 11}},
    {"tube", 7, {1, 2, 3, 4, 5, 6, 7}}};
}  // namespace

class Percussion : public Instrument {
public:
    const std::vector<ParamInfo>& params() const override {
        static const std::vector<ParamInfo> P = {
            {"tune", "Tune", "st", -24, 24, 0}, {"decay", "Decay", "s", .05, 8, 1.2}, {"mat", "Material", "%", 0, 100, 30},
            {"pos", "Hit point", "x%", .03, .97, .3}, {"stiff", "Mallet", "%", 0, 100, 45}, {"noise", "Noise", "%", 0, 100, 10},
            {"inh", "Inharmonic", "", -50, 50, 0}, {"bright", "Bright", "Hz", 300, 18000, 9000}, {"gain", "Level", "x%", 0, 1, .6}};
        return P;
    }
    void setText(const std::string& key, const std::string& v) override {
        if (key != "rt") return;
        for (int i = 0; i < 7; i++) if (v == kBodies[i].key) body_ = i;
    }

protected:
    void reset() override {
        for (V& v : v_) v.on = false;
        for (dsp::Smoother* s : {&tune_, &dec_, &mat_, &pos_, &stf_, &inh_, &brt_, &gain_}) s->setTime(5, sr_);
        fgC_ = 1 - std::exp(-1 / (.004 * sr_));
        settle();
        age_ = 0; k_ = 0;
        lp_.reset();
    }
    void settle() override {
        tune_.snap(p("tune")); dec_.snap(p("decay")); mat_.snap(p("mat")); pos_.snap(p("pos")); stf_.snap(p("stiff"));
        inh_.snap(p("inh")); brt_.snap(std::log(p("bright"))); gain_.snap(p("gain"));
        modes(true);
    }
    void changed(const std::string& key) override {
        const double x = p(key);
        if (key == "tune") tune_.set(x); else if (key == "decay") dec_.set(x); else if (key == "mat") mat_.set(x);
        else if (key == "pos") pos_.set(x); else if (key == "stiff") stf_.set(x); else if (key == "inh") inh_.set(x);
        else if (key == "bright") brt_.set(std::log(x)); else if (key == "gain") gain_.set(x);
    }
    void onNoteOn(int pitch, double vel) override {
        V* slot = nullptr; int live = 0;
        for (V& v : v_) if (v.on && !v.fade) live++;
        for (V& v : v_) if (!v.on) { slot = &v; break; }
        if (live >= kPoly || !slot) {
            V* old = nullptr;
            for (V& v : v_) if (v.on && !v.fade && (!old || v.born < old->born)) old = &v;
            if (old) old->fade = old->fadeN = std::max(1, (int)(.003 * sr_));
            if (!slot) { slot = old; slot->on = false; }
        }
        V& v = *slot;
        v = V();
        v.on = true; v.born = ++age_; v.vel = vel; v.f0 = dsp::mtof(pitch);
        for (int k = 0; k < kModes; k++) { v.re[k] = 0; v.im[k] = 1; v.env[k] = 1; v.fg[k] = 1; }   // every mode starts at the sine's zero
        // the strike: band-passed noise, its colour and level from the Mallet and Noise of this moment
        const double nz = p("noise") / 100, st = p("stiff");
        v.ng = (.15 + nz * .9) * (.4 + st / 150);
        const double nd = .004 + nz * .03;
        v.nc = std::pow(.0005 / v.ng, 1.0 / (nd * sr_));
        v.bp.set(800 + st * 60, .8, sr_, dsp::Svf::BP);
        v.noise.seed(0x7E3Cu + 2654435761u * (uint32_t)age_);
        v.atkN = std::max(1.0, .0015 * sr_);
        v.nAtk = std::max(1.0, .0005 * sr_);
    }
    void onNoteOff(int pitch) override { (void)pitch; }
    void onAllOff() override { for (V& v : v_) if (v.on && !v.fade) v.fade = v.fadeN = std::max(1, (int)(.005 * sr_)); }

    void renderSpan(float* L, float* R, int n) override {
        for (int i = 0; i < n; i++) {
            tune_.tick(); dec_.tick(); mat_.tick(); pos_.tick(); stf_.tick(); inh_.tick(); brt_.tick();
            const double g = gain_.tick();
            const double pm = pitchMod(sr_);
            const bool gridNow = (k_++ % kGrid) == 0;
            if (gridNow) { pmG_ = pm; modes(false); lp_.set(std::exp(brt_.v), .8, sr_); }
            double sum = 0;
            for (V& v : v_) {
                if (!v.on) continue;
                if (gridNow || !v.ready) voiceGrid(v);
                double x = 0;
                const double atk = v.age < v.atkN ? v.age / v.atkN : 1;
                for (int k = 0; k < nm_; k++) {
                    // the mode: a rotating phasor, its level falling by its own rate
                    const double re = v.re[k] * v.c[k] - v.im[k] * v.s[k], im = v.re[k] * v.s[k] + v.im[k] * v.c[k];
                    v.re[k] = re; v.im[k] = im;
                    v.env[k] = dsp::flush(v.env[k] * v.cd[k]);
                    v.fg[k] += (v.fd[k] - v.fg[k]) * fgC_;   // the end fade moves smoothly (Decay may move it at once)
                    x += re * v.env[k] * v.fg[k] * amp_[k];
                }
                x *= atk;
                if (v.ng > 0) {
                    const double nAt = v.age < v.nAtk ? v.age / v.nAtk : 1;
                    x += v.bp.tickMode(v.noise.next(), dsp::Svf::BP) * v.ng * nAt;
                    v.ng *= v.nc; if (v.ng < 1e-7) v.ng = 0;
                }
                x *= v.vel;
                if (v.fade) { x *= (double)v.fade / v.fadeN; if (--v.fade == 0) v.on = false; }
                v.age++;
                sum += x;
            }
            // the level after the normalisation of the modes (the app: gain x 0.55 / max(1, 0.75 x the sum of levels))
            for (int k = 0; k < nm_; k++) amp_[k] += dAmp_[k];
            const double y = lp_.tickMode(sum * g * .55 * norm_, dsp::Svf::LP);
            L[i] = (float)y; R[i] = (float)y;
        }
    }

private:
    static constexpr int kPoly = 16;
    struct V {
        bool on = false, ready = false; int fade = 0, fadeN = 0; unsigned long born = 0;
        double vel = 1, f0 = 440, age = 0, atkN = 1, nAtk = 1, ng = 0, nc = 0;
        double re[kModes] = {0}, im[kModes] = {0}, env[kModes] = {0}, fg[kModes] = {0}, c[kModes] = {0}, s[kModes] = {0}, cd[kModes] = {0}, fd[kModes] = {0};
        dsp::Svf bp; dsp::Noise noise;
    };

    // the modes of this moment (from the gliding knobs): ratio, level (ramped over 16 frames), time
    void modes(bool snap) {
        const Body& B = kBodies[body_];
        const double damp = 1.6 - 1.4 * mat_.v / 100, inh = inh_.v, pos = pos_.v, stf = stf_.v;
        double sA = 0, a[kModes] = {0};
        nm_ = B.n;
        for (int k = 0; k < B.n; k++) {
            const double r = B.r[k] * (1 + inh / 100 * k * .03);
            ratio_[k] = r;
            a[k] = std::fabs(std::sin(dsp::kPi * (k + 1) * pos)) * std::exp(-k * (1 - stf / 100) * .55) / std::pow(k + 1, .35);
            T_[k] = std::max(.01, dec_.v * std::pow(std::max(.05, r), -damp));
            sA += a[k];
        }
        norm_ = 1 / std::max(1.0, sA * .75);
        for (int k = 0; k < kModes; k++) {
            const double t = k < B.n ? a[k] : 0;
            if (snap) { amp_[k] = t; dAmp_[k] = 0; } else dAmp_[k] = (t - amp_[k]) / kGrid;
        }
        // (a new body: the ringing hits take its modes at once, phase-continuous, their levels ramped)
        tuneF_ = std::exp2(tune_.v / 12);
    }
    // a voice's rotation, fall and end fade for the next 16 frames
    void voiceGrid(V& v) {
        v.ready = true;
        const double f = v.f0 * tuneF_ * (pmG_ > 0 ? pmG_ : 1), top = .45 * sr_, wd = .03 * sr_;
        bool alive = v.ng > 0 || v.age < v.atkN;
        for (int k = 0; k < nm_; k++) {
            const double fr = f * ratio_[k];
            const double w = fr >= top ? 0 : fr > top - wd ? (top - fr) / wd : 1;   // modes near Nyquist fade out
            const double an = dsp::kTau * std::min(fr, top) / sr_;
            v.c[k] = std::cos(an); v.s[k] = std::sin(an);
            // keep the phasor on the unit circle
            const double m = std::sqrt(v.re[k] * v.re[k] + v.im[k] * v.im[k]);
            if (m > 0) { v.re[k] /= m; v.im[k] /= m; }
            const double T = T_[k];
            v.cd[k] = std::exp(-6.907755278982137 / (T * sr_));
            const double t = v.age / sr_, e = (1.2 * T - t) / (.2 * T);
            v.fd[k] = w * (e >= 1 ? 1 : e <= 0 ? 0 : e * e * (3 - 2 * e));
            if ((v.fd[k] > 0 || v.fg[k] > 1e-6) && v.env[k] > 1e-7) alive = true;
        }
        if (!alive && !v.fade) v.on = false;
    }

    V v_[kPoly + 4];
    int body_ = 1, nm_ = 6;
    double ratio_[kModes] = {0}, T_[kModes] = {0}, amp_[kModes] = {0}, dAmp_[kModes] = {0}, norm_ = 1, tuneF_ = 1, pmG_ = 1, fgC_ = 1;
    dsp::Smoother tune_, dec_, mat_, pos_, stf_, inh_, brt_, gain_;
    dsp::Svf lp_;
    unsigned long age_ = 0, k_ = 0;
};

REGISTER_AL_INSTRUMENT("perc", Percussion);

}  // namespace inst
}  // namespace al
