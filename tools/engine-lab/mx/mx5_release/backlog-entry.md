## 28 November 2026, v@VER@: task MX-5, Dual Path Latency (lane K, mixing engine)
- Dual Path Latency (AudioLab Pro Technology), off by default, Settings, Audio (`audio.dualPath`, command `mx.dualPath`): the track you play keeps its slow devices without waiting (Limiter look-ahead 1 sample, Gate and Soft Clipper stand-ins; Drive and Vocoder dry part at once, wet part when ready); other tracks, playback and exports exact. Tag, tooltip, one first-use card, About section (designed by Ilja V. Jakovliev). Hook `MX_HOOKS.dpl`.
- Tests: @GATE@. Not covered: the browser Compressor's fixed 6 ms (also OTT, Multiband) and 2048-sample devices without a Mix knob.
- mixing engine complete
