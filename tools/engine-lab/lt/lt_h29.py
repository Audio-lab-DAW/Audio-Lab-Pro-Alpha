"""Task LT H29 (lane J): per-channel timing nudge in the mixer (the user's live session of 1 and 2 Dec, his yes 1 Dec 23:59).
Inserts lt_h29.js after lane J's H15 A block and makes two small edits:
- renderMix (one-track renders: stems, analysis): the nudge map instead of an empty map (ltNgOnly; freeze excluded, fast previews excluded);
- bounceTrack: the bounced track keeps the original's nudge (the bounce itself is rendered without it).
Run from the repository root: python3 tools/engine-lab/lt/lt_h29.py"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '../../..'))
p = os.path.join(ROOT, 'index.html'); s = open(p, encoding='utf-8').read()
if 'task LT H29 (lane J)' in s: print('H29 already in index.html'); sys.exit(0)
def rep(a, b):
    global s
    assert s.count(a) == 1, ('anchor', a[:100], s.count(a))
    s = s.replace(a, b)
rep("PDC=only||fast?new Map():pdcMap(sr);", "PDC=only||fast?(typeof ltNgOnly==='function'?ltNgOnly(sr,only,fast):new Map()):pdcMap(sr);/* task LT H29: one-track renders keep the timing nudges */")
rep("nt.vol=t.vol;nt.pan=t.pan;nt.clips.push(", "nt.vol=t.vol;nt.pan=t.pan;if(t.ltNg)nt.ltNg=t.ltNg;/* task LT H29 */nt.clips.push(")
A = "/* ===== end of lane J H15 A ===== */\n"
assert s.count(A) == 1
s = s.replace(A, A + open(os.path.join(H, 'lt_h29.js'), encoding='utf-8').read())
open(p, 'w', encoding='utf-8').write(s); print('H29 inserted')
