// 2x oversampling (task NB, N1): a linear-phase halfband FIR (a Kaiser-windowed sinc), used both ways.
// Taps = 4 * H - 1 with H nonzero side taps (every other tap of a halfband is zero, so half the work); H = 16
// (63 taps, Kaiser beta 8): flat within 0.01 dB to 0.40 of the outer rate, about 85 dB down from 0.60.
//   Up2x   one sample in, two out (at twice the rate), gain 1
//   Down2x two samples in, one out
// Latency: a round trip (up, then down) is 2 * (2H - 1) inner samples = 2H - 1 outer frames (31 at H = 16).
// Written fresh for AudioLab.
#pragma once
#include "al_dsp_base.h"

namespace al {
namespace dsp {

template <int H = 16>
struct HalfbandKernel {
    static constexpr int L = 4 * H - 1, M = 2 * H - 1;   // length and centre
    double side[H];      // the nonzero taps left of the centre, from the centre outwards: h[M-1], h[M-3], ...
    double centre = 0.5;
    static double bessel0(double x) {
        double s = 1, t = 1;
        for (int k = 1; k < 50; k++) { t *= (x / (2 * k)) * (x / (2 * k)); s += t; if (t < 1e-17 * s) break; }
        return s;
    }
    explicit HalfbandKernel(double beta = 8.0) {
        const double d = bessel0(beta);
        double sum = 0;
        for (int j = 0; j < H; j++) {
            const int m = 2 * j + 1;   // the odd offsets from the centre
            const double r = (double)m / M;
            const double w = bessel0(beta * std::sqrt(std::max(0.0, 1 - r * r))) / d;
            side[j] = std::sin(kPi * m / 2) / (kPi * m) * w;
            sum += 2 * side[j];
        }
        // centre exactly 0.5 and the side taps scaled to 0.5 together: unity at DC, and both phases of the
        // up sampler have the same DC gain (no ripple at the inner Nyquist)
        centre = 0.5;
        for (int j = 0; j < H; j++) side[j] *= 0.5 / sum;
    }
    static const HalfbandKernel& get() { static const HalfbandKernel k; return k; }
};

// up: zero-stuffing then the halfband, times 2. The even outputs use the side taps, the odd ones only the centre.
template <int H = 16>
struct Up2x {
    static constexpr int N = 2 * H;          // history of input samples
    double buf[2 * N] = {0}; int pos = 0;
    void reset() { for (double& v : buf) v = 0; pos = 0; }
    static constexpr int latencyInner() { return 2 * H - 1; }
    // writes two inner samples
    void process(double x, double& o0, double& o1) {
        const HalfbandKernel<H>& k = HalfbandKernel<H>::get();
        buf[pos] = buf[pos + N] = x; pos = pos + 1 == N ? 0 : pos + 1;
        const double* w = buf + pos;   // w[0] oldest .. w[N-1] newest
        // inner output index i = 2n (even): taps at odd offsets from the centre, i.e. x[n - H + 1 + j] and x[n - H - j]
        double e = 0;
        for (int j = 0; j < H; j++) e += k.side[j] * (w[N - H + j] + w[N - H - 1 - j]);
        o0 = 2 * e;
        // inner output 2n + 1: the centre tap only, x[n - H + 1] (the same delay)
        o1 = 2 * k.centre * w[N - H];
    }
};

// down: the halfband, then every other sample
template <int H = 16>
struct Down2x {
    static constexpr int L = 4 * H - 1;
    double buf[2 * L] = {0}; int pos = 0;
    void reset() { for (double& v : buf) v = 0; pos = 0; }
    static constexpr int latencyInner() { return 2 * H - 1; }
    double process(double a, double b) {   // a then b, at the inner rate
        // the output is taken at a's time (the window ends at a), so a round trip with Up2x is a whole number of
        // outer frames; b enters the window afterwards
        push(a);
        const HalfbandKernel<H>& k = HalfbandKernel<H>::get();
        const double* w = buf + pos;       // w[L-1] newest
        const int c = L - 1 - (2 * H - 1); // the centre
        double y = k.centre * w[c];
        for (int j = 0; j < H; j++) y += k.side[j] * (w[c - 1 - 2 * j] + w[c + 1 + 2 * j]);
        push(b);
        return y;
    }
private:
    void push(double x) { buf[pos] = buf[pos + L] = x; pos = pos + 1 == L ? 0 : pos + 1; }
};

// a mono 2x wrapper: f(double) -> double runs at the inner rate. Latency: 2H - 1 outer frames.
template <int H = 16>
struct Oversample2x {
    Up2x<H> up; Down2x<H> dn;
    void reset() { up.reset(); dn.reset(); }
    static constexpr int latency() { return 2 * H - 1; }
    template <class F> double process(double x, F&& f) { double a, b; up.process(x, a, b); return dn.process(f(a), f(b)); }
};

}  // namespace dsp
}  // namespace al
