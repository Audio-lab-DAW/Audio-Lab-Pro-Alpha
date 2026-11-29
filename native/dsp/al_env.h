// Envelopes (task NB, N1): an ADSR with shaped stages, a one-shot AR, and envelope followers for dynamics
// (peak and RMS, with attack and release). Written fresh for AudioLab.
#pragma once
#include "al_dsp_base.h"

namespace al {
namespace dsp {

// ADSR. Times in seconds. Each stage is an exponential approach to a target past its end (the analogue capacitor
// shape); `curve` 0 = straight lines, 1 = strongly curved. The release starts from wherever the envelope is, a new
// note restarts the attack from wherever it is (no click). Output 0 .. 1.
struct Adsr {
    enum Stage { Idle, Attack, Decay, Sustain, Release };
    Stage st = Idle;
    double v = 0, a = 0.005, d = 0.2, s = 0.7, r = 0.3, curve = 0.6, sr = 48000;
    // per-stage coefficient and the target the stage aims past
    double coef = 0, base = 0, aim = 0; bool linear = false; double step = 0;
    void setSampleRate(double rate) { sr = rate; }
    void set(double att, double dec, double sus, double rel, double crv = 0.6) {
        a = std::max(0.0, att); d = std::max(0.0, dec); s = clampd(sus, 0, 1); r = std::max(0.0, rel); curve = clampd(crv, 0, 1);
    }
    void gateOn() { begin(Attack, 1.0, a); }
    void gateOff() { if (st != Idle) begin(Release, 0.0, r); }
    void kill() { st = Idle; v = 0; }
    bool active() const { return st != Idle; }
    double tick() {
        switch (st) {
            case Idle: return 0;
            case Sustain: return v = s;
            default: break;
        }
        if (linear) v += step; else v = base + v * coef;
        if (st == Attack && v >= 1.0) { v = 1.0; begin(Decay, s, d); }
        else if (st == Decay && v <= s) { v = s; st = Sustain; }
        else if (st == Release && v <= 1e-5) { v = 0; st = Idle; }
        return v;
    }
private:
    void begin(Stage stg, double target, double secs) {
        st = stg;
        const long n = std::max(1L, (long)std::lround(secs * sr));
        if (stg == Decay && v <= s) { st = Sustain; v = s; return; }
        // overshoot: with curve c the stage aims at target + (target - from) * ov and stops at the target
        const double from = v;
        if (curve < 1e-3) { linear = true; step = (target - from) / (double)n; if (stg == Release && step == 0) { v = 0; st = Idle; } return; }
        linear = false;
        const double ov = 0.001 + (1 - curve) * 0.3;   // small overshoot = strongly curved
        aim = target + (target >= from ? ov : -ov) * std::max(1e-3, std::fabs(target - from));
        // v(n) = aim + (from - aim) * coef^n reaches target at n: coef = ((target - aim) / (from - aim))^(1/n)
        const double num = target - aim, den = from - aim;
        coef = (std::fabs(den) < 1e-12) ? 0 : std::pow(std::max(1e-12, num / den), 1.0 / (double)n);
        base = aim * (1 - coef);
    }
};

// AR one-shot (drums, plucks): rises in `att`, falls exponentially to -80 dB over `dec`, then stops
struct AR {
    double v = 0, up = 0, mul = 1; long n = 0, nAtt = 1; bool on = false;
    void trigger(double att, double dec, double sr, double peak = 1.0) {
        nAtt = std::max(1L, (long)std::lround(att * sr)); up = peak / (double)nAtt; v = 0; n = 0; on = true;
        mul = std::pow(1e-4, 1.0 / std::max(1.0, dec * sr));
    }
    double tick() {
        if (!on) return 0;
        if (n++ < nAtt) v += up; else { v *= mul; if (v < 1e-5) { on = false; v = 0; } }
        return v;
    }
};

// envelope follower: rises with the attack time, falls with the release time (both 63 % times in ms)
struct Follower {
    double env = 0, ca = 0, cr = 0;
    void set(double attMs, double relMs, double sr) { ca = tauCoef(attMs * 0.001, sr); cr = tauCoef(relMs * 0.001, sr); }
    void reset() { env = 0; }
    // peak: give |x| (or max of |L|, |R|)
    double tickPeak(double x) { x = std::fabs(x); const double c = x > env ? ca : cr; env = flush(x + (env - x) * c); return env; }
    // RMS: give x*x (or the mean of the channels' squares); returns the RMS
    double tickRms(double x2) { const double c = x2 > env ? ca : cr; env = flush(x2 + (env - x2) * c); return std::sqrt(env); }
};

}  // namespace dsp
}  // namespace al
