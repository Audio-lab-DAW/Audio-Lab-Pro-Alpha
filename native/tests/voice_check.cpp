// for: task NB FX
// The Voice device (dev_voice.h, task NB FX run 46). Every preset of the page (the page's vp() defaults plus each
// preset's changes): finite, not silent, a sane level, no click at the start; Natural is the input exactly D frames late
// (D = vxLat: what the page's fxLat sends to delay compensation for 'voice'); hard tune moves a 227 Hz buzz to A#3 in
// Chromatic and to A3 in C major, Correct 0 leaves it; Pitch +7 and Giant move it; the choir and doubler widen the
// stereo; knobs turned while it plays make no click; blocks of 32 and 512 give the same bits as 128; two runs give the
// same bits; under ASan+UBSan too.
//   build/alvoicecheck
#include "../engine/core/dev_voice.h"
#include "../engine/core/json_value.h"
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <functional>
#include <map>

using namespace al;
static const double SR = 48000;
static int fails = 0, total = 0;
static void check(const std::string& name, bool ok, double v) { total++; if (!ok) fails++; printf("%s %-90s %.6g\n", ok ? "ok  " : "FAIL", name.c_str(), v); }
static JValue jv(const std::string& s) { JValue v; std::string e; if (!parseJson(s, v, e)) { fprintf(stderr, "bad json %s\n", s.c_str()); exit(2); } return v; }
static void run(const std::string& init, std::vector<float>& oL, std::vector<float>& oR, const std::vector<float>& in, int block,
                std::function<void(vox::Voice&, size_t)> hook = nullptr) {
    RenderContext c; c.sampleRate = SR; c.bpm = 120; vox::Voice d(c); d.set(jv(init));
    oL.assign(in.size(), 0); oR.assign(in.size(), 0);
    for (size_t i = 0; i < in.size(); i += block) {
        if (hook) hook(d, i);
        c.currentFrame = (double)i;
        const int m = (int)std::min<size_t>(block, in.size() - i);
        d.process(&in[i], &in[i], &oL[i], &oR[i], m);
    }
}
static bool finite(const std::vector<float>& x) { for (float v : x) if (!std::isfinite(v)) return false; return true; }
static double rms(const std::vector<float>& x, size_t a = 0, size_t b = 0) { if (!b) b = x.size(); double s = 0; for (size_t i = a; i < b; i++) s += (double)x[i] * x[i]; return std::sqrt(s / std::max<size_t>(1, b - a)); }
static double peak(const std::vector<float>& x) { double p = 0; for (float v : x) p = std::max(p, (double)std::fabs(v)); return p; }
static double db(double v) { return 20 * std::log10(std::max(v, 1e-12)); }
static double maxStep(const std::vector<float>& x, size_t a, size_t b) { double m = 0; for (size_t i = a + 1; i < b; i++) m = std::max(m, (double)std::fabs(x[i] - x[i - 1])); return m; }
static double diffSum(const std::vector<float>& a, const std::vector<float>& b) { double s = 0; for (size_t i = 0; i < a.size(); i++) s += std::fabs(a[i] - b[i]); return s; }
static double harm(const std::vector<float>& x, double hz, size_t a, size_t b) {
    const double w = 2 * M_PI * hz / SR, cw = 2 * std::cos(w); double s1 = 0, s2 = 0;
    for (size_t i = a; i < b; i++) { const double s = x[i] + cw * s1 - s2; s2 = s1; s1 = s; }
    return std::sqrt(std::max(0.0, s1 * s1 + s2 * s2 - cw * s1 * s2)) / ((b - a) / 2.0);
}
static double strongest(const std::vector<float>& x, double lo, double hi, size_t a, size_t b) {
    double bf = lo, bv = -1; for (double f = lo; f <= hi; f += .5) { const double v = harm(x, f, a, b); if (v > bv) { bv = v; bf = f; } } return bf;
}
// a sung vowel: a buzz with falling harmonics, a little breath noise
static std::vector<float> sung(double hz, double secs, double amp) {
    std::vector<float> t((size_t)(secs * SR)); uint32_t s = 777; double ph = 0;
    for (size_t i = 0; i < t.size(); i++) {
        ph += hz / SR; ph -= std::floor(ph);
        double b = 0; for (int h = 1; h <= 18; h++) b += std::sin(2 * M_PI * h * ph) / (h * (1 + (h > 3 ? (h - 3) * .3 : 0)));
        s ^= s << 13; s ^= s >> 17; s ^= s << 5; const double nz = (double)s / 4294967296.0 - .5;
        t[i] = (float)(amp * (b + .02 * nz) * std::min(1.0, i / (0.01 * SR)));
    }
    return t;
}
// the page's vp() defaults with a preset's changes (a tiny JSON merge: keys are replaced in order)
static std::string VP(const std::map<std::string, std::string>& o) {
    std::map<std::string, std::string> d = {{"ch", "\"none\""}, {"corr", "0"}, {"spd", "40"}, {"pitch", "0"}, {"fm", "0"}, {"nv", "1"}, {"spr", "0"}, {"det", "0"}, {"fsp", "0"},
        {"wd", "80"}, {"dbl", "0"}, {"mix", "100"}, {"tune", "0"}, {"harm", "\"uni\""}, {"keep", "true"}, {"key", "0"}, {"scaleN", "\"chrom\""}, {"rg", "\"n\""}};
    for (const auto& kv : o) d[kv.first] = kv.second;
    std::string s = "{"; bool f = true; for (const auto& kv : d) { if (!f) s += ","; f = false; s += "\"" + kv.first + "\":" + kv.second; } return s + "}";
}
int main() {
    std::vector<float> L, R, L2, R2;
    const int64_t D = vox::Voice::latOf(SR, "n");
    const auto v = sung(227, 3, .2);
    const size_t b0 = (size_t)(1.8 * SR), b1 = (size_t)(2.8 * SR);
    // ---- every preset of the page ----
    const std::vector<std::pair<std::string, std::map<std::string, std::string>>> PRE = {
        {"natural", {}}, {"gentle", {{"corr", "60"}, {"spd", "90"}}}, {"tuned", {{"corr", "100"}, {"spd", "25"}}}, {"hard", {{"corr", "100"}, {"spd", "0"}}}, {"rap", {{"corr", "100"}, {"spd", "5"}}},
        {"man", {{"ch", "\"man\""}}}, {"woman", {{"ch", "\"woman\""}}}, {"child", {{"ch", "\"child\""}}}, {"deep", {{"ch", "\"deep\""}}}, {"bright", {{"ch", "\"bright\""}}},
        {"giant", {{"ch", "\"giant\""}}}, {"small", {{"ch", "\"small\""}}}, {"robot", {{"ch", "\"robot\""}, {"corr", "100"}, {"spd", "0"}}},
        {"double", {{"dbl", "60"}, {"wd", "80"}}}, {"wide", {{"dbl", "100"}, {"wd", "100"}, {"corr", "70"}, {"spd", "40"}}},
        {"group", {{"nv", "3"}, {"spr", "25"}, {"det", "12"}, {"fsp", ".6"}, {"wd", "70"}}},
        {"choir", {{"nv", "8"}, {"spr", "45"}, {"det", "18"}, {"fsp", "1.2"}, {"wd", "100"}, {"corr", "80"}, {"spd", "40"}}},
        {"octave", {{"nv", "6"}, {"spr", "30"}, {"det", "10"}, {"fsp", ".8"}, {"wd", "100"}, {"harm", "\"oct\""}, {"corr", "100"}, {"spd", "20"}}},
        {"thirds", {{"nv", "2"}, {"spr", "12"}, {"det", "6"}, {"wd", "60"}, {"harm", "\"third\""}, {"corr", "100"}, {"spd", "20"}, {"scaleN", "\"major\""}}},
        {"chord", {{"nv", "6"}, {"spr", "20"}, {"det", "10"}, {"fsp", ".5"}, {"wd", "100"}, {"harm", "\"triad\""}, {"corr", "100"}, {"spd", "15"}, {"scaleN", "\"major\""}}},
        {"poplead", {{"corr", "100"}, {"spd", "25"}, {"dbl", "25"}, {"wd", "70"}}}, {"pophard", {{"corr", "100"}, {"spd", "0"}, {"dbl", "35"}, {"wd", "80"}}},
        {"popair", {{"corr", "80"}, {"spd", "45"}, {"dbl", "45"}, {"wd", "100"}, {"fm", ".5"}}},
        {"low_range", {{"rg", "\"l\""}, {"corr", "100"}, {"spd", "0"}}}, {"high_range", {{"rg", "\"h\""}, {"corr", "100"}, {"spd", "0"}}}};
    for (const auto& pr : PRE) {
        run(VP(pr.second), L, R, v, 128);
        const double lv = db(rms(L, b0, b1)) - db(rms(v, b0, b1)), lr = db(rms(R, b0, b1)) - db(rms(v, b0, b1));
        const bool ok = finite(L) && finite(R) && rms(L, b0, b1) > 1e-3 && lv > -9 && lv < 6 && lr > -9 && lr < 6 && peak(L) < 1.5 && peak(R) < 1.5 && maxStep(L, 0, D + 4000) < .25;
        check("voice preset " + pr.first + ": finite, sound, level (dB vs dry), no start click", ok, lv);
        if (!ok) printf("     L %.2f dB R %.2f dB, peak %.3f, start step %.3f\n", lv, lr, peak(L), maxStep(L, 0, D + 4000));
    }
    // ---- latency and what it does ----
    run(VP({}), L, R, v, 128);
    { double m = 0; for (size_t i = D; i < v.size(); i++) m = std::max(m, (double)std::fabs(L[i] - v[i - D])); check("natural: the input exactly D = " + std::to_string(D) + " frames late (max diff)", m < 1e-7, m); }
    check("the latency is the page's vxLat (2 x 48000 / 85, rounded)", D == 1129, (double)D);
    run(VP({{"corr", "100"}, {"spd", "0"}}), L, R, v, 128);
    { const double f = strongest(L, 210, 245, b0, b1); check("hard tune, chromatic: 227 Hz is moved to A#3 233.1 Hz (Hz)", std::fabs(f - 233.08) < 1.5, f); }
    run(VP({{"corr", "100"}, {"spd", "0"}, {"scaleN", "\"major\""}}), L, R, v, 128);
    { const double f = strongest(L, 210, 245, b0, b1); check("hard tune, C major: 227 Hz is moved to A3 220 Hz (Hz)", std::fabs(f - 220) < 1.5, f); }
    run(VP({{"corr", "100"}, {"spd", "0"}, {"tune", "-30"}}), L, R, v, 128);
    { const double f = strongest(L, 210, 245, b0, b1), w = 233.08 * std::exp2(-.3 / 12); check("tuning -30 ct: A#3 lands 30 cents low (Hz)", std::fabs(f - w) < 1.5, f); }
    run(VP({{"corr", "0"}, {"pitch", "7"}}), L, R, v, 128);
    { const double f = strongest(L, 300, 360, b0, b1), w = 227 * std::exp2(7.0 / 12); check("pitch +7: 227 Hz comes out a fifth up (Hz)", std::fabs(f - w) < 2, f); }
    run(VP({{"ch", "\"giant\""}}), L, R, v, 128);
    { const double f = strongest(L, 100, 130, b0, b1); check("giant: an octave down (Hz)", std::fabs(f - 113.5) < 1.5, f); }
    run(VP({{"fm", "6"}}), L, R, v, 128); run(VP({{"fm", "0"}, {"pitch", ".0001"}}), L2, R2, v, 128);
    check("formant +6 changes the tone (2.27 kHz harmonic dB, +6 minus 0)", std::fabs(db(harm(L, 2270, b0, b1)) - db(harm(L2, 2270, b0, b1))) > 1.5, db(harm(L, 2270, b0, b1)) - db(harm(L2, 2270, b0, b1)));
    run(VP({{"nv", "8"}, {"spr", "45"}, {"det", "18"}, {"fsp", "1.2"}, {"wd", "100"}}), L, R, v, 128);
    { double s = 0; for (size_t i = b0; i < b1; i++) s += std::fabs(L[i] - R[i]); s /= (b1 - b0); check("choir: left and right differ (mean |L-R|)", s > .005, s); }
    run(VP({{"dbl", "100"}, {"wd", "100"}}), L, R, v, 128);
    { double s = 0; for (size_t i = b0; i < b1; i++) s += std::fabs(L[i] - R[i]); s /= (b1 - b0); check("doubler: left and right differ (mean |L-R|)", s > .005, s); }
    run(VP({{"corr", "100"}, {"spd", "0"}, {"mix", "0"}}), L, R, v, 128);
    { double m = 0; for (size_t i = D; i < v.size(); i++) m = std::max(m, (double)std::fabs(L[i] - v[i - D])); check("mix 0: the input exactly D frames late (max diff)", m < 1e-6, m); }
    { std::vector<float> z(v.size(), 0.f); run(VP({{"nv", "8"}, {"corr", "100"}}), L, R, z, 128); check("silence in, silence out (peak)", peak(L) == 0 && peak(R) == 0, peak(L)); }
    // ---- knobs turned while it plays ----
    {
        const std::string from = VP({{"corr", "60"}, {"spd", "40"}});
        for (const auto& to : {VP({{"corr", "100"}, {"spd", "0"}}), VP({{"corr", "60"}, {"spd", "40"}, {"pitch", "7"}}), VP({{"corr", "60"}, {"spd", "40"}, {"nv", "6"}, {"spr", "30"}, {"det", "10"}}),
                               VP({{"corr", "60"}, {"spd", "40"}, {"mix", "30"}}), VP({}), VP({{"corr", "60"}, {"spd", "40"}, {"fm", "4"}})}) {
            run(from, L, R, v, 128); double base = maxStep(L, D + 4000, L.size());
            run(to, L2, R2, v, 128); base = std::max(base, maxStep(L2, D + 4000, L2.size()));
            run(from, L2, R2, v, 128, [&](vox::Voice& d, size_t i) { if (i == (size_t)(1.5 * SR) / 128 * 128) d.set(jv(to)); });
            const double st = maxStep(L2, D + 4000, L2.size());
            check("turned while playing, no click (largest step / plain): " + to.substr(0, 60), finite(L2) && st < base * 1.6 + .01, st / base);
        }
    }
    // ---- block sizes, repeatability ----
    const std::string cho = VP({{"nv", "6"}, {"spr", "30"}, {"det", "10"}, {"fsp", ".8"}, {"wd", "100"}, {"harm", "\"oct\""}, {"corr", "100"}, {"spd", "20"}, {"dbl", "40"}});
    run(cho, L, R, v, 128); run(cho, L2, R2, v, 128);
    check("two runs give the same bits (sum of differences)", diffSum(L, L2) == 0 && diffSum(R, R2) == 0, diffSum(L, L2));
    for (int bl : {32, 512}) { run(cho, L2, R2, v, bl); check("blocks of " + std::to_string(bl) + " give the same bits as 128", diffSum(L, L2) == 0 && diffSum(R, R2) == 0, diffSum(L, L2)); }
    {   // the graph's path: settings by init() only (no set() before the first block), as albus and the engine do
        RenderContext c; c.sampleRate = SR; vox::Voice d(c); d.init(jv(VP({{"corr", "100"}, {"spd", "0"}, {"nv", "3"}})));
        L.assign(v.size(), 0); R.assign(v.size(), 0);
        for (size_t i = 0; i < v.size(); i += 128) d.process(&v[i], &v[i], &L[i], &R[i], (int)std::min<size_t>(128, v.size() - i));
        const double f = strongest(L, 210, 245, b0, b1);
        check("settings from init() only: plays and corrects (Hz)", finite(L) && std::fabs(f - 233.08) < 1.5, f);
    }
    // ---- cost ----
    {
        const auto t0 = std::chrono::steady_clock::now(); run(VP({{"nv", "8"}, {"spr", "45"}, {"det", "18"}, {"fsp", "1.2"}, {"corr", "80"}, {"dbl", "100"}}), L, R, v, 128);
        const double s = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count(), x = 3.0 / std::max(s, 1e-9);
        printf("info choir of 8 + doubler: %.0f x real time\n", x);
    }
    printf("voice_check: %s %d/%d\n", fails ? "FAIL" : "PASS", total - fails, total);
    return fails ? 1 : 0;
}
