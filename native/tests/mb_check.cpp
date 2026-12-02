// for: task NB FX
// OTT and Multiband Dynamics (dev_mb.h, task NB FX run 37): knobs turned while a tone plays glide (no click), the
// same settings twice give the same bits, nothing is NaN, a block size of 32 or 512 changes nothing. Run under
// ASan+UBSan too. Prints one line per check.   build/almbcheck
#include "../engine/core/dev_mb.h"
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
    for (size_t i = 0; i < tone.size(); i++) tone[i] = (float)(0.5 * std::sin(2 * M_PI * hz * i / SR));
    std::vector<float> L, R, L2, R2;
    const char* ottI = "{\"depth\":100,\"time\":120,\"up\":70,\"down\":75,\"lo\":0,\"mid\":0,\"hi\":0,\"out\":0}";
    // every OTT knob jumps while the tone plays: out -12 -> +12, depth 100 -> 0, down 0 -> 100, mid band +12
    run<mb::Ott>(ottI, L, R, tone, 128, [](mb::Ott& d, size_t i) {
        if (i == 19200) d.set(jv("{\"out\":12}")); if (i == 28800) d.set(jv("{\"depth\":0}")); if (i == 38400) d.set(jv("{\"depth\":100,\"down\":0}"));
        if (i == 48000) d.set(jv("{\"down\":100,\"mid\":12}")); if (i == 57600) d.set(jv("{\"up\":100,\"time\":10}")); });
    check("ott_knob_jumps_glide_no_click (2nd-diff ratio)", clickRatio(L, hz, 9600) < 3, clickRatio(L, hz, 9600));
    check("ott_finite", finite(L) && finite(R), 0);
    const char* mbI = "{\"mode\":\"multi\",\"x1\":200,\"x2\":2500,\"solo\":0,\"t1\":-24,\"r1\":2,\"a1\":20,\"l1\":200,\"g1\":0,\"t2\":-24,\"r2\":2,\"a2\":15,\"l2\":160,\"g2\":0,\"t3\":-24,\"r3\":2,\"a3\":8,\"l3\":120,\"g3\":0,\"out\":0}";
    run<mb::Multiband>(mbI, L, R, tone, 128, [](mb::Multiband& d, size_t i) {
        if (i == 19200) d.set(jv("{\"t2\":-60,\"r2\":20}")); if (i == 28800) d.set(jv("{\"g2\":12}")); if (i == 38400) d.set(jv("{\"x2\":800}"));
        if (i == 48000) d.set(jv("{\"x2\":5000,\"x1\":900}")); if (i == 57600) d.set(jv("{\"solo\":2}")); if (i == 62400) d.set(jv("{\"solo\":0,\"out\":-12}")); });
    check("mband_knob_jumps_glide_no_click (2nd-diff ratio)", clickRatio(L, hz, 9600) < 3, clickRatio(L, hz, 9600));
    check("mband_finite", finite(L) && finite(R), 0);
    // blocks of 32 and 512 give the same samples (settings sent at the same frames)
    run<mb::Multiband>(mbI, L, R, tone, 32); run<mb::Multiband>(mbI, L2, R2, tone, 512);
    double md = 0; for (size_t i = 0; i < L.size(); i++) md = std::max(md, (double)std::fabs(L[i] - L2[i]));
    check("mband_block_32_equals_block_512 (max diff)", md == 0, md);
    run<mb::Ott>(ottI, L, R, tone, 128); run<mb::Ott>(ottI, L2, R2, tone, 128);
    check("ott_two_runs_bit_identical", L == L2 && R == R2, 0);
    // extreme settings on noise: nothing runs away
    std::vector<float> nz(tone.size()); dsp::Noise n; for (auto& v : nz) v = (float)n.next();
    run<mb::Ott>("{\"depth\":100,\"time\":10,\"up\":100,\"down\":100,\"lo\":12,\"mid\":12,\"hi\":12,\"out\":12}", L, R, nz, 128);
    double pk = 0; for (float v : L) pk = std::max(pk, (double)std::fabs(v));
    check("ott_all_max_on_full_noise_bounded (peak)", finite(L) && pk < 40, pk);
    printf("mb_check: %s %d/%d\n", fails ? "FAIL" : "PASS", total - fails, total);
    return fails ? 1 : 0;
}
