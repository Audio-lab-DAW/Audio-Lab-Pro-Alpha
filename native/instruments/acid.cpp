// Acid (preset "acid", the app's 303-style line), native (task NB2). Written fresh, close to the app's acidPlay in
// character: one oscillator (saw, square or triangle: text "wave"), two low passes in a row (the first resonant,
// Resonance 0..30 dB as the browser's lowpass Q), a tanh drive (Dist), the amp gate. Each note the filter jumps to
// Cutoff x 2^(Env x 5 octaves) and falls back to Cutoff with time Decay / 3; an accent (velocity above .88) opens
// it further by Accent %, falls faster, rings 15 % more and plays louder. A note that starts while the one before
// still sounds (or within 12 ms of its end) slides to its pitch in Slide seconds and does not restart the amp.
// Mono. Runs at twice the rate (the drive and the resonance stay clean) and comes down through a halfband.
// Licences: no third-party code.
#include <cmath>
#include "inst_dsp.h"
#include "instrument.h"

namespace al {
namespace inst {

class Acid : public Instrument {
public:
    Acid() { held_.reserve(64); }
    const std::vector<ParamInfo>& params() const override {
        static const std::vector<ParamInfo> P = {
            {"cut", "Cutoff", "Hz", 60, 8000, 380}, {"res", "Resonance", "", 0, 30, 18}, {"env", "Env mod", "%", 0, 100, 70},
            {"dec", "Decay", "s", .03, 1.5, .18}, {"acc", "Accent", "%", 0, 100, 60}, {"slide", "Slide", "s", .01, .3, .06},
            {"dist", "Dist", "%", 0, 100, 30}, {"gain", "Level", "x%", 0, 1, .35}};
        return P;
    }
    void setText(const std::string& key, const std::string& v) override {
        if (key == "wave") wave_ = v == "square" ? dsp::Osc::Square : v == "triangle" ? dsp::Osc::Triangle : dsp::Osc::Saw;
    }
    int latency() const override { return 20; }

protected:
    void reset() override { cutNow_ = p("cut"); on_ = false; held_.clear(); hb_.reset(); amp_ = 0; }
    void onNoteOn(int pitch, double vel) override {
        const double fs = 2 * sr_;
        const bool acc = vel > .88;
        const bool slide = on_ && (!held_.empty() || sinceOff_ < (long)(.012 * fs));
        held_.erase(std::remove(held_.begin(), held_.end(), pitch), held_.end());
        if (held_.size() < 64) held_.push_back(pitch);
        const double f = dsp::mtof(pitch);
        if (slide) {
            glideC_ = std::exp(-1.0 / (std::max(.001, p("slide")) / 3 * fs));   // most of the way in Slide seconds
        } else {
            freq_ = f; glideC_ = 0; osc_.ph = 0; osc_.tri = 0;
            f1_.reset(); f2_.reset(); amp_ = 0;
        }
        target_ = f;
        on_ = true; rel_ = false; sinceOff_ = 0;
        const double ea = 1 + (acc ? p("acc") / 100 : 0);
        fcStart_ = std::min(16000.0, p("cut") * std::pow(2.0, p("env") / 100 * 5 * ea));
        fcNow_ = fcStart_;
        fcC_ = std::exp(-1.0 / (p("dec") / (acc ? 1.6 : 3) * fs));
        q1_ = std::max(.7071, dsp::dbToGain(p("res") * (acc ? 1.15 : 1)));
        const double g = 1 + p("dist") / 100 * 12;
        dg_ = g; dn_ = 1 / std::tanh(g);
        levT_ = p("gain") * (acc ? 1.35 : .85) * vel * .7;
        attackStep_ = 1.0 / (.003 * fs);
        if (!slide) amp_ = 0;
        coef_ = 0;
    }
    void onNoteOff(int pitch) override {
        const bool cur = !held_.empty() && held_.back() == pitch;
        held_.erase(std::remove(held_.begin(), held_.end(), pitch), held_.end());
        if (!on_) return;
        if (held_.empty()) { rel_ = true; relStep_ = std::max(amp_, 1e-9) / (.018 * 2 * sr_); }
        else if (cur) {   // back to the note still held: slide to it
            target_ = dsp::mtof(held_.back());
            glideC_ = std::exp(-1.0 / (std::max(.001, p("slide")) / 3 * 2 * sr_));
        }
    }
    void onAllOff() override { held_.clear(); if (on_) { rel_ = true; relStep_ = std::max(amp_, 1e-9) / (.005 * 2 * sr_); } }
    void renderSpan(float* L, float* R, int n) override {
        const double fs = 2 * sr_;
        for (int i = 0; i < n; i++) {
            for (int o = 0; o < 2; o++) {
                double y = 0;
                if (on_) {
                    if (glideC_ > 0) { freq_ = target_ + (freq_ - target_) * glideC_; if (std::fabs(freq_ - target_) < 1e-4) { freq_ = target_; glideC_ = 0; } }
                    fcNow_ = p_cut() + (fcNow_ - p_cut()) * fcC_;
                    if ((coef_++ & 7) == 0) { f1_.set(fcNow_, q1_, fs); f2_.set(fcNow_, .75, fs); osc_.setFreq(freq_, fs); }
                    double x = osc_.tick(wave_);
                    x = f2_.tick(f1_.tick(x));
                    x = std::tanh(dsp::clamp(x, -1, 1) * dg_) * dn_;
                    if (rel_) { amp_ -= relStep_; if (amp_ <= 0) { amp_ = 0; on_ = false; } }
                    else if (amp_ < levT_) amp_ = std::min(levT_, amp_ + levT_ * attackStep_);
                    else amp_ = levT_ + (amp_ - levT_) * .999;   // a new level after a slide, without a step
                    y = x * amp_;
                } else sinceOff_++;
                if (rel_ && on_) sinceOff_++;
                hb_.push(y);
            }
            L[i] = R[i] = (float)dsp::flush(hb_.out());
        }
    }

private:
    double p_cut() const { return cutNow_; }
    void changed(const std::string& key) override { if (key == "cut") cutNow_ = p("cut"); }
    dsp::Osc osc_;
    dsp::Osc::Wave wave_ = dsp::Osc::Saw;
    dsp::Svf f1_, f2_;
    dsp::Halfband2x hb_;
    std::vector<int> held_;
    bool on_ = false, rel_ = false;
    long sinceOff_ = 1L << 30;
    unsigned coef_ = 0;
    double freq_ = 110, target_ = 110, glideC_ = 0, fcStart_ = 1000, fcNow_ = 1000, fcC_ = 0, q1_ = 1, dg_ = 1, dn_ = 1;
    double amp_ = 0, levT_ = 0, attackStep_ = 0, relStep_ = 0, cutNow_ = 380;
};

REGISTER_AL_INSTRUMENT("acid", Acid);

}  // namespace inst
}  // namespace al
