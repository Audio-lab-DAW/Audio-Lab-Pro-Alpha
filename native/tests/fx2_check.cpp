// for: task NB FX
// The Phaser and the Blur (dev_fx2.h, task NB FX run 38): knobs turned while a tone plays glide (no click), the
// same settings twice give the same bits, nothing is NaN, a block size of 32 or 512 changes nothing. Run under
// ASan+UBSan too. Prints one line per check.   build/alfx2check
#include "../engine/core/dev_fx2.h"
#include "../engine/core/json_value.h"
#include <cstdio>
#include <cstdlib>
#include <functional>

using namespace al;
static const double SR = 48000;
static int fails = 0, total = 0;
static void check(const char* name, bool ok, double v) { total++; if (!ok) fails++; printf("%s %-62s %.6g\n", ok ? "ok  " : "FAIL", name, v); }
static JValue jv(const std::string& s) { JValue v; std::string e; if (!parseJson(s, v, e)) { fprintf(stderr, "bad json %s\n", s.c_str()); exit(2); } return v; }

template <class D> static void run(const std::string& init, std::vector<float>& oL, std::vector<float>& oR, const std::vector<float>& in, int block,
                                   std::function<void(D&, size_t)> hook = nullptr) {
    RenderContext c; c.sampleRate = SR; D d(c); d.init(jv(init));
    oL.assign(in.size(), 0); oR.assign(in.size(), 0);
    for (size_t i = 0; i < in.size(); i += block) {
        if (hook) hook(d, i);
        const int m = (int)std::min<size_t>(block, in.size() - i);
        d.process(&in[i], &in[i], &oL[i], &oR[i], m);
    }
}
// the biggest second difference against what a sine of the same local level can have: about 1 for a clean tone, a click is many times more
static double clickRatio(const std::vector<float>& x, double hz, size_t from) {
    const double w2 = std::pow(2 * M_PI * hz / SR, 2); double worst = 0;
    for (size_t i = from + 2; i + 1 < x.size(); i++) {
        double pk = 1e-6; for (size_t k = i > 60 ? i - 60 : 0; k < i + 1 && k < x.size(); k++) pk = std::max(pk, (double)std::fabs(x[k]));
        const double d2 = std::fabs(x[i] - 2 * x[i - 1] + x[i - 2]);
        worst = std::max(worst, d2 / (pk * w2));
    }
    return worst;
}
static bool finite(const std::vector<float>& x) { for (float v : x) if (!std::isfinite(v)) return false; return true; }

int main() {
    const double hz = 1000; std::vector<float> tone((size_t)(1.5 * SR));
    for (size_t i = 0; i < tone.size(); i++) tone[i] = (float)(0.5 * std::min(1.0, i / (0.01 * SR)) * std::sin(2 * M_PI * hz * i / SR));   // faded in: the blur echoes the start
    std::vector<float> L, R, L2, R2;
    const char* phI = "{\"rate\":0.35,\"depth\":70,\"fb\":45,\"mix\":50}";
    run<fx2::Phaser>(phI, L, R, tone, 128, [](fx2::Phaser& d, size_t i) {
        if (i == 19200) d.set(jv("{\"mix\":100}")); if (i == 28800) d.set(jv("{\"depth\":0,\"fb\":90}")); if (i == 38400) d.set(jv("{\"rate\":8,\"depth\":100}"));
        if (i == 48000) d.set(jv("{\"mix\":0}")); if (i == 57600) d.set(jv("{\"mix\":60,\"fb\":0,\"rate\":0.02}")); });
    check("phaser_knob_jumps_glide_no_click (2nd-diff ratio)", clickRatio(L, hz, 9600) < 3, clickRatio(L, hz, 9600));
    check("phaser_finite", finite(L) && finite(R), 0);
    const char* blI = "{\"size\":0.35,\"blur\":70,\"hold\":40,\"tone\":5000,\"mix\":40}";
    run<fx2::Blur>(blI, L, R, tone, 128, [](fx2::Blur& d, size_t i) {
        if (i == 19200) d.set(jv("{\"mix\":100}")); if (i == 28800) d.set(jv("{\"size\":0.05}")); if (i == 38400) d.set(jv("{\"tone\":800,\"blur\":0}"));
        if (i == 48000) d.set(jv("{\"hold\":80,\"size\":1.2}")); if (i == 57600) d.set(jv("{\"mix\":0}")); });
    // the blur's repeats are many copies of the tone at other phases: compare against the input's own sharpness, a click is far above
    check("blur_knob_jumps_glide_no_click (2nd-diff ratio)", clickRatio(L, hz, 9600) < 3, clickRatio(L, hz, 9600));
    check("blur_finite", finite(L) && finite(R), 0);
    run<fx2::Phaser>(phI, L, R, tone, 32); run<fx2::Phaser>(phI, L2, R2, tone, 512);
    double md = 0; for (size_t i = 0; i < L.size(); i++) md = std::max(md, (double)std::fabs(L[i] - L2[i]));
    check("phaser_block_32_equals_block_512 (max diff)", md == 0, md);
    run<fx2::Blur>(blI, L, R, tone, 32); run<fx2::Blur>(blI, L2, R2, tone, 512);
    md = 0; for (size_t i = 0; i < L.size(); i++) md = std::max(md, (double)std::fabs(L[i] - L2[i]));
    check("blur_block_32_equals_block_512 (max diff)", md == 0, md);
    run<fx2::Blur>(blI, L, R, tone, 128); run<fx2::Blur>(blI, L2, R2, tone, 128);
    check("blur_two_runs_bit_identical", L == L2 && R == R2, 0);
    std::vector<float> nz((size_t)(6 * SR)); dsp::Noise n; for (auto& v : nz) v = (float)n.next();
    run<fx2::Phaser>("{\"rate\":8,\"depth\":100,\"fb\":90,\"mix\":100}", L, R, nz, 128);
    double pk = 0; for (float v : L) pk = std::max(pk, (double)std::fabs(v));
    check("phaser_all_max_on_full_noise_bounded (peak)", finite(L) && pk < 20, pk);
    run<fx2::Blur>("{\"size\":0.03,\"blur\":0,\"hold\":99,\"tone\":16000,\"mix\":100}", L, R, nz, 128);
    pk = 0; for (float v : L) pk = std::max(pk, (double)std::fabs(v));
    check("blur_hold_99_on_full_noise_bounded (peak)", finite(L) && pk < 20, pk);
    printf("fx2_check: %s %d/%d\n", fails ? "FAIL" : "PASS", total - fails, total);
    return fails ? 1 : 0;
}
