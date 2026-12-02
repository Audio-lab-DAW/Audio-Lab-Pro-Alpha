// Echo Tape ('etape'), task NB H30 (the user, 2 Dec 02:10 and his picks 05:20): an echo in the family of the tape and
// analogue echo machines, built straight in the native engine (no web version). Research: docs/research-echo-tape.md
// (lane L). Our own names everywhere; no maker's, machine's or artist's names in the app.
//
// Settings (f.p, the ids of the research's parameter table 6.2):
//   mode   'One' | 'Two' | 'Bounce' | 'Pattern'          mach  'Reel' | 'Loop' | 'Worn' | 'Bucket' | 'Clean' | 'Grit' | 'Haze'
//   sync   'Free' | 'Note' | 'Dotted' | 'Triplet'         time, timeR (ms, Free)      note, noteR ('1/2' .. '1/64')
//   rep    Repeats 0..120 %  blend 0..100 %  warm 0..100 %  wtype '' (the machine's) | 'Tape' | 'Tube' | 'Clip' | 'Pump'
//   lheat, oheat 0..100 %    drag 0..100 %   drate 0.1..12 Hz  dshape 'Sine' | 'Triangle' | 'Square' | 'Walk' | 'Hold'
//   dlink -100..100 %        lowc 20..1000 Hz  highc 1000..20000 Hz  tone -6..6 dB  fade 0..100 %
//   swing -100..100 %        lean -100..100 %  spread 0..200 %  offset 0..25 ms  pulse -100..100 %  unlock 0/1
//   smear, ssize 0..100 %    splace 'After' | 'Loop'  xfeed 0..100 %  xbias -100..100 %  duck 0..100 %  duckr 50..1000 ms
//   glide 5..1500 ms (0 or missing: the machine's)  age 0..100 %  drive -12..18 dB  level -24..12 dB
//   pat [[step, level %], ...] (step in 1/64 notes, up to 16 taps)  patlen 1..8 beats  patshape 'Flat' | 'Decay' | 'Rise' |
//   'Swell' | 'Dip' | 'Cluster'   kill (a number: each new value empties the loop with a 10 ms fade)
//
// Signal flow (research 2 and 6.1): input -> Drive in -> sum with the feedback -> loop saturator (2x oversampled,
// the machine's or Warmth type's curve) -> delay line -> read (cubic, Drag wobble, Lean, Offset; time changes glide
// like a tape motor, or crossfade for synced times, tempo changes and the Clean machine) -> loop filters (Cut low,
// Cut high, the machine's voicing, Tone tilt, the Fade shelf that darkens every pass) -> [Smear in the loop] ->
// Repeats gain, DC blocker, soft limit -> back to the sum. Out: [Smear after] -> Out heat -> Spread (mid/side) ->
// Duck -> Level out -> Blend (equal power). Every knob moves through a 4 to 10 ms smoother; the device reports no
// latency (the oversampler's 31 frames are taken out of the read time, so echoes land on time).
#pragma once
#include "device.h"
#include "../../dsp/al_dsp.h"
#include <array>

namespace al {
namespace et {

using namespace al::dsp;

enum Kind { kNone, kTape, kTube, kClip, kPump };
enum Mode { One, Two, Bounce, Pattern };
enum Shape { Sine, Tri, Square, Walk, Hold };

// the machines (research 3.10; our names, the user's picks: all seven in the first version)
struct Machine {
    const char* name; Kind kind; double fadeDb;   // high-shelf loss per pass at Fade 50 %
    double capHc, floorLc;                        // fixed voicing of the loop band (0: none)
    bool emph, bbd, tubePre; double scoopDb;      // tape pre/de-emphasis, time-following low pass, tube pre-stage, 500 Hz dip
    double wobMul, flutMix; Shape shape;          // Drag scale, flutter share, the machine's wobble shape
    double hissDb;                                // the hiss at Age 100 % (dBFS), before the loop so it recirculates
    double glideMs; bool xfade;                   // time change: glide (motor) or crossfade
    double smearLoop;                             // the machine's own smear in the loop (Haze)
};
static const Machine kMach[] = {
    {"Reel",   kTape, 0.6, 16000, 0,   true,  false, false, 0,  1.0, 0.25, Sine, -66, 150, false, 0},
    {"Loop",   kTape, 0.8, 9000,  60,  true,  false, true, -2,  1.3, 0.32, Sine, -60, 600, false, 0},
    {"Worn",   kTape, 1.5, 5000,  90,  true,  false, false, 0,  1.6, 0.35, Walk, -50, 300, false, 0},
    {"Bucket", kClip, 1.0, 0,     60,  false, true,  false, 0,  1.0, 0.10, Sine, -70, 80,  false, 0},
    {"Clean",  kNone, 0.8, 0,     0,   false, false, false, 0,  1.0, 0.20, Sine, -80, 40,  true,  0},
    {"Grit",   kClip, 1.0, 3000,  400, false, false, false, 0,  1.0, 0.20, Hold, -46, 100, false, 0},
    {"Haze",   kTape, 0.4, 8000,  0,   true,  false, false, 0,  1.0, 0.25, Sine, -66, 200, false, 0.35},
};
inline int machIndex(const std::string& s) { for (int i = 0; i < 7; i++) if (s == kMach[i].name) return i; return 1; }   // default Loop

inline double noteBeats(const std::string& s) {
    if (s == "1/1") return 4; if (s == "1/2") return 2; if (s == "1/4") return 1; if (s == "1/8") return 0.5;
    if (s == "1/16") return 0.25; if (s == "1/32") return 0.125; if (s == "1/64") return 0.0625; return 0.5;
}

// curves, unity slope for small signals (research 3.4)
inline double erfTape(double x, double g) { const double a = 0.886226925452758 * g; return std::erf(a * x) / g; }
inline double tube(double x, double g) { const double b = 0.1 * g; const double y = std::tanh(g * x + b * x * x) - std::tanh(b * x * x); return y / g; }
inline double softClip(double x, double g) {   // a clip with a 4th-order knee: u - u^5/5 up to |u| = 1 (0.8), then flat
    const double u = g * x; if (u >= 1) return 0.8 / g; if (u <= -1) return -0.8 / g;
    const double u2 = u * u; return (u - u * u2 * u2 * 0.2) / g;
}
// the loop's safety limit: x / (1 + |x/T|^4)^(1/4), T = 0.9
inline double limit(double x) { const double a = x * (1 / 0.9), a2 = a * a; return x / std::sqrt(std::sqrt(1 + a2 * a2)); }

struct Lfo {   // one wobble source: shape, a seeded random walk and sample-and-hold, the flutter sine
    double ph = 0, walkS = 0, hold = 0, holdS = 0; Noise nz;
    double tick(Shape s, double rate, double sr, double phOff, double holdC, double walkC) {
        ph += rate / sr; if (ph >= 1) { ph -= 1; hold = nz.next(); }
        const double p = ph + phOff - std::floor(ph + phOff);
        switch (s) {
            case Sine: return std::sin(kTau * p);
            case Tri: return 4 * std::fabs(p - 0.5) - 1;
            case Square: holdS = (p < 0.5 ? 1.0 : -1.0) + (holdS - (p < 0.5 ? 1.0 : -1.0)) * holdC; return holdS;   // 5 ms edges
            case Hold: holdS = hold + (holdS - hold) * holdC; return holdS;
            case Walk: walkS = hold + (walkS - hold) * walkC; return walkS;   // a new random target each cycle, wandered to
        }
        return 0;
    }
};

// one delay line with its own read head (glide or crossfade)
struct Line {
    DelayLine d; double cur = 0, from = 0, to = 0, want = 0, xf = 1; bool fading = false;
    double read(double off) const {
        if (!fading) return d.read(cur + off);
        const double a = std::cos(xf * kPi * 0.5), b = std::sin(xf * kPi * 0.5);
        return a * d.read(from + off) + b * d.read(to + off);
    }
};

// the loop's filters on one side (one pass)
struct Voice {
    static constexpr int kOs = 31;
    Svf hp, lp, lp2, cap, floorHp, lo, hi, fadeSh, scoop, preE, deE; DcBlock dc;
    Oversample2x<16> os; double comp = 1;   // Pump's 1:2 compressor gain
    double fifo[32] = {0}; int fp = 0;      // the clean loop: the oversampler's latency without its filters
    void reset() { comp = 1; std::fill(fifo, fifo + 32, 0.0); fp = 0; hp.reset(); lp.reset(); lp2.reset(); cap.reset(); floorHp.reset(); lo.reset(); hi.reset(); fadeSh.reset(); scoop.reset(); preE.reset(); deE.reset(); dc.reset(); os.reset(); }
};

struct Diffuser {   // Smear: 4 all-passes 5, 7.3, 11.1, 13.7 ms scaled by size, gain 0.6, slowly modulated
    DelayLine d[4]; double ph = 0;
    void alloc(double sr) { for (auto& x : d) x.allocate((size_t)(sr * 0.03) + 8); }
    void reset() { for (auto& x : d) x.reset(); }
    double tick(double x, double size, double amt, double sr, double phOff) {
        if (amt <= 0) return x;
        static const double base[4] = {5.0, 7.3, 11.1, 13.7};
        ph += 0.3 / sr; if (ph >= 1) ph -= 1;
        const double m = 0.2e-3 * sr * std::sin(kTau * (ph + phOff));
        double y = x; const double g = 0.5 + 0.2 * amt;
        for (int k = 0; k < 4; k++) {
            const double D = std::max(2.0, base[k] * 1e-3 * sr * size + (k & 1 ? m : -m));
            const double v = d[k].read(D), w = y + g * v;
            d[k].push(w); y = v - g * w;
        }
        return x + amt * (y - x);
    }
};

struct EchoTape : Processor {
    RenderContext& c;
    static constexpr int kOs = Oversample2x<16>::latency();   // 31 frames in the loop, taken out of the read time
    Line ln[2]; Voice v[3];   // v[2]: the right side of Pattern's taps
    Diffuser dfLoop[2], dfOut[2];
    Lfo wob[2], flut[2]; Noise hiss; Svf hissHp; Follower det; DcBlock outDc[2];
    Smoother sRep, sBlend, sWarm, sLheat, sOheat, sDrag, sLc, sHc, sTone, sFade, sSpread, sDuck, sAge, sDrive, sLevel, sXf, sXb, sSmear, sPulse;
    double duckEnv = 0, gTime = 0.15, killGain = 1, lastKill = NAN, outPeak = 0, hotFor = 0, fbCap = 1.2;
    int killLeft = 0, killLen = 480, coefTick = 0, machI = 1, lastMach = -1, passCount = 0;
    bool first = true; double sr;
    // the read time targets (samples, before the oversampler's latency is taken off)
    double tgt[2] = {0, 0}; Mode mode = One; bool xfadeMode = false;
    struct Tap { double beats, lev; }; std::vector<Tap> taps; double patBeats = 2;

    explicit EchoTape(RenderContext& cx) : c(cx), sr(cx.sampleRate) {
        for (auto& l : ln) l.d.allocate((size_t)(sr * 8.6) + 64);   // Pattern: 8 beats at 60 BPM, plus Lean and wobble
        for (int k = 0; k < 2; k++) { dfLoop[k].alloc(sr); dfOut[k].alloc(sr); wob[k].nz.seed(0x5EED1u + 77u * k); flut[k].nz.seed(0xF1A7u + 31u * k); outDc[k].setCutoff(5, sr); v[k].dc.setCutoff(5, sr); }
        hiss.seed(0xA6E5u); hissHp.set(2000, 0.707, sr, Svf::HP);
        for (Smoother* s : {&sRep, &sWarm, &sLheat, &sOheat, &sDrag, &sTone, &sFade, &sSpread, &sDuck, &sAge, &sDrive, &sXf, &sXb, &sSmear, &sPulse}) s->setTime(8, sr);
        sBlend.setTime(4, sr); sLevel.setTime(4, sr); sLc.setTime(10, sr); sHc.setTime(10, sr);
        det.set(10, 300, sr);
        killLen = (int)(0.01 * sr);
    }
    bool runsOnSilence() const override { return true; }   // the repeats (and a self-oscillating loop) go on after the input stops
    std::string str(const char* k, const char* d) const { const JValue& x = p.at(k); return x.t == JValue::String ? x.s : std::string(d); }

    double secsFor(int side) const {
        const std::string sy = str("sync", "Note");
        double s;
        if (sy == "Free") s = clampd(p.nnNum(side ? "timeR" : "time", side ? p.nnNum("time", 350) : 350), 1.5, 3000) / 1000;
        else {
            double b = noteBeats(str(side ? "noteR" : "note", side ? str("note", "1/8").c_str() : "1/8"));
            if (sy == "Dotted") b *= 1.5; else if (sy == "Triplet") b *= 2.0 / 3;
            s = b * 60.0 / std::max(20.0, c.bpm);
        }
        // Lean: the whole echo later (back, +) or earlier (forward, -), a quarter of a beat at full; never under 1.5 ms
        s += clampd(p.nnNum("lean", 0), -100, 100) / 100 * 0.25 * 60.0 / std::max(20.0, c.bpm);
        if (p.truthy("unlock")) s *= side ? 1.0127 : 1.0063;   // tiny irregular offsets: repeats stop lining up
        return clampd(s, 0.0015, 4.0);
    }
    void readSettings() {
        const std::string m = str("mode", "One");
        mode = m == "Two" ? Two : m == "Bounce" ? Bounce : m == "Pattern" ? Pattern : One;
        machI = machIndex(str("mach", "Loop"));
        const Machine& M = kMach[machI];
        xfadeMode = M.xfade || str("sync", "Note") != "Free";
        const double gm = p.nnNum("glide", 0);
        gTime = (gm > 0 ? clampd(gm, 5, 1500) : M.glideMs) / 1000;
        double offMs = clampd(p.nnNum("offset", 8), 0, 25) * std::min(1.0, clampd(p.nnNum("spread", 80), 0, 200) / 50);
        const double t0 = secsFor(0);
        if (mode == One) { tgt[0] = t0 * sr; tgt[1] = (t0 + offMs / 1000) * sr; }
        else if (mode == Pattern) {
            patBeats = clampd(p.nnNum("patlen", 2), 1, 8);
            tgt[0] = tgt[1] = patBeats * 60.0 / std::max(20.0, c.bpm) * sr;   // the loop repeats the whole pattern
            readPattern();
        } else { tgt[0] = t0 * sr; tgt[1] = secsFor(1) * sr; }
        for (auto& t : tgt) t = clampd(t, std::max(0.0015 * sr, kOs + 4.0), ln[0].d.buf.size() - 64.0);
        const double rep = clampd(p.nnNum("rep", 35), 0, 120) / 100;
        sRep.set(std::min(rep, fbCap)); sBlend.set(clampd(p.nnNum("blend", 25), 0, 100) / 100);
        sWarm.set(clampd(p.nnNum("warm", 35), 0, 100) / 100); sLheat.set(clampd(p.nnNum("lheat", 50), 0, 100) / 50);
        sOheat.set(clampd(p.nnNum("oheat", 0), 0, 100) / 100); sDrag.set(dragEps(clampd(p.nnNum("drag", 25), 0, 100)));
        sLc.set(std::log(clampd(p.nnNum("lowc", 100), 20, 1000))); sHc.set(std::log(clampd(p.nnNum("highc", 6000), 1000, 20000)));
        sTone.set(clampd(p.nnNum("tone", 0), -6, 6)); sFade.set(clampd(p.nnNum("fade", 30), 0, 100) / 50);
        sSpread.set(clampd(p.nnNum("spread", 80), 0, 200) / 100); sDuck.set(clampd(p.nnNum("duck", 0), 0, 100) / 100);
        sAge.set(clampd(p.nnNum("age", 0), 0, 100) / 100); sDrive.set(dbToGain(clampd(p.nnNum("drive", 0), -12, 18)));
        sLevel.set(dbToGain(clampd(p.nnNum("level", 0), -24, 12))); sXf.set(clampd(p.nnNum("xfeed", 0), 0, 100) / 100);
        sXb.set(clampd(p.nnNum("xbias", 0), -100, 100) / 100); sPulse.set(clampd(p.nnNum("pulse", 0), -100, 100) / 100);
        sSmear.set(clampd(p.nnNum("smear", 0), 0, 100) / 100);
        det.set(10, clampd(p.nnNum("duckr", 300), 50, 1000), sr);
        const double kv = p.nnNum("kill", 0);
        if (!std::isnan(lastKill) && kv != lastKill) killLeft = 2 * killLen;
        lastKill = kv;
        if (first) {
            for (Smoother* s : {&sRep, &sBlend, &sWarm, &sLheat, &sOheat, &sDrag, &sLc, &sHc, &sTone, &sFade, &sSpread, &sDuck, &sAge, &sDrive, &sLevel, &sXf, &sXb, &sSmear, &sPulse}) s->snap(s->target);
            for (int k = 0; k < 2; k++) { ln[k].cur = ln[k].want = tgt[k]; }
            first = false;
        }
    }
    // Drag 0..100 % -> peak speed deviation (research 3.3): 0.15 % at 30 %, 1.5 % at 100 %, linear to 0 below 30 %
    static double dragEps(double d) { return d < 30 ? 0.0015 * d / 30 : 0.0015 * std::pow(10.0, (d - 30) / 70); }
    void readPattern() {
        taps.clear();
        const JValue& a = p.at("pat");
        if (a.t == JValue::Array) {
            for (const auto& e : a.a) {
                if (taps.size() >= 16) break;
                if (e.t == JValue::Array && e.a.size() >= 2) taps.push_back({Params::toNumber(e.a[0]) / 16.0, clampd(Params::toNumber(e.a[1]), 0, 100) / 100});
            }
        }
        if (taps.empty()) taps = {{0.5, 1.0}, {1.0, 0.7}, {1.5, 0.5}, {1.75, 0.35}};
        const std::string sh = str("patshape", "Flat"); const size_t n = taps.size();
        for (size_t i = 0; i < n; i++) {
            const double x = n > 1 ? (double)i / (n - 1) : 0;
            double m = 1;
            if (sh == "Decay") m = 1 - 0.75 * x; else if (sh == "Rise") m = 0.25 + 0.75 * x;
            else if (sh == "Swell") m = 0.3 + 0.7 * std::sin(kPi * x); else if (sh == "Dip") m = 1 - 0.7 * std::sin(kPi * x);
            else if (sh == "Cluster") taps[i].beats = patBeats * std::pow(clampd(taps[i].beats / patBeats, 0, 1), 1.6);
            taps[i].lev *= m;
            taps[i].beats = clampd(taps[i].beats, 0.0015 * c.bpm / 60, patBeats);
        }
    }
    void setCoefs(double lc, double hc, double tone, double fade) {
        const Machine& M = kMach[machI];
        for (int k = 0; k < 3; k++) {
            Voice& V = v[k];
            double hcE = hc;
            if (M.bbd) hcE = std::min(hc, clampd(12000 * std::sqrt(0.05 / std::max(1e-3, ln[std::min(k, 1)].cur / sr)), 1500, 10000));
            V.hp.set(std::max(lc, M.floorLc), 0.707, sr, Svf::HP);
            V.lp.set(hcE, 0.707, sr, Svf::LP); V.lp2.set(hcE * 1.15, 0.54, sr, Svf::LP);
            if (M.capHc > 0) V.cap.set(M.capHc, 0.6, sr, Svf::LP);
            V.lo.set(300, 0.707, sr, Svf::LowShelf, -tone * 0.5); V.hi.set(3000, 0.707, sr, Svf::HighShelf, tone * 0.5);
            V.fadeSh.set(4000, 0.707, sr, Svf::HighShelf, -M.fadeDb * fade);
            if (M.scoopDb != 0) V.scoop.set(500, 0.8, sr, Svf::Bell, M.scoopDb);
            if (M.emph) { V.preE.set(6000, 0.707, sr, Svf::HighShelf, 3); V.deE.set(6000, 0.707, sr, Svf::HighShelf, -3); }
        }
    }
    double loopFilter(int k, double x, bool open) {
        const Machine& M = kMach[machI]; Voice& V = v[k];
        if (!open || M.floorLc > 0) x = V.hp.tickMode(x, Svf::HP);
        if (!open || M.bbd) { x = V.lp.tickMode(x, Svf::LP); if (M.bbd) x = V.lp2.tickMode(x, Svf::LP); }
        if (M.capHc > 0) x = V.cap.tickMode(x, Svf::LP);
        if (M.scoopDb != 0) x = V.scoop.tickMode(x, Svf::Bell);
        if (sTone.v != 0 || sTone.target != 0) { x = V.lo.tickMode(x, Svf::LowShelf); x = V.hi.tickMode(x, Svf::HighShelf); }
        if (sFade.v > 0 || sFade.target > 0) x = V.fadeSh.tickMode(x, Svf::HighShelf);
        return x;
    }
    Kind kind() const {
        const std::string w = str("wtype", "");
        if (w == "Tape") return kTape; if (w == "Tube") return kTube; if (w == "Clip") return kClip; if (w == "Pump") return kPump;
        return kMach[machI].kind;
    }
    // the record side: the loop saturator, 2x oversampled (its latency is constant whatever the curve)
    double recordSide(int k, double x, Kind kd, double warm, double heat, double inLev) {
        const Machine& M = kMach[machI]; Voice& V = v[k];
        if (M.emph) x = V.preE.tickMode(x, Svf::HighShelf);
        const double h = warm * heat;
        if (kd == kPump) {   // a 1:2 compressor from the input's level, then the tape curve: the echo breathes
            const double over = std::max(0.0, gainToDb(inLev) + 24);
            const double tg = dbToGain(-over * 0.5 * std::min(1.0, h));
            V.comp = tg + (V.comp - tg) * (tg < V.comp ? 0.9958 : 0.99983);
            x *= V.comp;
        }
        const double g = 1 + 3 * h, gt = 1 + 5 * h, gc = 1 + 2.5 * h;
        const bool pre = M.tubePre;
        if (kd == kNone && !pre) { const double o = V.fifo[V.fp]; V.fifo[V.fp] = x; V.fp = (V.fp + 1) % kOs; return M.emph ? V.deE.tickMode(o, Svf::HighShelf) : o; }
        double y = V.os.process(x, [&](double u) {
            if (pre) u = tube(u, 1 + 1.5 * h);
            switch (kd) {
                case kNone: return u;
                case kTape: case kPump: return erfTape(u, g) + 0.005 * h * (u * u);
                case kTube: return tube(u, gt);
                case kClip: return softClip(u, gc);
            }
            return u;
        });
        if (M.emph) y = V.deE.tickMode(y, Svf::HighShelf);
        return y;
    }
    void stepHead(Line& L, double target, double glideC) {
        if (xfadeMode) {
            if (L.fading) {
                L.xf += 1.0 / (0.04 * sr);
                if (L.xf >= 1) { L.fading = false; L.cur = L.to; L.xf = 1; }
            } else if (std::fabs(target - L.cur) > 0.5) { L.fading = true; L.from = L.cur; L.to = target; L.xf = 0; }
        } else {
            if (L.fading) { L.xf += 1.0 / (0.04 * sr); if (L.xf >= 1) { L.fading = false; L.cur = L.to; } return; }
            const double lt = std::log(target), lc = std::log(std::max(1.0, L.cur));
            const double nx = std::exp(lt + (lc - lt) * glideC);
            L.cur += clampd(nx - L.cur, -0.5, 1.0 / 3);   // the tape's speed: at most 1.5x faster or 0.67x slower
            if (std::fabs(L.cur - target) < 1e-6) L.cur = target;
        }
    }
    void process(const float* IL, const float* IR, float* oL, float* oR, int n) override {
        readSettings();
        const Machine& M = kMach[machI];
        if (machI != lastMach) { lastMach = machI; coefTick = 0; }
        const Kind kd = kind();
        const double glideC = tauCoef(gTime / 3, sr);   // about 95 % there after the Glide time
        const Shape shp = [&] { const std::string s = str("dshape", ""); return s == "Sine" ? Sine : s == "Triangle" ? Tri : s == "Square" ? Square : s == "Walk" ? Walk : s == "Hold" ? Hold : M.shape; }();
        const double rate = clampd(p.nnNum("drate", 0.7), 0.1, 12), link = clampd(p.nnNum("dlink", 0), -100, 100) / 100;
        const double holdC = tauCoef(0.005, sr / 8), walkC = tauCoef(1.0 / (kTau * rate), sr / 8);
        const bool smearLoop = str("splace", "After") == "Loop";
        const double ssize = 0.3 + 1.7 * clampd(p.nnNum("ssize", 50), 0, 100) / 100;
        const double hissBase = dbToGain(M.hissDb);
        for (int i = 0; i < n; i++) {
            const double rep = tk(sRep), blend = tk(sBlend), warm = tk(sWarm), heat = tk(sLheat), oheat = tk(sOheat);
            const double eps = tk(sDrag) * M.wobMul, tone = tk(sTone), fade = tk(sFade), spread = tk(sSpread);
            const double duck = tk(sDuck), age = tk(sAge), drive = tk(sDrive), level = tk(sLevel);
            const double xf = tk(sXf), xb = tk(sXb), smear = tk(sSmear), pulse = tk(sPulse);
            if (sLc.moving() || lcHz < 0) lcHz = std::exp(sLc.tick()); if (sHc.moving() || hcHz < 0) hcHz = std::exp(sHc.tick());
            const double lc = lcHz, hc = hcHz;
            if (coefTick-- <= 0) { setCoefs(lc, hc, tone, fade); coefTick = (sLc.moving() || sHc.moving() || sTone.moving() || sFade.moving()) ? 16 : 256; }
            const bool open = lc <= 20.5 && hc >= 19900;
            const double xl = IL[i], xr = IR[i];
            const double inLev = det.tickPeak(std::max(std::fabs(xl), std::fabs(xr)));
            // the wobble: a speed deviation eps turned into a delay offset in frames: eps / (2 pi f) seconds
            // the wobble sources run at an eighth of the rate (they are under 12 Hz), the offset is interpolated
            if (ctl <= 0) {
                ctl = 8;
                for (int k = 0; k < 2; k++) {
                    offA[k] = offB[k];
                    if (eps <= 0) { offB[k] = 0; continue; }
                    const double r = link < 0 ? rate * (1 + 0.13 * -link * k) : rate, po = link > 0 ? 0.5 * link * k : 0.0;
                    const double w = wob[k].tick(shp, r, sr / 8, po, holdC, walkC), f = flut[k].tick(Sine, 9.7 + 1.3 * k, sr / 8, po, holdC, walkC);
                    offB[k] = eps * sr * ((1 - M.flutMix) * w / (kTau * r) + M.flutMix * f / (kTau * 10.0));
                }
            }
            double off[2]; const double fr = --ctl / 8.0;
            for (int k = 0; k < 2; k++) off[k] = offB[k] + (offA[k] - offB[k]) * fr;
            for (int k = 0; k < 2; k++) if (ln[k].fading || ln[k].cur != tgt[k]) stepHead(ln[k], tgt[k], glideC);
            double y[2];
            if (mode == Pattern) {
                // one line, read at every tap; the loop repeats the whole pattern (read at its length)
                double acc[2] = {0, 0}; const double spb = 60.0 / std::max(20.0, c.bpm) * sr;
                for (size_t t = 0; t < taps.size(); t++) {
                    const double s = ln[0].d.read(std::max(2.0, taps[t].beats * spb - kOs + off[0])) * taps[t].lev;
                    const double pan = taps.size() > 1 ? (t & 1 ? 1.0 : -1.0) * 0.6 : 0.0;
                    acc[0] += s * (1 - pan) * 0.5 * 2 / (1 + std::fabs(pan)); acc[1] += s * (1 + pan) * 0.5 * 2 / (1 + std::fabs(pan));
                }
                const double lp = loopFilter(0, ln[0].read(-kOs + off[0]), open);
                y[0] = loopFilter(1, acc[0], open); y[1] = loopFilter(2, acc[1], open);   // the taps get the band too
                double fb = lp;
                if (smearLoop || M.smearLoop > 0) fb = dfLoop[0].tick(fb, ssize, std::min(1.0, smearLoop ? smear : 0.0) + M.smearLoop, sr, 0);
                fb = limit(v[0].dc.tick(fb * rep));
                const double w = recordSide(0, 0.5 * (xl + xr) * drive + fb + hissIn(age, hissBase), kd, warm, heat, inLev) * killStep(0);
                ln[0].d.push(w); ln[1].d.push(0);
            } else {
                double r0 = loopFilter(0, ln[0].read(-kOs + off[0]), open), r1 = loopFilter(1, ln[1].read(-kOs + off[1]), open);
                if (smearLoop || M.smearLoop > 0) {
                    const double a = std::min(1.0, (smearLoop ? smear : 0.0) + M.smearLoop);
                    r0 = dfLoop[0].tick(r0, ssize, a, sr, 0); r1 = dfLoop[1].tick(r1, ssize, a, sr, 0.37);
                }
                y[0] = r0; y[1] = r1;
                const double pu = 0 * pulse;   // Pulse (odd/even repeats) comes with step 2
                double f0, f1, w0, w1;
                if (mode == Bounce) {   // the mono input goes to the left line, the left line feeds the right, the right the left
                    const double hs = hissIn(age, hissBase);
                    f0 = limit(v[0].dc.tick(r1 * rep)); f1 = limit(v[1].dc.tick(r0 * rep));
                    w0 = 0.5 * (xl + xr) * drive * (1 + pu) + f0 + hs; w1 = f1;
                } else {
                    double a = r0, b = r1;
                    if (mode == Two && xf > 0) {   // Cross feed: each side takes part of its feedback from the other; Cross bias leans it
                        const double xl2 = xf * (1 + xb) * 0.5, xr2 = xf * (1 - xb) * 0.5;
                        a = (1 - xl2) * r0 + xl2 * r1; b = (1 - xr2) * r1 + xr2 * r0;
                    }
                    f0 = limit(v[0].dc.tick(a * rep * (1 - pu))); f1 = limit(v[1].dc.tick(b * rep * (1 - pu)));
                    const double hs = hissIn(age, hissBase);
                    w0 = xl * drive * (1 + pu) + f0 + hs; w1 = xr * drive * (1 + pu) + f1 + hs;
                }
                const double ks = killStep(0);
                ln[0].d.push(recordSide(0, w0, kd, warm, heat, inLev) * ks);
                ln[1].d.push(recordSide(1, w1, kd, warm, heat, inLev) * ks);
            }
            // out: Smear after, Out heat, Spread, Duck, Level, Blend
            double wl = y[0], wr = y[1];
            if (!smearLoop && smear > 0) { wl = dfOut[0].tick(wl, ssize, smear, sr, 0); wr = dfOut[1].tick(wr, ssize, smear, sr, 0.37); }
            if (oheat > 0) { const double g = 1 + 2 * oheat; wl = wl + oheat * (erfTape(wl, g) - wl); wr = wr + oheat * (erfTape(wr, g) - wr); }
            const double mid = 0.5 * (wl + wr), side = 0.5 * (wl - wr) * spread;
            wl = mid + side; wr = mid - side;
            if (duck > 0) { const double e = clampd((gainToDb(inLev) + 40) / 30, 0, 1); duckEnv = e; const double g = dbToGain(-12 * duck * e); wl *= g; wr *= g; }
            wl = safe(wl); wr = safe(wr);
            if (blend != blendAt) { blendAt = blend; bS = std::sin(blend * kPi * 0.5); bC = std::cos(blend * kPi * 0.5); }
            const double ga = bS * level * (killLeft > 0 ? killOut() : 1.0), gd = bC;
            double ol = gd * xl + ga * wl, orr = gd * xr + ga * wr;
            if (!std::isfinite(ol) || !std::isfinite(orr)) { emergency(); ol = gd * xl; orr = gd * xr; }
            outPeak = std::max(outPeak, std::max(std::fabs(wl), std::fabs(wr)));
            oL[i] = (float)ol; oR[i] = (float)orr;
            if (killLeft > 0) killLeft--;
            if (killLeft == killLen) { for (auto& l : ln) l.d.reset(); for (int k = 0; k < 2; k++) { v[k].reset(); dfLoop[k].reset(); dfOut[k].reset(); } v[2].reset(); }
        }
        // the hard safety (research 3.7): a loop over +6 dBFS for 200 ms pulls Repeats down to 80 % (never expected)
        if (outPeak > 2.0) { hotFor += n / sr; if (hotFor > 0.2) fbCap = 0.8; } else { hotFor = 0; }
        lastPeak = outPeak; outPeak = 0;
    }
    static double tk(Smoother& x) { return x.moving() ? x.tick() : x.v; }
    double lastPeak = 0, lcHz = -1, hcHz = -1, offA[2] = {0, 0}, offB[2] = {0, 0}; int ctl = 0; double blendAt = -1, bS = 0, bC = 1;
    static double safe(double x) { const double a = std::fabs(x); return a <= 0.7 ? x : std::copysign(0.7 + 0.3 * std::tanh((a - 0.7) / 0.3), x); }
    double hissIn(double age, double base) {
        if (age <= 0) return 0;
        const double g = age * base;
        return hissHp.tickMode(hiss.next(), Svf::HP) * g;
    }
    // Kill loop: 10 ms fade of what goes into the loop and of the echo, the line emptied, 10 ms back
    double killStep(int) const { return killOut(); }
    double killOut() const { if (killLeft <= 0) return 1; const int k = killLeft - killLen; return k > 0 ? (double)k / killLen : 1.0 - (double)killLeft / killLen; }
    void emergency() { for (auto& l : ln) l.d.reset(); for (int k = 0; k < 2; k++) { v[k].reset(); dfLoop[k].reset(); dfOut[k].reset(); } v[2].reset(); }
    std::vector<std::pair<std::string, double>> meters() const override {
        return {{"timeL", ln[0].cur / sr * 1000}, {"timeR", ln[1].cur / sr * 1000}, {"peak", lastPeak}, {"duck", duckEnv}};
    }
    void flushTiny() override {}
};

}  // namespace et
}  // namespace al
