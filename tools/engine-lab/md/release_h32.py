#!/usr/bin/env python3
"""Task MD H32: docs for the release (backlog-log entry, update notes). python3 tools/engine-lab/md/release_h32.py VERSION"""
import sys
V = sys.argv[1]
E = f"""
## 2 December 2026, task MD H32 (lane O): v{V}, the Shaper (a volume shaper in time with the song)
- Checked first: the app already has it. Lane C's Volume Shaper (fx 'ftvs', FT-F16a/b, v0.293/v0.294) has the drawn curve with bends, snap, a song-locked worklet that follows the tempo map and loop jumps, Depth, Smooth, Offset, up to three bands with two crossovers, a note or audio trigger that restarts the shape, the curve with the passing sound folded over it, presets. So H32 is not a second device and not a Ducker mode (the Ducker follows a key signal; this follows the song position): it extends the Volume Shaper, reusing its worklet as the core.
- Built: Length now 1/16 note, 1/8 note, 1/4, 1/2, 1 bar, 2 bars, 4 bars; a changed setting glides over 6 ms on sounding audio (time constant 1.5 ms, also with Smooth at 0), unchanged settings keep every bit; snap inside cycles shorter than a beat (eighths of the cycle); grid of eight inside short cycles; preset groups renamed 'Sidechain' and 'Gates' (no product names in the app); six new presets in 'Psytrance and EDM': Kick room rolling bass, Rolling bass soft edge, Lead pump 6 dB, Master breathe 2 dB, Chop 1/16, Riser swell 4 bars.
- Measured in the cloud, not on the Mac: worklet in an offline render equals the core bit for bit; pinned render (Kick duck 1/4, 145 BPM, 48 kHz, fixed input) -10.36961 dB, ddf2265ecd46; depth 100 to 30 inside a dip: largest step 0.0034 (without the glide 0.118); after the glide bit for bit equal to a device made with the new depth; lane C's tests F16a and F16b still pass (37 of 37 in F16b). Projects without the device: no code path changed. Test tools/ui-tests/taskMD_H32.py, edit script tools/engine-lab/md/md_h32.py.
- Not added: a Mix knob (for a pure volume change Mix and Depth give the same result). No look-ahead, no latency.
- NB (native): Volume Shaper = gain from a curve of points (x, y, bend c: t^(1+3c) or 1-(1-t)^(1-3c), optional cosine smoothing) at beat/cycle + offset from the song's tempo map, then depth (1-d+d*v), one-pole Smooth (ms), 6 ms glide after a setting change; optional LR4 split at x1 (and x2) with the gain on chosen bands; note or audio trigger (audio: peak over -24 dB, 60 ms re-arm) restarts the cycle. No look-ahead.
- Test:
  1. Add an effect, Modulation group, Volume Shaper; preset menu, Psytrance and EDM, 'Kick room, rolling bass' on a bass track: the bass dips under each kick and comes back by the second 16th.
  2. Set Length to 1/16 note: a fast chop; drag a middle point sideways: it snaps to eighths of the cycle.
  3. While playing, turn Depth quickly: no clicks.
  4. Preset 'Riser swell 4 bars' on a pad: it swells over four bars and starts again on the bar line after a loop jump.
- Open choices: (1) retire the older 'Sidechain' pump effect now that the Volume Shaper covers it? (2) add a Mix knob anyway for habit? (3) a short Length (1/16, 1/8) drawn as one cycle or repeated across a beat? (4) which preset should a new Volume Shaper start with on a bass track?
- task MD H32 summary for the scheduling chat: v{V}, H32 done by extending the existing Volume Shaper (1/16 to 4 bars, glide, psy/EDM presets); next H33 transient shaper.
"""
open('docs/backlog-log.md', 'a', encoding='utf-8').write(E)
open('desktop/update-notes.txt', 'a', encoding='utf-8').write(f"v{V}: task MD H32: Volume Shaper lengths from 1/16 note to 4 bars, smooth knob changes, six psytrance and EDM presets\n")
print('docs written', V)
