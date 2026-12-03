// Growl (preset "growl"), native (task NI run 6): the app's growl bass for dubstep, EDM, drum and bass and psytrance.
// Written fresh in C++ on native/dsp after the app's grwRender (index.html, 'Growl (instrument, v0.168)'). The app works
// every note out once as a buffer; here every voice runs in real time with the same steps:
//   source  a sine FM pair (FM, FM ratio in half steps) with feedback for a saw-like Shape, an optional second voice
//           detuned by Reese (cents), Drive (tanh) before the mouth
//   mouth   three resonances (a vowel: OO OH AH ER EH EE) moving from Vowel A to Vowel B by Move, Sharpness (Q), Mouth
//           (wet amount); the movement is an LFO in note lengths (rate: '1/1' .. '1/32', triplets) of the song's tempo
//           with a shape (lsh: sine, tri, down, up, sq, yoi, rise over the note, rnd steps), restarted on every note;
//           Move FM opens or closes the FM with it; Stereo gives left and right slightly different mouths
//   squeal  a narrow band with a whistle from Squeal from to Squeal to over the note; Scrape: stick-slip bursts
//   dirt    Fold, Crush (sample hold), Squash (an OTT-style leveller), Tone (two one-pole low passes), a low cut
//           (95 Hz with Sub, else 30 Hz), a soft clip; then a clean sine Sub (an octave down above 135 Hz)
//   Bend / Bend time: each note starts Bend semitones away and slides to its pitch.
// 8 voices; a 9th note takes the oldest after a 3 ms fade. Attack is a straight fade in; after the key the note falls
// with Release (time constant Release / 3) and ends 3 x Release + 30 ms later with a 4 ms fade (as the app's buffer).
// A note's length (a clip's note) sets the 'rise' movement and the squeal's sweep; played live they take 1 s.
//
// Every knob glides on the sounding voices (H20, 6 ms one-pole). Pitch bend and the mod wheel as the other built-in
// instruments (instrument.h); velocity scales the level (the app: v x Level x 1.25).
#include <cmath>
#include "../dsp/al_dsp.h"
#include "instrument.h"

namespace al {
namespace inst {

namespace {
// vowels as three resonances in Hz, from closed to open to bright: OO, OH, AH, ER, EH, EE
const double kVow[6][3] = {{310, 780, 2300}, {460, 820, 2700}, {780, 1180, 2800}, {490, 1350, 1700}, {560, 1750, 2550}, {280, 2200, 2950}};
void vowel(double p, double* o) {
    const double x = dsp::clampd(p, 0, 1) * 5;
    const int i = std::min(4, (int)x);
    const double f = x - i;
    for (int k = 0; k < 3; k++) o[k] = kVow[i][k] + (kVow[i + 1][k] - kVow[i][k]) * f;
}
enum Shape { Sine, Tri, Down, Up, Sq, Yoi, Rise, Rnd };
double lfoShape(int sh, double x, double rs) {
    switch (sh) {
        case Tri: return x < .5 ? x * 2 : 2 - x * 2;
        case Down: return 1 - x;
        case Up: return x;
        case Sq: return x < .5 ? 1 : 0;
        case Yoi: return x < .08 ? x / .08 : std::exp(-(x - .08) * 4.2);
        case Rnd: return rs;
        default: return .5 - .5 * std::cos(x * dsp::kTau);
    }
}
}  // namespace

class Growl : public Instrument {
public:
    const std::vector<ParamInfo>& params() const override {
        static const std::vector<ParamInfo> P = {
            {"fm", "FM", "%", 0, 100, 45}, {"ratio", "FM ratio", "", .5, 5, 1}, {"shape", "Saw", "%", 0, 100, 40},
            {"det", "Reese", "ct", 0, 60, 0}, {"sub", "Sub", "%", 0, 100, 45},
            {"va", "Vowel A", "%", 0, 100, 15}, {"vb", "Vowel B", "%", 0, 100, 75}, {"q", "Sharpness", "", 1, 24, 8},
            {"mouth", "Mouth", "%", 0, 100, 85}, {"depth", "Move", "%", 0, 100, 100}, {"mfm", "Move FM", "%", -100, 100, 30},
            {"gl", "Bend", "st", -24, 24, 0}, {"gt", "Bend time", "s", .01, 2, .15, false},   // acts only with Bend
            {"scr", "Scrape", "%", 0, 100, 0}, {"scrR", "Scrape speed", "Hz", 6, 140, 40, false},   // only with Scrape
            {"sq", "Squeal", "%", 0, 100, 0}, {"sq1", "Squeal from", "Hz", 150, 6000, 500, false}, {"sq2", "Squeal to", "Hz", 150, 6000, 1400, false},
            {"drive", "Drive", "%", 0, 100, 55}, {"fold", "Fold", "%", 0, 100, 0}, {"crush", "Crush", "%", 0, 100, 0},
            {"squash", "Squash", "%", 0, 100, 60}, {"tone", "Tone", "Hz", 400, 18000, 9000}, {"wide", "Stereo", "%", 0, 100, 40},
            {"a", "Attack", "s", .001, 1, .005}, {"r", "Release", "s", .01, 2, .06}, {"gain", "Level", "x%", 0, 1, .6}};
        return P;
    }
    void setText(const std::string& key, const std::string& v) override {
        if (key == "rate") {
            static const std::pair<const char*, double> R[] = {{"1/1", .25}, {"1/2", .5}, {"1/4", 1}, {"1/4T", 1.5}, {"1/8", 2}, {"1/8T", 3}, {"1/16", 4}, {"1/16T", 6}, {"1/32", 8}};
            mult_ = 2;
            for (auto& r : R) if (v == r.first) mult_ = r.second;
        } else if (key == "lsh") {
            static const char* S[] = {"sine", "tri", "down", "up", "sq", "yoi", "rise", "rnd"};
            shape_ = Sine;
            for (int i = 0; i < 8; i++) if (v == S[i]) shape_ = i;
        }
    }

protected:
    void reset() override {
        for (V& v : v_) v.on = false;
        for (int i = 0; i < kK; i++) sm_[i].setTime(6, sr_);
        detOn_.setTime(6, sr_); subOn_.setTime(6, sr_);
        settle();
        age_ = 0;
    }
    void settle() override {
        for (int i = 0; i < kK; i++) sm_[i].snap(p(params()[i].key));
        detOn_.snap(p("det") > 0 ? 1 : 0); subOn_.snap(p("sub") > 0 ? 1 : 0);
    }
    void changed(const std::string& key) override {
        const auto& P = params();
        for (int i = 0; i < kK; i++) if (P[i].key == key) { sm_[i].set(p(key)); break; }
        if (key == "det") detOn_.set(p("det") > 0 ? 1 : 0);
        if (key == "sub") subOn_.set(p("sub") > 0 ? 1 : 0);
    }
    void onNoteOn(int pitch, double vel) override { onNoteOnLen(pitch, vel, -1); }
    void onNoteOnLen(int pitch, double vel, long lenFrames) override {
        V* slot = nullptr; int live = 0;
        for (V& v : v_) if (v.on && !v.fade) live++;
        for (V& v : v_) if (!v.on) { slot = &v; break; }
        if (live >= kPoly || !slot) {
            V* old = nullptr;
            for (V& v : v_) if (v.on && !v.fade && (!old || v.born < old->born)) old = &v;
            if (old) old->fade = old->fadeN = std::max(1, (int)(.003 * sr_));
            if (!slot) { slot = old; slot->on = false; }
        }
        V& v = *slot;
        v = V();
        v.on = true; v.pitch = pitch; v.born = ++age_; v.vel = vel; v.f0 = dsp::mtof(pitch);
        v.dur = lenFrames > 0 ? lenFrames / sr_ : 1.0;
        v.dur = std::max(.02, std::min(10.0, v.dur));
        v.seed = ((uint32_t)std::lround(v.f0 * 100) ^ 0x9e3779b9u) ^ (uint32_t)(age_ * 2654435761u);
        if (!v.seed) v.seed = 1;
        v.ph1 = rnd(v); v.ph2 = rnd(v); v.rs = rnd(v);
        for (int c = 0; c < 2; c++) v.pc[c][4] = .3;
    }
    void onNoteOff(int pitch) override {
        for (V& v : v_) if (v.on && v.pitch == pitch && !v.rel) { v.rel = true; v.tOff = v.n / sr_; }
    }
    void onAllOff() override { for (V& v : v_) if (v.on && !v.fade) v.fade = v.fadeN = std::max(1, (int)(.005 * sr_)); }

    void renderSpan(float* L, float* R, int n) override {
        double k[kK];
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < kK; j++) k[j] = sm_[j].tick();
            const double detOn = detOn_.tick(), subOn = subOn_.tick();
            const double pm = pitchMod(sr_);
            double oL = 0, oR = 0;
            for (V& v : v_) if (v.on) voice(v, k, detOn, subOn, pm, oL, oR);
            L[i] = (float)oL; R[i] = (float)oR;
        }
    }

private:
    // the knobs in params() order
    enum { FM, RATIO, SHAPE, DET, SUB, VA, VB, Q, MOUTH, DEPTH, MFM, GL, GT, SCR, SCRR, SQ, SQ1, SQ2, DRIVE, FOLD, CRUSH, SQUASH, TONE, WIDE, A, REL, GAIN, kK };
    static constexpr int kPoly = 8;
    struct V {
        bool on = false, rel = false; int pitch = 0, fade = 0, fadeN = 1, tail = 0, tailN = 1; long n = 0; unsigned long born = 0;
        double vel = 0, f0 = 110, dur = 1, tOff = 0;
        uint32_t seed = 1;
        double ph1 = 0, ph2 = 0, phm = 0, fb1 = 0, fb2 = 0, phs = 0, sph = 0, sj = 1, drift = 0, rs = 0, phq = 0, cyc = 0;
        long lastL = -1;
        double idx = 0, glF = 1, sqf = 500, l = 0;
        double st[2][4][2] = {}, co[2][4][3] = {}, pc[2][8] = {};
    };
    static double rnd(V& v) { uint32_t& s = v.seed; s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s / 4294967296.0; }

    void voice(V& v, const double* k, double detOn, double subOn, double pm, double& oL, double& oR) {
        const double t = v.n / sr_;
        const double qk = 1 / k[Q], qS = 1 / std::max(8.0, k[Q] * 2.2), bpG = .55 + std::sqrt(k[Q]) * .5;
        const double scr = k[SCR] / 100, sq = k[SQ] / 100, wide = k[WIDE] / 100;
        if ((v.n & 15) == 0) {   // control rate: movement, pitch slide, squeal, mouth settings
            const double x = v.cyc - std::floor(v.cyc);
            if (shape_ == Rnd && (long)std::floor(v.cyc) != v.lastL) { v.lastL = (long)std::floor(v.cyc); v.rs = rnd(v); }
            const double dur = v.dur;
            v.l = shape_ == Rise ? std::min(1.0, t / dur) : lfoShape(shape_, x, v.rs);
            v.cyc += bpm_ / 60 * mult_ * 16 / sr_;
            double F[3];
            const double va = k[VA] / 100, vb = k[VB] / 100;
            vowel(va + (vb - va) * v.l * k[DEPTH] / 100, F);
            v.idx = std::max(0.0, k[FM] / 100 * 6 * (1 + k[MFM] / 100 * (v.l * 2 - 1)));
            v.glF = std::exp2(k[GL] / 12 * std::exp(-t / k[GT]));
            v.drift = dsp::clampd(v.drift + (rnd(v) - .5) * .06, -1, 1);
            const double tn = std::min(1.0, t / dur);
            v.sqf = k[SQ1] * std::pow(k[SQ2] / k[SQ1], tn) * (1 + v.drift * .05 * (.4 + scr));
            for (int c = 0; c < 2; c++) {
                const double w = c ? 1 + wide * .045 : 1 - wide * .045;
                band(v, c, 0, F[0] * w, qk); band(v, c, 1, F[1] / w, qk); band(v, c, 2, F[2] * w, qk); band(v, c, 3, v.sqf * (c ? 1.012 : 1), qS);
            }
        }
        // source: the FM pair with feedback (Saw), the second detuned voice (Reese)
        const double f = v.f0 * v.glF * pm, df = f / sr_;
        const double ratio = std::round(k[RATIO] * 2) / 2, beta = k[SHAPE] / 100 * 1.35;
        v.ph1 += df; if (v.ph1 >= 1) v.ph1 -= 1;
        v.phm += df * ratio; if (v.phm >= 1) v.phm -= std::floor(v.phm);
        const double m = std::sin(dsp::kTau * v.phm);
        double x = std::sin(dsp::kTau * v.ph1 + v.idx * m + beta * v.fb1); v.fb1 = x;
        if (detOn > 1e-6) {
            v.ph2 += df * std::exp2(k[DET] / 1200); if (v.ph2 >= 1) v.ph2 -= 1;
            const double y2 = std::sin(dsp::kTau * v.ph2 + v.idx * m * .93 + beta * v.fb2); v.fb2 = y2;
            x = x * (1 - detOn) + (x + y2) * .62 * detOn;
        }
        // stick-slip: the sound breaks into bursts, the squeal jumps with them
        double sqm = 1, pam = 1;
        if (scr > 0) {
            v.sph += k[SCRR] * v.sj / sr_;
            if (v.sph >= 1) { v.sph -= 1; v.sj = .7 + rnd(v) * .6; }
            const double burst = std::exp(-v.sph * 3.6);
            x *= 1 - scr * .4 + scr * .4 * (.12 + 1.75 * burst);
            pam = 1 - scr * .8 + scr * .8 * (.08 + 1.7 * burst);
            sqm = .35 + .65 * burst * 1.6;
        }
        double whis = 0;
        if (sq > 0) {
            v.phq += v.sqf * (1 + scr * .035 * (sqm - 1)) / sr_; if (v.phq >= 1) v.phq -= std::floor(v.phq);
            whis = std::sin(dsp::kTau * v.phq) * (scr > 0 ? sqm : 1);
        }
        x = std::tanh(x * (1 + k[DRIVE] / 100 * 9));
        const double nz = rnd(v) * 2 - 1;
        const double mouth = k[MOUTH] / 100, fold = k[FOLD] / 100, sqsh = k[SQUASH] / 100;
        const double cr = k[CRUSH] / 100;
        const int crN = cr > 0 ? std::max(1, (int)std::lround(1 + cr * cr * 40 * sr_ / 48000)) : 1;
        const double lpc = 1 - std::exp(-dsp::kTau * std::min(k[TONE], sr_ * .45) / sr_);
        const double hpc = 1 - std::exp(-dsp::kTau * (30 + 65 * subOn) / sr_);
        double y2[2];
        for (int c = 0; c < 2; c++) {
            double y = 0, sqv = 0;
            for (int b = 0; b < 4; b++) {
                double* s = v.st[c][b]; const double* co = v.co[c][b];
                const double inp = b < 3 ? x : x * .5 + whis * .9 + nz * .2 * (scr + .15);
                const double v3 = inp - s[1], v1 = co[0] * s[0] + co[1] * v3, v2 = s[1] + co[1] * s[0] + co[2] * v3;
                s[0] = dsp::flush(2 * v1 - s[0]); s[1] = dsp::flush(2 * v2 - s[1]);
                if (b < 3) y += v1 * qk * (b == 0 ? 1 : b == 1 ? .85 : .5); else sqv = v1 * qS;
            }
            double* pc = v.pc[c];
            y = x * (1 - mouth) + y * mouth * bpG;
            if (fold > 0) y = std::sin(y * (1 + fold * 4.5) * 1.15);
            if (crN > 1) { if (pc[6] <= 0) { pc[5] = y; pc[6] = crN; } pc[6]--; y = pc[5]; }
            const double ay = std::fabs(y);
            pc[4] += (ay > pc[4] ? .02 : .0006) * (ay - pc[4]);
            if (sqsh > 0) y *= std::pow(pc[4] + .04, -sqsh * .8) * (1 - sqsh * .45);
            y = y * pam * (1 - sq * .3) + sqv * sq * 2.4;
            pc[2] += hpc * (y - pc[2]); y -= pc[2]; pc[3] += hpc * (y - pc[3]); y -= pc[3];
            pc[2] = dsp::flush(pc[2]); pc[3] = dsp::flush(pc[3]);
            pc[0] += lpc * (y - pc[0]); pc[1] += lpc * (pc[0] - pc[1]);
            pc[0] = dsp::flush(pc[0]); pc[1] = dsp::flush(pc[1]);
            y2[c] = std::tanh(pc[1] * 1.3) * .72;
        }
        const double sub = k[SUB] / 100;
        v.phs += df / (f > 135 ? 2 : 1); if (v.phs >= 1) v.phs -= 1;
        const double s = std::sin(dsp::kTau * v.phs) * sub * .85;
        // the level: attack, then the release after the key; the end 3 x Release + 30 ms after it, with a 4 ms fade
        const double att = std::max(.0005, k[A]);
        double env = t < att ? t / att : 1;
        if (v.rel) {
            const double tr = t - v.tOff;
            env *= std::exp(-tr / (k[REL] / 3 + .002));
            if (tr > k[REL] * 3 + .03 - .004 && v.tail == 0) v.tail = v.tailN = std::max(1, (int)(.004 * sr_));
        }
        if (v.tail) { env *= (double)v.tail / v.tailN; if (--v.tail == 0) v.on = false; }
        if (v.fade) { env *= (double)v.fade / v.fadeN; if (--v.fade == 0) v.on = false; }
        const double g = env * v.vel * k[GAIN] * 1.25;
        oL += (y2[0] * (1 - sub * .25) + s) * g;
        oR += (y2[1] * (1 - sub * .25) + s) * g;
        v.n++;
    }
    void band(V& v, int c, int b, double fr, double kq) {
        const double g = std::tan(dsp::kPi * std::min(fr, sr_ * .45) / sr_), a1 = 1 / (1 + g * (g + kq));
        double* co = v.co[c][b];
        co[0] = a1; co[1] = g * a1; co[2] = g * g * a1;
    }

    V v_[kPoly + 2];
    dsp::Smoother sm_[kK], detOn_, subOn_;
    double mult_ = 2; int shape_ = Sine;
    unsigned long age_ = 0;
};

REGISTER_AL_INSTRUMENT("growl", Growl);

}  // namespace inst
}  // namespace al
