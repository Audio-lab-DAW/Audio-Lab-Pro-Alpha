// task NB FX run 47: the analysis devices in the native engine: Loudness ('loud'), Spectrum ('spec'), Tuner ('tuner') and
// Meter ('measure'). The sound passes through untouched (output = input, bit for bit). Each device copies what passes into
// its own ring; the engine's meter thread (engine_main.cpp, ~60 lines a second) reads every ring of the playing project and
// sends, per device (by the page's device id, p._nbid):
//   - Loudness and Meter: the readings the page's 'al-meter' worklet posts every 100 ms (M, S, I, LRA, true peaks, peaks,
//     correlation, goniometer points; the Meter's extended ones too: block true peaks, mean squares, waveform min/max), so
//     the page's device code draws them unchanged (page-nb.js, block 'task NB FX run 47');
//   - Spectrum, Tuner and Meter: the samples (16-bit, as the master's), which the page's analysers answer from.
// Written fresh from the page's Met worklet (BS.1770-5 K-weighting, 400 ms / 3 s windows on 100 ms hops, gated integrated
// loudness and LRA from 0.1 LU histograms, true peak with the Annex 2 interpolator). The device thread only copies; it never
// waits or allocates. An export's graph has no taps (RenderContext::taps false): nothing is measured there, the sound is the
// same. A device with no id (an old page) measures nothing and still passes the sound.
#pragma once
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <memory>
#include <mutex>
#include <string>
#include <vector>
#include "device.h"

namespace al {
namespace tap {

enum Kind { LOUD = 1, SPEC = 2, TUNER = 3, MEASURE = 4 };

// what one device hands the meter thread: its id, kind and the frames that passed (single writer: the thread rendering it)
struct Ring {
    static constexpr size_t N = 65536;   // 1.4 s at 48 kHz: the meter thread reads every ~17 ms (250 ms while quiet)
    std::string id; int kind = 0;
    std::vector<float> L = std::vector<float>(N), R = std::vector<float>(N);
    std::atomic<uint64_t> w{0};
};
struct Registry {
    std::mutex m;
    std::vector<std::weak_ptr<Ring>> list;   // newest last: while a project loads, its devices replace the playing ones by id
    std::vector<std::string> resets;   // ids whose integrated readings start again (the page's Reset buttons)
};
inline Registry& registry() { static Registry r; return r; }

struct Tap : Processor {
    RenderContext& c; const int kind; std::shared_ptr<Ring> ring;
    Tap(RenderContext& cx, int k) : c(cx), kind(k) {}
    void ready() override {   // on the loading thread, once the settings are in
        if (!c.taps || ring) return;
        const JValue& id = p.at("_nbid");
        if (id.t != JValue::String || id.s.empty()) return;
        ring = std::make_shared<Ring>(); ring->id = id.s; ring->kind = kind;
        Registry& g = registry(); std::lock_guard<std::mutex> l(g.m);
        for (auto it = g.list.begin(); it != g.list.end();) { if (it->expired()) it = g.list.erase(it); else ++it; }
        g.list.push_back(ring);
    }
    void process(const float* L, const float* R, float* oL, float* oR, int n) override {
        if (oL != L) std::memcpy(oL, L, sizeof(float) * (size_t)n);
        if (oR != R) std::memcpy(oR, R, sizeof(float) * (size_t)n);
        if (!ring) return;
        Ring& r = *ring; uint64_t w = r.w.load(std::memory_order_relaxed);
        for (int i = 0; i < n; i++) { const size_t k = (size_t)(w + i) & (Ring::N - 1); r.L[k] = L[i]; r.R[k] = R[i]; }
        r.w.store(w + (uint64_t)n, std::memory_order_release);
    }
    void flushTiny() override {}
    bool runsOnSilence() const override { return true; }   // the page's meter worklet runs on silence too: readings fall
};
struct Loud : Tap { explicit Loud(RenderContext& c) : Tap(c, LOUD) {} };
struct Spec : Tap { explicit Spec(RenderContext& c) : Tap(c, SPEC) {} };
struct Tuner : Tap { explicit Tuner(RenderContext& c) : Tap(c, TUNER) {} };
struct Measure : Tap { explicit Measure(RenderContext& c) : Tap(c, MEASURE) {} };

// ---- the readings (meter thread only) ----
// ITU-R BS.1770-5 Annex 2: 4x oversampling with the 48-tap interpolator (12 taps per phase), the coefficients as printed there
static const double TPH[48] = {0.001708984375, 0.010986328125, -0.0196533203125, 0.033203125, -0.0594482421875, 0.1373291015625, 0.97216796875, -0.102294921875, 0.047607421875, -0.026611328125, 0.014892578125, -0.00830078125,
    -0.0291748046875, 0.029296875, -0.0517578125, 0.089111328125, -0.16650390625, 0.465087890625, 0.77978515625, -0.2003173828125, 0.1015625, -0.0582275390625, 0.0330810546875, -0.0189208984375,
    -0.0189208984375, 0.0330810546875, -0.0582275390625, 0.1015625, -0.2003173828125, 0.77978515625, 0.465087890625, -0.16650390625, 0.089111328125, -0.0517578125, 0.029296875, -0.0291748046875,
    -0.00830078125, 0.014892578125, -0.026611328125, 0.047607421875, -0.102294921875, 0.97216796875, 0.1373291015625, -0.0594482421875, 0.033203125, -0.0196533203125, 0.010986328125, 0.001708984375};
inline double lgdb(double x) { return 20 * std::log10(std::max(1e-9, x)); }

struct Meter {
    double fs = 48000;
    double s1b[3], s1a[2], s2a[2]; double z[2][4] = {};
    int hop = 4800, ws = 480;
    double hs[32] = {}; int hn = 0, hw = 0; double sec = 0; int cnt = 0;
    std::vector<double> bH = std::vector<double>(760), bE = std::vector<double>(760), sH = std::vector<double>(760);
    double nS = 0, I = -70, LRA = 0; long n = 0;
    double tq[2][24] = {}; int tw = 0;
    double tpL = 0, tpR = 0, pkL = 0, pkR = 0, btL = 0, btR = 0, sLR = 0, sLL = 0, sRR = 0, qL = 0, qR = 0, dc = 0;
    float wv[20]; int wc = 0, wk = 0; float wmn = 0, wmx = 0;
    float gp[192]; int gc = 0, gs = 0;
    std::string out;   // the messages of this line, as JSON objects separated by commas

    void setRate(double r) {
        fs = r; const double pi = 3.14159265358979323846;
        double K = std::tan(pi * 1681.974450955533 / fs), Vh = std::pow(10.0, 3.999843853973347 / 20), Vb = std::pow(Vh, .4996667741545416), Q = .7071752369554196, a0 = 1 + K / Q + K * K;
        s1b[0] = (Vh + Vb * K / Q + K * K) / a0; s1b[1] = 2 * (K * K - Vh) / a0; s1b[2] = (Vh - Vb * K / Q + K * K) / a0; s1a[0] = 2 * (K * K - 1) / a0; s1a[1] = (1 - K / Q + K * K) / a0;
        K = std::tan(pi * 38.13547087602444 / fs); Q = .5003270373238773; a0 = 1 + K / Q + K * K; s2a[0] = 2 * (K * K - 1) / a0; s2a[1] = (1 - K / Q + K * K) / a0;
        hop = (int)std::lround(fs * .1); ws = std::max(1, (int)std::lround(hop / 10.0)); dc = std::exp(-1 / (.3 * fs));
        std::memset(z, 0, sizeof z); reset();
    }
    void reset() {
        std::memset(hs, 0, sizeof hs); hn = hw = 0; sec = 0; cnt = 0; std::fill(bH.begin(), bH.end(), 0.0); std::fill(bE.begin(), bE.end(), 0.0); std::fill(sH.begin(), sH.end(), 0.0);
        nS = 0; I = -70; LRA = 0; n = 0; tpL = tpR = pkL = pkR = btL = btR = 0; sLR = sLL = sRR = 0; qL = qR = 0; wc = wk = 0; wmn = wmx = 0; gc = gs = 0;
    }
    inline double kw(int ch, double x) {
        double* q = z[ch];
        double y = x - s1a[0] * q[0] - s1a[1] * q[1]; double o = s1b[0] * y + s1b[1] * q[0] + s1b[2] * q[1]; q[1] = q[0]; q[0] = y;
        y = o - s2a[0] * q[2] - s2a[1] * q[3]; o = y - 2 * q[2] + q[3]; q[3] = q[2]; q[2] = y; return o;
    }
    static inline double tpx(const double* q, int w) {
        double m = std::fabs(q[w + 6]);
        for (int p = 0; p < 48; p += 12) { double s = 0; for (int k = 0; k < 12; k++) s += TPH[p + k] * q[w + 11 - k]; s = std::fabs(s); if (s > m) m = s; }
        return m;
    }
    void push(float lf, float rf) {
        const double l = lf, r = rf;
        const double kl = kw(0, l), kr = kw(1, r); sec += kl * kl + kr * kr; cnt++;
        tq[0][tw] = tq[0][tw + 12] = l; tq[1][tw] = tq[1][tw + 12] = r; tw = tw == 11 ? 0 : tw + 1;
        const double tl = tpx(tq[0], tw), tr = tpx(tq[1], tw);
        if (tl > btL) btL = tl; if (tr > btR) btR = tr; if (tl > tpL) tpL = tl; if (tr > tpR) tpR = tr;
        pkL = std::max(pkL, std::fabs(l)); pkR = std::max(pkR, std::fabs(r));
        sLR = sLR * dc + l * r * (1 - dc); sLL = sLL * dc + l * l * (1 - dc); sRR = sRR * dc + r * r * (1 - dc);
        qL += l * l; qR += r * r;
        const float lo = lf < rf ? lf : rf, hi = lf < rf ? rf : lf; if (lo < wmn) wmn = lo; if (hi > wmx) wmx = hi;
        if (++wk >= ws) { wk = 0; if (wc < 10) { wv[wc * 2] = wmn; wv[wc * 2 + 1] = wmx; wc++; } wmn = 0; wmx = 0; }
        if (++gs >= 250 && gc < 96) { gs = 0; gp[gc * 2] = lf; gp[gc * 2 + 1] = rf; gc++; }
        if (cnt >= hop) { hs[hw] = sec / cnt; hw = (hw + 1) & 31; if (hn < 32) hn++; sec = 0; cnt = 0; tick(); }
    }
    static std::string num(double v, int d = 2) {
        if (!std::isfinite(v)) return "0";
        char b[32]; snprintf(b, sizeof b, "%.*f", d, v);
        std::string s = b; if (s.find('.') != std::string::npos) { while (s.back() == '0') s.pop_back(); if (s.back() == '.') s.pop_back(); }
        return s == "-0" ? "0" : s;
    }
    void tick() {
        auto LU = [](double e) { return e > 0 ? -.691 + 10 * std::log10(e) : -90.0; };
        auto avg = [&](int k) { double s = 0; for (int i = 1; i <= k; i++) s += hs[(hw - i + 32) & 31]; return s / k; };
        auto bin = [](double v) { return std::min(759, std::max(0, (int)std::lround((v + 70) * 10))); };
        double M = -90, S = -90;
        if (hn >= 4) { const double e = avg(4); M = LU(e); if (M > -70) { const int k = bin(M); bH[k]++; bE[k] += e; } }
        if (hn >= 30) { S = LU(avg(30)); if (S > -70) { sH[bin(S)]++; nS++; } }
        if (++n % 5 == 0) {
            double cN = 0, e = 0; for (int k = 0; k < 760; k++) { cN += bH[k]; e += bE[k]; }
            if (cN > 0) { const double th = LU(e / cN) - 10; const int k0 = bin(th); double n2 = 0, e2 = 0; for (int k = k0; k < 760; k++) { n2 += bH[k]; e2 += bE[k]; } I = n2 > 0 ? LU(e2 / n2) : -70; }
            if (nS > 10) {
                double w = 0; for (int k = 0; k < 760; k++) w += sH[k] * std::pow(10.0, (k / 10.0 - 70) / 10);
                const double th = 10 * std::log10(w / nS) - 20; const int k0 = bin(th); double g = 0; for (int k = k0; k < 760; k++) g += sH[k];
                if (g > 2) { double c2 = 0; int lo = -1, hi = -1; for (int k = k0; k < 760; k++) { c2 += sH[k]; if (lo < 0 && c2 > g * .1) lo = k; if (hi < 0 && c2 > g * .95) { hi = k; break; } } if (lo >= 0 && hi >= 0) LRA = (hi - lo) / 10.0; }
            }
        }
        const double corr = sLR / std::sqrt(sLL * sRR + 1e-12);
        std::string m = "{\"M\":" + num(M) + ",\"S\":" + num(S) + ",\"I\":" + num(I) + ",\"LRA\":" + num(LRA) + ",\"tpL\":" + num(lgdb(tpL)) + ",\"tpR\":" + num(lgdb(tpR)) +
            ",\"pkL\":" + num(lgdb(pkL)) + ",\"pkR\":" + num(lgdb(pkR)) + ",\"corr\":" + num(corr, 3) + ",\"btL\":" + num(lgdb(btL)) + ",\"btR\":" + num(lgdb(btR)) +
            ",\"msL\":" + num(qL / hop, 9) + ",\"msR\":" + num(qR / hop, 9) + ",\"pts\":[";
        for (int i = 0; i < gc * 2; i++) m += (i ? "," : "") + num(gp[i], 3);
        m += "],\"wv\":[";
        for (int i = 0; i < wc * 2; i++) m += (i ? "," : "") + num(wv[i], 4);
        m += "]}";
        if (!out.empty()) out += ",";
        out += m;
        pkL = pkR = btL = btR = 0; gc = 0; qL = qR = 0; wc = 0; wk = 0;
    }
};

}  // namespace tap
}  // namespace al
