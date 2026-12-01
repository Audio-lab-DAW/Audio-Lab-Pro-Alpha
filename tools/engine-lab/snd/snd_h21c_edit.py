#!/usr/bin/env python3
"""task SND H21c: Emit's particles glide their level and their filter width and Q when a knob changes (the worklet 'al-emit' got new settings for sounding notes at once, but applied
them as steps every 64 samples: Level, Grains, Rate, Burst, Lifetime and Flt width change the level through `gn`, so a turned knob could click). Now each particle's level moves in a
short ramp (about 4 ms: 30 % of the way every 64 samples) and its filter width and Q the same. While nothing changes the values are exactly equal, so the sound is bit-identical.
Re-runnable on a fresh index.html: python3 tools/engine-lab/snd/snd_h21c_edit.py index.html"""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
if 'a.aT=v.vel' in s: print('already in'); sys.exit(0)
def rep(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
rep("inc:1,gl:2048,jit:0,amp:0}}", "inc:1,gl:2048,jit:0,amp:0,aT:0,da:0,am0:0,fwS:E.fw,fqS:E.fq}}")
rep("a.amp=v.vel*P.gain*E.gn;a.inc=", "a.aT=v.vel*P.gain*E.gn;if(!a.am0){a.amp=a.aT;a.am0=1}a.da=(a.aT-a.amp)*.3/CK;a.fwS+=(E.fw-a.fwS)*.3;a.fqS+=(E.fq-a.fqS)*.3;/* H21c: a changed knob glides (about 4 ms), no click */a.inc=")
rep("wd=Math.max(.1,Math.min(10,E.fw+M.fw)),q=E.fq;", "wd=Math.max(.1,Math.min(10,a.fwS+M.fw)),q=a.fqS;")
rep("const g0=a.g0,g1=a.g1,amp=a.amp,pl=a.pl,pr=a.pr,nf=a.nf,de=a.de;let e=a.e,", "const g0=a.g0,g1=a.g1,pl=a.pl,pr=a.pr,nf=a.nf,de=a.de,da=a.da;let amp=a.amp,e=a.e,")
rep("const s=x*e*amp;L[i0+j]+=s*pl;R[i0+j]+=s*pr}\n   a.e=e;", "const s=x*e*amp;amp+=da;L[i0+j]+=s*pl;R[i0+j]+=s*pr}\n   a.amp=amp;a.e=e;")
open(p, 'w', encoding='utf-8').write(s); print('done')
