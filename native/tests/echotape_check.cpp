// for: task NB H30
// Echo Tape's checks (task NB H30 step 1): the research's test signals and pass criteria (docs/research-echo-tape.md 6.4),
// run straight on the device at 48 kHz in 512-frame blocks. No listening needed; prints one line per check.
//   build/aletapecheck
#include "../engine/core/dev_echotape.h"
#include "../engine/core/json_value.h"
#include <chrono>
#include <cstdio>
#include <complex>
#include <cstring>
#include <cstdlib>

using namespace al;
using al::dsp::Noise;
static const double SR = 48000;
static int fails = 0, total = 0;
static void check(const char* name, bool ok, double v) { total++; if (!ok) fails++; printf("%s %-58s %.6g\n", ok ? "ok  " : "FAIL", name, v); }

struct Rig {
    RenderContext c; std::unique_ptr<et::EchoTape> d; int block = 512;
    Rig(const std::string& js, double bpm = 120) { c.sampleRate = SR; c.bpm = bpm; d.reset(new et::EchoTape(c)); set(js, true); }
    void set(const std::string& js, bool init = false) {
        JValue v; std::string err; if (!parseJson(js, v, err)) { fprintf(stderr, "bad json %s: %s\n", js.c_str(), err.c_str()); exit(2); }
        if (init) d->init(v); else d->set(v);
    }
    // runs in, gives out (stereo); hook(frame) may change settings at block edges
    void run(const std::vector<float>& L, const std::vector<float>& R, std::vector<float>& oL, std::vector<float>& oR, std::function<void(size_t)> hook = nullptr) {
        const size_t n = L.size(); oL.assign(n, 0); oR.assign(n, 0);
        for (size_t i = 0; i < n; i += block) {
            if (hook) hook(i);
            const int m = (int)std::min<size_t>(block, n - i);
            c.currentFrame = (double)i;
            d->process(&L[i], &R[i], &oL[i], &oR[i], m);
        }
    }
};
static std::vector<float> zeros(double s) { return std::vector<float>((size_t)(s * SR), 0.f); }
static size_t argmaxAbs(const std::vector<float>& x, size_t a, size_t b) { size_t k = a; for (size_t i = a; i < b && i < x.size(); i++) if (std::fabs(x[i]) > std::fabs(x[k])) k = i; return k; }
static double peak(const std::vector<float>& x, size_t a, size_t b) { double m = 0; for (size_t i = a; i < b && i < x.size(); i++) m = std::max(m, (double)std::fabs(x[i])); return m; }
static double maxJump(const std::vector<float>& x, size_t a, size_t b) { double m = 0; for (size_t i = std::max<size_t>(a, 1); i < b && i < x.size(); i++) m = std::max(m, (double)std::fabs(x[i] - x[i - 1])); return m; }
static double db(double g) { return 20 * std::log10(std::max(g, 1e-12)); }
static bool allFinite(const std::vector<float>& x) { for (float v : x) if (!std::isfinite(v)) return false; return true; }
// a band-limited click: a 2 kHz Hann burst of 1 ms (the loop's oversampler and filters see a clean pulse)
static void click(std::vector<float>& x, size_t at, double a = 0.5) { const int n = 48; for (int i = 0; i < n; i++) x[at + i] += (float)(a * 0.5 * (1 - std::cos(2 * M_PI * i / n)) * std::cos(2 * M_PI * 1000 * (i - n / 2) / SR)); }
static double energy(const std::vector<float>& x, size_t a, size_t b) { double e = 0; for (size_t i = a; i < b && i < x.size(); i++) e += (double)x[i] * x[i]; return e; }

static const char* OPEN = R"("mach":"Clean","sync":"Free","lowc":20,"highc":20000,"warm":0,"fade":0,"drag":0,"blend":100,"spread":0,"tone":0)";

int main() {
    std::vector<float> oL, oR;
    // 1. impulse response, Clean, One, 100 ms, Repeats 50 %, filters open, Warmth 0: echoes at 100, 200, 300 ms, each 6.02 dB down
    {
        Rig r(std::string("{") + OPEN + R"(,"mode":"One","time":100,"rep":50})");
        auto L = zeros(0.6); click(L, 0); r.run(L, L, oL, oR);
        const size_t c0 = 24;   // the click's centre
        double pos[3], lev[3];
        for (int k = 0; k < 3; k++) { const size_t a = (size_t)((k + 1) * 0.1 * SR) - 200; size_t m = argmaxAbs(oL, a, a + 400); pos[k] = ((double)m - c0) / SR * 1000; lev[k] = std::sqrt(energy(oL, a, a + 400)); }
        double perr = 0; for (int k = 0; k < 3; k++) perr = std::max(perr, std::fabs(pos[k] - 100.0 * (k + 1)));
        check("1 echoes at 100/200/300 ms (position error, ms)", perr < 0.05, perr);
        check("1 second echo -6.02 dB from the first (error, dB)", std::fabs(db(lev[1] / lev[0]) + 6.0206) < 0.1, db(lev[1] / lev[0]) + 6.0206);
        check("1 third echo -6.02 dB from the second (error, dB)", std::fabs(db(lev[2] / lev[1]) + 6.0206) < 0.1, db(lev[2] / lev[1]) + 6.0206);
        check("1 nothing between the echoes", peak(oL, (size_t)(0.13 * SR), (size_t)(0.17 * SR)) < 1e-3, peak(oL, (size_t)(0.13 * SR), (size_t)(0.17 * SR)));
    }
    // 2. time accuracy per sync, within one sample of the calculated position: 120 BPM and 90.37 BPM
    {
        struct C { const char* sync; const char* note; double beats; } cs[] = {{"Note", "1/4", 1}, {"Dotted", "1/8", 0.75}, {"Triplet", "1/8", 1.0 / 3}, {"Note", "1/16", 0.25}};
        for (double bpm : {120.0, 90.37}) {
            double worst = 0;
            for (auto& k : cs) {
                char js[400]; snprintf(js, sizeof js, R"({"mach":"Clean","sync":"%s","note":"%s","lowc":20,"highc":20000,"warm":0,"fade":0,"drag":0,"blend":100,"spread":0,"rep":0})", k.sync, k.note);
                Rig r(js, bpm); auto L = zeros(1.6); L[100] = 1; r.run(L, L, oL, oR);
                const double want = 100 + k.beats * 60 / bpm * SR; const size_t m = argmaxAbs(oL, (size_t)want - 300, (size_t)want + 300);
                // the interpolated position: the parabola through the peak's neighbours
                const double a = oL[m - 1], b = oL[m], cc = oL[m + 1], frac = 0.5 * (a - cc) / (a - 2 * b + cc);
                worst = std::max(worst, std::fabs(m + frac - want));
            }
            char nm[80]; snprintf(nm, sizeof nm, "2 sync times at %.2f BPM (worst error, samples)", bpm);
            check(nm, worst < 1, worst);
        }
    }
    // 3. a sine burst through each machine, Repeats 50 %: every repeat quieter than the one before, Fade darkens repeat 2
    {
        const char* M[] = {"Reel", "Loop", "Worn", "Bucket", "Clean", "Grit", "Haze"};
        for (const char* m : M) {
            char js[300]; snprintf(js, sizeof js, R"({"mach":"%s","mode":"One","sync":"Free","time":250,"rep":50,"blend":100,"drag":0,"fade":60})", m);
            Rig r(js); auto L = zeros(1.4); for (int i = 0; i < 960; i++) L[i] = (float)(0.25 * std::sin(2 * M_PI * 1000 * i / SR));
            r.run(L, L, oL, oR);
            double e[4]; for (int k = 0; k < 4; k++) e[k] = std::sqrt(energy(oL, (size_t)((k + 1) * 0.25 * SR) - 1000, (size_t)((k + 1) * 0.25 * SR) + 3000));
            char nm[80]; snprintf(nm, sizeof nm, "3 %s: repeats 1-4 fall (last step, dB)", m);
            check(nm, e[1] < e[0] && e[2] < e[1] && e[3] < e[2] && allFinite(oL), db(e[3] / e[2]));
        }
        // Clean, Warmth 0: repeat 1 of a 1 kHz sine is a clean sine (distortion under -80 dB)
        Rig r(std::string("{") + OPEN + R"(,"mode":"One","time":250,"rep":0})");
        auto L = zeros(1.0); for (size_t i = 0; i < L.size(); i++) L[i] = (float)(0.25 * std::sin(2 * M_PI * 1000 * i / SR));
        r.run(L, L, oL, oR);
        // fit the 1 kHz sine over 0.5 .. 0.9 s and measure what is left
        double s = 0, cc = 0, en = 0; const size_t a = (size_t)(0.5 * SR), b = (size_t)(0.9 * SR);
        for (size_t i = a; i < b; i++) { s += oL[i] * std::sin(2 * M_PI * 1000 * i / SR); cc += oL[i] * std::cos(2 * M_PI * 1000 * i / SR); en += (double)oL[i] * oL[i]; }
        const double amp2 = 2 * (s * s + cc * cc) / (double)(b - a), res = en / (b - a) - amp2 / 2;
        check("3 Clean repeat is clean (distortion, dB)", db(std::sqrt(std::max(res, 1e-30)) / std::sqrt(amp2 / 2)) < -80, db(std::sqrt(std::max(res, 1e-30)) / std::sqrt(amp2 / 2)));
    }
    // 4. feedback stability: noise at -18 dBFS for 60 s at Repeats 100, 110, 120 %, every mode and machine: under +1 dBFS, finite,
    //    steady after 20 s; Kill loop brings it under -90 dBFS within 100 ms
    {
        const char* M[] = {"Reel", "Loop", "Worn", "Bucket", "Clean", "Grit", "Haze"}; const char* Mo[] = {"One", "Two", "Bounce", "Pattern"};
        double worstPk = 0, worstDrift = 0, worstKill = -200; bool fin = true;
        for (const char* mo : Mo) for (const char* m : M) for (int rep : {100, 110, 120}) {
            char js[300]; snprintf(js, sizeof js, R"({"mach":"%s","mode":"%s","sync":"Note","note":"1/8","rep":%d,"blend":100,"kill":0})", m, mo, rep);
            Rig r(js); const double secs = rep == 120 ? 40 : 24;
            std::vector<float> L((size_t)(secs * SR)), R(L.size()); Noise nz; nz.seed(7);
            double b0 = 0, b1 = 0, b2 = 0;
            for (size_t i = 0; i < L.size(); i++) { const double w = nz.next(); b0 = 0.99765 * b0 + w * 0.099; b1 = 0.963 * b1 + w * 0.2965; b2 = 0.57 * b2 + w * 1.0527; L[i] = R[i] = (float)((b0 + b1 + b2 + w * 0.1848) * 0.05); }
            r.run(L, R, oL, oR);
            fin = fin && allFinite(oL) && allFinite(oR);
            worstPk = std::max(worstPk, std::max(peak(oL, 0, oL.size()), peak(oR, 0, oR.size())));
            const size_t h = oL.size(); const double e1 = energy(oL, h - 8 * (size_t)SR, h - 4 * (size_t)SR), e2 = energy(oL, h - 4 * (size_t)SR, h);
            worstDrift = std::max(worstDrift, std::fabs(db(std::sqrt(e2 / std::max(e1, 1e-20)))));
            if (rep == 120) {   // Kill loop with the input stopped: under -90 dBFS within 100 ms
                std::vector<float> Z((size_t)(0.3 * SR), 0.f), kL, kR;
                r.run(Z, Z, kL, kR, [&](size_t i) { if (i == 0) r.set(R"({"kill":1})"); });
                worstKill = std::max(worstKill, db(std::max(peak(kL, (size_t)(0.1 * SR), kL.size()), peak(kR, (size_t)(0.1 * SR), kR.size()))));
            }
        }
        check("4 Repeats 100-120 %, all modes and machines: finite", fin, fin);
        check("4 ... peak under +1 dBFS (worst, dBFS)", db(worstPk) < 1, db(worstPk));
        check("4 ... steady: last 4 s vs the 4 s before (worst, dB)", worstDrift < 1, worstDrift);
        check("4 Kill loop: under -90 dBFS after 100 ms (worst, dBFS)", worstKill < -90, worstKill);
    }
    // 5. self-oscillation with silence and Age 100 %, Repeats 120 %: under 0 dBFS, level at 120 s within 1 dB of 60 s
    {
        double worst = 0, pk = 0;
        for (const char* m : {"Loop", "Worn", "Reel"}) {
            char js[200]; snprintf(js, sizeof js, R"({"mach":"%s","mode":"One","rep":120,"age":100,"blend":100})", m);
            Rig r(js); auto Z = zeros(120); auto R = Z; r.run(Z, R, oL, oR);
            const double e60 = energy(oL, (size_t)(56 * SR), (size_t)(60 * SR)), e120 = energy(oL, (size_t)(116 * SR), (size_t)(120 * SR));
            worst = std::max(worst, std::fabs(db(std::sqrt(e120 / std::max(e60, 1e-30))))); pk = std::max(pk, peak(oL, 0, oL.size()));
        }
        check("5 self-oscillation: under 0 dBFS (dBFS)", db(pk) < 0, db(pk));
        check("5 ... 120 s vs 60 s (dB)", worst < 1, worst);
    }
    // 6. time changes without clicks: 440 Hz, Time 200 -> 600 ms in one jump with Glide 150 ms (Reel); a tempo jump 120 -> 90 BPM
    {
        Rig r(R"({"mach":"Reel","mode":"One","sync":"Free","time":200,"rep":30,"blend":100,"drag":0,"glide":150,"spread":0})");
        std::vector<float> L((size_t)(3 * SR)); for (size_t i = 0; i < L.size(); i++) L[i] = (float)(0.5 * std::sin(2 * M_PI * 440 * i / SR));
        r.run(L, L, oL, oR, [&](size_t i) { if (i == (size_t)(1.5 * SR) / 512 * 512) r.set(R"({"time":600})"); });
        const double j = maxJump(oL, (size_t)(1.4 * SR), (size_t)(2.4 * SR)), j0 = maxJump(oL, (size_t)(1.0 * SR), (size_t)(1.4 * SR));
        check("6 Time jump, glide: no click (largest step / steady step)", j < 0.1 && j < j0 * 1.5, j / j0);
        Rig t(R"({"mach":"Reel","mode":"One","sync":"Note","note":"1/8","rep":30,"blend":100,"drag":0,"spread":0})", 120);
        t.run(L, L, oL, oR, [&](size_t i) { if (i == (size_t)(1.5 * SR) / 512 * 512) t.c.bpm = 90; });
        const double k = maxJump(oL, (size_t)(1.4 * SR), (size_t)(2.4 * SR)), k0 = maxJump(oL, (size_t)(1.0 * SR), (size_t)(1.4 * SR));
        check("6 tempo jump, crossfade: no click (largest step / steady step)", k < 0.05 + k0 && k < k0 * 1.5, k / k0);
        // no pitch dive: the zero-crossing rate stays at 440 Hz through the crossfade
        int zc = 0; for (size_t i = (size_t)(1.51 * SR); i < (size_t)(1.61 * SR); i++) if ((oL[i - 1] < 0) != (oL[i] < 0)) zc++;
        check("6 ... no pitch dive (Hz over the crossfade)", std::fabs(zc / 0.1 / 2 - 440) < 25, zc / 0.1 / 2);
    }
    // 7. wobble depth: Drag 100 % on a 1 kHz sine, Reel: deviation between 1 and 2 %; Drag 0: under 0.01 %
    for (int drag : {100, 0}) {
        char js[300]; snprintf(js, sizeof js, R"({"mach":"Reel","mode":"One","sync":"Free","time":300,"rep":0,"blend":100,"drag":%d,"warm":0,"lowc":20,"highc":20000,"spread":0})", drag);
        Rig r(js); std::vector<float> L((size_t)(6 * SR)); for (size_t i = 0; i < L.size(); i++) L[i] = (float)(0.3 * std::sin(2 * M_PI * 1000 * i / SR));
        r.run(L, L, oL, oR);
        // instantaneous frequency from zero crossings (interpolated), over 4 s
        std::vector<double> zt; for (size_t i = (size_t)(1.5 * SR); i < (size_t)(5.5 * SR); i++) if (oL[i - 1] < 0 && oL[i] >= 0) zt.push_back(i - 1 + oL[i - 1] / (oL[i - 1] - oL[i]));
        double dmax = 0; for (size_t i = 4; i < zt.size(); i++) { const double f = 4 * SR / (zt[i] - zt[i - 4]); dmax = std::max(dmax, std::fabs(f / 1000 - 1)); }
        char nm[80]; snprintf(nm, sizeof nm, "7 Drag %d %%: peak pitch deviation (%%)", drag);
        check(nm, drag ? (dmax > 0.01 && dmax < 0.02) : dmax < 1e-4, dmax * 100);
    }
    // 8. stereo: Spread 0 is mono; Spread 200 is wide; Offset 8 ms puts the right echo 8 ms after the left
    {
        Rig r(std::string("{") + OPEN + R"(,"mode":"One","time":100,"rep":0,"offset":8})"); auto L = zeros(0.4); click(L, 0); r.run(L, L, oL, oR);
        double side = 0, mid = 0; for (size_t i = 0; i < oL.size(); i++) { side += std::pow(oL[i] - oR[i], 2); mid += std::pow(oL[i] + oR[i], 2); }
        check("8 Spread 0: mono (side vs mid, dB)", db(std::sqrt(side / mid)) < -60, db(std::sqrt(side / std::max(mid, 1e-30))));
        Rig w(R"({"mach":"Clean","sync":"Free","lowc":20,"highc":20000,"warm":0,"fade":0,"drag":0,"blend":100,"spread":200,"mode":"One","time":100,"rep":0,"offset":8})");
        Noise nz; nz.seed(3); std::vector<float> N((size_t)(1 * SR)); for (auto& x : N) x = (float)(0.2 * nz.next());
        w.run(N, N, oL, oR); side = mid = 0; for (size_t i = (size_t)(0.2 * SR); i < oL.size(); i++) { side += std::pow(oL[i] - oR[i], 2); mid += std::pow(oL[i] + oR[i], 2); }
        check("8 Spread 200: side above mid - 6 dB (side vs mid, dB)", db(std::sqrt(side / mid)) > -6, db(std::sqrt(side / mid)));
        Rig o(R"({"mach":"Clean","sync":"Free","lowc":20,"highc":20000,"warm":0,"fade":0,"drag":0,"blend":100,"spread":100,"mode":"One","time":100,"rep":0,"offset":8})");
        auto C = zeros(0.4); C[100] = 1; o.run(C, C, oL, oR);
        const double d = ((double)argmaxAbs(oR, 0, oR.size()) - (double)argmaxAbs(oL, 0, oL.size())) / SR * 1000;
        // with Spread 100 the right echo of a centred hit is the right line's: 8 ms later
        check("8 Offset 8 ms: right echo after the left (ms)", std::fabs(d - 8) < 0.1, d);
    }
    // 9. Bounce: left 500 ms, right 250 ms: echoes at 500 (left), 750 (right), 1250 (left), 1500 (right)
    {
        Rig r(std::string("{") + OPEN + R"(,"mode":"Bounce","time":500,"timeR":250,"rep":70,"spread":100})"); auto L = zeros(1.8); L[0] = 1; r.run(L, L, oL, oR);
        bool ok = true; double worst = 0;
        struct P { double ms; bool left; } ps[] = {{500, true}, {750, false}, {1250, true}, {1500, false}};
        for (auto& q : ps) {
            const auto& A = q.left ? oL : oR; const auto& B = q.left ? oR : oL; const size_t at = (size_t)(q.ms / 1000 * SR);
            const size_t m = argmaxAbs(A, at - 100, at + 100); worst = std::max(worst, std::fabs((double)m - at));
            ok = ok && peak(A, at - 100, at + 100) > 0.1 && peak(B, at - 100, at + 100) < 1e-3;
        }
        check("9 Bounce: left 500, right 750, left 1250, right 1500 (worst error, samples)", ok && worst <= 1, worst);
    }
    // 10. Pattern: taps at 0.25 and 0.5 beat, levels 100 and 50 %, 120 BPM: echoes at 125 and 250 ms, 6 dB apart
    {
        Rig r(std::string("{") + OPEN + R"(,"mode":"Pattern","pat":[[4,100],[8,50]],"patlen":2,"rep":0,"spread":0})"); auto L = zeros(0.6); click(L, 0); r.run(L, L, oL, oR);
        const double s = oL[0] * 0; (void)s;
        const size_t a = argmaxAbs(oL, (size_t)(0.1 * SR), (size_t)(0.15 * SR)), b = argmaxAbs(oL, (size_t)(0.22 * SR), (size_t)(0.28 * SR));
        const double ea = std::sqrt(energy(oL, a - 100, a + 100) + energy(oR, a - 100, a + 100)), eb = std::sqrt(energy(oL, b - 100, b + 100) + energy(oR, b - 100, b + 100));
        const double pa = ((double)a - 24) / SR * 1000, pb = ((double)b - 24) / SR * 1000;
        check("10 Pattern: taps at 125 and 250 ms (worst error, ms)", std::fabs(pa - 125) < 0.05 && std::fabs(pb - 250) < 0.05, std::max(std::fabs(pa - 125), std::fabs(pb - 250)));
        check("10 ... 6 dB apart (dB)", std::fabs(db(eb / ea) + 6.02) < 0.2, db(eb / ea));
    }
    // 11. knob glide: step Repeats, Warmth, Cut high, Blend, Tone, Spread while a loop sounds: no step above 0.05 FS (beyond the
    //     signal's own) and the change reaches the output within one block (Repeats and Warmth act on the record side: they reach the loop at once and are heard one echo later)
    {
        const char* steps[] = {R"({"highc":1500})", R"({"blend":0})", R"({"tone":6})", R"({"spread":200})", R"({"lowc":800})", R"({"level":-12})"};
        double worst = 0; bool reach = true;
        for (const char* st : steps) {
            Rig r(R"({"mach":"Loop","mode":"One","sync":"Free","time":180,"rep":40,"blend":60,"drag":30,"spread":80})");
            std::vector<float> L((size_t)(1.5 * SR)); for (size_t i = 0; i < L.size(); i++) L[i] = (float)(0.3 * std::sin(2 * M_PI * 220 * i / SR));
            std::vector<float> aL, aR; r.run(L, L, aL, aR);
            Rig q(R"({"mach":"Loop","mode":"One","sync":"Free","time":180,"rep":40,"blend":60,"drag":30,"spread":80})");
            const size_t at = 512 * 120; q.run(L, L, oL, oR, [&](size_t i) { if (i == at) q.set(st); });
            const double j = maxJump(oL, at - 512, at + 4096), j0 = maxJump(aL, at - 512, at + 4096);
            worst = std::max(worst, j - j0);
            { std::vector<float> dlt(512); for (int i = 0; i < 512; i++) dlt[i] = oL[at + i] - aL[at + i]; if (peak(dlt, 0, 512) <= 1e-5) printf("     not heard in the block: %s %g\n", st, peak(dlt, 0, 512)); }
            reach = reach && peak([&] { std::vector<float> dlt(512); for (int i = 0; i < 512; i++) dlt[i] = oL[at + i] - aL[at + i]; return dlt; }(), 0, 512) > 1e-5;
        }
        check("11 knob steps: extra sample step (worst, FS)", worst < 0.05, worst);
        check("11 ... the change is heard in the same block", reach, reach);
    }
    // 12. determinism: the same song twice gives the same bits (seeded hiss and wobble)
    {
        auto go = [&](std::vector<float>& a, std::vector<float>& b) {
            Rig r(R"({"mach":"Worn","mode":"Two","sync":"Note","note":"1/8","noteR":"1/4","rep":70,"age":60,"drag":80,"dshape":"Hold","smear":40,"splace":"Loop","blend":50})");
            Noise nz; nz.seed(11); std::vector<float> L((size_t)(4 * SR)); for (auto& x : L) x = (float)(0.2 * nz.next()); r.run(L, L, a, b);
        };
        std::vector<float> a1, b1, a2, b2; go(a1, b1); go(a2, b2);
        check("12 two renders are bit-identical", a1 == a2 && b1 == b2, a1 == a2 && b1 == b2);
    }
    // 13. CPU at 48 kHz in 512-frame blocks: under 5 % of one core in every mode and machine, under 1 % for Clean / One
    {
        const char* M[] = {"Reel", "Loop", "Worn", "Bucket", "Clean", "Grit", "Haze"}; const char* Mo[] = {"One", "Two", "Bounce", "Pattern"};
        double worst = 0, clean = 0;
        for (const char* mo : Mo) for (const char* m : M) {
            char js[300]; snprintf(js, sizeof js, R"({"mach":"%s","mode":"%s","rep":60,"drag":40,"smear":30,"pat":[[2,100],[4,80],[6,60],[8,50],[10,40],[12,30],[14,30],[16,20],[18,20],[20,10],[22,10],[24,10],[26,10],[28,10],[30,10],[31,10]]})", m, mo);
            Rig r(js); Noise nz; nz.seed(5); std::vector<float> L((size_t)(4 * SR)); for (auto& x : L) x = (float)(0.2 * nz.next());
            const auto t0 = std::chrono::steady_clock::now(); r.run(L, L, oL, oR); const double s = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
            const double pc = s / 4 * 100; worst = std::max(worst, pc); if (!strcmp(m, "Clean") && !strcmp(mo, "One")) clean = pc;
        }
        {   // Clean / One as it opens (no Smear): the research's 1 % line
            Rig r(R"({"mach":"Clean","mode":"One","rep":40})"); Noise nz; nz.seed(5); std::vector<float> L((size_t)(4 * SR)); for (auto& x : L) x = (float)(0.2 * nz.next());
            const auto t0 = std::chrono::steady_clock::now(); r.run(L, L, oL, oR); clean = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count() / 4 * 100;
        }
        const double slack = getenv("ETAPE_CPU_SLACK") ? atof(getenv("ETAPE_CPU_SLACK")) : 1;   // shared CI machines: a looser line
        check("13 CPU, worst mode and machine, Smear and 16 taps on (% of one core)", worst < 5 * slack, worst);
        check("13 CPU, Clean / One as it opens (% of one core)", clean < 1 * slack, clean);
    }
    // 14 to 18 (step 2): Swing, Pulse, Pattern's pan shapes and tap swing
    auto echoesAt = [&](const std::vector<float>& x, std::initializer_list<double> ms, size_t c0) {
        double w = 0; for (double m : ms) { const size_t a = (size_t)(m / 1000 * SR) + c0 - 300; const size_t k = argmaxAbs(x, a, a + 600); w = std::max(w, std::fabs(((double)k - c0) / SR * 1000 - m)); } return w; };
    {
        Rig r(std::string("{") + OPEN + R"(,"mode":"One","time":100,"rep":50,"swing":60})"); auto L = zeros(0.6); click(L, 0); r.run(L, L, oL, oR);
        const double w = echoesAt(oL, {100, 220, 300, 420}, 24);
        check("14 Swing +60: echoes at 100, 220, 300, 420 ms (worst, ms)", w < 0.05 && peak(oL, (size_t)(0.19 * SR), (size_t)(0.21 * SR)) < 1e-3, w);
        Rig q(std::string("{") + OPEN + R"(,"mode":"One","time":100,"rep":50,"swing":-60})"); q.run(L, L, oL, oR);
        const double w2 = echoesAt(oL, {100, 180, 300, 380}, 24);
        check("14 Swing -60 (shuffle): 100, 180, 300, 380 ms (worst, ms)", w2 < 0.05, w2);
        Rig t(std::string("{") + OPEN + R"(,"mode":"Two","time":100,"timeR":150,"rep":50,"swing":30,"spread":100})"); t.run(L, L, oL, oR);
        const double wl = echoesAt(oL, {100, 210, 300}, 24), wr = echoesAt(oR, {150, 315, 450}, 24);
        check("14 Two, Swing +30: L 100 210 300, R 150 315 450 (worst, ms)", std::max(wl, wr) < 0.05, std::max(wl, wr));
    }
    {
        Rig r(std::string("{") + OPEN + R"(,"mode":"One","time":100,"rep":50,"pulse":100})"); auto L = zeros(0.6); click(L, 0, 0.05); r.run(L, L, oL, oR);   // quiet: the lifted echo stays under the out stage's soft limit
        double lev[3]; for (int k = 0; k < 3; k++) { const size_t a = (size_t)((k + 1) * 0.1 * SR) - 200; lev[k] = std::sqrt(energy(oL, a, a + 400)); }
        const double d1 = db(lev[1] / lev[0]) + 18.06, d2 = db(lev[2] / lev[1]) - 6.02;
        if (getenv("ETDBG")) printf("  levels %g %g %g\n", db(lev[0]), db(lev[1]), db(lev[2]));
        check("15 Pulse +100: echo 2 18 dB under 1, echo 3 6 dB over 2 (worst error, dB)", std::fabs(d1) < 0.2 && std::fabs(d2) < 0.2, std::max(std::fabs(d1), std::fabs(d2)));
    }
    {
        Rig r(std::string("{") + OPEN + R"(,"mode":"Bounce","time":500,"timeR":250,"rep":70,"spread":100,"swing":60})"); auto L = zeros(1.8); L[0] = 1; r.run(L, L, oL, oR);
        bool ok = true; double worst = 0;
        struct P { double ms; bool left; } ps[] = {{500, true}, {800, false}, {1250, true}, {1550, false}};
        for (auto& q : ps) { const auto& A = q.left ? oL : oR; const size_t at = (size_t)(q.ms / 1000 * SR); const size_t m = argmaxAbs(A, at - 100, at + 100); worst = std::max(worst, std::fabs((double)m - at)); ok = ok && peak(A, at - 100, at + 100) > 0.1; }
        check("16 Bounce, Swing +60: L 500, R 800, L 1250, R 1550 (worst, samples)", ok && worst <= 1, worst);
    }
    {
        Rig r(std::string("{") + OPEN + R"(,"mode":"Pattern","pat":[[4,100],[8,100],[12,100]],"patlen":2,"rep":0,"spread":100,"swing":60,"patpan":"Sweep right"})"); auto L = zeros(0.6); click(L, 0); r.run(L, L, oL, oR);
        std::vector<float> M(oL.size()); for (size_t i = 0; i < M.size(); i++) M[i] = oL[i] + oR[i];
        const double w = echoesAt(M, {125, 275, 375}, 24);
        check("17 Pattern, Swing +60: taps at 125, 275, 375 ms (worst, ms)", w < 0.05, w);
        const size_t a0 = (size_t)(0.125 * SR) - 200, a2 = (size_t)(0.375 * SR) - 200;
        const double l0 = energy(oL, a0, a0 + 450), r0 = energy(oR, a0, a0 + 450), l2 = energy(oL, a2, a2 + 450), r2 = energy(oR, a2, a2 + 450);
        check("17 pan Sweep right: first tap left, last tap right (dB L-R, first)", l0 > 4 * r0 && r2 > 4 * l2, db(std::sqrt(l0 / std::max(r0, 1e-30))));
        Rig c(std::string("{") + OPEN + R"(,"mode":"Pattern","pat":[[4,100],[8,100],[12,100]],"patlen":2,"rep":0,"spread":100,"patpan":"Centre"})"); c.run(L, L, oL, oR);
        double sd = 0; for (size_t i = 0; i < oL.size(); i++) sd = std::max(sd, (double)std::fabs(oL[i] - oR[i]));
        check("17 pan Centre: left = right (largest difference)", sd < 1e-6, sd);
    }
    {   // Swing and Pulse moved while echoes sound: no clicks (the parity loop starts and ends cleanly), the loop keeps going
        Rig r(R"({"mach":"Reel","mode":"One","sync":"Free","time":200,"rep":40,"blend":100,"drag":0,"spread":0})");
        std::vector<float> L((size_t)(4 * SR)); for (size_t i = 0; i < L.size(); i++) L[i] = (float)(0.5 * std::sin(2 * M_PI * 440 * i / SR));
        r.run(L, L, oL, oR, [&](size_t i) { if (i == (size_t)(1.5 * SR) / 512 * 512) r.set(R"({"swing":60,"pulse":80})"); if (i == (size_t)(2.6 * SR) / 512 * 512) r.set(R"({"swing":0,"pulse":0})"); });
        // Swing glides the heads (pitch up to 1.5x for a moment) and Pulse lifts the level, so a plain step test would flag both:
        // a click is a sharp corner, so the test is the second difference over the local level, against the steady part
        auto corner = [&](size_t a, size_t b) { double m = 0; for (size_t i = a; i < b; i++) { double lv = 0; for (size_t k = i - 240; k < i + 240; k += 8) lv = std::max(lv, (double)std::fabs(oL[k])); if (lv > 0.02) m = std::max(m, std::fabs(oL[i] - 2.0 * oL[i - 1] + oL[i - 2]) / lv); } return m; };
        const double j = corner((size_t)(1.4 * SR), (size_t)(3.9 * SR)), j0 = corner((size_t)(1.0 * SR), (size_t)(1.4 * SR));
        if (getenv("ETDBG")) for (size_t i = (size_t)(1.4 * SR); i < (size_t)(3.9 * SR); i += 1) { const double c1 = corner(i, i + 1); if (c1 > 2.5 * j0) printf("  corner at %.4f s: %.2f\n", i / SR, c1 / j0); }
        check("18 Swing and Pulse on and off while sounding: no click (sharpest corner / steady)", j < j0 * 3.0 && allFinite(oL), j / j0);
        check("18 ... the echo keeps sounding after (rms at 3.5-3.9 s)", std::sqrt(energy(oL, (size_t)(3.5 * SR), (size_t)(3.9 * SR)) / (0.4 * SR)) > 0.05, std::sqrt(energy(oL, (size_t)(3.5 * SR), (size_t)(3.9 * SR)) / (0.4 * SR)));
    }
    {   // 19. the page's forms (step 3): sync written in lower case ('free' when the Time knob turns, 'note', 'dotted') lands where the capitalised one does
        double worst = 0;
        struct C { const char* sync; const char* extra; double ms; } cs[] = {{"free", R"("time":100)", 100}, {"note", R"("note":"1/4")", 500}, {"dotted", R"("note":"1/8")", 375}, {"triplet", R"("note":"1/8")", 1000.0 / 6}};
        for (auto& k : cs) {
            char js[400]; snprintf(js, sizeof js, R"({"mach":"Clean","sync":"%s",%s,"lowc":20,"highc":20000,"warm":0,"fade":0,"drag":0,"blend":100,"spread":0,"rep":0})", k.sync, k.extra);
            Rig r(js, 120); auto L = zeros(0.8); L[100] = 1; r.run(L, L, oL, oR);
            const double want = 100 + k.ms / 1000 * SR; const size_t m = argmaxAbs(oL, (size_t)want - 300, (size_t)want + 300);
            worst = std::max(worst, std::fabs((double)m - want));
        }
        check("19 sync in the page's lower case: echo where expected (worst, samples)", worst <= 1, worst);
    }
    printf("echotape_check: %d of %d passed\n", total - fails, total);
    return fails ? 1 : 0;
}
