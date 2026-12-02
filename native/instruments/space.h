// The built-in "Space" of the Plant and FX instruments, native (task NI). In the app every Plant and FX track sends
// into one shared room (a 3-second convolver plus a slow stereo chorus doubling); natively each instrument keeps its
// own small one: the same chorus (12 and 17 ms taps, a 0.35 Hz drift of 3 ms, at half level) and an 8-line feedback
// delay network (Householder matrix, damped in the loop, RT60 about 1.5 s) in place of the convolver. Written fresh
// for AudioLab on native/dsp (the FDN is the textbook Jot / Stautner-Puckette structure). No third-party code.
//
// The instrument feeds its dry sound in and scales what comes back with its Space knob (a glide on the RETURN, so a
// turned knob changes the room that already rings at once, H20). Silent input and a silent room: process() is skipped.
#pragma once
#include <cmath>
#include "../dsp/al_dsp.h"

namespace al {
namespace inst {

class SpaceRoom {
public:
    void prepare(double sr) {
        sr_ = sr;
        static const int kLen[8] = {1153, 1327, 1499, 1693, 1879, 2083, 2297, 2539};   // samples at 48 kHz, mutually prime
        for (int i = 0; i < 8; i++) {
            len_[i] = std::max(16, (int)std::lround(kLen[i] * sr / 48000.0));
            line_[i].allocate((size_t)len_[i] + 4);
            g_[i] = std::pow(10.0, -3.0 * len_[i] / (kRt60 * sr));
            damp_[i].set(6500, sr);
        }
        chL_.allocate((size_t)(.03 * sr) + 8); chR_.allocate((size_t)(.03 * sr) + 8);
        lfo_.setRate(.35, sr);
        inLp_.set(9000, sr); inHp_.set(120, sr);
        reset();
    }
    void reset() {
        for (int i = 0; i < 8; i++) { line_[i].reset(); damp_[i].reset(); }
        chL_.reset(); chR_.reset(); lfo_.reset(0); inLp_.reset(); inHp_.reset(); energy_ = 0;
    }
    // true while the room still rings (or input arrives): the caller may skip it otherwise
    bool ringing() const { return energy_ > 1e-12; }
    // adds the room's answer to x (L, R) times `ret`
    void tick(double inL, double inR, double ret, double& outL, double& outR) {
        const double m = .5 * (inL + inR);
        // chorus doubling: two drifting taps, one each side
        chL_.push(m); chR_.push(m);
        const double lf = lfo_.tick(dsp::Lfo::Sine) * .003 * sr_;
        const double cl = chL_.read(.012 * sr_ + lf), cr = chR_.read(.017 * sr_ - lf);
        // FDN
        double y[8], s = 0;
        for (int i = 0; i < 8; i++) { y[i] = damp_[i].tick(line_[i].at((size_t)len_[i])) * g_[i]; s += y[i]; }
        const double in = inHp_.tick(inLp_.tick(m));
        const double hs = s * (2.0 / 8.0);
        double rl = 0, rr = 0;
        for (int i = 0; i < 8; i++) {
            const double fb = y[i] - hs;   // Householder reflection: energy preserving
            line_[i].push(fb + ((i & 1) ? -in : in) * .35);
            if (i & 1) rr += y[i]; else rl += y[i];
        }
        const double e = rl * rl + rr * rr + m * m;
        energy_ = e + (energy_ - e) * .9995;
        outL += ret * (.5 * cl + .55 * rl);
        outR += ret * (.5 * cr + .55 * rr);
    }

private:
    static constexpr double kRt60 = 1.5;
    double sr_ = 48000, energy_ = 0;
    int len_[8] = {0};
    double g_[8] = {0};
    dsp::DelayLine line_[8], chL_, chR_;
    dsp::OnePole damp_[8], inLp_;
    struct Hp { dsp::OnePole p; void set(double f, double sr) { p.set(f, sr); } void reset() { p.reset(); } double tick(double x) { p.tick(x); return p.hp; } } inHp_;
    dsp::Lfo lfo_;
};

}  // namespace inst
}  // namespace al
