// The Pro EQ ('eq', mkEQ2 in index.html) on the engine core's interface (task NB-N3e; SND-4 port, task NB run 34).
//
// Since SND-4 (v0.449, lane L) every band stage is a matched second-order filter (sndEqCore in index.html): the
// analog bell, shelf or cut with its poles matched (e^(sT)) and the magnitude matched at DC, at the centre and at
// Nyquist, so a 12 to 18 kHz bell no longer droops; pass filters are true Butterworth stages (the handle is the -3 dB
// point at 12, 24, 36 and 48 dB). Written fresh here in double precision (the user's N5/N6: it must work and sound
// good, no bit matching with the web version); a stage's coefficients glide over one block when they change.
//   stereo placement:  in -> [band stages ...] -> out gain
//   mid/side (any band placed on M or S): mid = (L + R) / 2, side = (L - R) / 2, each through its bands' stages,
//       L = mid + side, R = mid - side -> out gain
//   a band's stages: 1, a pass filter 1 per 12 dB/oct of slope, a tilt 2 shelves; a soloed band alone, as one
//   band-pass; bells and shelves at 0 dB are left out until they are first used (mkEQ2's `keep`), so the chain is
//   rebuilt only when its shape changes; at most 64 stages per chain (SNDEQ_N).
//   out gain = 10^((out + auto) / 20); auto (the 'auto' switch) from the stages' response at 48 points.
// The dynamic bands' gain moves from a timer in live play in the web engine and is not ported yet.
#pragma once
#include <memory>
#include <algorithm>
#include <cmath>
#include <set>
#include <string>
#include <vector>
#include "../../dsp/al_mix.h"
#include "device.h"

namespace al {
namespace eq {

struct Band { bool on = false, dyn = false, solo = false; std::string t, pl; double f = 1000, g = 0, q = 1, sl = 12; };
// one matched stage: type t (0 peaking, 1 lowshelf, 2 highshelf, 3 lowpass, 4 highpass, 5 bandpass, 6 notch, 7 allpass)
struct Matched {
    double c[5] = {1, 0, 0, 0, 0};   // b0 b1 b2 a1 a2 (a0 = 1)
    double nt[5] = {1, 0, 0, 0, 0};
    double kt = -1, kf = 0, kg = 0, kq = 0;
    double z[2][2] = {{0, 0}, {0, 0}};
    bool fresh = true, ramp = false;

    static void coef(int t, double fs, double f, double q, double g, double* o) {
        const double PI = 3.14159265358979323846;
        f = std::min(std::max(f, 5.0), fs * .49); q = std::max(q, .05);
        const double W = 2 * PI * f / fs, A = std::pow(10.0, (t <= 2 ? g : 0) / 40);
        double n2, n1, n0, d2, d1, d0;
        switch (t) {
            case 1: { const double r = std::sqrt(A) / .70710678118654752; n2 = A; n1 = A * r; n0 = A * A; d2 = A; d1 = r; d0 = 1; break; }
            case 2: { const double r = std::sqrt(A) / .70710678118654752; n2 = A * A; n1 = A * r; n0 = A; d2 = 1; d1 = r; d0 = A; break; }
            case 3: n2 = 0; n1 = 0; n0 = 1; d2 = 1; d1 = 1 / q; d0 = 1; break;
            case 4: n2 = 1; n1 = 0; n0 = 0; d2 = 1; d1 = 1 / q; d0 = 1; break;
            case 5: n2 = 0; n1 = 1 / q; n0 = 0; d2 = 1; d1 = 1 / q; d0 = 1; break;
            case 6: n2 = 1; n1 = 0; n0 = 1; d2 = 1; d1 = 1 / q; d0 = 1; break;
            case 7: n2 = 1; n1 = -1 / q; n0 = 1; d2 = 1; d1 = 1 / q; d0 = 1; break;
            default: n2 = 1; n1 = A / q; n0 = 1; d2 = 1; d1 = 1 / (A * q); d0 = 1;
        }
        const double wp = std::sqrt(d0 / d2), zz = d1 / (2 * std::sqrt(d0 * d2)), th = wp * W;
        double a1, a2;
        if (zz < 1) { const double e = std::exp(-zz * th); a1 = -2 * e * std::cos(th * std::sqrt(1 - zz * zz)); a2 = e * e; }
        else { const double sq = std::sqrt(zz * zz - 1), r1 = std::exp(-th * (zz - sq)), r2 = std::exp(-th * (zz + sq)); a1 = -(r1 + r2); a2 = r1 * r2; }
        auto mag2 = [&](double w) { const double w2 = w * w, nr = n0 - n2 * w2, ni = n1 * w, dr = d0 - d2 * w2, di = d1 * w; return (nr * nr + ni * ni) / (dr * dr + di * di); };
        const double M0 = mag2(0), M1 = mag2(1), M2 = mag2(PI / W), Ad0 = (1 + a1 + a2) * (1 + a1 + a2), Ad1 = (1 - a1 + a2) * (1 - a1 + a2), Ad2 = -4 * a2;
        const double sn = std::sin(W / 2), p1 = sn * sn, p0 = 1 - p1, p2 = 4 * p0 * p1, Dw = Ad0 * p0 + Ad1 * p1 + Ad2 * p2;
        const double A0 = M0 * Ad0, A1 = M2 * Ad1, A2 = (M1 * Dw - A0 * p0 - A1 * p1) / p2;
        const double R0 = std::sqrt(A0 > 0 ? A0 : 0), R1 = std::sqrt(A1 > 0 ? A1 : 0), S = (R0 + R1) / 2, disc = S * S + A2, c0 = (S + std::sqrt(disc > 0 ? disc : 0)) / 2;
        o[0] = c0; o[1] = (R0 - R1) / 2; o[2] = S - c0; o[3] = a1; o[4] = a2;
    }
    // Butterworth stage k (0-based) of n biquads (order 2n): its Q, the highest last
    static double butter(int k, int n) { return 1 / (2 * std::cos(3.14159265358979323846 * (2 * k + 1) / (4 * n))); }

    void set(int t, double fs, double f, double q, double g) {
        if (t == kt && f == kf && g == kg && q == kq) return;
        kt = t; kf = f; kg = g; kq = q;
        coef(t, fs, f, q, g, nt);
        if (fresh) { std::copy(nt, nt + 5, c); fresh = false; ramp = false; } else ramp = true;
    }
    double mag(double fs, double fr) const {   // linear magnitude of the target coefficients
        const double w = 2 * 3.14159265358979323846 * fr / fs, c1 = std::cos(w), s1 = std::sin(w), c2 = std::cos(2 * w), s2 = std::sin(2 * w);
        const double nr = nt[0] + nt[1] * c1 + nt[2] * c2, ni = -(nt[1] * s1 + nt[2] * s2), dr = 1 + nt[3] * c1 + nt[4] * c2, di = -(nt[3] * s1 + nt[4] * s2);
        return std::sqrt((nr * nr + ni * ni) / (dr * dr + di * di));
    }
    // in place on y[0..chans), n samples; a change of coefficients glides over the block (no click)
    void run(float* const* y, int chans, int n) {
        double d[5] = {0, 0, 0, 0, 0};
        if (ramp) for (int m = 0; m < 5; m++) d[m] = (nt[m] - c[m]) / n;
        for (int ch = 0; ch < chans; ch++) {
            double z1 = z[ch][0], z2 = z[ch][1], b0 = c[0], b1 = c[1], b2 = c[2], a1 = c[3], a2 = c[4];
            float* v = y[ch];
            for (int j = 0; j < n; j++) {
                if (ramp) { b0 += d[0]; b1 += d[1]; b2 += d[2]; a1 += d[3]; a2 += d[4]; }
                const double x = v[j], o = b0 * x + z1;
                z1 = b1 * x - a1 * o + z2; z2 = b2 * x - a2 * o;
                v[j] = (float)o;
            }
            if (!(z1 > -1e30 && z1 < 1e30) || !(z2 > -1e30 && z2 < 1e30)) z1 = z2 = 0;   // NaN or runaway: start clean
            if (z1 < 1e-30 && z1 > -1e-30) z1 = 0;
            if (z2 < 1e-30 && z2 > -1e-30) z2 = 0;
            z[ch][0] = z1; z[ch][1] = z2;
        }
        if (ramp) { std::copy(nt, nt + 5, c); ramp = false; }
    }
};
struct Stage { int bi, k, n; char ch; std::unique_ptr<Matched> q; };

inline double jnum(const JValue& x) { return Params::toNumber(x); }

struct ProEQ : Processor {
    double sr;
    std::vector<Band> bands;
    std::set<int> keep;
    std::string sig;
    bool ms = false;
    std::vector<Stage> stages;
    float outGain = 1.f;
    double autoDb = 0;
    explicit ProEQ(RenderContext& ctx) : sr(ctx.sampleRate) {}
    bool worklet() const override { return false; }

    static bool has(const std::string& s, const char* sub) { return s.find(sub) != std::string::npos; }
    static bool isPass(const std::string& t) { return has(t, "pass") && t != "bandpass"; }                 // /pass/.test(t)&&t!=='bandpass'
    static bool isShelfPeak(const std::string& t) { return has(t, "shelf") || has(t, "peak"); }            // /shelf|peak/
    static bool isShelfPeakTilt(const std::string& t) { return isShelfPeak(t) || has(t, "tilt"); }
    static int stagesOf(const Band& b) {                                                                  // eqStages
        if (b.t == "tilt") return 2;
        if (isPass(b.t)) return std::max(1, (int)js::round((b.sl ? b.sl : 12) / 12)); // Math.max(1,Math.round((b.sl||12)/12))
        return 1;
    }
    static bool idle(const Band& b) { return isShelfPeakTilt(b.t) && !b.dyn && js::abs(b.g ? b.g : 0) < 1e-4; }  // eqIdle (UI.eqAll off)

    void readBands() {
        bands.clear();
        const JValue& a = p.at("bands");
        for (const JValue& x : a.a) {
            Band b;
            b.on = Params::truthy(x["on"]); b.dyn = Params::truthy(x["dyn"]); b.solo = Params::truthy(x["solo"]);
            b.t = x["t"].t == JValue::String ? x["t"].s : "";
            b.pl = Params::truthy(x["pl"]) && x["pl"].t == JValue::String ? x["pl"].s : "st";                     // b.pl||'st'
            const JValue& sl = x["sl"]; b.sl = Params::truthy(sl) ? jnum(sl) : 12;                                // b.sl||12
            // if(!isFinite(b.f))b.f=1000; if(!isFinite(b.g))b.g=0; if(!isFinite(b.q)||b.q<=0)b.q=1
            b.f = jnum(x["f"]); if (!std::isfinite(b.f)) b.f = 1000;
            b.g = jnum(x["g"]); if (!std::isfinite(b.g)) b.g = 0;
            b.q = jnum(x["q"]); if (!std::isfinite(b.q) || b.q <= 0) b.q = 1;
            bands.push_back(b);
        }
    }
    int soloIndex() const { for (size_t i = 0; i < bands.size(); i++) if (bands[i].on && bands[i].solo) return (int)i; return -1; }

    void build() {
        stages.clear();
        const int solo = soloIndex();
        std::vector<int> act;
        for (size_t i = 0; i < bands.size(); i++) {
            const Band& b = bands[i];
            if (b.on && (solo < 0 || (int)i == solo) && (solo == (int)i || !idle(b) || keep.count((int)i))) act.push_back((int)i);
        }
        ms = false;
        for (int i : act) if (bands[i].pl != "st") ms = true;
        auto chain = [&](char ch) {
            for (int i : act) {
                const Band& b = bands[i];
                const char pl = b.pl == "m" ? 'm' : b.pl == "s" ? 's' : (b.pl == "st" ? 't' : '?');
                if (ms && ch != 't' && pl != 't' && pl != ch) continue;
                const int n = solo == i ? 1 : stagesOf(b);
                for (int k = 0; k < n; k++) {
                    if ((int)std::count_if(stages.begin(), stages.end(), [&](const Stage& x) { return x.ch == ch; }) >= 64) break;
                    stages.push_back(Stage{i, k, n, ch, std::unique_ptr<Matched>(new Matched())});
                }
            }
        };
        if (!ms) chain('t'); else { chain('m'); chain('s'); }
    }

    void apply() {
        readBands();
        for (size_t i = 0; i < bands.size(); i++) if (bands[i].on && !idle(bands[i])) keep.insert((int)i);
        std::string s;
        for (size_t i = 0; i < bands.size(); i++) {
            const Band& b = bands[i];
            s += (b.on ? "1" : "0") + b.t + "|" + std::to_string(b.sl) + "|" + b.pl + (b.dyn ? "D" : "d") + (b.solo ? "S" : "s") + (keep.count((int)i) ? "K" : "k") + ";";
        }
        if (s != sig) { sig = s; build(); }
        const double ny = sr / 2 - 60, gs = p.nnNum("gs", 100) / 100;
        const int solo = soloIndex();
        static const char* TN[] = {"peaking", "lowshelf", "highshelf", "lowpass", "highpass", "bandpass", "notch", "allpass"};
        for (Stage& st : stages) {
            const Band& b = bands[st.bi];
            Matched& q = *st.q;
            const double fr = js::max(10, js::min(ny, b.f));
            if (solo == st.bi) { q.set(5, sr, fr, js::max(.4, b.q), 0); continue; }
            const double gg = b.g * gs;                                                        // + the dynamic band's move: live only
            if (b.t == "tilt") { q.set(st.k ? 2 : 1, sr, fr, .5, st.k ? gg / 2 : -gg / 2); continue; }
            int t = -1;
            for (int m = 0; m < 8; m++) if (b.t == TN[m]) t = m;
            if (t < 0) t = q.kt >= 0 ? (int)q.kt : 0;     // an unknown type keeps the old one
            const double qq = isPass(b.t) ? Matched::butter(st.k, st.n) * (st.k == st.n - 1 ? js::max(.3, b.q) / .70710678 : 1) : js::max(.1, b.q);
            q.set(t, sr, fr, qq, isShelfPeak(b.t) ? gg : 0);
        }
        double au = 0;
        if (Params::truthy(p.at("auto")) && !stages.empty()) {
            const int n = 48;
            double T[n];
            for (int k = 0; k < n; k++) T[k] = 1;
            for (Stage& st : stages) for (int k = 0; k < n; k++) T[k] *= st.q->mag(sr, 40 * js::pow(400, (double)k / (n - 1)));
            double sum = 0;
            for (int k = 0; k < n; k++) sum += 20 * js::log10(js::max(1e-4, T[k]));
            au = -sum / n;
        }
        autoDb = au;
        const JValue& o = p.at("out");
        outGain = (float)js::pow(10, ((Params::truthy(o) ? Params::toNumber(o) : 0) + au) / 20);   // (p.out||0)
    }

    bool built = false;
    void ensure() { if (!built) { built = true; apply(); } }
    void set(const JValue& np) override { Processor::set(np); built = true; apply(); }

    void runChain(char ch, const float* const* in, float* const* out, int chans, int n) {
        for (int c = 0; c < chans; c++) if (out[c] != in[c]) std::copy(in[c], in[c] + n, out[c]);
        for (Stage& st : stages) if (st.ch == ch) st.q->run(out, chans, n);
    }

    void process(const float* L, const float* R, float* oL, float* oR, int n) override {
        NodeFloatState fz;   // denormals flushed
        ensure();
        for (auto& v : buf_) if ((int)v.size() < n) v.resize(n);
        const int chans = monoIn ? 1 : 2;
        if (!ms) {
            const float* in[2] = {L, R};
            float* out[2] = {oL, oR};
            runChain('t', in, out, chans, n);
            monoOut = monoIn;
        } else {
            float *m = buf_[0].data(), *s = buf_[1].data(), *nr = buf_[2].data();
            // splitter: channel 1 of a mono input is silence
            // an input with two connections: the first copied, the second added (AudioChannel::SumFrom); a mono
            // input's splitter output 1 is silent and skipped
            for (int i = 0; i < n; i++) { float l = L[i], r = monoIn ? 0.f : R[i]; nr[i] = r; m[i] = l; if (!monoIn) m[i] += r; }
            gainFixed(.5f, m, m, n);
            gainFixed(-1.f, nr, nr, n);
            for (int i = 0; i < n; i++) { s[i] = L[i]; if (!monoIn) s[i] += nr[i]; }
            gainFixed(.5f, s, s, n);
            float *mo = buf_[3].data(), *so = buf_[4].data();
            const float* im[1] = {m}; float* om[1] = {mo}; runChain('m', im, om, 1, n);
            const float* is[1] = {s}; float* os[1] = {so}; runChain('s', is, os, 1, n);
            gainFixed(-1.f, so, nr, n);   // nS
            for (int i = 0; i < n; i++) { float a = mo[i]; a += so[i]; float b = mo[i]; b += nr[i]; oL[i] = a; oR[i] = b; }
            monoOut = false;
        }
        // GainNode at exactly 1 copies (measured: tiny values pass it untouched, where a multiply under the
        // flushing state would make them zero); any other value multiplies
        if (outGain != 1.f) { gainFixed(outGain, oL, oL, n); if (!monoOut) gainFixed(outGain, oR, oR, n); }
        if (monoOut) std::copy(oL, oL + n, oR);
    }
    void flushTiny() override {}
    std::vector<std::pair<std::string, double>> meters() const override { return {{"auto", autoDb}, {"stages", (double)stages.size()}}; }

private:
    std::vector<float> buf_[5];
};

}  // namespace eq
}  // namespace al
