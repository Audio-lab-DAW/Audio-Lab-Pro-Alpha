// for: task NB FX
// The Pro EQ's linear-phase mode (dev_eq.h, task NB FX run 54, lane L's SND-5b, f.p.lin): exactly 2048 frames late at
// 48 and 44.1 kHz and at any call size, a symmetric impulse response, the same level per frequency as the normal mode
// within a fraction of a dB, blocks of 32, 128 and 500 alike, a knob turned on sounding audio and both mode switches
// without a click, dynamic bands and mid/side work, a hot input stays finite. Run under ASan+UBSan too.   build/aleqlincheck
#include "../engine/core/dev_eq.h"
#include "../engine/core/json_value.h"
#include <cstdio>
#include <cstdlib>

using namespace al;
static double SR = 48000;
static int fails = 0, total = 0;
static void check(const std::string& name, bool ok, double v) { total++; if (!ok) fails++; printf("%s %-78s %.6g\n", ok ? "ok  " : "FAIL", name.c_str(), v); }
static JValue jv(const std::string& s) { JValue v; std::string e; if (!parseJson(s, v, e)) { fprintf(stderr, "bad json %s\n", s.c_str()); exit(2); } return v; }
static std::vector<float> sine(double hz, double secs, double amp) {
    std::vector<float> t((size_t)(secs * SR)); for (size_t i = 0; i < t.size(); i++) t[i] = (float)(amp * std::min(1.0, i / (0.01 * SR)) * std::sin(2 * M_PI * hz * i / SR)); return t;
}
static double harm(const std::vector<float>& x, double hz, size_t a, size_t b) {
    const double w = 2 * M_PI * hz / SR, cw = 2 * std::cos(w); double s1 = 0, s2 = 0;
    for (size_t i = a; i < b; i++) { const double s = x[i] + cw * s1 - s2; s2 = s1; s1 = s; }
    return std::sqrt(std::max(0.0, s1 * s1 + s2 * s2 - cw * s1 * s2)) / ((b - a) / 2.0);
}
static double db(double v) { return 20 * std::log10(std::max(v, 1e-12)); }
static bool finite(const std::vector<float>& x) { for (float v : x) if (!std::isfinite(v)) return false; return true; }
static double maxStep(const std::vector<float>& x, size_t a, size_t b) { double m = 0; for (size_t i = a + 1; i < b && i < x.size(); i++) m = std::max(m, (double)std::fabs(x[i] - x[i - 1])); return m; }
// changes: at frame f, send settings s
struct Chg { size_t f; std::string s; };
static void run(const std::string& p, const std::vector<float>& L, const std::vector<float>& R, std::vector<float>& oL, std::vector<float>& oR, int block,
                const std::vector<Chg>& ch = {}) {
    RenderContext c; c.sampleRate = SR; eq::ProEQ d(c); d.init(jv(p)); d.ready();
    oL.assign(L.size(), 0); oR.assign(L.size(), 0);
    size_t k = 0;
    for (size_t i = 0; i < L.size(); i += block) {
        while (k < ch.size() && ch[k].f <= i) d.set(jv(ch[k++].s));
        const int m = (int)std::min<size_t>(block, L.size() - i);
        d.process(&L[i], &R[i], &oL[i], &oR[i], m);
    }
}
static std::string EQ(const std::string& bands, bool lin, const std::string& extra = "") { return "{\"bands\":[" + bands + "],\"gs\":100,\"out\":0,\"lin\":" + (lin ? "true" : "false") + extra + "}"; }
static const std::string BELL = "{\"on\":true,\"t\":\"peaking\",\"f\":1000,\"q\":1,\"g\":6}";
static const std::string FULL = "{\"on\":true,\"t\":\"highpass\",\"f\":60,\"q\":.7,\"g\":0,\"sl\":24},{\"on\":true,\"t\":\"lowshelf\",\"f\":200,\"q\":.7,\"g\":-3},"
                                "{\"on\":true,\"t\":\"peaking\",\"f\":1000,\"q\":1.5,\"g\":6},{\"on\":true,\"t\":\"highshelf\",\"f\":8000,\"q\":.7,\"g\":4},{\"on\":true,\"t\":\"lowpass\",\"f\":16000,\"q\":.7,\"g\":0,\"sl\":12}";

int main() {
    std::vector<float> L, R, L2, R2;
    for (double rate : {48000.0, 44100.0}) {
        SR = rate; const std::string at = rate == 48000 ? " 48k" : " 44.1k";
        std::vector<float> imp((size_t)SR, 0.f); imp[100] = 1;
        run(EQ(FULL, true), imp, imp, L, R, 128);
        size_t pk = 0; for (size_t i = 0; i < L.size(); i++) if (std::fabs(L[i]) > std::fabs(L[pk])) pk = i;
        check("eqlin_latency_exactly_2048" + at + " (frames)", pk == 100 + 2048, (double)pk - 100);
        double asym = 0, en = 0; for (int k = 1; k < 1900; k++) { asym += std::fabs(L[pk + k] - L[pk - k]); en += std::fabs(L[pk + k]); }
        check("eqlin_impulse_response_symmetric" + at + " (rel)", finite(L) && asym < 1e-3 * en + 1e-6, asym / std::max(en, 1e-12));
        run(EQ(FULL, true), imp, imp, L2, R2, 37);
        double dd = 0; for (size_t i = 0; i < L.size(); i++) dd = std::max(dd, (double)std::fabs(L[i] - L2[i]));
        check("eqlin_call_size_37_same_as_128" + at, dd < 1e-6, dd);
        for (double hz : {40.0, 100.0, 200.0, 1000.0, 3000.0, 10000.0}) {
            const auto x = sine(hz, 1.5, .25);
            run(EQ(FULL, true), x, x, L, R, 128); run(EQ(FULL, false), x, x, L2, R2, 128);
            const size_t a = (size_t)(.6 * SR), b = (size_t)(1.4 * SR);
            const double d = db(harm(L, hz, a, b)) - db(harm(L2, hz, a, b));
            char nm[96]; snprintf(nm, sizeof nm, "eqlin_level_matches_normal_mode at %g Hz%s (dB)", hz, at.c_str());
            check(nm, std::fabs(d) < (hz < 50 ? 2.0 : .25), d);   // 40 Hz sits on a 24 dB/oct cut's slope: 3841 taps resolve ~12 Hz (the web's 4096 alike)
        }
    }
    SR = 48000;
    const auto tone = sine(1000, 3, .3);
    const size_t a = (size_t)(1.0 * SR), b = (size_t)(2.0 * SR);
    // blocks 32 and 500
    run(EQ(FULL, true), tone, tone, L, R, 32); run(EQ(FULL, true), tone, tone, L2, R2, 500);
    { double dd = 0; for (size_t i = 0; i < L.size(); i++) dd = std::max(dd, (double)std::fabs(L[i] - L2[i])); check("eqlin_blocks_32_and_500_identical", dd < 1e-6, dd); }
    // a knob turned on sounding audio: the bell from +6 to -6 dB at 1 s, no click (step vs a static +6 run)
    run(EQ(BELL, true), tone, tone, L2, R2, 128);
    run(EQ(BELL, true), tone, tone, L, R, 128, {{a, EQ("{\"on\":true,\"t\":\"peaking\",\"f\":1000,\"q\":1,\"g\":-6}", true)}});
    { const double s1 = maxStep(L, a, a + SR / 2), s0 = maxStep(L2, a, a + SR / 2);
      check("eqlin_knob_change_no_click (step vs static)", s1 < 1.05 * s0, s1 / s0);
      const double g = db(harm(L, 1000, b, b + SR / 2)) - db(harm(tone, 1000, b, b + SR / 2));
      check("eqlin_knob_change_lands (dB, -6 wanted)", std::fabs(g + 6) < .3, g); }
    // mode switches on sounding audio: on at 1 s, off at 2 s; no click (no step above the tone's own largest)
    run(EQ(BELL, false), tone, tone, L, R, 128, {{a, EQ(BELL, true)}, {b, EQ(BELL, false)}});
    { const double s0 = maxStep(L2, a, b), s1 = maxStep(L, a - 128, a + SR / 10), s2 = maxStep(L, b - 128, b + SR / 10);
      check("eqlin_switch_on_no_click (step vs static)", finite(L) && s1 < 1.05 * s0, s1 / s0);
      check("eqlin_switch_off_no_click (step vs static)", s2 < 1.05 * s0, s2 / s0);
      const double g = db(harm(L, 1000, a + SR / 10, b - 128)) - db(harm(tone, 1000, a + SR / 10, b - 128));
      check("eqlin_after_switch_on_plays_the_bell (dB, +6 wanted)", std::fabs(g - 6) < .3, g); }
    // a dynamic band in linear phase: a loud 220 Hz tone turned down by about the range
    const auto loud = sine(220, 2, .5);
    run(EQ("{\"on\":true,\"t\":\"peaking\",\"f\":220,\"q\":1.8,\"g\":0,\"dyn\":1,\"dr\":-6,\"th\":-28}", true), loud, loud, L, R, 128);
    { const double d = db(harm(L, 220, a, (size_t)(1.9 * SR))) - db(harm(loud, 220, a, (size_t)(1.9 * SR)));
      check("eqlin_dynamic_band (dB)", finite(L) && d < -4.5 && d > -7.5, d); }
    // mid/side: a bell on the side only; a pure-side input is raised, a pure-mid one is not
    { std::vector<float> n(tone.size()); for (size_t i = 0; i < n.size(); i++) n[i] = -tone[i];
      const std::string sb = "{\"on\":true,\"t\":\"peaking\",\"f\":1000,\"q\":1,\"g\":6,\"pl\":\"s\"}";
      run(EQ(sb, true), tone, n, L, R, 128); const double ds = db(harm(L, 1000, a, b)) - db(harm(tone, 1000, a, b));
      run(EQ(sb, true), tone, tone, L2, R2, 128); const double dm = db(harm(L2, 1000, a, b)) - db(harm(tone, 1000, a, b));
      check("eqlin_mid_side_side_band_raises_side (dB)", std::fabs(ds - 6) < .3, ds);
      check("eqlin_mid_side_mid_untouched (dB)", std::fabs(dm) < .1, dm); }
    // the auto gain and out still apply; hot input finite; mono input
    { const auto hot = sine(100, 1, 8); run(EQ(FULL, true, ",\"auto\":true"), hot, hot, L, R, 64); check("eqlin_hot_input_finite", finite(L) && finite(R), db(harm(L, 100, SR / 2, SR))); }
    printf("eqlin_check: %d of %d passed\n", total - fails, total);
    return fails ? 1 : 0;
}
