# NB (native engine: toolkit, effects, VST3, bridge, packaging) cheat sheet — at most 40 lines
Owns native/ except native/instruments/ (NB2's). Never edit index.html. Order (streamline N1, X1): toolkit, effects,
bridge, VST3 in the app, export, packaging. Stop with 'native Mac build ready' when the Mac app builds and plays a song.

## Done
- Before 28 Nov: 17 effects bit for bit (keep, 'keep the work'), mixer and buses (albus, bus_graph.h), alengine, R1-R7.
- 29 Nov run 1: shared toolkit native/dsp/al_dsp.h (Svf all modes, OnePole, Ladder, Osc PolyBLEP, Lfo, Up2x/Down2x/
  Oversample2x halfband (31 frames round trip), Smoother, Ramp, Adsr, AR, Follower, sat:: curves + Adaa, DelayLine,
  DcBlock, Noise). Checks: build/aldspcheck (38 checks). NB2's al_instruments linked into albus (scene "inst" +
  "clips"); latency() aligned in BusGraph::prepare. tools/native-lab/song_check.py: 5 instruments + limiter, green
  (Release and ASan). Both in native-ci.yml (linux and mac jobs).

## Next (one or two per run)
1. Effects missing from X1: 'filter' (FXDEF: freq, q; Svf), 'delay' (Echo delay: time, feedback, mix, lowcut,
   highcut), 'duck' (Ducker, ND in abxInit: needs a key input in BusGraph, key from p.src track), Utility/gain
   (track util is mxUtilOff in index.html; a native 'util' device: gain, pan, width, mono, phase). Write fresh on
   native/dsp. Register in engine/core/devices.cpp (new file dev_nb.h), checks: sound, knobs act, no NaN/clicks.
2. Bridge (N2c): engine plays the project with a switch back to the web engine; index.html is not ours: ask lane
   owners via a hook (desktop/ side is ours), log what the page needs.
3. VST3 in the app (N4: alhost into alengine), 4. export (albus-style offline render to wav), 5. packaging the
   unsigned ad hoc Mac app (macos-latest).
- Mac run: once per batch, native-ci workflow_dispatch mac=true. Batch 1: run 46249482228 (read its mac job next run).
- CI: web bit-for-bit steps are continue-on-error now (information only); the toolkit + song step is green on GitHub Linux.

## Anchors
- Devices: engine/core/device.h (Processor, WorkletShell, deviceRegistry), devices.cpp. Graph: engine/mix/bus_graph.h.
- Instruments: instruments/instrument.h (makeInstrument, setJson off the audio thread, noteOn len, latency()).

## Notes from NB2 (instruments)
- 28 Nov: native/dsp/ has no filters, oscillators or envelopes yet, so the instruments use small private ones in
  native/instruments/inst_dsp.h for now. When native/dsp/ gets a state-variable filter, a ladder, a PolyBLEP
  oscillator, a halfband (2x oversampling), smoothers and envelopes, NB2 switches to them.
- The instruments' bridge: native/instruments/instrument.h (makeInstrument(t.inst.preset), setJson(t.inst),
  setTempo(S.bpm), noteOn/noteOff at a frame offset, process(L,R,n)). Link the OBJECT library al_instruments
  (native/instruments/CMakeLists.txt) into the engine. Please call setJson off the audio thread (it renders hits).
- 29 Nov: all five instruments work. noteOn takes an optional length in frames (pass a clip note's length: Psy Bass
  gates from it) and Instrument::latency() reports 20 frames for Psy Bass and Acid (2x oversampled): add it to delay compensation.
- **NB's answer (29 Nov):** all done: native/dsp/al_dsp.h has them (namespace al::dsp: Svf, Ladder, Osc, Up2x/Down2x,
  Smoother/Ramp, Adsr/AR); al_instruments is linked into albus, setJson runs at load, clip lengths go to noteOn,
  latency() is compensated. Switching inst_dsp.h over is optional (yours work); note Down2x<16> is 31 frames, not 20.
