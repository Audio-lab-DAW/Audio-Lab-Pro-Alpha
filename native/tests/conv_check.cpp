// for: task NB FX
// The Convolution reverb (dev_conv.h, task NB FX run 44): every preset of the page with True stereo off and on, on a chord:
// finite, not silent, a sane level, the tail differs from the dry; Mix 0 is the dry sound; a longer Decay gives a longer tail;
// True stereo feeds a left-only input into the right side (off: it does not); every Space type builds; knobs turned while
// the chord plays make no click (mix, out, decay, type, damping, True stereo: the impulse is made again and crossfaded);
// blocks of 32 and 512 give the same sound (a held sub-block apart); two runs give the same bits; under ASan+UBSan too.
//   build/alconvcheck
#include "../engine/core/dev_conv.h"
#include "../engine/core/json_value.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <functional>

using namespace al;
static const double SR = 48000;
static int fails = 0, total = 0;
static void check(const std::string& name, bool ok, double v) { total++; if (!ok) fails++; printf("%s %-78s %.6g\n", ok ? "ok  " : "FAIL", name.c_str(), v); }
static JValue jv(const std::string& s) { JValue v; std::string e; if (!parseJson(s, v, e)) { fprintf(stderr, "bad json %s\n", s.c_str()); exit(2); } return v; }
template <class D>
static void run(const std::string& init, std::vector<float>& oL, std::vector<float>& oR, const std::vector<float>& in, int block,
                std::function<void(D&, size_t)> hook = nullptr) {
    RenderContext c; c.sampleRate = SR; c.bpm = 120; D d(c); d.set(jv(init));
    oL.assign(in.size(), 0); oR.assign(in.size(), 0);
    int w = 0;
    for (size_t i = 0; i < in.size(); i += block) {
        if (hook) hook(d, i);
        c.currentFrame = (double)i;
        const int m = (int)std::min<size_t>(block, in.size() - i);
        d.process(&in[i], &in[i], &oL[i], &oR[i], m);
        if ((++w & 15) == 0) d.flushTiny();
    }
}
static bool finite(const std::vector<float>& x) { for (float v : x) if (!std::isfinite(v)) return false; return true; }
static double rms(const std::vector<float>& x, size_t a = 0, size_t b = 0) { if (!b) b = x.size(); double s = 0; for (size_t i = a; i < b; i++) s += (double)x[i] * x[i]; return std::sqrt(s / std::max<size_t>(1, b - a)); }
static double peak(const std::vector<float>& x) { double p = 0; for (float v : x) p = std::max(p, (double)std::fabs(v)); return p; }
static double db(double v) { return 20 * std::log10(std::max(v, 1e-12)); }
static double maxStep(const std::vector<float>& x, size_t a, size_t b) { double m = 0; for (size_t i = a + 1; i < b; i++) m = std::max(m, (double)std::fabs(x[i] - x[i - 1])); return m; }
static double diffSum(const std::vector<float>& a, const std::vector<float>& b) { double s = 0; for (size_t i = 0; i < a.size(); i++) s += std::fabs(a[i] - b[i]); return s; }
static std::vector<float> chord(double secs, double amp = .2) {
    std::vector<float> t((size_t)(secs * SR));
    for (size_t i = 0; i < t.size(); i++) { const double e = std::min(1.0, i / (0.01 * SR)); t[i] = (float)(e * amp * (std::sin(2 * M_PI * 110 * i / SR) + std::sin(2 * M_PI * 277 * i / SR) + std::sin(2 * M_PI * 1330 * i / SR))); }
    return t;
}
static std::vector<float> sine(double hz, double secs, double amp) {
    std::vector<float> t((size_t)(secs * SR)); for (size_t i = 0; i < t.size(); i++) t[i] = (float)(amp * std::sin(2 * M_PI * hz * i / SR)); return t;
}
// the level of one harmonic (Goertzel) over [a, b)
static double harm(const std::vector<float>& x, double hz, size_t a, size_t b) {
    const double w = 2 * M_PI * hz / SR, cw = 2 * std::cos(w); double s1 = 0, s2 = 0;
    for (size_t i = a; i < b; i++) { const double s = x[i] + cw * s1 - s2; s2 = s1; s1 = s; }
    return std::sqrt(std::max(0.0, s1 * s1 + s2 * s2 - cw * s1 * s2)) / ((b - a) / 2.0);
}

static std::string CV(const char* t, double dec, double pd, double sz, double dmp, double lc, double w, double mix, bool ts) {
    char b[400]; snprintf(b, sizeof b, "{\"type\":\"%s\",\"decay\":%g,\"pdel\":%g,\"size\":%g,\"damp\":%g,\"lowcut\":%g,\"width\":%g,\"mix\":%g,\"out\":0,\"src\":\"gen\",\"ts\":%s}", t, dec, pd, sz, dmp, lc, w, mix, ts ? "true" : "false");
    return b;
}
struct Pre { const char* n; const char* t; double dec, pd, sz, dmp, lc, w, mix; };
static void runLR(const std::string& init, std::vector<float>& oL, std::vector<float>& oR, const std::vector<float>& inL, const std::vector<float>& inR, int block,
                  std::function<void(cvr::ConvReverb&, size_t)> hook = nullptr) {
    RenderContext c; c.sampleRate = SR; c.bpm = 120; c.quantum = 128; cvr::ConvReverb d(c); d.set(jv(init));
    oL.assign(inL.size(), 0); oR.assign(inL.size(), 0);
    for (size_t i = 0; i < inL.size(); i += block) {
        if (hook) hook(d, i);
        c.currentFrame = (double)i;
        const int m = (int)std::min<size_t>(block, inL.size() - i);
        d.process(&inL[i], &inR[i], &oL[i], &oR[i], m);
    }
}
int main() {
    const std::vector<Pre> P = {
        {"small", "room", .5, 2, 25, 9000, 200, 90, 22}, {"live", "room", .9, 5, 50, 10000, 150, 100, 26}, {"tile", "tile", 1.1, 0, 35, 14000, 250, 100, 24},
        {"booth", "room", .35, 0, 15, 7000, 250, 80, 16}, {"drum", "room", .8, 3, 60, 11000, 180, 100, 28}, {"hall", "hall", 2.4, 18, 60, 8000, 120, 100, 28},
        {"big", "hall", 3.8, 28, 80, 7000, 100, 100, 26}, {"church", "cathedral", 4.8, 30, 65, 5500, 110, 100, 25}, {"cath", "cathedral", 8, 45, 90, 4500, 100, 100, 24},
        {"chamber", "chamber", 1.6, 10, 45, 9000, 140, 100, 26}, {"plate", "plate", 1.8, 0, 50, 13000, 150, 100, 28}, {"plated", "plate", 2.2, 5, 50, 6000, 160, 100, 26},
        {"vplate", "plate", 1.4, 12, 40, 9500, 220, 100, 22}, {"snare", "plate", .9, 0, 30, 12000, 250, 100, 24}, {"spring", "spring", 1.6, 0, 40, 6500, 260, 90, 24},
        {"bloom", "ambient", 6.5, 40, 80, 6500, 160, 100, 38}, {"swell", "ambient", 11, 60, 100, 5000, 140, 100, 45}, {"psy", "hall", 5.2, 12, 75, 10000, 200, 100, 32},
        {"gate", "plate", .4, 0, 20, 14000, 300, 100, 30}, {"wash", "ambient", 14, 80, 100, 4000, 180, 100, 55}};
    const auto ch = chord(3);
    std::vector<float> L, R, L2, R2;
    const double dry = db(rms(ch));
    for (const auto& p : P) for (int ts = 0; ts < 2; ts++) {
        runLR(CV(p.t, p.dec, p.pd, p.sz, p.dmp, p.lc, p.w, p.mix, ts), L, R, ch, ch, 128);
        const double lv = db(rms(L)) - dry, d = diffSum(L, ch) / L.size();
        check(std::string("preset ") + p.n + (ts ? " true stereo" : "") + ": finite, sound, level (dB vs dry), wet", finite(L) && finite(R) && rms(R) > 1e-3 && lv > -12 && lv < 12 && peak(L) < 3 && d > 1e-3, lv);
    }
    runLR(CV("hall", 2.4, 18, 60, 8000, 120, 100, 0, false), L, R, ch, ch, 128);
    { double m = 0; for (size_t i = 0; i < L.size(); i++) m = std::max(m, (double)std::fabs(L[i] - ch[i])); check("mix 0 is the dry sound (max diff)", m < 1e-6, m); }
    std::vector<float> imp((size_t)(5 * SR), 0.f), z((size_t)(5 * SR), 0.f); imp[100] = .8f;
    runLR(CV("hall", .5, 0, 50, 9000, 120, 100, 100, false), L, R, imp, imp, 128);
    runLR(CV("hall", 4, 0, 50, 9000, 120, 100, 100, false), L2, R2, imp, imp, 128);
    const double t1 = db(rms(L, (size_t)(1.5 * SR), (size_t)(2 * SR))), t2 = db(rms(L2, (size_t)(1.5 * SR), (size_t)(2 * SR)));
    check("decay 4 s rings longer than 0.5 s (dB at 1.5-2 s, 4 s minus 0.5 s)", t2 - t1 > 30, t2 - t1);
    runLR(CV("hall", 2, 0, 50, 9000, 120, 100, 100, false), L, R, imp, z, 128);
    runLR(CV("hall", 2, 0, 50, 9000, 120, 100, 100, true), L2, R2, imp, z, 128);
    check("true stereo off: a left-only input leaves the right side silent (rms)", rms(R) < 1e-7, rms(R));
    check("true stereo on: a left-only input reaches the right side (dB right vs left)", rms(R2) > 1e-4 && db(rms(R2)) - db(rms(L2)) > -12, db(rms(R2)) - db(rms(L2)));
    for (const char* t : {"room", "hall", "plate", "chamber", "cathedral", "spring", "ambient", "tile"}) {
        runLR(CV(t, 1.5, 5, 50, 9000, 120, 100, 50, false), L, R, ch, ch, 128);
        check(std::string("type ") + t + " builds and sounds (rms)", finite(L) && rms(L) > 1e-3, rms(L));
    }
    // knobs turned while the chord plays: no click (largest step against the plain render's own largest step)
    runLR(CV("hall", 2.4, 18, 60, 8000, 120, 100, 30, false), L, R, ch, ch, 128);
    const double base = maxStep(L, (size_t)(.5 * SR), L.size());
    const std::vector<std::pair<const char*, std::string>> K = {{"mix 30 -> 90", CV("hall", 2.4, 18, 60, 8000, 120, 100, 90, false)},
        {"out +9 dB", "{\"type\":\"hall\",\"decay\":2.4,\"pdel\":18,\"size\":60,\"damp\":8000,\"lowcut\":120,\"width\":100,\"mix\":30,\"out\":9,\"src\":\"gen\",\"ts\":false}"},
        {"decay 2.4 -> 6", CV("hall", 6, 18, 60, 8000, 120, 100, 30, false)}, {"type hall -> plate", CV("plate", 2.4, 18, 60, 8000, 120, 100, 30, false)},
        {"damping 8000 -> 2000", CV("hall", 2.4, 18, 60, 2000, 120, 100, 30, false)}, {"true stereo on", CV("hall", 2.4, 18, 60, 8000, 120, 100, 30, true)}};
    for (const auto& k : K) {
        const std::string to = k.second;
        runLR(CV("hall", 2.4, 18, 60, 8000, 120, 100, 30, false), L2, R2, ch, ch, 128, [&](cvr::ConvReverb& d, size_t i) { if (i == (size_t)(1.2 * SR) / 128 * 128) d.set(jv(to)); });
        const double st = maxStep(L2, (size_t)(.5 * SR), L2.size());
        check(std::string("turned while playing, no click: ") + k.first + " (largest step / plain)", finite(L2) && st < base * 2.5 + .02, st / std::max(1e-9, base));
    }
    runLR(CV("hall", 2.4, 18, 60, 8000, 120, 100, 30, true), L, R, ch, ch, 128);
    runLR(CV("hall", 2.4, 18, 60, 8000, 120, 100, 30, true), L2, R2, ch, ch, 128);
    check("two runs give the same bits (sum of differences)", diffSum(L, L2) == 0 && diffSum(R, R2) == 0, diffSum(L, L2));
    runLR(CV("hall", 2.4, 18, 60, 8000, 120, 100, 30, true), L2, R2, ch, ch, 32);
    { double s = 0; for (size_t i = 0; i + 128 < L.size(); i++) s += std::fabs(L[i] - L2[i + 128]);   // off the grid: one held quantum (reported to delay compensation)
      check("blocks of 32 give the same bits as 128, one held quantum later (sum of differences)", s == 0, s); }
    runLR(CV("hall", 2.4, 18, 60, 8000, 120, 100, 30, true), L2, R2, ch, ch, 512);
    check("blocks of 512 give the same bits as 128 (sum of differences)", diffSum(L, L2) == 0, diffSum(L, L2));
    printf("conv_check: %s %d/%d\n", fails ? "FAIL" : "PASS", total - fails, total);
    return fails ? 1 : 0;
}
