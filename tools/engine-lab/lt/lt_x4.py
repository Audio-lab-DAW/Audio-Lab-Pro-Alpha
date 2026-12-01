"""Task LT H26 step 1 (LT-5c, the x4 proof): the Fractals remake at x4 (four copies of every track) played live from bar 161 at buffer Auto 256
for 14 s, render ahead off and on (and, with the two buffers of H26, at the playing buffer 128 with a track armed). Dropouts counted over the
last 9 s (the first windows take about 3 s). Measured in the cloud (headless Chromium), not on the Mac.
Run: python3 tools/engine-lab/lt/lt_x4.py [copies]"""
import json,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../ae2'))
from common import *
B0=(161-1)*4.0
K=int(sys.argv[1]) if len(sys.argv)>1 else 4
LIVE="""(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));UI.ltRa=%s;UI.buf=-1;UI.abuf=256;UI.ltPlayBuf=%s;
for(const t of S.tracks)t.arm=false;if(%s){const t=S.tracks.find(t=>t.kind==='inst');t.arm=true;selT=t.id}
restartAudio(true);ensureCtx();await ctx.resume();await w(1500);if(typeof ltBufEval==='function'){ltSoon(10);await w(900)}
const d0=URS.total||0;pos=%f;start();await w(5000);const d1=URS.total||0;CPU.pkMax=0;const a=[];for(let i=0;i<9;i++){await w(1000);if(CPU.aud!=null)a.push(CPU.aud)}
const ra=LT_HOOKS.renderAhead();stop();
return{ra:%s,armed:%s,buf_samples:Math.round(ctx.baseLatency*ctx.sampleRate),rq:ctx.renderQuantumSize,load_avg:a.length?+(a.reduce((x,y)=>x+y)/a.length).toFixed(3):null,load_peak:+(CPU.pkMax||0).toFixed(3),dropouts_first5s:d1-d0,dropouts_last9s:(URS.total||0)-d1,rendered_tracks:ra.tracks.length,tracks:S.tracks.length,late:ra.late,mem_mb:Math.round((ra.mem||0)/1048576)}})()"""
al=start();R=fractals(al,K);out=[]
for ra,armed in ((False,False),(True,False),(True,True)):
    r=al.run(LIVE%('true' if ra else 'false','null','true' if armed else 'false',B0,'true' if ra else 'false','true' if armed else 'false'));r['copies']=K;out.append(r);print(json.dumps(r),flush=True)
json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lt_x4_result_%d.json'%K),'w'),indent=1)
al.stop()
