// for: task NB FX
// Filter v2 and the Auto Filter (dev_filt.h, task NB FX run 39): every model makes sound and stays finite and bounded at
// full resonance and drive on loud noise; knobs turned while a tone plays glide (no click); a block size of 32 or 512
// changes nothing; two runs give the same bits; the cutoff acts as named; the Auto Filter's synced LFO moves the cutoff
// and its envelope opens it. Run under ASan+UBSan too. Prints one line per check.   build/alfiltcheck
#include "../engine/core/dev_filt.h"
#include "../engine/core/json_value.h"
#include <cstdio>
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

int main() {
    std::vector<float> L, R, L2, R2;
    std::vector<float> nz((size_t)(3 * SR)); dsp::Noise n; for (auto& v : nz) v = (float)(0.9 * n.next());
    // every model and shape: sound out, finite, bounded with resonance 100 % and drive 100 % on loud noise, 1x and 2x
    const char* models[] = {"ladder", "diode", "ms20", "svf12", "svf24", "comb", "formant"};
    const char* modes[] = {"lp", "bp", "hp", "notch", "peak"};
    for (const char* m : models) for (const char* md : modes) for (const char* os : {"2x", "1x"}) {
        if (std::string(m) != "svf12" && std::string(m) != "svf24" && std::string(md) != "lp" && !(std::string(m) == "comb" && std::string(md) == "notch")) continue;
        char b[256]; snprintf(b, sizeof b, "{\"model\":\"%s\",\"mode\":\"%s\",\"os\":\"%s\",\"freq\":900,\"res\":100,\"drive\":100,\"mix\":100,\"out\":0,\"vowel\":2}", m, md, os);
        run<flt::Filter2>(b, L, R, nz, 128);
        const double pk = peak(L), r = rms(L);
        check(std::string("filter2_") + m + "_" + md + "_" + os + "_extreme_bounded (peak)", finite(L) && finite(R) && pk < 8 && r > 1e-3, pk);
    }
    // the cutoff acts as named: a 4 kHz tone through a clean low pass at 500 Hz is far quieter than at 16 kHz
    auto t4 = sine(4000, 1, .5);
    for (const char* m : {"ladder", "diode", "ms20", "svf12", "svf24"}) {
        char lo[200], hi[200];
        snprintf(lo, sizeof lo, "{\"model\":\"%s\",\"mode\":\"lp\",\"freq\":500,\"res\":0}", m); snprintf(hi, sizeof hi, "{\"model\":\"%s\",\"mode\":\"lp\",\"freq\":16000,\"res\":0}", m);
        run<flt::Filter2>(lo, L, R, t4, 128); const double a = rms(L, SR / 2); run<flt::Filter2>(hi, L, R, t4, 128); const double b2 = rms(L, SR / 2);
        check(std::string("filter2_") + m + "_cutoff_cuts (dB 16k minus 500 Hz on a 4 kHz tone)", db(b2) - db(a) > 20, db(b2) - db(a));
    }
    // knob jumps while a tone plays glide
    const double hz = 1000; auto tone = sine(hz, 1.5, .4);
    for (const char* m : {"ladder", "svf24", "ms20"}) {
        char b[200]; snprintf(b, sizeof b, "{\"model\":\"%s\",\"mode\":\"lp\",\"freq\":3000,\"res\":30}", m);
        run<flt::Filter2>(b, L, R, tone, 128, [](flt::Filter2& d, size_t i) {
            if (i == 19200) d.set(jv("{\"freq\":400}")); if (i == 28800) d.set(jv("{\"res\":70}")); if (i == 38400) d.set(jv("{\"freq\":2500}"));
            if (i == 48000) d.set(jv("{\"mix\":0}")); if (i == 57600) d.set(jv("{\"mix\":100,\"out\":-12}")); });
        check(std::string("filter2_") + m + "_knob_jumps_glide_no_click (2nd-diff ratio)", clickRatio(L, hz, 9600) < 3, clickRatio(L, hz, 9600));
    }
    const char* f2 = "{\"model\":\"diode\",\"mode\":\"lp\",\"freq\":700,\"res\":80,\"drive\":35}";
    run<flt::Filter2>(f2, L, R, nz, 32); run<flt::Filter2>(f2, L2, R2, nz, 512);
    check("filter2_block_32_equals_block_512", L == L2 && R == R2, 0);
    // the Auto Filter: every type, Hi-Fi on and off, LFO and envelope at full, bounded
    const char* types[] = {"lp12", "lp24", "hp12", "hp24", "bp", "notch", "peak", "formant", "comb", "ladder", "diode", "ms20"};
    for (const char* t : types) for (const char* q : {"clean", "classic"}) {
        char b[300]; snprintf(b, sizeof b, "{\"type\":\"%s\",\"q\":\"%s\",\"freq\":800,\"res\":%s,\"drive\":60,\"lamt\":100,\"lrate\":7,\"lshape\":\"square\",\"env\":100,\"erel\":20,\"mix\":100,\"vowel\":3}",
                                       t, q, std::string(t) == "comb" ? "-0.95" : "20");
        run<flt::AutoFilter>(b, L, R, nz, 128);
        check(std::string("afilt_") + t + "_" + q + "_all_max_bounded (peak)", finite(L) && finite(R) && peak(L) < 8 && rms(L) > 1e-4, peak(L));
    }
    // a synced 1/4 sine LFO at 120 bpm (2 Hz) moves a 2 kHz tone through a low pass; lamt 0 holds it still
    auto t2 = sine(2000, 2, .4);
    auto spread = [&](const std::vector<float>& x) { double mx = 0, mn = 1e9; for (size_t a = SR / 4; a + 1200 < x.size(); a += 1200) { const double v = rms(x, a, a + 1200); mx = std::max(mx, v); mn = std::min(mn, v); } return db(mx) - db(std::max(mn, 1e-9)); };
    run<flt::AutoFilter>("{\"type\":\"lp24\",\"q\":\"clean\",\"freq\":1500,\"res\":2,\"lamt\":60,\"lsync\":\"1/4\"}", L, R, t2, 128);
    const double s1 = spread(L);
    run<flt::AutoFilter>("{\"type\":\"lp24\",\"q\":\"clean\",\"freq\":1500,\"res\":2,\"lamt\":0,\"lsync\":\"1/4\"}", L, R, t2, 128);
    check("afilt_synced_lfo_sweeps (level spread dB, lamt 60 minus 0)", s1 - spread(L) > 6, s1 - spread(L));
    // the envelope opens the filter: a loud 4 kHz tone through a low pass at 300 Hz gets louder with env +100
    run<flt::AutoFilter>("{\"type\":\"lp24\",\"q\":\"clean\",\"freq\":300,\"res\":1,\"env\":100,\"erel\":50}", L, R, t4, 128); const double eo = rms(L, SR / 2);
    run<flt::AutoFilter>("{\"type\":\"lp24\",\"q\":\"clean\",\"freq\":300,\"res\":1,\"env\":0,\"erel\":50}", L, R, t4, 128); const double ec = rms(L, SR / 2);
    check("afilt_envelope_opens (dB env 100 minus env 0)", db(eo) - db(ec) > 10, db(eo) - db(ec));
    // knob jumps glide on the Auto Filter too; block sizes; two runs
    run<flt::AutoFilter>("{\"type\":\"lp24\",\"q\":\"clean\",\"freq\":3000,\"res\":1.5}", L, R, tone, 128, [](flt::AutoFilter& d, size_t i) {
        if (i == 19200) d.set(jv("{\"freq\":500}")); if (i == 28800) d.set(jv("{\"lamt\":50,\"lrate\":0.5}")); if (i == 38400) d.set(jv("{\"mix\":0}"));
        if (i == 48000) d.set(jv("{\"mix\":100,\"drive\":70}")); });
    check("afilt_knob_jumps_glide_no_click (2nd-diff ratio)", clickRatio(L, hz, 9600) < 3, clickRatio(L, hz, 9600));
    const char* af = "{\"type\":\"bp\",\"q\":\"clean\",\"freq\":900,\"res\":6,\"lamt\":55,\"lsync\":\"1/8\",\"env\":40,\"mix\":100}";
    run<flt::AutoFilter>(af, L, R, nz, 32); run<flt::AutoFilter>(af, L2, R2, nz, 512);
    double md = 0; for (size_t i = 0; i < L.size(); i++) md = std::max(md, (double)std::fabs(L[i] - L2[i]));
    check("afilt_synced_block_32_vs_512 (max diff)", md < 1e-4, md);
    run<flt::AutoFilter>(af, L, R, nz, 128); run<flt::AutoFilter>(af, L2, R2, nz, 128);
    check("afilt_two_runs_bit_identical", L == L2 && R == R2, 0);
    printf("filt_check: %s %d/%d\n", fails ? "FAIL" : "PASS", total - fails, total);
    return fails ? 1 : 0;
}
