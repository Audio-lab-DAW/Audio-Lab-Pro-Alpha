## 28 November 2026, v@VER@: task MX-4, spectral ducking and Bass mono (lane K, mixing engine)
- The Ducker's Listen to gets Spectral (32 bands, its 1024-sample frame compensated by MX-2); a Bass mono switch on every track's first device and on the master (Linkwitz-Riley 48 dB/oct on the side, matching all-pass on the mid, 50 to 500 Hz). Hooks `MX_HOOKS` bandFilter, bassMono, setBassMono, specBands, specEdges.
- Tests: @TESTS@. Left: lane E's band listen (X17) can now use `MX_HOOKS.bandFilter`.
