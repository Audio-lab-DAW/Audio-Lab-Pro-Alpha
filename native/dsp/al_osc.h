// Oscillators (task NB, N1): band-limited with PolyBLEP (Valimaki and Huovilainen, "Antialiasing oscillators in
// subtractive synthesis", 2007), and a plain LFO. Written fresh for AudioLab.
#pragma once
#include "al_dsp_base.h"

namespace al {
namespace dsp {

// the correction around a step: t = phase in [0, 1), dt = phase step per sample
inline double polyBlep(double t, double dt) {
    if (t < dt) { t /= dt; return t + t - t * t - 1.0; }
    if (t > 1.0 - dt) { t = (t - 1.0) / dt; return t * t + t + t + 1.0; }
    return 0.0;
}

struct Osc {
    enum Wave { Sine, Saw, Square, Triangle };
    double ph = 0, dt = 0, width = 0.5, tri = 0;
    void setFreq(double hz, double sr) { dt = clampd(hz / sr, 0.0, 0.48); }
    void setWidth(double w) { width = clampd(w, 0.02, 0.98); }
    void reset(double phase = 0) { ph = phase - std::floor(phase); tri = 0; }
    // true when the phase wrapped during the last tick (hard sync)
    bool wrapped = false;
    double tick(Wave w) {
        const double t = ph;
        double y;
        switch (w) {
            case Sine: y = std::sin(kTau * t); break;
            case Saw: y = 2.0 * t - 1.0 - polyBlep(t, dt); break;
            default: {
                double t2 = t + 1.0 - width; if (t2 >= 1.0) t2 -= 1.0;
                y = (t < width ? 1.0 : -1.0) + polyBlep(t, dt) - polyBlep(t2, dt);
                if (w == Triangle) {   // a leaky integral of the square: band-limited too
                    tri = flush(tri * (1.0 - 0.0015) + y * dt * 4.0);
                    y = tri;
                }
            }
        }
        ph += dt; wrapped = ph >= 1.0; if (wrapped) ph -= 1.0;
        return y;
    }
};

// LFO: sine, triangle, saw up, square, sample and hold; output -1 .. 1. Free running or set to a phase.
struct Lfo {
    enum Shape { Sine, Tri, SawUp, Square, SampleHold };
    double ph = 0, dt = 0, held = 0; Noise rnd;
    void setRate(double hz, double sr) { dt = std::max(0.0, hz / sr); }
    // the rate as a note length in beats (1 = a quarter note) at a tempo
    void setSync(double beats, double bpm, double sr) { setRate(bpm / 60.0 / std::max(1e-3, beats), sr); }
    void reset(double phase = 0) { ph = phase - std::floor(phase); held = 0; }
    double tick(Shape s) {
        double y;
        switch (s) {
            case Sine: y = std::sin(kTau * ph); break;
            case Tri: y = ph < 0.5 ? 4 * ph - 1 : 3 - 4 * ph; break;
            case SawUp: y = 2 * ph - 1; break;
            case Square: y = ph < 0.5 ? 1 : -1; break;
            default: y = held; break;
        }
        ph += dt;
        if (ph >= 1.0) { ph -= std::floor(ph); held = rnd.next(); }
        return y;
    }
};

}  // namespace dsp
}  // namespace al
