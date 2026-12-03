// for: task NB FX
// Fractal (dev_crk.h, task NB FX run 41): every preset of the page on a chord is finite, not silent, at a sane level and
// changes the sound; Mix 0 passes the sound untouched; fully open, the sound comes out 45 frames late (the latency the page
// reports); the 1/16 trance gate chops in time; the knobs turned while a chord plays make no click; blocks of 32 and 512 give
// the same bits; two runs give the same bits; a jump in the song position stays finite and clean. Run under ASan+UBSan too.
//   build/alcrkcheck
#include "../engine/core/dev_crk.h"
#include "../engine/core/json_value.h"
#include <cstdio>
#include <cstdlib>
#include <functional>

using namespace al;
static const double SR = 48000;
static int fails = 0, total = 0;
static void check(const std::string& name, bool ok, double v) { total++; if (!ok) fails++; printf("%s %-70s %.6g\n", ok ? "ok  " : "FAIL", name.c_str(), v); }
static JValue jv(const std::string& s) { JValue v; std::string e; if (!parseJson(s, v, e)) { fprintf(stderr, "bad json %s\n", s.c_str()); exit(2); } return v; }
static void run(const std::string& init, std::vector<float>& oL, std::vector<float>& oR, const std::vector<float>& in, int block,
                std::function<void(crk::Fractal&, size_t)> hook = nullptr, std::function<double(size_t)> frameOf = nullptr) {
    RenderContext c; c.sampleRate = SR; c.bpm = 120; crk::Fractal d(c); d.set(jv(init));
    oL.assign(in.size(), 0); oR.assign(in.size(), 0);
    for (size_t i = 0; i < in.size(); i += block) {
        if (hook) hook(d, i);
        c.currentFrame = frameOf ? frameOf(i) : (double)i;
        const int m = (int)std::min<size_t>(block, in.size() - i);
        d.process(&in[i], &in[i], &oL[i], &oR[i], m);
    }
}
static bool finite(const std::vector<float>& x) { for (float v : x) if (!std::isfinite(v)) return false; return true; }
static double rms(const std::vector<float>& x, size_t a = 0, size_t b = 0) { if (!b) b = x.size(); double s = 0; for (size_t i = a; i < b; i++) s += (double)x[i] * x[i]; return std::sqrt(s / std::max<size_t>(1, b - a)); }
static double peak(const std::vector<float>& x) { double p = 0; for (float v : x) p = std::max(p, (double)std::fabs(v)); return p; }
static double db(double v) { return 20 * std::log10(std::max(v, 1e-12)); }
static double maxStep(const std::vector<float>& x, size_t a, size_t b) { double m = 0; for (size_t i = a + 1; i < b; i++) m = std::max(m, (double)std::fabs(x[i] - x[i - 1])); return m; }
static std::vector<float> chord(double secs) {
    std::vector<float> t((size_t)(secs * SR));
    for (size_t i = 0; i < t.size(); i++) { const double e = std::min(1.0, i / (0.01 * SR)); t[i] = (float)(e * .2 * (std::sin(2 * M_PI * 220 * i / SR) + std::sin(2 * M_PI * 277 * i / SR) + std::sin(2 * M_PI * 330 * i / SR))); }
    return t;
}
static std::string PP(const std::string& o) {   // crkPP: the page's preset defaults, then the preset's own values
    return "{\"ns\":4,\"l1\":100,\"l2\":100,\"l3\":100,\"l4\":100,\"l5\":100,\"l6\":100,\"l7\":100,\"l8\":100,\"spd\":35,\"len\":45,\"shp\":15,\"sm\":0.6,\"sw\":0,\"rl\":0,\"rt\":0,\"seed\":1,\"mix\":100,\"spr\":0,\"dep\":0,\"pha\":0,\"phr\":0.3,\"phf\":40,\"md\":\"p\"" + (o.empty() ? "" : "," + o) + "}";
}

int main() {
    const std::vector<std::pair<const char*, std::string>> PRE = {
        {"draw", "\"ns\":3,\"l1\":35,\"l2\":100,\"l3\":65,\"spd\":35,\"len\":40,\"shp\":10"}, {"drawab", "\"ns\":2,\"l1\":40,\"l2\":100,\"spd\":35,\"len\":40,\"shp\":10"},
        {"pump4", "\"md\":\"s\",\"ns\":4,\"spd\":15,\"len\":70,\"shp\":45,\"sm\":2"}, {"pump8", "\"md\":\"s\",\"ns\":2,\"l1\":100,\"l2\":70,\"spd\":25,\"len\":80,\"shp\":40,\"sm\":1.5"},
        {"pumpbar", "\"md\":\"s\",\"ns\":4,\"l1\":100,\"l2\":80,\"l3\":100,\"l4\":80,\"spd\":15,\"len\":55,\"shp\":70,\"sm\":1"},
        {"tg16", "\"ns\":8,\"l1\":100,\"l2\":60,\"l3\":100,\"l4\":0,\"l5\":100,\"l6\":60,\"l7\":0,\"l8\":100,\"spd\":35,\"len\":60,\"shp\":20,\"sm\":1"},
        {"tgsw", "\"ns\":4,\"l1\":100,\"l2\":70,\"l3\":100,\"l4\":45,\"spd\":35,\"len\":55,\"shp\":25,\"sw\":55,\"sm\":1"}, {"tg8t", "\"ns\":3,\"l1\":100,\"l2\":55,\"l3\":75,\"spd\":30,\"len\":60,\"shp\":25,\"sm\":1"},
        {"stut32", "\"ns\":4,\"l1\":100,\"l2\":80,\"l3\":60,\"l4\":40,\"spd\":45,\"len\":50,\"shp\":5,\"sm\":0.3"}, {"stut64", "\"ns\":2,\"l1\":100,\"l2\":70,\"spd\":55,\"len\":45,\"shp\":0,\"sm\":0.2"},
        {"rattle", "\"ns\":3,\"l1\":60,\"l2\":100,\"l3\":30,\"spd\":62,\"len\":30,\"shp\":0,\"sm\":0"}, {"growl", "\"ns\":4,\"l1\":100,\"l2\":40,\"l3\":80,\"l4\":20,\"spd\":70,\"len\":45,\"shp\":10,\"sm\":0"},
        {"buzz", "\"ns\":2,\"l1\":100,\"l2\":60,\"spd\":82,\"len\":25,\"shp\":0,\"sm\":0"}, {"rumble", "\"ns\":4,\"l1\":100,\"l2\":70,\"l3\":90,\"l4\":60,\"spd\":60,\"len\":70,\"shp\":60,\"sm\":3"},
        {"crackle", "\"ns\":8,\"l1\":100,\"l2\":20,\"l3\":70,\"l4\":10,\"l5\":90,\"l6\":35,\"l7\":5,\"l8\":60,\"spd\":72,\"len\":8,\"shp\":0,\"sm\":0,\"rl\":80,\"rt\":100,\"seed\":7"},
        {"bursts", "\"ns\":5,\"l1\":100,\"l2\":0,\"l3\":60,\"l4\":0,\"l5\":30,\"spd\":40,\"len\":30,\"shp\":0,\"sm\":0,\"rl\":60,\"rt\":40,\"seed\":3"},
        {"psyr", "\"ns\":4,\"l1\":100,\"l2\":55,\"l3\":85,\"l4\":40,\"spd\":55,\"len\":40,\"shp\":5,\"sm\":0.15"},
        {"phgrowl", "\"ns\":3,\"l1\":100,\"l2\":35,\"l3\":70,\"spd\":72,\"len\":40,\"shp\":5,\"sm\":0,\"pha\":70,\"phr\":0.35,\"phf\":65"},
        {"space", "\"ns\":6,\"l1\":100,\"l2\":40,\"l3\":80,\"l4\":25,\"l5\":90,\"l6\":55,\"spd\":66,\"len\":18,\"shp\":0,\"sm\":0,\"rl\":50,\"rt\":60,\"seed\":11,\"spr\":100,\"dep\":6,\"pha\":40,\"phr\":0.15,\"phf\":40"},
        {"spiral", "\"ns\":8,\"l1\":100,\"l2\":85,\"l3\":70,\"l4\":55,\"l5\":40,\"l6\":55,\"l7\":70,\"l8\":85,\"spd\":40,\"len\":55,\"shp\":30,\"sm\":1,\"spr\":100,\"dep\":3,\"pha\":45,\"phr\":0.2,\"phf\":50"}};
    std::vector<float> L, R, L2, R2;
    const auto in = chord(2);
    const double inDb = db(rms(in, (size_t)(.1 * SR)));
    for (auto& pr : PRE) {
        run(PP(pr.second), L, R, in, 128);
        double diff = 0; for (size_t i = 45; i < in.size(); i++) diff += std::fabs(L[i] - in[i - 45]);
        const double lv = db(rms(L, (size_t)(.1 * SR))) - inDb;
        check(std::string("preset_") + pr.first + "_works (level dB vs dry)", finite(L) && finite(R) && rms(L) > 1e-3 && lv > -30 && lv < 6 && peak(L) < 2 && peak(R) < 2 && diff > 10, lv);
    }
    run(PP("\"mix\":0"), L, R, in, 128);
    check("mix_0_passes_the_sound_untouched_and_on_time", L == in && R == in, 0);
    // fully open (two steps at 100 %, length 100 %, no smoothing): the sound itself, 45 frames late
    run(PP("\"ns\":2,\"len\":100,\"shp\":0,\"sm\":0"), L, R, in, 128);
    double e = 0; for (size_t i = (size_t)(.1 * SR); i < in.size(); i++) e = std::max(e, (double)std::fabs(L[i] - in[i - crk::LAT]));
    check("open_gate_is_the_sound_45_frames_late (max diff)", e < 2e-3, e);
    // the 1/16 trance gate: the 4th and 7th steps (level 0) are quiet, the 1st loud, in time with the song (120 bpm: 6000 frames a step)
    run(PP("\"ns\":8,\"l1\":100,\"l2\":60,\"l3\":100,\"l4\":0,\"l5\":100,\"l6\":60,\"l7\":0,\"l8\":100,\"spd\":35,\"len\":60,\"shp\":20,\"sm\":1"), L, R, in, 128);
    const size_t st = 6000, b0 = 8 * st;   // bar 2's first step
    const double s1 = rms(L, b0 + 45 + 300, b0 + 45 + 3000), s4 = rms(L, b0 + 3 * st + 45 + 300, b0 + 3 * st + 45 + 3000);
    check("trance_gate_1/16_chops_in_time (dB step 1 over step 4)", db(s1) - db(s4) > 40, db(s1) - db(s4));
    // knobs turned while the chord plays: no click (the biggest step stays near the one without the change)
    const std::string slow = PP("\"ns\":4,\"spd\":15,\"len\":80,\"shp\":60,\"sm\":4");
    run(slow, L2, R2, in, 128);
    const double ref = maxStep(L2, (size_t)(.2 * SR), in.size());
    const char* turns[] = {"\"ns\":4,\"spd\":15,\"len\":50,\"shp\":60,\"sm\":4", "\"ns\":4,\"spd\":15,\"len\":80,\"shp\":60,\"sm\":4,\"l1\":20,\"l2\":40",
                           "\"ns\":4,\"spd\":15,\"len\":80,\"shp\":60,\"sm\":4,\"mix\":10", "\"ns\":4,\"spd\":15,\"len\":80,\"shp\":60,\"sm\":4,\"pha\":100", "\"ns\":3,\"spd\":15,\"len\":80,\"shp\":60,\"sm\":4"};
    for (const char* t : turns) {
        const std::string to = PP(t);
        run(slow, L, R, in, 128, [&](crk::Fractal& d, size_t i) { if (i == 70016) d.set(jv(to)); });
        const double m = maxStep(L, 70016, 70016 + 4800);   // the 100 ms after the turn, against the biggest step of the whole untouched render
        check(std::string("turned_while_playing_no_click {") + t + "} (biggest step vs none)", finite(L) && m < 1.6 * ref + 1e-3, m / ref);
    }
    // blocks of 32 and 512, two runs
    const std::string cr = PP(PRE[14].second);
    run(cr, L, R, in, 32); run(cr, L2, R2, in, 512);
    check("blocks_of_32_and_512_give_the_same_bits", L == L2 && R == R2, 0);
    run(cr, L2, R2, in, 32);
    check("two_runs_give_the_same_bits", L == L2 && R == R2, 0);
    // a loop: the song position jumps back every 0.75 s
    run(PP(PRE[5].second), L, R, in, 128, nullptr, [](size_t i) { return (double)(i % 36096); });
    check("song_position_jumps_stay_finite_and_bounded (peak)", finite(L) && peak(L) < 2, peak(L));
    // audio rate (4 kHz pulses) on a loud chord stays bounded
    run(PP("\"ns\":2,\"l1\":100,\"l2\":30,\"spd\":100,\"len\":20,\"shp\":0,\"sm\":0,\"pha\":100,\"phf\":90,\"spr\":100,\"dep\":10"), L, R, in, 128);
    check("4kHz_pulses_phaser_fb_90_stays_bounded (peak)", finite(L) && finite(R) && peak(L) < 3 && peak(R) < 3, std::max(peak(L), peak(R)));
    printf("crk_check: %s %d/%d\n", fails ? "FAIL" : "PASS", total - fails, total);
    return fails ? 1 : 0;
}
