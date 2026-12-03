// task NB FX run 48: the MIDI devices in the native engine: Chord ('chord'), Arpeggiator ('arp'), MIDI Toolkit ('mutil')
// and Bouncy Notes ('bnotes'). They change notes before the instrument, never the sound: in a chain they pass the audio
// through untouched (output = input, bit for bit).
//   - Chord: the engine itself turns every note the track's instrument gets (clip notes AND keys played live) into the
//     chord: one note per interval of p.notes (default [0]), the i-th started i x strum ms later, the added notes at
//     vel % of the velocity (the root keeps its own), each released strum-shifted too, as the page's synth() does. The
//     bus node reads the settings below at every note (bus_graph.h, BusNode::nOn/nOff), so a turned knob or a new chord
//     acts on the next note with no reload; a strummed note waits in the node's own small queue (no allocation).
//   - Arpeggiator, MIDI Toolkit, Bouncy Notes: the page sends each clip's notes after its own note devices (mfxNotes,
//     the same code the web engine plays them through), so the patterns are the web version's to the note; a changed
//     knob changes the notes and the project is sent again. Keys played live go to the instrument unchanged (as in the
//     web version, which applies these three to clips only).
#pragma once
#include <cmath>
#include <cstring>
#include "device.h"

namespace al {
namespace midi {

struct Pass : Processor {
    explicit Pass(RenderContext&) {}
    bool worklet() const override { return false; }
    void process(const float* L, const float* R, float* oL, float* oR, int n) override {
        if (oL != L) std::memcpy(oL, L, sizeof(float) * (size_t)n);
        if (oR != R) std::memcpy(oR, R, sizeof(float) * (size_t)n);
    }
    void flushTiny() override {}
};

struct Chord : Pass {
    static constexpr int kMax = 16;
    int n = 1; int iv[kMax] = {0};   // the intervals in semitones, in the device's order (the strum order)
    double strumMs = 0, vel = .85;
    explicit Chord(RenderContext& c) : Pass(c) {}
    void ready() override { parse(); }
    void set(const JValue& np) override { Processor::set(np); parse(); }
    void parse() {
        const JValue& a = p.at("notes");
        if (a.t == JValue::Array && !a.a.empty()) {
            n = 0;
            for (auto& x : a.a) { if (n >= kMax) break; const double v = Params::toNumber(x); if (std::isfinite(v)) iv[n++] = (int)std::lround(std::max(-96.0, std::min(96.0, v))); }
            if (n == 0) { n = 1; iv[0] = 0; }
        } else if (a.t == JValue::Undefined || a.t == JValue::Null || a.t == JValue::Array) { n = 1; iv[0] = 0; }
        const double s = Params::toNumber(p.at("strum")); strumMs = std::isfinite(s) ? std::max(0.0, std::min(500.0, s)) : 0;
        const JValue& vv = p.at("vel");
        const double v = Params::toNumber(vv); vel = (vv.t == JValue::Undefined || !std::isfinite(v)) ? .85 : std::max(0.0, std::min(1.0, v / 100));
    }
};

}  // namespace midi
}  // namespace al
