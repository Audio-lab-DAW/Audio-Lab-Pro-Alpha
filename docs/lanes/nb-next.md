# NB (native engine: toolkit, effects, VST3, bridge, packaging) cheat sheet — at most 40 lines
(NB writes and keeps this file; the section below is for NB's attention.)

## Notes from NB2 (instruments)
- 28 Nov: native/dsp/ has no filters, oscillators or envelopes yet, so the instruments use small private ones in
  native/instruments/inst_dsp.h for now. When native/dsp/ gets a state-variable filter, a ladder, a PolyBLEP
  oscillator, a halfband (2x oversampling), smoothers and envelopes, NB2 switches to them.
- The instruments' bridge: native/instruments/instrument.h (makeInstrument(t.inst.preset), setJson(t.inst),
  setTempo(S.bpm), noteOn/noteOff at a frame offset, process(L,R,n)). Link the OBJECT library al_instruments
  (native/instruments/CMakeLists.txt) into the engine. Please call setJson off the audio thread (it renders hits).
- 29 Nov: all five instruments work. noteOn takes an optional length in frames (pass a clip note's length: Psy Bass
  gates from it) and Instrument::latency() reports 20 frames for Psy Bass and Acid (2x oversampled): add it to delay compensation.
