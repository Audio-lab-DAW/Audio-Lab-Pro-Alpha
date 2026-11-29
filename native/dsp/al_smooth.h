// Parameter smoothers (task NB, N1): a knob or automation value moves to its target without clicks.
#pragma once
#include "al_dsp_base.h"

namespace al {
namespace dsp {

// one pole: reaches 63 % in `ms`, about 99 % in 4.6 * ms. Good for gains and cutoffs.
struct Smoother {
    double v = 0, target = 0, c = 0;
    void setTime(double ms, double sr) { c = tauCoef(ms * 0.001, sr); }
    void snap(double x) { v = target = x; }
    void set(double x) { target = x; }
    double tick() { v = target + (v - target) * c; if (std::fabs(v - target) < 1e-9) v = target; return v; }
    bool moving() const { return v != target; }
};

// linear ramp: reaches the target in exactly `ms` (a new target restarts the ramp from where it is)
struct Ramp {
    double v = 0, target = 0, step = 0; long left = 0, len = 1;
    void setTime(double ms, double sr) { len = std::max(1L, (long)std::lround(ms * 0.001 * sr)); }
    void snap(double x) { v = target = x; left = 0; step = 0; }
    void set(double x) {
        if (x == target) return;
        target = x; left = len; step = (target - v) / (double)len;
    }
    double tick() { if (left > 0) { v += step; if (--left == 0) v = target; } return v; }
    bool moving() const { return left > 0; }
};

}  // namespace dsp
}  // namespace al
