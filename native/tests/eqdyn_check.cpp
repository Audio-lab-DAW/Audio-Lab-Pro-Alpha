// for: task NB FX
// The Pro EQ's dynamic bands (dev_eq.h, task NB FX run 53, lane L's SND-5a): a loud tone in a dynamic bell's band is turned
// down by about its range (up for a positive range), a quiet one is left alone; the same on a shelf, a tilt and on the side
// of a mid/side EQ; the sidechain key (lane K's row) drives the band instead of the input; the move is click free and
// blocks of 32 and 512 sound the same within a fraction of a dB; a static band is untouched; the 'Tight bass' preset
// works; finite under a hot input. Also the sidechain key of the Compressor and the Gate (lane K's row, run 53): a loud key
// compresses a quiet input, a silent key shuts the gate, a loud one opens it. Run under ASan+UBSan too.   build/aleqdyncheck
#include "../engine/core/dev_eq.h"
#include "../engine/core/dev_comp.h"
#include "../engine/core/dev_dynamics.h"
#include "../engine/core/json_value.h"
#include <cstdio>
#include <cstdlib>

using namespace al;
static const double SR = 48000;
static int fails = 0, total = 0;
static void check(const std::string& name, bool ok, double v) { total++; if (!ok) fails++; printf("%s %-78s %.6g\n", ok ? "ok  " : "FAIL", name.c_str(), v); }
static JValue jv(const std::string& s) { JValue v; std::string e; if (!parseJson(s, v, e)) { fprintf(stderr, "bad json %s\n", s.c_str()); exit(2); } return v; }
static std::vector<float> sine(double hz, double secs, double amp, double ph = 0) {
    std::vector<float> t((size_t)(secs * SR)); for (size_t i = 0; i < t.size(); i++) t[i] = (float)(amp * std::min(1.0, i / (0.01 * SR)) * std::sin(2 * M_PI * hz * i / SR + ph)); return t;
}
static double harm(const std::vector<float>& x, double hz, size_t a, size_t b) {
    const double w = 2 * M_PI * hz / SR, cw = 2 * std::cos(w); double s1 = 0, s2 = 0;
    for (size_t i = a; i < b; i++) { const double s = x[i] + cw * s1 - s2; s2 = s1; s1 = s; }
    return std::sqrt(std::max(0.0, s1 * s1 + s2 * s2 - cw * s1 * s2)) / ((b - a) / 2.0);
}
static double db(double v) { return 20 * std::log10(std::max(v, 1e-12)); }
static bool finite(const std::vector<float>& x) { for (float v : x) if (!std::isfinite(v)) return false; return true; }
static double maxStep(const std::vector<float>& x, size_t a, size_t b) { double m = 0; for (size_t i = a + 1; i < b; i++) m = std::max(m, (double)std::fabs(x[i] - x[i - 1])); return m; }
static void run(const std::string& p, const std::vector<float>& L, const std::vector<float>& R, std::vector<float>& oL, std::vector<float>& oR, int block,
                const std::vector<float>* key = nullptr) {
    RenderContext c; c.sampleRate = SR; eq::ProEQ d(c); d.init(jv(p)); d.ready();
    oL.assign(L.size(), 0); oR.assign(L.size(), 0);
    if (key) { d.keyL = key->data(); d.keyR = key->data(); }
    for (size_t i = 0; i < L.size(); i += block) {
        const int m = (int)std::min<size_t>(block, L.size() - i);
        d.keyPos = (int)i;
        d.process(&L[i], &R[i], &oL[i], &oR[i], m);
    }
}
static std::string EQ(const std::string& band, const std::string& extra = "") { return "{\"bands\":[" + band + "],\"gs\":100,\"out\":0" + extra + "}"; }

int main() {
    std::vector<float> L, R, L2, R2;
    const size_t a = (size_t)(1.0 * SR), b = (size_t)(2.0 * SR);
    const auto loud = sine(220, 2, .5), quiet = sine(220, 2, .003);
    const std::string bell = "{\"on\":true,\"t\":\"peaking\",\"f\":220,\"q\":1.8,\"g\":0";
    // a loud tone in the band: turned down by about the range; a quiet one left alone
    run(EQ(bell + ",\"dyn\":1,\"dr\":-6,\"th\":-28}"), loud, loud, L, R, 128);
    const double dl = db(harm(L, 220, a, b)) - db(harm(loud, 220, a, b));
    check("eqdyn_loud_tone_turned_down_by_the_range (dB)", finite(L) && dl < -5 && dl > -7, dl);
    run(EQ(bell + ",\"dyn\":1,\"dr\":-6,\"th\":-28}"), quiet, quiet, L, R, 128);
    const double dq = db(harm(L, 220, a, b)) - db(harm(quiet, 220, a, b));
    check("eqdyn_quiet_tone_left_alone (dB)", std::fabs(dq) < .2, dq);
    run(EQ(bell + ",\"dyn\":1,\"dr\":6,\"th\":-28}"), loud, loud, L, R, 128);
    const double du = db(harm(L, 220, a, b)) - db(harm(loud, 220, a, b));
    check("eqdyn_positive_range_turns_up (dB)", du > 5 && du < 7, du);
    run(EQ(bell + ",\"dr\":-6,\"th\":-28}"), loud, loud, L, R, 128);
    const double ds = db(harm(L, 220, a, b)) - db(harm(loud, 220, a, b));
    check("eqdyn_static_band_untouched (dB)", std::fabs(ds) < .05, ds);
    // a tone outside the band (3 kHz) does not trigger it
    const auto hi = sine(3000, 2, .5); std::vector<float> mix(hi.size()); for (size_t i = 0; i < mix.size(); i++) mix[i] = hi[i] + quiet[i];
    run(EQ(bell + ",\"dyn\":1,\"dr\":-6,\"th\":-28}"), mix, mix, L, R, 128);
    const double dout = db(harm(L, 220, a, b)) - db(harm(quiet, 220, a, b));
    check("eqdyn_tone_outside_the_band_does_not_trigger (dB at 220)", std::fabs(dout) < .5, dout);
    // shelf and tilt
    run(EQ("{\"on\":true,\"t\":\"lowshelf\",\"f\":400,\"q\":.7,\"g\":0,\"dyn\":1,\"dr\":-8,\"th\":-30}"), loud, loud, L, R, 128);
    const double dsh = db(harm(L, 220, a, b)) - db(harm(loud, 220, a, b));
    check("eqdyn_low_shelf_moves (dB)", dsh < -3, dsh);
    run(EQ("{\"on\":true,\"t\":\"tilt\",\"f\":1000,\"q\":1,\"g\":0,\"dyn\":1,\"dr\":-6,\"th\":-40}"), loud, loud, L, R, 128);
    check("eqdyn_tilt_works (finite, dB)", finite(L) && finite(R), db(harm(L, 220, a, b)) - db(harm(loud, 220, a, b)));
    // mid/side: a dynamic band on the side; the input is pure side (L = -R): turned down
    std::vector<float> nloud(loud.size()); for (size_t i = 0; i < loud.size(); i++) nloud[i] = -loud[i];
    run(EQ(bell + ",\"pl\":\"s\",\"dyn\":1,\"dr\":-6,\"th\":-28}"), loud, nloud, L, R, 128);
    const double dms = db(harm(L, 220, a, b)) - db(harm(loud, 220, a, b));
    check("eqdyn_side_band_in_mid_side (dB)", dms < -4.5 && dms > -7.5, dms);
    // the key drives the band: a quiet input with a loud key is turned down
    run(EQ(bell + ",\"dyn\":1,\"dr\":-6,\"th\":-28}"), quiet, quiet, L, R, 128, &loud);
    const double dk = db(harm(L, 220, a, b)) - db(harm(quiet, 220, a, b));
    check("eqdyn_sidechain_key_drives_the_band (dB)", dk < -5 && dk > -7, dk);
    // click free: a loud burst enters at 1 s; the largest step stays near the static band's
    std::vector<float> burst(loud.size()); for (size_t i = 0; i < burst.size(); i++) burst[i] = i < a ? quiet[i] : loud[i];
    run(EQ(bell + ",\"dr\":-6,\"th\":-28}"), burst, burst, L2, R2, 128);
    run(EQ(bell + ",\"dyn\":1,\"dr\":-6,\"th\":-28}"), burst, burst, L, R, 128);
    const double s1 = maxStep(L, a, a + (size_t)(.2 * SR)), s0 = maxStep(L2, a, a + (size_t)(.2 * SR));
    check("eqdyn_no_click_when_the_band_moves (step vs static)", s1 < 1.2 * s0, s1 / std::max(s0, 1e-12));
    // block sizes
    run(EQ(bell + ",\"dyn\":1,\"dr\":-6,\"th\":-28}"), burst, burst, L, R, 32);
    run(EQ(bell + ",\"dyn\":1,\"dr\":-6,\"th\":-28}"), burst, burst, L2, R2, 512);
    const double bd = std::fabs(db(harm(L, 220, a + SR / 4, b)) - db(harm(L2, 220, a + SR / 4, b)));
    check("eqdyn_blocks_32_and_512_sound_the_same (dB)", bd < .3, bd);
    // the page's 'Tight bass' preset (EQPRE.bass) on a loud 220 Hz tone
    run(EQ("{\"on\":true,\"t\":\"highpass\",\"f\":32,\"q\":.7,\"g\":0,\"sl\":36},{\"on\":true,\"t\":\"peaking\",\"f\":90,\"q\":1,\"g\":2},{\"on\":true,\"t\":\"peaking\",\"f\":220,\"q\":1.8,\"g\":-4,\"dyn\":1,\"dr\":-6,\"th\":-28},{\"on\":true,\"t\":\"lowpass\",\"f\":6000,\"q\":.7,\"g\":0,\"sl\":12}"), loud, loud, L, R, 128);
    const double dt = db(harm(L, 220, a, b)) - db(harm(loud, 220, a, b));
    check("eqdyn_tight_bass_preset (dB at 220, static -4 plus the move)", finite(L) && dt < -8 && dt > -11.5, dt);
    // hot input
    const auto hot = sine(220, 2, 4);
    run(EQ(bell + ",\"dyn\":1,\"dr\":12,\"th\":-60}"), hot, hot, L, R, 64);
    check("eqdyn_hot_input_stays_finite", finite(L) && finite(R), db(harm(L, 220, a, b)));
    // the Compressor and the Gate with a key
    auto dev = [&](Processor& d, const std::string& pj, const std::vector<float>& in, const std::vector<float>* key, std::vector<float>& o) {
        d.init(jv(pj)); d.ready(); o.assign(in.size(), 0); std::vector<float> oR(in.size());
        if (key) { d.keyL = key->data(); d.keyR = key->data(); }
        for (size_t i = 0; i < in.size(); i += 128) { const int m = (int)std::min<size_t>(128, in.size() - i); d.keyPos = (int)i; d.process(&in[i], &in[i], &o[i], &oR[i], m); }
    };
    const auto mid = sine(220, 2, .05), kick = sine(60, 2, .9);
    const std::string CJ = "{\"threshold\":-30,\"ratio\":8,\"attack\":3,\"release\":250,\"makeup\":0}";
    { RenderContext c; c.sampleRate = SR; comp::Comp d0(c), d1(c); std::vector<float> o0, o1;
      dev(d0, CJ, mid, nullptr, o0); dev(d1, CJ, mid, &kick, o1);
      const double r = db(harm(o1, 220, a, b)) - db(harm(o0, 220, a, b));
      check("sidechain_compressor_loud_key_turns_a_quiet_input_down (dB)", finite(o1) && r < -6, r); }
    const std::string GJ = "{\"thr\":-40,\"hyst\":4,\"floor\":-80,\"att\":1,\"rel\":120,\"hold\":40}";
    { RenderContext c; c.sampleRate = SR; dyn::Gate d0(c), d1(c); std::vector<float> o0, o1; const std::vector<float> zero(mid.size(), 0.f);
      dev(d0, GJ, mid, &zero, o0); dev(d1, GJ, mid, &kick, o1);
      const double shut = db(harm(o0, 220, a, b)) - db(harm(mid, 220, a, b)), open = db(harm(o1, 220, a, b)) - db(harm(mid, 220, a, b));
      check("sidechain_gate_silent_key_shuts_it (dB)", shut < -40, shut);
      check("sidechain_gate_loud_key_opens_it (dB)", std::fabs(open) < .5, open); }
    printf("eqdyn_check: %d of %d passed\n", total - fails, total);
    return fails ? 1 : 0;
}
