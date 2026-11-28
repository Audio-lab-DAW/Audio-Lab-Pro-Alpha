"""Task LT-3b (lane J): the release's docs (backlog entry, Where it stands, the plan's status, the update note). Run after the VERSION bump:
  python3 tools/engine-lab/lt/lt_3b_docs.py"""
import os,re
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
def load(p):return open(os.path.join(ROOT,p),encoding='utf-8').read()
def save(p,s):open(os.path.join(ROOT,p),'w',encoding='utf-8').write(s)
def rep(s,a,b):
    n=s.count(a);assert n==1,(n,a[:90]);return s.replace(a,b)
V=re.search(r"const VERSION='([\d.]+)'",load('index.html')).group(1)

ENTRY=f"""
## 28 November 2026, v{V}: task LT-3b, fast MIDI notes for every worklet instrument and the Drum kit (lane J, AE2 pick L5, second part)

Edit script `tools/engine-lab/lt/lt_3b.py`, test `tools/ui-tests/taskLT_3b_electron.js` (44/44), exports `tools/engine-lab/lt/lt3b_exports.py`. `desktop/` unchanged (LT-3a's shell side).
- **Built:** in the desktop app a MIDI keyboard now plays straight into the worklet of Plant, the basic synths, Wavetable, Sampler grains, Emit, Vector grains, Vector FM, Orbit, Sub bass, Psy bass and Crackle (the page works out each key's note message once with the instrument's own play function; the worklet only adds time, tag and velocity) and the Drum kit (a lane J worklet pad player `al-lt-drum` from the page's own pad buffers, level, pan, hat and kick chokes, key-up fade). Left to the page: Acid, Venom, Bouncing ball, the classic Sampler, Kick designer, MIDI effects and chord devices. The page's no-double-note check now sits outside every other voiceOn wrapper (instruments wrapped it after lane J's script and played fast notes twice). Recording places a MIDI note by its Web MIDI time stamp (browser too). Settings row "Fast MIDI notes" (desktop only, `fastMidi`, `UI.ltFast`).
- **Measured:** note to sound during a 200 ms long task, Drum kit 181.4 to 41.9 ms, Orbit 185.3 to 40.1 ms (median of 6, Electron under xvfb); fast note against the page's note within 0.7 dB on every kind, Drum kit pads 0.00 dB; recorded MIDI notes with the page busy 150 ms after each press: 150.0 ms late before, 0.1 ms after. taskLT_3a_electron, taskLT_1 42/42, taskLT_2 14/14 pass; quick gate passed (smoke 14 of 14, frame times, windows, exports).
- **Exports unchanged:** measured on this build, Fractals Kick -19.05560 dB (fb577dd5202b), Bass -35.48685 dB (392ec52590c7) at master -10 dB; the newly wrapped engines render identically with and without lane J's worklet piece in one page (`--toggle`). Emit and Vector grains differ between page loads on v0.314 as well (unseeded page random numbers, older than this step).
- **Only the Mac proves:** Push 1 and nanoKEY through CoreMIDI; needs a new desktop app.
- **Left:** LT-3 complete; next LT-4. A recorded note's end still uses the page's time at key-up.
"""

b=load('docs/backlog-log.md')
if f'v{V}: task LT-3b' not in b:
    save('docs/backlog-log.md',b.rstrip('\n')+'\n'+ENTRY)

d=load('docs/device-backlog-2026-11-25.md')
a="**step LT-3b built and tested** (28 Nov: fast MIDI notes for every worklet instrument and the Drum kit, recording by the MIDI time stamp, the Settings row; taskLT_3b_electron 44/44 on v0.314; waits for the release gate's freeze of 16:41:15 UTC; this sentence is replaced when it is released)."
if a in d:
    d=rep(d,a,f"**step LT-3b done**, v{V}: fast MIDI notes for every worklet instrument whose notes are held voices (Plant, basic synths, Wavetable, Sampler grains, Emit, Vector grains, Vector FM, Orbit, Sub bass, Psy bass, Crackle) and the Drum kit (a worklet pad player); note to sound during a 200 ms long task 181 to 42 ms (Drum kit), 185 to 40 ms (Orbit); recorded MIDI notes placed by their time stamp (150 ms late while the page was busy, now 0.1 ms); the Settings row Fast MIDI notes; needs a new desktop app. LT-3 complete. Next: LT-4.")
    save('docs/device-backlog-2026-11-25.md',d)

l=load('docs/latency-build.md')
a="| LT-3b | AE2-3 | L5 | desktop: every worklet instrument, drums, recording and the read-out; the Electron proof | claimed (28 Nov) |"
if a in l:
    l=rep(l,a,f"| LT-3b | AE2-3 | L5 | desktop: every worklet instrument, drums, recording and the read-out; the Electron proof | **done**, v{V} (28 Nov): 11 instrument kinds and the Drum kit played by the worklet; long task 181 to 42 ms (kit), 185 to 40 ms (Orbit); recorded MIDI notes 150 to 0.1 ms off while the page is busy |")
    l=rep(l,"| LT-4 | AE2-5 | L8 | sleep idle tracks | |","| LT-4 | AE2-5 | L8 | sleep idle tracks | next |")
    save('docs/latency-build.md',l)

u=load('desktop/update-notes.txt')
line=f"Fast MIDI notes (v{V}): in the next desktop app every instrument that plays held notes and the Drum kit sound straight from a MIDI keyboard, even while the app is busy; recorded MIDI notes now land where you played them. Settings, Fast MIDI notes."
if f'(v{V})' not in u:
    save('desktop/update-notes.txt',u.rstrip('\n')+'\n'+line+'\n')
print('docs for v'+V)
