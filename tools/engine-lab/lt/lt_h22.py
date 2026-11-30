"""Task LT H22 part 2 (lane J): audio recording goes on until Stop, the take is placed by the audio clock, and it is drawn while it
records. The block comes from tools/engine-lab/lt/lt_h22.js. Safe to re-run.
Run from the repository root: python3 tools/engine-lab/lt/lt_h22.py"""
import os,sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
p=os.path.join(ROOT,'index.html');s=open(p,encoding='utf-8').read()
if 'end of lane J H22 =====' in s:print('H22 already in index.html');sys.exit(0)
def rep(s,a,b):
    n=s.count(a);assert n==1,(n,a[:100]);return s.replace(a,b)
blk=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lt_h22.js'),encoding='utf-8').read()
s=rep(s,"/* ===== end of lane J H15a ===== */\n","/* ===== end of lane J H15a ===== */\n"+blk)
# recStart: the worklet recorder instead of MediaRecorder (MediaRecorder stays only where no worklet exists)
s=rep(s,"  REC.audio=[];for(const t of armed)if(t.kind==='audio'&&t._mic&&window.MediaRecorder){",
        "  REC.audio=[];if(!ltRecPrep(armed))for(const t of armed)if(t.kind==='audio'&&t._mic&&window.MediaRecorder){")
s=rep(s,"  if(!play.on)start();const wait=()=>{if(!REC.on)return;if(play.counting){setTimeout(wait,20);return}for(const a of REC.audio){a.b0=curDisp();a.mr.start()}};wait()}",
        "  const _ltFs=!play.on;if(!play.on)start();ltRecGo(_ltFs);const wait=()=>{if(!REC.on)return;if(play.counting){setTimeout(wait,20);return}for(const a of REC.audio){a.b0=curDisp();a.mr.start()}};wait()}")
# recStop: the takes become clips
s=rep(s,"  REC.cc=null;\n  for(const r of REC.audio){",
        "  REC.cc=null;\n  made+=await ltRecEnd();\n  for(const r of REC.audio){")
s=rep(s,"REC.audio=null;changed(true);toast(made?`Recorded ${made} clip${made>1?'s':''}.`:'Nothing was recorded.')}",
        "REC.audio=null;changed(true);toast((made?`Recorded ${made} clip${made>1?'s':''}.`:'Nothing was recorded.')+ltRecNote())}")
# lane A's arrangement: the live take's waveform inside the red box
s=rep(s,"for(const n of ns)g.fillRect(X0+(n.s-V.x)*V.ppb,y+V.th-8-((n.p%24)/24)*(V.th-14),Math.max(2,n.l*V.ppb),2)}});",
        "for(const n of ns)g.fillRect(X0+(n.s-V.x)*V.ppb,y+V.th-8-((n.p%24)/24)*(V.th-14),Math.max(2,n.l*V.ppb),2);if(t.kind==='audio')ltRecDraw(g,t,y)}});")
# the playhead-only paths (lane A, lane O): while recording, only when the take grew a pixel
s=rep(s,"if(phOnly&&ARRC&&ARRWH===arr.width+'x'+arr.height&&!REC.on){",
        "if(phOnly&&ARRC&&ARRWH===arr.width+'x'+arr.height&&!(REC.on&&ltRecFull())){")
s=rep(s,"if(ph&&PHL.on&&PHL.wh===arr.width+'x'+arr.height&&!REC.on&&!OVW.on&&!OVW.a){",
        "if(ph&&PHL.on&&PHL.wh===arr.width+'x'+arr.height&&!(REC.on&&ltRecFull())&&!OVW.on&&!OVW.a){")
# the automatic buffer: dropouts while recording are counted (the buffer goes up at Stop), the engine is not restarted mid-take
s=rep(s,"if(DBUF.ev.length>=3&&i>=0&&i<ABUF.length-1&&!DBUF.busy){",
        "if(DBUF.ev.length>=3&&i>=0&&i<ABUF.length-1&&!DBUF.busy&&!REC.on){")
# no 'Drop audio files here' hint under a take that is recording
s=rep(s,"if(!t.clips.length&&V.th>=30){g.fillStyle=TH.hint||'#55555f';","if(!t.clips.length&&V.th>=30&&!(REC.on&&t.arm)){g.fillStyle=TH.hint||'#55555f';")
open(p,'w',encoding='utf-8').write(s);print('H22 part 2 written')
