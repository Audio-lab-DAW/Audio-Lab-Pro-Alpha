// Small building blocks for the native instruments (task NB2). NB's shared toolkit (native/dsp/) has no filters,
// oscillators or envelopes yet; until it does, the instruments use these. When native/dsp/ has them, the
// instruments switch over and this file shrinks (see docs/lanes/nb2-next.md). Written fresh for AudioLab; the
// methods are textbook ones: the TPT state-variable filter (Zavalishin, "The Art of VA Filter Design", and
// Simper's SVF notes), PolyBLEP (Valimaki and Huovilainen), xorshift32 (Marsaglia). No third-party code.
#pragma once
#include <cmath>
#include <algorithm>
#include <cstdint>

namespace al {
namespace inst {
namespace dsp {

constexpr double PI = 3.14159265358979323846;
constexpr double TAU = 2 * PI;

inline double clamp(double v, double a, double b) { return v < a ? a : v > b ? b : v; }
inline double mtof(double n) { return 440.0 * std::pow(2.0, (n - 69.0) / 12.0); }
inline double dbToGain(double db) { return std::pow(10.0, db / 20.0); }
// a value that has fallen this far is zero: keeps denormals out of the filters' state
inline double flush(double v) { return (v > -1e-20 && v < 1e-20) ? 0.0 : v; }

// white noise in [-1, 1), the same numbers every time for one seed
struct Noise {
    uint32_t s = 0x9E3779B9u;
    void seed(uint32_t v) { s = v ? v : 0x9E3779B9u; }
    double next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return (double)s * (2.0 / 4294967296.0) - 1.0; }
};

// TPT state-variable filter: low, band and high pass at once; stable at any cutoff below Nyquist
struct Svf {
    double g = 0, k = 1.414, a1 = 0, a2 = 0, a3 = 0, ic1 = 0, ic2 = 0;
    double lp = 0, bp = 0, hp = 0;
    void set(double fc, double Q, double sr) {
        fc = clamp(fc, 5.0, sr * 0.49);
        g = std::tan(PI * fc / sr);
        k = 1.0 / clamp(Q, 0.025, 100.0);
        a1 = 1.0 / (1.0 + g * (g + k)); a2 = g * a1; a3 = g * a2;
    }
    void reset() { ic1 = ic2 = lp = bp = hp = 0; }
    double tick(double x) {
        const double v3 = x - ic2, v1 = a1 * ic1 + a2 * v3, v2 = ic2 + a2 * ic1 + a3 * v3;
        ic1 = flush(2 * v1 - ic1); ic2 = flush(2 * v2 - ic2);
        lp = v2; bp = v1; hp = x - k * v1 - v2;
        return lp;
    }
    double bandNorm() const { return bp * k; }   // band pass with 0 dB at the centre
};

// a peaking (bell) band from the SVF: x + (A^2 - 1) * k * bp, gain in dB (an approximation of a bell, fine here)
struct Bell {
    Svf f; double amt = 0;
    void set(double fc, double Q, double db, double sr) { f.set(fc, Q, sr); amt = dbToGain(db) - 1.0; }
    void reset() { f.reset(); }
    double tick(double x) { f.tick(x); return x + amt * f.bandNorm(); }
};

// PolyBLEP: the correction around a jump, t = phase in [0,1), dt = phase step
inline double blep(double t, double dt) {
    if (t < dt) { t /= dt; return t + t - t * t - 1.0; }
    if (t > 1.0 - dt) { t = (t - 1.0) / dt; return t * t + t + t + 1.0; }
    return 0.0;
}
// band-limited oscillator: saw, square (pulse with width), triangle (integrated square), sine
struct Osc {
    enum Wave { Saw, Square, Triangle, Sine };
    double ph = 0, dt = 0, tri = 0, width = 0.5;
    void setFreq(double f, double sr) { dt = clamp(f / sr, 0.0, 0.45); }
    double tick(Wave w) {
        double y;
        const double t = ph;
        switch (w) {
            case Saw: y = 2.0 * t - 1.0 - blep(t, dt); break;
            case Square: case Triangle: {
                double t2 = t + (1.0 - width); if (t2 >= 1.0) t2 -= 1.0;
                y = (t < width ? 1.0 : -1.0) + blep(t, dt) - blep(t2, dt);
                if (w == Triangle) { tri = flush(dt * y * 4.0 + (1.0 - 0.0025) * tri); y = tri; }
                break;
            }
            default: y = std::sin(TAU * t); break;
        }
        ph += dt; if (ph >= 1.0) ph -= 1.0;
        return y;
    }
};

// a gain that follows its target in about `ms` milliseconds (one pole): settings move without clicks
struct Smooth {
    double v = 0, t = 0, c = 0;
    void init(double ms, double sr) { c = std::exp(-1.0 / (ms * 0.001 * sr)); }
    void snap(double x) { v = t = x; }
    double tick() { v = t + (v - t) * c; return v; }
};

// envelope of the drum sounds: linear up to `peak` in `att` s, then exponential down to `floor` at `dec` s, then
// done. Extra stages (the clap's bursts) are made by restarting it.
struct ExpEnv {
    double v = 0, up = 0, mul = 1, peak = 0, floorV = 0.0008; long n = 0, nAtt = 1, nEnd = 0; bool on = false;
    void start(double pk, double att, double dec, double sr, double fl = 0.0008) {
        peak = pk; floorV = fl; nAtt = std::max(1L, (long)std::lround(att * sr)); nEnd = std::max(nAtt + 1, (long)std::lround(dec * sr));
        up = pk / (double)nAtt; v = 0; n = 0; on = true;
        mul = std::pow(fl / std::max(1e-9, pk), 1.0 / (double)(nEnd - nAtt));
    }
    // from where it is now, down to `to` in `sec`
    void fall(double from, double to, double sec, double sr) {
        v = from; peak = from; nAtt = 0; n = 0; nEnd = std::max(1L, (long)std::lround(sec * sr)); floorV = to;
        mul = std::pow(std::max(1e-9, to) / std::max(1e-9, from), 1.0 / (double)nEnd); on = true;
    }
    double tick() {
        if (!on) return 0;
        if (n < nAtt) v += up; else v *= mul;
        if (++n >= nEnd) { on = false; double e = v; v = 0; return e; }
        return v;
    }
};

// equal-power pan of a mono sound, p in [-1, 1]
inline void panGains(double p, double& gl, double& gr) {
    const double x = (clamp(p, -1, 1) + 1) * 0.5;
    gl = std::cos(x * PI * 0.5); gr = std::sin(x * PI * 0.5);
}

}  // namespace dsp
}  // namespace inst
}  // namespace al
