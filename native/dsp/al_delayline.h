// A delay line (task NB, N1) with whole-sample and fractional reads (4-point cubic Hermite), for delays, chorus,
// flanger and reverbs. The buffer is sized once (not on the audio thread). Written fresh for AudioLab.
#pragma once
#include "al_dsp_base.h"
#include <vector>

namespace al {
namespace dsp {

struct DelayLine {
    std::vector<float> buf; size_t mask = 0, w = 0;
    // room for at least `maxSamples` of delay (rounded up to a power of two)
    void allocate(size_t maxSamples) {
        size_t n = 4; while (n < maxSamples + 4) n <<= 1;
        buf.assign(n, 0.f); mask = n - 1; w = 0;
    }
    void reset() { std::fill(buf.begin(), buf.end(), 0.f); w = 0; }
    void push(double x) { buf[w] = (float)flush(x); w = (w + 1) & mask; }
    // d samples ago (d >= 1: 1 = the sample just pushed)
    double at(size_t d) const { return buf[(w - d) & mask]; }
    // fractional delay, d >= 1
    double read(double d) const {
        d = clampd(d, 1.0, (double)(mask - 3));
        const size_t i = (size_t)d; const double f = d - (double)i;
        const double xm1 = at(i - 1 > 0 ? i - 1 : 1), x0 = at(i), x1 = at(i + 1), x2 = at(i + 2);
        const double c1 = 0.5 * (x1 - xm1), c2 = xm1 - 2.5 * x0 + 2 * x1 - 0.5 * x2, c3 = 0.5 * (x2 - xm1) + 1.5 * (x0 - x1);
        return ((c3 * f + c2) * f + c1) * f + x0;
    }
};

}  // namespace dsp
}  // namespace al
