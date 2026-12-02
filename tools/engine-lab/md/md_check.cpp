// for: task MD native
// task MD native (lane O): 'does it work' checks of dev_md.h (Transient shaper, Clipper, headroom guard), run under ASan+UBSan:
// per preset: no NaN, not silent, a sane level, the Clipper never above its ceiling; every main knob changes the sound;
// knobs jumping while a tone plays do not click; latency equals what the page reports (mdTrLat, mdClLat); blocks of 32
// and 512 give the same samples; two renders are identical. Measured in the cloud, not on the Mac.
//   g++ -std=c++17 -O1 -g -fsanitize=address,undefined -I native tools/engine-lab/md/md_check.cpp -o build-md/mdcheck
#include "engine/core/dev_md.h"
#include "engine/core/json_value.h"
#include <cstdio>
#include <cstring>
#include <functional>

using namespace al;
static double SR = 48000;
static int fails = 0, total = 0;
static void check(const std::string& name, bool ok, double v) { total++; if (!ok) fails++; printf("%s %-64s %.6g\n", ok ? "ok  " : "FAIL", name.c_str(), v); }
static JValue jv(const std::string& s) { JValue v; std::string e; if (!parseJson(s, v, e)) { fprintf(stderr, "bad json %s\n", s.c_str()); exit(2); } return v; }
using Hook = std::function<void(Processor&, size_t)>;
template <class D> static void run(const std::string& init, const std::vector<float>& L, const std::vector<float>& R, std::vector<float>& oL, std::vector<float>& oR, int block, Hook hook = nullptr) {
    RenderContext c; c.sampleRate = SR; D d(c); d.init(jv(init));
    oL.assign(L.size(), 0); oR.assign(L.size(), 0);
    for (size_t i = 0; i < L.size(); i += block) {
        if (hook) hook(d, i);
        const int m = (int)std::min<size_t>(block, L.size() - i);
        d.process(&L[i], &R[i], &oL[i], &oR[i], m);
        if (((i / block) & 15) == 15) d.flushTiny();
    }
}
static double peak(const std::vector<float>& x, size_t from = 0) { double m = 0; for (size_t i = from; i < x.size(); i++) m = std::max(m, (double)std::fabs(x[i])); return m; }
static double rms(const std::vector<float>& x) { double s = 0; for (float v : x) s += (double)v * v; return std::sqrt(s / std::max<size_t>(1, x.size())); }
static double rmsDiff(const std::vector<float>& a, const std::vector<float>& b) { double s = 0; for (size_t i = 0; i < a.size(); i++) { const double d = a[i] - b[i]; s += d * d; } return std::sqrt(s / a.size()); }
static bool finiteAll(const std::vector<float>& x) { for (float v : x) if (!std::isfinite(v)) return false; return true; }
static double clickRatio(const std::vector<float>& x, double hz, size_t from) {
    const double w2 = std::pow(2 * M_PI * hz / SR, 2); double worst = 0;
    for (size_t i = from + 2; i + 1 < x.size(); i++) {
        double pk = 1e-6; for (size_t k = i > 60 ? i - 60 : 0; k < i + 1; k++) pk = std::max(pk, (double)std::fabs(x[k]));
        worst = std::max(worst, std::fabs(x[i] - 2 * x[i - 1] + x[i - 2]) / (pk * w2));
    }
    return worst;
}
static void clickAt(const char* who, const std::vector<float>& x, double hz) {
    if (!getenv("MD_WHERE")) return;
    const double w2 = std::pow(2 * M_PI * hz / SR, 2);
    for (size_t seg = 9600; seg < x.size(); seg += 9600) { double worst = 0; size_t at = 0;
        for (size_t i = seg + 2; i < std::min(x.size() - 1, seg + 9600); i++) { double pk = 1e-6; for (size_t k = i - 60; k < i + 1; k++) pk = std::max(pk, (double)std::fabs(x[k]));
            const double r = std::fabs(x[i] - 2 * x[i - 1] + x[i - 2]) / (pk * w2); if (r > worst) { worst = r; at = i; } }
        printf("   %s %zu..: worst %.3g at %zu\n", who, seg, worst, at); }
}
static size_t argmax(const std::vector<float>& x) { size_t b = 0; for (size_t i = 0; i < x.size(); i++) if (std::fabs(x[i]) > std::fabs(x[b])) b = i; return b; }
// a drum-and-bass test signal: kicks (a falling sine with a click) every half second, hats, a rolling bass; loud enough to clip
static void song(std::vector<float>& L, std::vector<float>& R, double secs) {
    const size_t n = (size_t)(secs * SR); L.assign(n, 0); R.assign(n, 0); uint32_t s = 1;
    for (size_t i = 0; i < n; i++) {
        const double t = i / SR, tk = std::fmod(t, .5), th = std::fmod(t + .25, .5), tb = std::fmod(t, .125);
        const double kick = .9 * std::exp(-tk * 18) * std::sin(2 * M_PI * (50 * tk + 180 * (1 - std::exp(-tk * 40)) / 40));
        s ^= s << 13; s ^= s >> 17; s ^= s << 5; const double nz = (double)s / 2147483648.0 - 1;
        const double hat = .25 * std::exp(-th * 90) * nz;
        const double bass = .35 * std::exp(-tb * 25) * std::sin(2 * M_PI * 55 * t) * (tk > .06 ? 1 : 0);
        L[i] = (float)(kick + hat + bass); R[i] = (float)(kick - .7 * hat + bass);
    }
}
struct Pre { const char* name; std::string json; };
static std::string clP(double g, double c, double k, double m, const char* os, const char* ph) {
    char b[256]; snprintf(b, sizeof b, "{\"gain\":%g,\"ceil\":%g,\"knee\":%g,\"mix\":%g,\"out\":0,\"os\":\"%s\",\"ph\":\"%s\",\"tp\":true,\"match\":false,\"delta\":false}", g, c, k, m, os, ph); return b;
}
static std::string trP(double a, double s, const std::string& extra) {
    char b[512]; snprintf(b, sizeof b, "{\"attack\":%g,\"sustain\":%g,\"speed\":1,\"sens\":50,\"out\":0,\"atime\":12,\"rtime\":140,\"look\":2,\"mix\":100,\"clip\":false,\"bands\":false,\"x1\":150,\"x2\":2500,\"bl\":true,\"bm\":true,\"bh\":true,\"focus\":\"full\"%s}", a, s, extra.c_str()); return b;
}
static std::string with(std::string j, const std::string& kv) { j.pop_back(); return j + "," + kv + "}"; }

int main(int argc, char** argv) {
    if (argc > 1) SR = atof(argv[1]);
    std::vector<float> L, R, oL, oR, aL, aR, bL, bR;
    song(L, R, 3.0);
    const double inR = rms(L);
    // ---------- Clipper ----------
    std::vector<Pre> cp = {{"gentle", clP(1, -.3, 40, 100, "4x", "lin")}, {"mdedm", clP(4, -.3, 20, 100, "8x", "lin")}, {"mdpsy", clP(5, -.2, 10, 100, "8x", "lin")},
        {"mdprelim", clP(2, -1, 30, 100, "4x", "min")}, {"mdkick", clP(6, -1, 0, 100, "4x", "min")}, {"mdtok", clP(8, -1, 5, 100, "8x", "min")},
        {"mddrum", clP(4, -1, 35, 80, "4x", "min")}, {"mdbass", clP(5, -3, 60, 100, "4x", "min")}, {"mdlead", clP(7, -2, 50, 70, "4x", "min")}};
    for (auto& pr : cp) {
        run<md::Clip>(pr.json, L, R, oL, oR, 128);
        const JValue j = jv(pr.json); const double ceil = std::pow(10.0, j["ceil"].n / 20);
        const std::string n = std::string("clip ") + pr.name;
        check(n + " finite", finiteAll(oL) && finiteAll(oR), 0);
        check(n + " not silent, sane level (rms out / in)", rms(oL) > .2 * inR && rms(oL) < 4 * inR, rms(oL) / inR);
        check(n + " peak at or under the ceiling (dB over)", std::max(peak(oL), peak(oR)) <= ceil * 1.0001, 20 * std::log10(std::max(peak(oL), peak(oR)) / ceil));
        // the main knobs change the sound
        const char* knobs[][2] = {{"gain", "\"gain\":12"}, {"ceil", "\"ceil\":-6"}, {"knee", "\"knee\":95"}, {"mix", "\"mix\":0"}, {"out", "\"out\":-6"}, {"delta", "\"delta\":true"}};
        for (auto& k : knobs) {
            if (!strcmp(k[0], "knee") && j["knee"].n > 80) continue;
            run<md::Clip>(with(pr.json, k[1]), L, R, aL, aR, 128);
            check(n + " knob " + k[0] + " changes the sound (rms diff)", rmsDiff(oL, aL) > 1e-3, rmsDiff(oL, aL));
        }
    }
    // latency equals the page's mdClLat (a quiet impulse passes the curve untouched)
    {
        std::vector<float> imp((size_t)(.05 * SR), 0.f); imp[1000] = .1f;
        for (const char* os : {"1x", "2x", "4x", "8x"}) for (const char* ph : {"lin", "min"}) for (int tpo = 0; tpo < 2; tpo++) {
            std::string pj = clP(0, 0, 25, 100, os, ph); if (!tpo) pj = with(pj, "\"tp\":false");
            run<md::Clip>(pj, imp, imp, aL, aR, 128);
            const int N = os[0] - '0';
            const int want = (!strcmp(ph, "lin") ? (N == 8 ? 43 : N == 4 ? 41 : N == 2 ? 35 : 0) : 0) + (tpo ? std::max(1, std::min((int)std::lround(.01 * SR), (int)std::lround(.5 * SR / 1000))) + 18 : 0);
            const int got = (int)argmax(aL) - 1000;
            // minimum phase: the energy's peak sits a few frames late by nature (nothing is reported for it)
            const bool ok = !strcmp(ph, "lin") || N == 1 ? got == want : (got >= want && got <= want + 10);
            check(std::string("clip latency ") + os + " " + ph + (tpo ? " tp" : "") + " (frames, page says " + std::to_string(want) + ")", ok, got);
        }
    }
    // knobs jumping on a quiet tone glide (no click)
    {
        std::vector<float> tone((size_t)(1.5 * SR)); for (size_t i = 0; i < tone.size(); i++) tone[i] = (float)(.1 * std::sin(2 * M_PI * 1000 * i / SR));
        run<md::Clip>(clP(0, -.3, 25, 100, "4x", "lin"), tone, tone, aL, aR, 128, [](Processor& d, size_t i) {
            if (i == 19200) d.set(jv("{\"out\":-12}")); if (i == 28800) d.set(jv("{\"out\":6,\"gain\":12}")); if (i == 38400) d.set(jv("{\"mix\":0}"));
            if (i == 48000) d.set(jv("{\"mix\":100,\"gain\":0,\"match\":true}")); if (i == 57600) d.set(jv("{\"ceil\":-1}")); });
        clickAt("clip", aL, 1000);
        check("clip knob jumps glide, no click (2nd-diff ratio)", clickRatio(aL, 1000, 9600) < 3, clickRatio(aL, 1000, 9600));
        check("clip finite after the jumps", finiteAll(aL) && finiteAll(aR), 0);
    }
    run<md::Clip>(cp[2].json, L, R, aL, aR, 32); run<md::Clip>(cp[2].json, L, R, bL, bR, 512);
    check("clip blocks of 32 and 512 give the same samples (max diff)", rmsDiff(aL, bL) == 0, rmsDiff(aL, bL));
    run<md::Clip>(cp[2].json, L, R, bL, bR, 32);
    check("clip two renders identical", rmsDiff(aL, bL) == 0 && rmsDiff(aR, bR) == 0, 0);
    // silence in, silence out (no denormal tail, no DC)
    { std::vector<float> z((size_t)SR, 0.f); run<md::Clip>(cp[4].json, z, z, aL, aR, 128); check("clip silence stays silent", peak(aL) == 0, peak(aL)); }

    // ---------- Transient shaper ----------
    std::vector<Pre> tp = {{"punch", trP(60, -10, "")}, {"kick", trP(35, -40, ",\"speed\":0.8")}, {"room", trP(0, 70, "")}, {"soft", trP(-50, 0, "")},
        {"mdkick", trP(45, -35, ",\"atime\":8,\"rtime\":90")}, {"mdroom", trP(10, -65, ",\"atime\":10,\"rtime\":120,\"bands\":true,\"focus\":\"low\"")},
        {"mdroll", trP(35, -25, ",\"atime\":5,\"rtime\":70,\"bands\":true,\"bh\":false,\"focus\":\"low\",\"x1\":120")},
        {"mdlead", trP(40, 0, ",\"atime\":15,\"rtime\":150,\"bands\":true,\"bl\":false,\"focus\":\"mid\",\"x1\":250,\"x2\":4000")},
        {"mddrum", trP(40, -15, ",\"atime\":10,\"rtime\":120,\"bands\":true,\"focus\":\"low\"")},
        {"mdhats", trP(30, -45, ",\"atime\":4,\"rtime\":60,\"bands\":true,\"bl\":false,\"bm\":false,\"focus\":\"high\",\"x2\":6000")},
        {"mdclap", trP(20, 40, ",\"atime\":12,\"rtime\":300")}, {"mdmast", trP(15, -5, ",\"atime\":20,\"rtime\":200,\"mix\":60,\"clip\":true")}};
    // the duplicate keys of trP(..., extra) are fine: the later value wins, as Object.assign in the page
    for (auto& pr : tp) {
        run<md::Trn>(pr.json, L, R, oL, oR, 128);
        const std::string n = std::string("trans ") + pr.name;
        check(n + " finite", finiteAll(oL) && finiteAll(oR), 0);
        check(n + " not silent, sane level (rms out / in)", rms(oL) > .2 * inR && rms(oL) < 4 * inR, rms(oL) / inR);
        check(n + " peak under +18 dB of the input's", peak(oL) < 8 * peak(L), peak(oL) / peak(L));
        const char* knobs[][2] = {{"attack", "\"attack\":100"}, {"sustain", "\"sustain\":-100"}, {"out", "\"out\":-6"}, {"mix", "\"mix\":0"}, {"speed", "\"speed\":3"}};
        for (auto& k : knobs) {
            run<md::Trn>(with(pr.json, k[1]), L, R, aL, aR, 128);
            check(n + " knob " + k[0] + " changes the sound (rms diff)", rmsDiff(oL, aL) > 1e-4, rmsDiff(oL, aL));
        }
    }
    // the band switches and the crossover act when bands are on
    run<md::Trn>(tp[8].json, L, R, oL, oR, 128);
    run<md::Trn>(with(tp[8].json, "\"bl\":false"), L, R, aL, aR, 128); check("trans bands: the low band switch changes the sound", rmsDiff(oL, aL) > 1e-3, rmsDiff(oL, aL));
    run<md::Trn>(with(tp[8].json, "\"x1\":600"), L, R, aL, aR, 128); check("trans bands: the crossover changes the sound", rmsDiff(oL, aL) > 1e-4, rmsDiff(oL, aL));
    // with nothing to shape, the bands add up flat (the split is inaudible): attack and sustain 0, bands on
    run<md::Trn>(trP(0, 0, ",\"bands\":true,\"look\":0"), L, R, aL, aR, 128);
    { double mx = 0; for (size_t i = 0; i < L.size(); i++) mx = std::max(mx, (double)std::fabs(aL[i])); check("trans bands sum keeps the level (peak out / in)", std::fabs(mx / peak(L) - 1) < .12, mx / peak(L)); }
    // latency = look
    { std::vector<float> imp((size_t)(.05 * SR), 0.f); imp[1000] = .5f;
      for (double lk : {0.0, 2.0, 5.0}) { char b[32]; snprintf(b, sizeof b, "\"look\":%g", lk); run<md::Trn>(with(trP(0, 0, ""), b), imp, imp, aL, aR, 128);
        const int want = (int)std::lround(lk * SR / 1000); check("trans latency look " + std::to_string((int)lk) + " ms (frames)", (int)argmax(aL) - 1000 == want, (int)argmax(aL) - 1000); } }
    {
        std::vector<float> tone((size_t)(1.5 * SR)); for (size_t i = 0; i < tone.size(); i++) tone[i] = (float)(.5 * std::sin(2 * M_PI * 1000 * i / SR));
        run<md::Trn>(trP(0, 0, ""), tone, tone, aL, aR, 128, [](Processor& d, size_t i) {
            if (i == 19200) d.set(jv("{\"out\":-12}")); if (i == 28800) d.set(jv("{\"attack\":100,\"sustain\":-100}")); if (i == 38400) d.set(jv("{\"mix\":0}"));
            if (i == 48000) d.set(jv("{\"mix\":100,\"out\":6}")); if (i == 57600) d.set(jv("{\"bands\":true,\"bl\":false}")); });
        clickAt("trans", aL, 1000);
        check("trans knob jumps glide, no click (2nd-diff ratio)", clickRatio(aL, 1000, 9600) < 3, clickRatio(aL, 1000, 9600));
    }
    run<md::Trn>(tp[6].json, L, R, aL, aR, 32); run<md::Trn>(tp[6].json, L, R, bL, bR, 512);
    check("trans blocks of 32 and 512 give the same samples (max diff)", rmsDiff(aL, bL) == 0, rmsDiff(aL, bL));
    { std::vector<float> z((size_t)SR, 0.f); run<md::Trn>(tp[5].json, z, z, aL, aR, 128); check("trans silence stays silent", peak(aL) == 0, peak(aL)); }
    // ---------- Master headroom guard (mdhg) ----------
    {
        // a song that gets 6 dB louder after 1 s: the guard turns down, never up, slowly, and holds the true peak near thr
        std::vector<float> sL(L), sR(R); for (size_t i = (size_t)SR; i < sL.size(); i++) { sL[i] *= 2.f; sR[i] *= 2.f; }
        std::vector<double> gains; double tEnd = 0;
        run<md::Hg>("{\"thr\":-1,\"tau\":1,\"g\":0,\"id\":1}", sL, sR, aL, aR, 128, [&](Processor& d, size_t) { gains.push_back(static_cast<md::Hg&>(d).cg); tEnd = static_cast<md::Hg&>(d).t; });
        bool up = false; for (size_t i = 2; i < gains.size(); i++) if (gains[i] > gains[i - 1] + 1e-12) up = true;
        check("guard finite", finiteAll(aL) && finiteAll(aR), 0);
        check("guard never raises by itself", !up, 0);
        const double gEnd = gains.back(); check("guard lowered (dB at the end)", gEnd < -1, gEnd);
        // timing: 1 s time constant, the gain is not yet down after 50 ms of the louder part, mostly down after 2 s
        const size_t b50 = (size_t)((SR + .05 * SR) / 128), b2 = gains.size() - 1;
        check("guard is slow (dB 50 ms into the louder part, not yet at the end value)", gains[b50] > gEnd + 2, gains[b50]);
        check("guard follows its target in about tau (dB left after 2 s, target " + std::to_string(tEnd).substr(0, 5) + ")", gains[b2] - tEnd > 0 && gains[b2] - tEnd < .25 * (0 - tEnd), gains[b2] - tEnd);
        // the last half second sits around the threshold (the gain has caught up): true peak not far over -1 dBTP
        std::vector<float> tail(aL.begin() + (size_t)(2.5 * SR), aL.end());
        check("guard brings the end near the threshold (dB of the peak, -1 dBTP, still catching up)", 20 * std::log10(peak(tail)) < .8 && 20 * std::log10(peak(tail)) > -4, 20 * std::log10(peak(tail)));
        // the threshold knob changes the sound
        run<md::Hg>("{\"thr\":-6,\"tau\":1,\"g\":0,\"id\":1}", sL, sR, bL, bR, 128);
        check("guard knob thr changes the sound", rmsDiff(aL, bL) > 1e-3, rmsDiff(aL, bL));
        // a quiet song: nothing happens, bit for bit
        std::vector<float> qL(L), qR(R); for (auto& v : qL) v *= .3f; for (auto& v : qR) v *= .3f;
        run<md::Hg>("{\"thr\":-1,\"tau\":1,\"g\":0,\"id\":1}", qL, qR, bL, bR, 128);
        check("guard leaves a quiet song bit for bit", rmsDiff(qL, bL) == 0 && rmsDiff(qR, bR) == 0, rmsDiff(qL, bL));
        // export: one fixed gain for the whole song (no lowering even when it gets loud)
        run<md::Hg>("{\"thr\":-1,\"tau\":1,\"g\":-4.5,\"id\":3,\"fixed\":true}", sL, sR, bL, bR, 512);
        { const double k = std::pow(10.0, -4.5 / 20); double worst = 0; for (size_t i = 0; i < sL.size(); i++) worst = std::max(worst, std::fabs(bL[i] - sL[i] * k)); check("guard export: one fixed gain (max diff to -4.5 dB)", worst < 1e-6, worst); }
        // the page's values: a higher g without a new id is not taken; a new id (Reset) raises, gliding (no click)
        std::vector<float> tone((size_t)(2 * SR)); for (size_t i = 0; i < tone.size(); i++) tone[i] = (float)(.2 * std::sin(2 * M_PI * 1000 * i / SR));
        double gA = 0, gB = 0;
        run<md::Hg>("{\"thr\":-1,\"tau\":1,\"g\":-6,\"id\":1}", tone, tone, aL, aR, 128, [&](Processor& d, size_t i) {
            if (i == 19200) d.set(jv("{\"g\":0,\"id\":1}")); if (i == 38400) gA = static_cast<md::Hg&>(d).cg;
            if (i == 48000) d.set(jv("{\"g\":0,\"id\":2}")); if (i == 76800) gB = static_cast<md::Hg&>(d).cg; });
        check("guard ignores a higher value without a new id (dB)", std::fabs(gA + 6) < 1e-9, gA);
        check("guard Reset (a new id) raises (dB)", gB > -.01, gB);
        check("guard Reset glides, no click (2nd-diff ratio)", clickRatio(aL, 1000, 9600) < 3, clickRatio(aL, 1000, 9600));
        run<md::Hg>("{\"thr\":-1,\"tau\":1,\"g\":0,\"id\":1}", sL, sR, aL, aR, 32); run<md::Hg>("{\"thr\":-1,\"tau\":1,\"g\":0,\"id\":1}", sL, sR, bL, bR, 512);
        check("guard blocks of 32 and 512 give the same samples", rmsDiff(aL, bL) == 0, rmsDiff(aL, bL));
        { std::vector<float> z((size_t)SR, 0.f); run<md::Hg>("{\"thr\":-1,\"g\":-3,\"id\":1}", z, z, aL, aR, 128); check("guard silence stays silent", peak(aL) == 0, peak(aL)); }
    }
    {
        // ---- the Volume Shaper (ftvs): the frame of each call is set as the engine's shell sets it (winStart) ----
        auto vs = [&](const std::string& init, const std::vector<float>& iL, const std::vector<float>& iR, std::vector<float>& xL, std::vector<float>& xR, int block, double bpm = 120,
                      std::function<void(md::Vs&, size_t)> h = nullptr, const std::vector<float>* key = nullptr) {
            RenderContext c; c.sampleRate = SR; c.bpm = bpm; md::Vs d(c); d.init(jv(init));
            xL.assign(iL.size(), 0); xR.assign(iL.size(), 0);
            for (size_t i = 0; i < iL.size(); i += block) {
                d.winStart = (double)i; d.winOff = 0; if (key) { d.keyL = key->data() + i; d.keyR = key->data() + i; d.keyPos = 0; }
                if (h) h(d, i);
                const int m = (int)std::min<size_t>(block, iL.size() - i);
                d.process(&iL[i], &iR[i], &xL[i], &xR[i], m);
                if (((i / block) & 15) == 15) d.flushTiny();
            }
        };
        auto pts = [](std::vector<double> a) { std::string o = "["; for (size_t i = 0; i + 2 < a.size() + 0 || i + 2 == a.size() - 0; i += 3) { if (i + 2 >= a.size()) break; char b[96]; snprintf(b, sizeof b, "%s{\"x\":%g,\"y\":%g,\"c\":%g}", i ? "," : "", a[i], a[i + 1], a[i + 2]); o += b; } return o + "]"; };
        auto P = [&](const char* cyc, std::vector<double> a, const std::string& extra = "") { return std::string("{\"cyc\":\"") + cyc + "\",\"depth\":100,\"soft\":1,\"phase\":0,\"smooth\":false,\"snap\":\"16\",\"pts\":" + pts(a) + extra + "}"; };
        std::vector<Pre> V = {{"Kick duck 1/4", P("1/4", {0, 0, -.35, .5, 1, 0, 1, 1, 0})},
                              {"Kick room, rolling bass", P("1/4", {0, 0, -.4, .22, 1, 0, 1, 1, 0}, ",\"soft\":.5")},
                              {"Lead pump, 6 dB", P("1/4", {0, 0, -.35, .5, 1, 0, 1, 1, 0}, ",\"depth\":50,\"soft\":2")},
                              {"Chop 1/16", P("1/16", {0, 1, 0, .45, 1, 0, .55, 0, 0, .9, 0, 0, 1, 1, 0})},
                              {"Off-beat 1/8", P("1/4", {0, 0, 0, .5, 0, 0, .5, 1, 0, 1, 1, 0})},
                              {"Riser swell 4 bars", P("4", {0, 0, .4, .97, 1, 0, 1, 0, 0}, ",\"soft\":3")},
                              {"Tremolo 1/8", P("1/4", {0, .5, 0, .25, 1, 0, .5, .5, 0, .75, 0, 0, 1, .5, 0}, ",\"depth\":60,\"smooth\":true")},
                              {"Low band only (2 bands)", P("1/4", {0, 0, -.35, .5, 1, 0, 1, 1, 0}, ",\"bnd\":2,\"bs\":\"100\",\"x1\":150")},
                              {"Low and high (3 bands)", P("1/4", {0, 0, -.35, .5, 1, 0, 1, 1, 0}, ",\"bnd\":3,\"bs\":\"101\",\"x1\":150,\"x2\":2500")}};
        const double inPk = std::max(peak(L), peak(R));
        for (auto& pr : V) {
            vs(pr.json, L, R, aL, aR, 128);
            const double pk = std::max(peak(aL), peak(aR)), r = rms(aL);
            check(std::string("shaper ") + pr.name + ": finite", finiteAll(aL) && finiteAll(aR), 0);
            check(std::string("shaper ") + pr.name + ": not silent (rms)", r > 1e-3, r);
            check(std::string("shaper ") + pr.name + ": sane level (peak / input peak)", pk < inPk * 1.15, pk / inPk);
            check(std::string("shaper ") + pr.name + ": changes the sound (rms diff)", rmsDiff(aL, L) > 1e-3, rmsDiff(aL, L));
        }
        // locked to the song: at 120 bpm a beat is 24000 frames; the kick duck is silent on the beat and open at its end
        const size_t B = (size_t)(SR / 2);   // one beat at 120 bpm
        std::vector<float> one(4 * B, .5f);
        vs(V[0].json, one, one, aL, aR, 128);
        check("shaper on the beat: gain near 0 at beat 2", std::fabs(aL[2 * B + 300]) < .05, aL[2 * B + 300]);
        check("shaper at the end of a beat: gain near 1", aL[2 * B - 10] > .45, aL[2 * B - 10]);
        vs(V[0].json, one, one, bL, bR, 128, 140);
        check("shaper follows the tempo (120 vs 140 bpm differ)", rmsDiff(aL, bL) > 1e-3, rmsDiff(aL, bL));
        // every main knob changes the sound
        vs(V[0].json, L, R, aL, aR, 128);
        for (auto kv : std::vector<std::pair<const char*, std::string>>{{"depth", "\"depth\":40"}, {"phase", "\"phase\":25"}, {"cyc", "\"cyc\":\"1/2\""}, {"soft", "\"soft\":15"}, {"smooth", "\"smooth\":true"}}) {
            vs(with(V[0].json, kv.second), L, R, bL, bR, 128);
            check(std::string("shaper knob ") + kv.first + " changes the sound", rmsDiff(aL, bL) > 1e-4, rmsDiff(aL, bL));
        }
        // blocks of 32 and 512 give the same samples; two renders are identical (a bounce is the playback)
        vs(V[3].json, L, R, aL, aR, 32); vs(V[3].json, L, R, bL, bR, 512);
        check("shaper blocks of 32 and 512 give the same samples", rmsDiff(aL, bL) == 0, rmsDiff(aL, bL));
        vs(V[7].json, L, R, aL, aR, 128); vs(V[7].json, L, R, bL, bR, 128);
        check("shaper two renders identical (bands)", rmsDiff(aL, bL) == 0, rmsDiff(aL, bL));
        // a knob jumping while a tone plays glides (no click)
        std::vector<float> tone((size_t)(2 * SR)); for (size_t i = 0; i < tone.size(); i++) tone[i] = (float)(.3 * std::sin(2 * M_PI * 200 * i / SR));
        const std::string sw = P("4", {0, 1, 0, 1, 1, 0}, ",\"soft\":0");
        vs(sw, tone, tone, aL, aR, 128, 120, [&](md::Vs& d, size_t i) { if (i == (size_t)(.8 * SR) / 128 * 128) d.set(jv("{\"depth\":100,\"pts\":[{\"x\":0,\"y\":.4,\"c\":0},{\"x\":1,\"y\":.4,\"c\":0}]}")); if (i == (size_t)(1.2 * SR) / 128 * 128) d.set(jv("{\"depth\":30}")); });
        check("shaper a curve or knob change glides, no click (2nd-diff ratio)", clickRatio(aL, 200, 9600) < 3, clickRatio(aL, 200, 9600));
        // started by notes of another track (tb, the beats): before the first note the curve rests at its end (open)
        const std::string nt = with(V[0].json, "\"trig\":\"note\",\"tb\":[1.5,2.75]");
        vs(nt, one, one, aL, aR, 128);
        check("shaper note trigger: open before the first note", aL[B] > .45, aL[B]);
        check("shaper note trigger: ducked on the note at beat 1.5", std::fabs(aL[3 * B / 2 + 300]) < .05, aL[3 * B / 2 + 300]);
        check("shaper note trigger: ducked on the note at beat 2.75", std::fabs(aL[11 * B / 4 + 300]) < .05, aL[11 * B / 4 + 300]);
        check("shaper note trigger: not on the bar line (beat 2)", aL[48000 + 30] > .4, aL[48000 + 30]);
        // a jump back (a loop): the trigger index finds its place again
        vs(nt, one, one, bL, bR, 128, 120, [&](md::Vs& d, size_t i) { if (i >= 3 * B) d.winStart = (double)i - 2.0 * B; });
        check("shaper note trigger after a loop jump: ducked on the note again", std::fabs(bL[7 * B / 2 + 300]) < .05, bL[7 * B / 2 + 300]);
        // started by the sound of another track (the key): a click at frame 30000
        std::vector<float> key(one.size(), 0.f); for (size_t i = 5 * B / 4; i < 5 * B / 4 + 200; i++) key[i] = .8f;
        vs(with(V[0].json, "\"trig\":\"audio\",\"thr\":-24"), one, one, aL, aR, 128, 120, nullptr, &key);
        check("shaper sound trigger: open before the hit", aL[B / 2] > .45, aL[B / 2]);
        check("shaper sound trigger: ducked right after the hit", std::fabs(aL[5 * B / 4 + 400]) < .08, aL[5 * B / 4 + 400]);
        check("shaper sound trigger: open again a beat later", aL[5 * B / 4 + B - 1000] > .45, aL[5 * B / 4 + B - 1000]);
        // bands: only the lows follow the curve, a 5 kHz tone passes
        std::vector<float> hi(one.size()); for (size_t i = 0; i < hi.size(); i++) hi[i] = (float)(.3 * std::sin(2 * M_PI * 5000 * i / SR));
        vs(V[7].json, hi, hi, aL, aR, 128);
        { std::vector<float> seg(aL.begin() + 2 * B, aL.begin() + 2 * B + 1000), ref(hi.begin() + 2 * B, hi.begin() + 2 * B + 1000); check("shaper low band only: a 5 kHz tone keeps its level on the beat (rms ratio)", rms(seg) / rms(ref) > .9, rms(seg) / rms(ref)); }
        { std::vector<float> z((size_t)SR, 0.f); vs(V[0].json, z, z, aL, aR, 128); check("shaper silence stays silent", peak(aL) == 0, peak(aL)); }
    }
    printf("md_check: %s %d/%d (rate %g)\n", fails ? "FAIL" : "PASS", total - fails, total, SR);
    return fails ? 1 : 0;
}
