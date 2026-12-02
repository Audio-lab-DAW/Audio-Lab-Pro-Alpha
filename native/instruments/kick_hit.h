// The Kick designer's hit, second version (task NB, port of lane L's SND-8a and SND-8b, v0.485 and v0.491).
// What changed from the first port (engine/core/inst_kick.h, kept for alnodes):
//   - the body and the clicks are made at 4x the rate and brought down by two IIR halfband stages (the same
//     all-pass pairs as the app's DSP kit: HB2 then HB4), so a hard-driven chirp does not fold back (no fizz);
//   - the drive is tanh through first-order ADAA (antiderivative log cosh) at 4x, the same law: gain 1 + drive x 14
//     over tanh(gain);
//   - a fifth click, "zap" (a short FM chirp), and the noise clicks keep their old corner frequencies at 4x;
//   - free-drawn curves (B4): "pc" pitch in semitones over seconds (relative to the set pitch, so Tune moves the whole
//     curve) and "ac" level over the hit's length (0..1); either replaces the dots' curve when it has 2 points or more;
//   - the level is set by the body after 6 ms (.95 of its peak); a band-limited first millisecond above .9 is rounded
//     off softly instead of making the whole kick quieter.
// Written for the native engine after the app's recipe; it sounds the same way, it is not matched sample for sample.
#pragma once
#include <algorithm>
#include <cmath>
#include <string>
#include <utility>
#include <vector>

namespace al {
namespace kick2 {

using Curve = std::vector<std::pair<double, double>>;   // (x, y), x rising

struct Params {
    double tune = 33, start = 2400, sweep = 0.045, bend = 82, len = 0.17, tail = 34, click = 55, drive = 12;
    std::string ctype = "tick";
    Curve pc, ac;
};

inline bool curveOk(const Curve& c) { return c.size() >= 2; }
inline double curveAt(const Curve& a, double x) {   // linear between points, flat outside
    const size_t n = a.size();
    if (x <= a[0].first) return a[0].second;
    if (x >= a[n - 1].first) return a[n - 1].second;
    size_t lo = 0, hi = n - 1;
    while (hi - lo > 1) { const size_t m = (lo + hi) >> 1; if (a[m].first > x) hi = m; else lo = m; }
    return a[lo].second + (a[hi].second - a[lo].second) * (x - a[lo].first) / std::max(1e-9, a[hi].first - a[lo].first);
}

// one chain of first-order all-pass sections at the low rate: y = c (x - y1) + x1
struct APChain {
    std::vector<double> c, x, y;
    explicit APChain(std::vector<double> co = {}) : c(std::move(co)), x(c.size(), 0), y(c.size(), 0) {}
    double tick(double v) {
        for (size_t i = 0; i < c.size(); i++) { const double o = c[i] * (v - y[i]) + x[i]; x[i] = v; y[i] = o; v = o; }
        return v;
    }
};
struct Half {
    APChain a0, a1;
    explicit Half(const std::vector<double>& co) {
        std::vector<double> e, o;
        for (size_t i = 0; i < co.size(); i++) (i & 1 ? o : e).push_back(co[i]);
        a0 = APChain(e); a1 = APChain(o);
    }
    double down(double a, double b) { return 0.5 * (a0.tick(b) + a1.tick(a)); }   // a = the earlier of the pair
};
inline const std::vector<double>& hb2() {   // 12 coefficients, flat to 20 kHz at 44.1 kHz, about -130 dB stop band
    static const std::vector<double> v = {0.024632766055914156, 0.0939079931803703, 0.19572860180114765, 0.3147561373767702,
        0.43678913138537423, 0.5515004677868941, 0.6531485656966076, 0.7399029427099999, 0.8126528761623639, 0.873903643889726,
        0.9270206247169374, 0.9758592958305158};
    return v;
}
inline const std::vector<double>& hb4() {   // 6 coefficients, the 4x to 2x stage
    static const std::vector<double> v = {0.03262941871683486, 0.12509227548391386, 0.26416656094596896, 0.4360438734971898,
        0.6339747877375774, 0.8647170642539785};
    return v;
}
struct Down4 {
    Half d2{hb4()}, d1{hb2()};
    double down(const double* o) { const double a = d2.down(o[0], o[1]), b = d2.down(o[2], o[3]); return d1.down(a, b); }
    void flush() {   // denormals out of the all-pass states (the tail decays towards zero)
        for (APChain* c : {&d2.a0, &d2.a1, &d1.a0, &d1.a1})
            for (size_t i = 0; i < c->x.size(); i++) { if (std::fabs(c->x[i]) < 1e-30) c->x[i] = 0; if (std::fabs(c->y[i]) < 1e-30) c->y[i] = 0; }
    }
};
struct AdaaTanh {
    double x1 = 0, F1 = 0;
    static double F(double x) {   // log cosh x; the log1p term is under 1e-17 past |x| = 20
        const double a = std::fabs(x);
        return a > 20 ? a - 0.6931471805599453 : a + std::log(1 + std::exp(-2 * a)) - 0.6931471805599453;   // log, not log1p: faster, the error stays under 1e-16
    }
    double tick(double x) {
        const double d = x - x1, Fx = F(x);
        const double y = (d > 1e-5 || d < -1e-5) ? (Fx - F1) / d : std::tanh(0.5 * (x + x1));
        x1 = x; F1 = Fx;
        return y;
    }
};

inline double hz(double n) { return 440 * std::pow(2.0, (n - 69) / 12); }

// the hit at rate sr, transposed by tr semitones (key tracking); mono
inline std::vector<float> render(const Params& I, double sr, double tr = 0) {
    const int OS = 4;
    const double S = sr * OS, TAU = 2 * 3.141592653589793;
    const size_t n1 = (size_t)std::ceil(I.len * sr) + 8, n = n1 * OS;
    std::vector<double> d(n, 0.0);
    const double fE = hz(I.tune + tr), fS = std::max(fE * 1.02, I.start * std::pow(2.0, tr / 12)), lE = std::log(fE), lS = std::log(fS);
    const double cp = 1 + I.bend / 100 * 5, att = .0005, hold = I.len * (.04 + .22 * I.tail / 100), tp = 2.8 - 2.4 * I.tail / 100,
                 fade = std::min(.006, I.len * .05);
    const bool PC = curveOk(I.pc), AC = curveOk(I.ac);
    // pitch and level are smooth: worked out once per output frame and drawn straight between (cost: one sin per
    // inner sample), so a long hit renders in a few ms when a knob moves while it sounds
    auto fa = [&](double t, double& f, double& a) {
        const double x = std::min(1.0, t / I.sweep);
        f = PC ? fE * std::pow(2.0, curveAt(I.pc, t) / 12) : (x >= 1 ? fE : std::exp(lE + (lS - lE) * std::pow(1 - x, cp)));
        a = t < att ? t / att : 1;
        const double y = std::min(1.0, std::max(0.0, (t - hold) / std::max(1e-4, I.len - hold)));
        a *= AC ? std::max(0.0, curveAt(I.ac, t / I.len)) : (y <= 0 ? 1 : std::pow(1 - y, tp));
        if (t > I.len - fade) a *= std::max(0.0, (I.len - t) / fade);
    };
    // the phase turns by a fixed step within each output frame (a rotating pair, two trig calls per frame), then
    // re-anchored on the running phase so no error builds up
    double ph = 0, f0, a0, f1, a1;
    fa(0, f0, a0);
    for (size_t i1 = 0; i1 < n1; i1++) {
        fa((double)(i1 + 1) * OS / S, f1, a1);
        const double w = TAU * f0 / S, cw = std::cos(w), sw = std::sin(w);
        double sn = std::sin(ph), cs = std::cos(ph);
        for (int j = 0; j < OS; j++) {
            const double u = (double)j / OS, a = a0 + (a1 - a0) * u;
            const double s2 = sn * cw + cs * sw, c2 = cs * cw - sn * sw;   // the phase one inner sample on
            sn = s2; cs = c2;
            d[i1 * OS + j] = sn * a;
        }
        ph += OS * w;
        if (ph > TAU) ph = std::fmod(ph, TAU);
        f0 = f1; a0 = a1;
    }
    // the click layer at 4x: one-pole high passes at 585 / 1560 / 210 Hz and a 4.2 kHz low pass, as before
    const double cl = I.click / 100 * .9;
    const std::string ct = I.ctype.empty() ? std::string("tick") : I.ctype;
    if (cl > 0 && ct != "off") {
        double xp = 0, yp = 0, lp = 0, zp = 0;
        const size_t m = std::min(n, (size_t)std::ceil(S * .06));
        unsigned seed = 12345;
        auto rnd = [&]() { seed = (seed * 1103515245u + 12345u) & 0x7fffffffu; return ((double)seed / 0x3fffffff - 1) * 2; };
        auto hpA = [&](double fc) { return std::exp(-TAU * fc / S); };
        const double lpA = 1 - std::exp(-TAU * 4200 / S), aT = hpA(585), aS = hpA(1560), aN = hpA(210);
        for (size_t i = 0; i < m; i++) {
            const double t = (double)i / S, nz = rnd();
            double s = 0;
            if (ct == "tick") { yp = aT * (yp + nz - xp); xp = nz; s = std::sin(TAU * 3400 * t) * std::exp(-t / .0012) * .9 + yp * std::exp(-t / .0018) * .6; }
            else if (ct == "snap") { yp = aS * (yp + nz - xp); xp = nz; lp += lpA * (yp - lp); s = lp * std::exp(-t / .007) * 1.4; }
            else if (ct == "knock") { s = std::sin(TAU * (260 - 1200 * t) * t) * std::exp(-t / .018) * .9; }
            else if (ct == "zap") { const double f0 = 420 + 3200 * std::exp(-t / .004); zp += TAU * f0 / S; s = std::sin(zp + 2.6 * std::exp(-t / .005) * std::sin(zp * 2.3)) * std::exp(-t / .0065) * .85; }
            else { yp = aN * (yp + nz - xp); xp = nz; s = yp * std::exp(-t / .012) * .5; }
            d[i] += s * cl;
        }
    }
    // the drive (ADAA tanh at 4x), then down to sr
    const double g = 1 + I.drive / 100 * 14, tg = std::tanh(g);
    AdaaTanh ad; Down4 os;
    std::vector<float> out(n1);
    const size_t b6 = std::min(n1 - 1, (size_t)std::floor(sr * .006));
    double pk = 0, o4[4];
    for (size_t i = 0; i < n1; i++) {
        for (int j = 0; j < 4; j++) o4[j] = ad.tick(d[i * 4 + j] * g) / tg;
        const double y = os.down(o4);
        out[i] = (float)y;
        if (i >= b6 && std::fabs(y) > pk) pk = std::fabs(y);
        if ((i & 2047) == 2047) os.flush();
    }
    const double nm = pk > 0 ? .95 / pk : 1;
    for (size_t i = 0; i < n1; i++) {
        double y = out[i] * nm;
        const double q = std::fabs(y);
        if (q > .9) { const double r = .9 + .1 * std::tanh((q - .9) / .1); y = y < 0 ? -r : r; }
        if (!std::isfinite(y)) y = 0;
        out[i] = (float)y;
    }
    return out;
}

}  // namespace kick2
}  // namespace al
