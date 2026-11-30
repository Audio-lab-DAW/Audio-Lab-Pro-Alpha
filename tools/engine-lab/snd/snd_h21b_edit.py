#!/usr/bin/env python3
"""task SND H21b: the instruments made of browser nodes (Kick designer, Drums, Percussion, Grid, SFX, the Sampler's classic modes, Plant's per-note path) follow knobs while
notes sound or wait: the live fix's re-voicing (`liveRevoice`, `liveKeysRevoice`; a 12 ms crossfade to the same note made again from where it is) now also runs when any setting of the
instrument changes, not only when its preset changes. Re-runnable on a fresh index.html: python3 tools/engine-lab/snd/snd_h21b_edit.py index.html"""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
if '==SNDH21B-js==' in s: print('already in'); sys.exit(0)
a = "/* ==SNDH21A-end== */"
assert s.count(a) == 1
s = s.replace(a, a + r"""
/* ==SNDH21B-js== (task SND H21b): notes made of browser nodes cannot change their numbers once they are scheduled, so a changed setting makes them again (the live fix's re-voicing:
   the old note fades out and the same note, made with the new settings from the point it has reached, fades in, 12 ms). Until now only a changed preset did that.
   `sndKS` is the instrument's settings as text without the labels and the selected pad; at most one round every 30 ms while a knob is dragged (a last one follows). */
const SNDLV={last:0,to:0,lastK:0,toK:0};
function sndKS(I){if(!I)return'';try{return JSON.stringify(I,(k,v)=>(k==='kOpen'||k==='psel'||k==='sel'||k==='ipk'||k==='pname'||k==='uname'||k==='sname'||k==='lock')?undefined:v)}catch(e){return instSig(I)}}
{const _la=liveAdd;liveAdd=function(t,ng){_la.apply(this,arguments);const e=LIVEN[LIVEN.length-1];if(e&&e.ng===ng&&e.t===t)e.ks=sndKS(t.inst)}}
{const _lr=liveRevoice;liveRevoice=function(t){if(!ctx||!play.on||!t||!t.inst)return _lr.apply(this,arguments);const now=ctx.currentTime;let k=null,want=false;
  for(const e of LIVEN){if(e.t!==t||e.end<=now||e.ks===undefined)continue;if(k===null)k=sndKS(t.inst);if(e.ks!==k){want=true;break}}
  if(want){const w=performance.now(),dt=w-SNDLV.last;if(dt<30){if(!SNDLV.to)SNDLV.to=setTimeout(()=>{SNDLV.to=0;try{liveRevoice(t)}catch(e){}},30-dt);return _lr.apply(this,arguments)}
    SNDLV.last=w;for(const e of LIVEN)if(e.t===t&&e.end>now&&e.ks!==undefined&&e.ks!==k){e.sig=null;e.ks=k}}
  return _lr.apply(this,arguments)}}
{const _lk=liveKeysRevoice;liveKeysRevoice=function(){if(!ctx)return;const now=ctx.currentTime,P=new Map();let want=false;
  for(const h of LIVEK){if(h.ks===undefined||now-h.w0>7.5)continue;let k=P.get(h.t);if(k===undefined)P.set(h.t,k=sndKS(h.t.inst));if(h.ks!==k){want=true;break}}
  if(want){const w=performance.now(),dt=w-SNDLV.lastK;if(dt<30){if(!SNDLV.toK)SNDLV.toK=setTimeout(()=>{SNDLV.toK=0;try{liveKeysRevoice()}catch(e){}},30-dt);return _lk.apply(this,arguments)}
    SNDLV.lastK=w;for(const h of LIVEK){if(h.ks===undefined)continue;const k=P.get(h.t);if(k!==undefined&&h.ks!==k){h.sig=null;h.ks=k}}}
  return _lk.apply(this,arguments)}}
{const _vo=voiceOn;voiceOn=function(t,p,v){const n0=LIVEK.size,r=_vo.apply(this,arguments);if(LIVEK.size>n0){const k=sndKS(t.inst);for(const h of LIVEK)if(h.ks===undefined)h.ks=k}return r}}
/* ==SNDH21B-end== */""")
open(p, 'w', encoding='utf-8').write(s); print('ok')
