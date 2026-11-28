"""Task LT-4 (lane J): the release's docs. Run after the VERSION bump: python3 tools/engine-lab/lt/lt_4_docs.py"""
import os,re
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
def load(p):return open(os.path.join(ROOT,p),encoding='utf-8').read()
def save(p,s):open(os.path.join(ROOT,p),'w',encoding='utf-8').write(s)
def rep(s,a,b):
    n=s.count(a);assert n==1,(n,a[:90]);return s.replace(a,b)
V=re.search(r"const VERSION='([\d.]+)'",load('index.html')).group(1)
ENTRY=f"""
## 28 November 2026, v{V}: task LT-4, sleep idle tracks by their notes (lane J, AE2 pick L8)

Edit script `tools/engine-lab/lt/lt_4.py`, test `tools/ui-tests/taskLT_4.py` (10/10).
- **Built:** the sleeping tracks of v0.137 unplug a track while the song plays when no clip is near the playhead; a long MIDI clip with a few notes kept its track awake for the whole clip. On an instrument track whose sound ends with its notes, a MIDI clip now keeps it awake only from 2.5 s before a note to its tail after it (6 beats, 12 with a reverb or delay); the ring check still keeps a sounding track awake. The clip rule as before for audio clips, Orbit, Bouncing ball, Grid, Crackle, Vector grains, Emit, MIDI effects and chord devices, clips with controller lanes, and a track that keys another track's effect. Live only (exports never sleep). `UI.ltNoteSleep=false` turns it off; `LT_HOOKS.noteSleep()` reports. LT-3b's setting gets its stable id `audio.fastMidi` (XT_SET_NS, docs/settings-ids.md).
- **Measured** (Fractals remake v6, 25 tracks, build machine): tracks awake per beat over the song 11.9 to 10.8; the sparsest 8 bars (from beat 980) 8.5 to 10.9 tracks asleep, live load (8 s, 4 runs) 0.403/0.420/0.441/0.473 to 0.380/0.374/0.430/0.415; the Peak 7.5 to 8.9 asleep, load 0.436 to 0.394. Dropouts 0 to 0 in 4 of 5 sparse runs; one run after the rebase gave 1 by clips and 12 by notes, three repeats right after 0 and 0 (the build machine is noisy; the user's Mac tells). A sparse clip with a reverb: sleeps in the gap, both notes sound, the tail rings out. Lint clean; quick gate (smoke, frame times, windows, Fractals levels and exports) below.
- **Left:** LT-5a next (render ahead).
"""
b=load('docs/backlog-log.md')
if f'v{V}: task LT-4' not in b: save('docs/backlog-log.md',b.rstrip('\n')+'\n'+ENTRY)
d=load('docs/device-backlog-2026-11-25.md')
a="one step per run): **step LT-3b done**"
if a in d and f'LT-4 done**, v{V}' not in d:
    d=rep(d,a,f"one step per run): **step LT-4 done**, v{V}: idle tracks sleep by their notes, not only by their clips (Fractals: 11.9 to 10.8 tracks awake per beat; Peak load 0.436 to 0.394; tails kept). Next: LT-5a. **step LT-3b done**");save('docs/device-backlog-2026-11-25.md',d)
l=load('docs/latency-build.md')
a="| LT-4 | AE2-5 | L8 | sleep idle tracks | next |"
if a in l:
    l=rep(l,a,f"| LT-4 | AE2-5 | L8 | sleep idle tracks | **done**, v{V} (28 Nov): by notes inside clips; awake per beat 11.9 to 10.8 of 25, Peak load 0.436 to 0.394 |")
    l=rep(l,"| LT-5a | RA1 | L9 | render ahead: the window renderer and playback as buffers | |","| LT-5a | RA1 | L9 | render ahead: the window renderer and playback as buffers | next |");save('docs/latency-build.md',l)
u=load('desktop/update-notes.txt')
if f'(v{V})' not in u: save('desktop/update-notes.txt',u.rstrip('\n')+'\n'+f"Lighter playback (v{V}): an instrument track now rests between its notes, not only between its clips, so busy songs play with less load.\n")
print('docs for v'+V)
