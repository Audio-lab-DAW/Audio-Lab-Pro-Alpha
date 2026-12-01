"""Task LT H22 R2 (lane J): loop recording into take lanes, comp by dragging.
The block comes from tools/engine-lab/lt/lt_h22r2.js (after lane J H22 R3). Safe to re-run.
Run from the repository root: python3 tools/engine-lab/lt/lt_h22r2.py"""
import os,sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
p=os.path.join(ROOT,'index.html');s=open(p,encoding='utf-8').read()
if 'end of lane J H22 R2 =====' in s:print('H22 R2 already in index.html');sys.exit(0)
def rep(s,a,b,n=1):
    c=s.count(a);assert c==n,(c,a[:100]);return s.replace(a,b)
blk=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lt_h22r2.js'),encoding='utf-8').read()
s=rep(s,"/* ===== end of lane J H22 R3 ===== */\n","/* ===== end of lane J H22 R3 ===== */\n"+blk)
# the web engine's loop take goes through the same hook as the native engine's (clip.ltLoop)
s=rep(s,"k.t.clips.push(mkClip({start:r.start,len:r.len,off:r.off,name:k.t.name+' take',buf:id,dur:r.buf.duration,gain:0,fi:0,fo:0,ltPass:r.pass}));made++;",
 "const C=mkClip({start:r.start,len:r.len,off:r.off,name:k.t.name+' take',buf:id,dur:r.buf.duration,gain:0,fi:0,fo:0,ltPass:r.pass});k.t.clips.push(C);made++;\n   if(LTR.lp&&r.passes>1&&r.pass>=1){C.ltLoop={a:loopA(),L:LTR.L*S.bpm/60,o:(LTR.sB-LTR.sBs)*S.bpm/60,n:r.pass};try{if(LT_HOOKS.takeLanes)LT_HOOKS.takeLanes(k.t,C)}catch(e){}}")
s=rep(s,"LTR.msg=(passes>1?` ${passes} loop passes are in one take: the clip plays the last full pass, the earlier ones are kept in its audio.`:'');",
 "LTR.msg=(passes>1?` ${passes} loop passes: each is a take lane under the track, the last full pass plays. Drag across a take lane to use that part, click it to use all of it.`:'');")
# lane A's lane header: no Write or envelope buttons on a take lane
s=rep(s,"<b>${esc(laneInfo(k).name)}</b>${k.startsWith('p:')?'':`","<b>${esc(laneInfo(k).name)}</b>${/^(p|tk):/.test(k)?'':`")
open(p,'w',encoding='utf-8').write(s);print('H22 R2 written')
