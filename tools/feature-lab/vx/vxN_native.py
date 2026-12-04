#!/usr/bin/env python3
"""task VX-5 (lane V): register the native Sing Synth and Mouth Kit in the instruments' build and in inst_check (re-runnable, asserted anchors)."""
import sys
R = sys.argv[1] if len(sys.argv) > 1 else '.'
def edit(p, pairs):
    s = open(f'{R}/{p}').read()
    for a, b, mark in pairs:
        if mark in s: continue
        assert s.count(a) == 1, (p, a[:60])
        s = s.replace(a, b)
    open(f'{R}/{p}', 'w').write(s)
edit('native/instruments/CMakeLists.txt', [(' grid.cpp fm6.cpp)', ' grid.cpp fm6.cpp vx_synth.cpp vx_kit.cpp)', 'vx_synth.cpp')])
VT = r'''
    // task VX-5: the Sing Synth's voice frames (cc 102 pitch, cc 103 loudness, brightness and breath, which runs a frame):
    // a voice sung 30 cents sharp of C4 for 0.6 s in A minor, then G#4 (not in A minor): the synth plays C4, then A4
    // or G4 (snapped into the key), and falls silent after the voice stops; A4 = 440 Hz means 69
    if (std::find(only.begin(), only.end(), std::string("vxsyn")) != only.end()) {
        int vN = 0, vOk = 0;
        auto I = makeInstrument("vxsyn"); I->prepare(SR);
        I->setText("ks", "minor"); I->set("kr", 9); I->set("rt", 0); I->setText("lat", "fast");
        std::vector<float> L((size_t)(2.0 * SR)), R2((size_t)(2.0 * SR));
        double out1 = -1, out2 = -1; const int hop = 120;   // 2.5 ms frames
        for (long pos = 0; pos < (long)L.size(); pos += hop) {
            const double t = pos / SR; const double m = t < .6 ? 60.3 : t < 1.2 ? 68.1 : 0;
            I->control(1, 102, m / 128); I->control(1, 103, (200.0 * 65536 + 100 * 256 + 10) / 16777216.0);
            I->process(&L[pos], &R2[pos], hop);
            if (t > .5 && t < .6) out1 = vxsynVoiceOut(I.get());
            if (t > 1.1 && t < 1.2) out2 = vxsynVoiceOut(I.get());
        }
        auto pkA = [&](double a, double b) { double q = 0; for (long i = (long)(a * SR); i < (long)(b * SR); i++) q = std::max(q, (double)std::fabs(L[i])); return q; };
        vN++; if (std::fabs(out1 - 60) < .05) vOk++; else std::printf("vxsyn voice: 60.3 sung played %.3f, not 60\n", out1);
        vN++; if (std::fabs(out2 - 67) < .05 || std::fabs(out2 - 69) < .05) vOk++; else std::printf("vxsyn voice: 68.1 sung played %.3f, not 67 or 69\n", out2);
        vN++; if (pkA(.2, .6) > .01) vOk++; else std::printf("vxsyn voice: silent while singing\n");
        vN++; if (pkA(1.7, 2.0) < 1e-4) vOk++; else std::printf("vxsyn voice: still sounds after the voice stopped\n");
        std::printf("vxsyn voice frames: %d of %d\n", vOk, vN);
        if (vOk != vN) fails++;
    }
'''
edit('native/instruments/tests/inst_check.cpp', [
 ('    if (preset == "drums") {', '    if (preset == "drums" || preset == "vxkit") {   // vxkit (task VX-5): the Mouth Kit plays 7 of these notes', 'preset == "vxkit"'),
 ('"vgrain", "grid", "fm6"}) if (makeInstrument(k)) only.push_back(k);', '"vgrain", "grid", "fm6", "vxsyn", "vxkit"}) if (makeInstrument(k)) only.push_back(k);', '"fm6", "vxsyn"'),
 ('    std::printf("%s: %d of %zu instruments work\\n"', VT + '    std::printf("%s: %d of %zu instruments work\\n"', 'task VX-5: the Sing Synth'),
 ('using namespace al::inst;', 'using namespace al::inst;\nnamespace al { namespace inst { double vxsynVoiceOut(Instrument* I); } }   // task VX-5 (vx_synth.cpp)', 'vxsynVoiceOut(Instrument* I); }'),
])
print('vxN_native ok')
