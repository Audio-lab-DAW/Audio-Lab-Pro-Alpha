"""Task LT-4 (lane J): sleep idle tracks by their notes (L8). docs/latency-build.md
The sleeping tracks of v0.137 (SLP, SLZ) unplug a track while the song plays when no clip is near the playhead. A long MIDI clip with a few
notes (risers, impacts, effects, a break) kept its track awake for the whole clip. Now, on an instrument track whose sound ends with its
notes, a MIDI clip only keeps the track awake from 2.5 s before a note to its tail after it (6 beats, 12 with a reverb or delay, as before),
and the existing ring check still keeps it awake while it sounds. Live only: offline renders do not use sleeping, so exports are the same.
Not by notes (the clip rule as before): audio clips, instruments that can sound after their notes (Bouncing ball, Orbit, Grid, Crackle,
Vector grains, Emit), tracks with a MIDI effect or a chord device, clips with controller lanes, a track whose sound keys another track's
effect (sidechain). UI.ltNoteSleep=false turns it off.
Also: the Settings row Fast MIDI notes (LT-3b) gets its stable settings id audio.fastMidi (XT_SET_NS, docs/settings-ids.md).
Edit script with unique, asserted anchors; safe to re-run. Needs LT-3b.
Run from the repository root: python3 tools/engine-lab/lt/lt_4.py"""
import os,sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
def load(p):return open(os.path.join(ROOT,p),encoding='utf-8').read()
def save(p,s):open(os.path.join(ROOT,p),'w',encoding='utf-8').write(s)
def rep(s,a,b):
    n=s.count(a);assert n==1,(n,a[:90]);return s.replace(a,b)

d=load('docs/settings-ids.md')
if '`audio.fastMidi`' not in d:
    a="| `audio.outCheck` | Check the output device | `outCheck` | 0.295 |\n"
    d=rep(d,a,a+"| `audio.fastMidi` | Fast MIDI notes (desktop app only) | `fastMidi` | 0.315 |\n");save('docs/settings-ids.md',d)

s=load('index.html')
if 'task LT-4 (lane J)' in s:
    print('LT-4 already in index.html');sys.exit(0)
assert 'task LT-3b (lane J)' in s,'LT-3b first'
JS=r"""/* ===== lane J, task LT-4 (lane J): sleep idle tracks by their notes (L8). docs/latency-build.md =====
   The sleeping tracks (v0.137) unplug a track while the song plays when no clip is near the playhead; a long MIDI clip with a few notes
   (risers, impacts, a break) kept its track awake for the whole clip. On an instrument track whose sound ends with its notes, a MIDI clip
   now keeps the track awake only from 2.5 s before a note to its tail after it (as the clip rule: 6 beats, 12 with a reverb or delay), and
   the ring check still keeps a track awake while it sounds. Live only (offline renders never sleep): exports are the same.
   The clip rule as before for audio clips, instruments that can sound after their notes, MIDI effects and chord devices, clips with
   controller lanes, and a track that keys another track's effect. UI.ltNoteSleep=false turns it off. */
const LTS={rev:-1,keyed:new Set(),n:0,saved:0};
const LTS_OK=new Set(['plant','acid','wtab','sampler','drums','kick','venom','sbass','psyb','vfm','perc','sfx','growl','saw','square','sub','bass','reese','pad','strings','pluck','keys']);
function ltSlpKeyed(){const r=typeof NC==='object'&&NC?NC.rev:null;if(r!=null&&r===LTS.rev)return LTS.keyed;LTS.rev=r;const ids=new Set(S.tracks.map(t=>t.id)),k=new Set();
 for(const t of S.tracks)for(const f of t.fx||[]){const p=f.p||{};for(const x in p){const v=p[x];if(typeof v==='string'&&ids.has(v)&&v!==t.id)k.add(v)}if(typeof f.sc==='string'&&ids.has(f.sc))k.add(f.sc)}
 LTS.keyed=k;return k}
function ltSlpByNotes(t){const I=t.inst;if(UI.ltNoteSleep===false||t.kind!=='inst'||!I||!LTS_OK.has(I.preset))return false;
 try{if(t.fx.some(f=>f.on&&(f.type==='chord'||MIDIFX.has(f.type))))return false}catch(e){return false}return!ltSlpKeyed().has(t.id)}
{const _n=slpNeed;slpNeed=function(t,b,spb){if(!ltSlpByNotes(t))return _n.apply(this,arguments);
  const pre=2.5/spb,tail=(t.fx.some(f=>/reverb|delay|conv|blur|vocoder/.test(f.type))?12:6)/spb;let clip=false;
  for(const c of t.clips){if(c.mute)continue;if(!(c.start-pre<=b&&c.start+c.len+tail>=b))continue;clip=true;
   if(!c.notes||(c.cc&&Object.keys(c.cc).length))return true;
   for(const n of c.notes){if(n.m||n.s<c.off||n.s>=c.off+c.len)continue;const nb=c.start+n.s-c.off,ne=nb+Math.min(n.l,c.off+c.len-n.s);if(nb-pre<=b&&ne+tail>=b)return true}}
  if(clip)LTS.saved++;return false}}
LT_HOOKS.noteSleep=()=>({on:UI.ltNoteSleep!==false,keyed:[...ltSlpKeyed()],saved:LTS.saved});
/* the stable settings id of LT-3b's row (lane H's registry, taskXT_DL3) */
setTimeout(()=>{try{if(typeof XT_SET_NS==='object'&&XT_SET_NS&&!XT_SET_NS.fastMidi)XT_SET_NS.fastMidi='audio.fastMidi'}catch(e){}},0);
/* ===== end of lane J LT-4 ===== */
"""
s=rep(s,"/* ===== end of lane J LT-3a ===== */\n","/* ===== end of lane J LT-3a ===== */\n"+JS)
save('index.html',s)
print('LT-4 applied')
