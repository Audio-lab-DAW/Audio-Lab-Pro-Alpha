# NB2 (native instruments) cheat sheet — at most 40 lines
Owns: native/instruments/ and its tests, .github/workflows/native-instruments.yml. Never edit native/dsp/ (NB's).

## Done (28 Nov 2026)
- instrument.h: the interface (noteOn/noteOff/allNotesOff at a frame offset, process(L,R,n) writes; set(key,v) in
  the app's keys and units; setText; setJson(t.inst) for the project's object; setTempo) and the registry
  (REGISTER_AL_INSTRUMENT(preset, Type), makeInstrument(preset)) under the app's preset keys.
- Kick ("kick"): plays NB-N3j's kick::render hit (kept as it is), 4 ms choke, key track.
- Drum kit ("drums"): 16 pads on notes 36..51, all the app's pad types, Tune/Decay/Tone/Level/Pan/Mute per pad
  (keys p0.tune .. p15.mute, setJson reads "pads"), hat choke, kick pads via the Kick hit.
- Analog ("analog" and the basic presets saw square sub bass reese pad strings pluck keys): 16 voices.
- inst_check: sound, finite, ends, same bits at 37/128/512 frames and twice, every main knob acts, CPU, JSON.
  Linux green (gcc, clang, ASan+UBSan). Mac: workflow_dispatch native-instruments.yml with mac ticked.

## Next (one per run, or two if small)
1. Psy Bass ("psyb"): saw/square PolyBLEP at 2x with halfband down, 24 dB ZDF ladder / 12 dB SVF (ft text "24"/"12"),
   keys cut res fe fd ad ar tk gt mix sub drv sat kt lc ph fa fs fc aa as ac vc vl acc, lv (dB), oc, rt, so;
   Gate to the kick needs setTempo (16ths), the roll pattern (pon, pat, poc, pdv) next week (N9).
   Mono, 2 voices with choke. Source to read: index.html psbCore() (line ~15150), PSBP ranges.
2. Acid ("acid"): wave text, cut res(0..30) env dec acc slide dist gain; accent = velocity > .88; overlapping
   notes slide (glide in `slide` s); two lowpasses into tanh drive. index.html acidPlay (~line 4840).
3. Mac batch run, then log 'native instruments ready'.

## Notes
- NB's toolkit (native/dsp/) had no filters/oscillators/envelopes yet: inst_dsp.h holds small private ones
  (SVF, PolyBLEP osc, noise, smoothers, envelopes). Switch to native/dsp/ when NB adds them (asked in nb-next.md).
- Kick hits render on setJson (control side); a knob moved alone re-renders at the next note (audio thread):
  NB's bridge should call setJson or a later 'prepare hits' off the audio thread.
- Not yet: the drum kit's notes outside 36..51 (the app's GM fallback), sample rate changes (call prepare again).
