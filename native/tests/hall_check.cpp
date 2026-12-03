// for: task NB FX
// The Hall reverb (dev_hall.h, task NB FX run 40): Hall and Plate ring after a burst for about the set decay and stay
// finite; Freeze holds the tail; Shimmer and Duck change the sound; Size, Decay, Mix and Pre-delay turned while a tone
// plays glide (no click); a block size of 32 or 512 changes nothing; two runs give the same bits; 30 s decay with
// shimmer 100 % on loud noise stays bounded. Run under ASan+UBSan too. Prints one line per check.   build/alhallcheck
#include "../engine/core/dev_hall.h"
#include "../engine/core/json_value.h"
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include <functional>

using namespace al;
static const double SR = 48000;
static int fails = 0, total = 0;
static void check(const std::string& name, bool ok, double v) { total++; if (!ok) fails++; printf("%s %-66s %.6g\n", ok ? "ok  " : "FAIL", name.c_str(), v); }
static JValue jv(const std::string& s) { JValue v; std::string e; if (!parseJson(s, v, e)) { fprintf(stderr, "bad json %s\n", s.c_str()); exit(2); } return v; }

template <class D> static void run(const std::string& init, std::vector<float>& oL, std::vector<float>& oR, const std::vector<float>& in, int block,
                                   std::function<void(D&, size_t)> hook = nullptr, double bpm = 120) {
    RenderContext c; c.sampleRate = SR; c.bpm = bpm; D d(c); d.init(jv(init));
    oL.assign(in.size(), 0); oR.assign(in.size(), 0);
    for (size_t i = 0; i < in.size(); i += block) {
        if (hook) hook(d, i);
        c.currentFrame = (double)i;
        const int m = (int)std::min<size_t>(block, in.size() - i);
        d.process(&in[i], &in[i], &oL[i], &oR[i], m);
    }
}
static double clickRatio(const std::vector<float>& x, double hz, size_t from) {
    const double w2 = std::pow(2 * M_PI * hz / SR, 2); double worst = 0;
    for (size_t i = from + 2; i + 1 < x.size(); i++) {
        double pk = 1e-6; for (size_t k = i > 60 ? i - 60 : 0; k < i + 1 && k < x.size(); k++) pk = std::max(pk, (double)std::fabs(x[k]));
        worst = std::max(worst, std::fabs(x[i] - 2 * x[i - 1] + x[i - 2]) / (pk * w2));
    }
    return worst;
}
static bool finite(const std::vector<float>& x) { for (float v : x) if (!std::isfinite(v)) return false; return true; }
static double rms(const std::vector<float>& x, size_t a = 0, size_t b = 0) { if (!b) b = x.size(); double s = 0; for (size_t i = a; i < b; i++) s += (double)x[i] * x[i]; return std::sqrt(s / std::max<size_t>(1, b - a)); }
static double peak(const std::vector<float>& x) { double p = 0; for (float v : x) p = std::max(p, (double)std::fabs(v)); return p; }
static double db(double v) { return 20 * std::log10(std::max(v, 1e-12)); }
static std::vector<float> sine(double hz, double secs, double a) {
    std::vector<float> t((size_t)(secs * SR)); for (size_t i = 0; i < t.size(); i++) t[i] = (float)(a * std::min(1.0, i / (0.01 * SR)) * std::sin(2 * M_PI * hz * i / SR)); return t;
}

static std::vector<float> burst() { std::vector<float> t((size_t)(6 * SR)); for (size_t i = 0; i < 480; i++) t[i] = (float)(.8 * std::sin(2 * M_PI * 1000 * i / SR)); return t; }

int main() {
    std::vector<float> L, R, L2, R2;
    auto bu = burst();
    for (const char* md : {"hall", "plate"}) {
        char b[200]; snprintf(b, sizeof b, "{\"mode\":\"%s\",\"decay\":2,\"mix\":100,\"pdl\":0}", md);
        run<hall::Hall>(b, L, R, bu, 128);
        const double a = rms(L, (size_t)(.1 * SR), (size_t)(.3 * SR)), c = rms(L, (size_t)(2.0 * SR), (size_t)(2.2 * SR));
        check(std::string(md) + "_tail_falls_about_60dB_in_the_decay (dB from 0.2 s to 2.1 s)", finite(L) && finite(R) && db(a) - db(c) > 35 && db(a) - db(c) < 85, db(a) - db(c));
        check(std::string(md) + "_stereo (L and R differ)", rms(L) > 1e-4 && L != R, rms(L));
        check(std::string(md) + "_sleeps_after_the_tail (last 0.5 s exactly 0)", peak(std::vector<float>(L.end() - (size_t)(.5 * SR), L.end())) == 0, 0);
    }
    // a longer decay rings longer
    run<hall::Hall>("{\"decay\":6,\"mix\":100,\"pdl\":0}", L, R, bu, 128); const double d6 = rms(L, (size_t)(2 * SR), (size_t)(2.5 * SR));
    run<hall::Hall>("{\"decay\":1,\"mix\":100,\"pdl\":0}", L2, R2, bu, 128); const double d1 = rms(L2, (size_t)(2 * SR), (size_t)(2.5 * SR));
    check("decay_knob_6s_rings_longer_than_1s (dB at 2 s)", db(d6) - db(d1) > 30, db(d6) - db(d1));
    // Freeze: turned on at 0.3 s, the tail is still there at 5 s
    run<hall::Hall>("{\"decay\":1,\"mix\":100}", L, R, bu, 128, [](hall::Hall& d, size_t i) { if (i == (size_t)(.3 * SR) / 128 * 128) d.set(jv("{\"decay\":1,\"mix\":100,\"freeze\":1}")); });
    check("freeze_holds_the_tail (dB at 5 s vs 0.5 s)", db(rms(L, (size_t)(5 * SR), (size_t)(5.5 * SR))) - db(rms(L, (size_t)(.5 * SR), (size_t)(.7 * SR))) > -12, db(rms(L, (size_t)(5 * SR), (size_t)(5.5 * SR))) - db(rms(L, (size_t)(.5 * SR), (size_t)(.7 * SR))));
    // Shimmer changes the tail; Duck lowers the wet under a held tone
    run<hall::Hall>("{\"decay\":4,\"mix\":100,\"shim\":80}", L, R, bu, 128); run<hall::Hall>("{\"decay\":4,\"mix\":100,\"shim\":0}", L2, R2, bu, 128);
    double dd = 0; for (size_t i = 0; i < L.size(); i++) dd += std::fabs(L[i] - L2[i]);
    check("shimmer_changes_the_tail (sum of differences)", dd > 1, dd);
    auto tone = sine(330, 3, .5);
    run<hall::Hall>("{\"decay\":2,\"mix\":100,\"duck\":100}", L, R, tone, 128); run<hall::Hall>("{\"decay\":2,\"mix\":100,\"duck\":0}", L2, R2, tone, 128);
    check("duck_lowers_the_wet_under_a_tone (dB)", db(rms(L, SR, 2 * SR)) - db(rms(L2, SR, 2 * SR)) < -10, db(rms(L, SR, 2 * SR)) - db(rms(L2, SR, 2 * SR)));
    // knob jumps while a tone plays glide (no click), dry/wet at 50 %
    for (const char* k : {"size", "decay", "mix", "pdl", "out", "width", "damp"}) {
        const std::string a = std::string("{\"mix\":50,\"decay\":2,\"size\":1,\"pdl\":20,\"out\":0,\"width\":100,\"damp\":7000}");
        std::string bj = a; const std::string key = std::string("\"") + k + "\":";
        const size_t pos = bj.find(key) + key.size(), end = bj.find_first_of(",}", pos);
        const char* nv = !strcmp(k, "size") ? "2" : !strcmp(k, "decay") ? "12" : !strcmp(k, "mix") ? "100" : !strcmp(k, "pdl") ? "300" : !strcmp(k, "out") ? "-12" : !strcmp(k, "width") ? "0" : "800";
        bj.replace(pos, end - pos, nv);
        run<hall::Hall>(a, L, R, tone, 128, [&](hall::Hall& d, size_t i) { if (i == 9600) d.set(jv(bj)); });
        std::vector<float> ref; run<hall::Hall>(a, ref, R2, tone, 128);
        // compare the jump's neighbourhood with the same moment untouched: no single-sample step
        double worst = 0; for (size_t i = 9600; i < 9600 + 4800; i++) worst = std::max(worst, std::fabs((double)L[i] - 2 * L[i - 1] + L[i - 2]));
        double base = 0; for (size_t i = 9600; i < 9600 + 4800; i++) base = std::max(base, std::fabs((double)ref[i] - 2 * ref[i - 1] + ref[i - 2]));
        check(std::string("knob_") + k + "_jump_glides_no_click (2nd-diff ratio)", worst < 3 * base + 1e-4, worst / std::max(base, 1e-9));
    }
    // block size 32 vs 512, two runs bit identical
    const char* full = "{\"decay\":3,\"mix\":60,\"shim\":40,\"duck\":30,\"mod\":60,\"freeze\":0}";
    run<hall::Hall>(full, L, R, tone, 32); run<hall::Hall>(full, L2, R2, tone, 512);
    double md = 0; for (size_t i = 0; i < L.size(); i++) md = std::max(md, (double)std::fabs(L[i] - L2[i]));
    check("block_32_vs_512 (max diff)", md < 1e-4, md);
    run<hall::Hall>(full, L2, R2, tone, 32);
    check("two_runs_bit_identical", L == L2 && R == R2, 0);
    // the extreme: 30 s decay, shimmer 100 %, size 2 on loud noise, then 10 s of silence: bounded
    std::vector<float> nz((size_t)(12 * SR)); dsp::Noise n; for (size_t i = 0; i < (size_t)(2 * SR); i++) nz[i] = (float)(0.9 * n.next());
    run<hall::Hall>("{\"decay\":30,\"shim\":100,\"size\":2,\"mix\":100,\"mod\":100,\"diff\":100}", L, R, nz, 128);
    check("extreme_30s_shimmer_100_bounded (peak)", finite(L) && finite(R) && peak(L) < 8, peak(L));
    printf("alhallcheck: %d of %d passed\n", total - fails, total);
    return fails ? 1 : 0;
}
