"""Task LT H26 / LT-5b part 2 (lane J): render ahead with Loop on. Edits lane J's own LT-5a lines (unrolled beats in the pump, the scheduler
wrapper, sleep and ring checks, the start wrappers' !S.loop) and H26's noteOn and start lines; inserts lt_5b2.js after the last lane J block.
Run from the repository root: python3 tools/engine-lab/lt/lt_5b2.py"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '../../..'))
p = os.path.join(ROOT, 'index.html'); s = open(p, encoding='utf-8').read()
if 'end of lane J LT-5b part 2' in s: print('LT-5b part 2 already in index.html'); sys.exit(0)
def rep(a, b):
    global s
    assert s.count(a) == 1, 'anchor moved: ' + a[:90]
    s = s.replace(a, b)
rep(" if(ltRaPa(t)===null)return false;\n return true}catch(e){return false}}",
    " if(ltRaPa(t)===null)return false;\n if(LTRA.lp&&!ltLpTrkOk(t))return false;\n return true}catch(e){return false}}")
rep("async function ltRaRender(t,s,e,sr){sr=sr||ctx.sampleRate;", "async function ltRaRender(t,s,e,sr){sr=sr||ctx.sampleRate;if(LTRA.lp)return ltLpRender(t,s,e,sr);")
rep("if(st.end!=null&&play.sched>st.end+1e-6&&!st.q.length)LTRA.T.delete(id);", "if(st.end!=null&&ltU(play.sched)>st.end+1e-6&&!st.q.length)LTRA.T.delete(id);")
rep(" const b=curBeat(),spb=60/S.bpm,ahead=b+Math.max(LTRA.WIN*1.5,8/spb);", " const b=ltUNow(),spb=60/S.bpm,ahead=b+Math.max(LTRA.WIN*1.5,8/spb);")
rep("t?ltRaRel(t,play.sched):LTRA.T.delete(id)}}", "t?ltRaRel(t,ltU(play.sched)):LTRA.T.delete(id)}}")
rep("const s0=Math.ceil((beatOf(secOf(b)+2.5+laSec()+2*LTRA.st.ms/1000)+1e-6)/4)*4;", "const s0=Math.ceil((ltBeatU(ltSecU(b)+2.5+laSec()+2*LTRA.st.ms/1000)+1e-6)/4)*4;")
rep(" const o0=Math.round((play.t0-secOf(play.b0)+N.pdcV)*sr),F=(st&&st.F)||(b=>o0+ltRaFr(b,sr)),f0=F(s),f1=F(e);",
    " const o0=Math.round(((LTRA.lp?LTRA.lp.R0:play.t0-secOf(play.b0))+N.pdcV)*sr),F=(st&&st.F)||(b=>o0+Math.round(ltSecU(b)*sr)),f0=F(s),f1=F(e);")
rep(" if(!st){if(s<play.sched+1e-6||", " if(!st){if(s<ltU(play.sched)+1e-6||")
rep("LTRA.st.late++;ltRaRel(t,Math.max(play.sched,s));return}", "LTRA.st.late++;ltRaRel(t,Math.max(ltU(play.sched),s));return}")
OLD_S = """  if(play.only){const st=LTRA.T.get(play.only.id);if(st&&st.end==null)ltRaRel(play.only,from)}
  for(const[id,st] of LTRA.T)if(st.end==null&&st.hb!=null&&to>st.next-1e-9){const t=trkById(id);if(t)ltRaRel(t,Math.max(from,st.next))}
  const cut=new Set();for(const st of LTRA.T.values()){if(st.hb==null)continue;for(const x of[st.hb,st.end])if(x!=null&&x>from+1e-9&&x<to-1e-9)cut.add(x)}
  const P=[from,...[...cut].sort((a,b)=>a-b),to];let res;
  for(let i=0;i<P.length-1;i++){const a=P[i],z=P[i+1],hid=[];"""
NEW_S = """  const uf=ltU(from),ut=ltU(to);/* task LT H26 loop: unrolled beats (the same beats without Loop) */
  if(play.only){const st=LTRA.T.get(play.only.id);if(st&&st.end==null)ltRaRel(play.only,uf)}
  for(const[id,st] of LTRA.T)if(st.end==null&&st.hb!=null&&ut>st.next-1e-9){const t=trkById(id);if(t)ltRaRel(t,Math.max(uf,st.next))}
  const cut=new Set();for(const st of LTRA.T.values()){if(st.hb==null)continue;for(const x of[st.hb,st.end])if(x!=null&&x>uf+1e-9&&x<ut-1e-9)cut.add(x)}
  const P=[uf,...[...cut].sort((a,b)=>a-b),ut],n=P.length-1;let res;
  for(let i=0;i<n;i++){const a=P[i],z=P[i+1],hid=[];"""
rep(OLD_S, NEW_S)
rep("   try{res=_s.call(this,a,z,i===0?first:false)}finally{for(const[t,c] of hid)t.clips=c}}",
    "   try{res=_s.call(this,i===0?from:ltSongS(a),i===n-1?to:ltSongS(z),i===0?first:false)}finally{for(const[t,c] of hid)t.clips=c}}")
rep("if(st&&!st.done&&st.hb!=null&&b>=st.hb+.5)return false;return _n.apply(this,arguments)}}", "if(st&&!st.done&&st.hb!=null&&ltU(b)>=st.hb+.5)return false;return _n.apply(this,arguments)}}")
rep("LTRA.T.get(st.id)===st&&curBeat()>=st.hb+.5)return 0;", "LTRA.T.get(st.id)===st&&ltU(curBeat())>=st.hb+.5)return 0;")
rep("ltRaDrop();LTRA.ses++;LTRA.give.clear();LTRA.on=UI.ltRa===true&&!S.loop&&typeof OfflineAudioContext==='function';",
    "ltRaDrop();LTRA.ses++;LTRA.give.clear();LTRA.lp=null;LTRA.on=UI.ltRa===true&&typeof OfflineAudioContext==='function';")
rep("const r=_sp.apply(this,arguments);LTRA.ses++;LTRA.on=false;ltRaDrop();return r}}", "const r=_sp.apply(this,arguments);LTRA.ses++;LTRA.on=false;ltRaDrop();LTRA.lp=null;return r}}")
rep("if(!LTRA.on&&ltPB()&&LT.cur==='play'&&!S.loop&&typeof OfflineAudioContext==='function'){LTRA.on=true;LT2.forced=true}",
    "if(!LTRA.on&&ltPB()&&LT.cur==='play'&&typeof OfflineAudioContext==='function'){LTRA.on=true;LT2.forced=true}")
rep("ltRaRel(t,Math.max(play.sched,st.hb!=null?st.hb:play.sched),true)", "{const u=ltU(play.sched);ltRaRel(t,Math.max(u,st.hb!=null?st.hb:u),true)}")
rep("const LTRA={on:false,ses:0,", "const LTRA={on:false,lp:null,ses:0,")
A = "/* ===== end of lane J H15 K2 ===== */\n"
assert s.count(A) == 1, 'H15 K2 block missing'
s = s.replace(A, A + open(os.path.join(H, 'lt_5b2.js'), encoding='utf-8').read())
open(p, 'w', encoding='utf-8').write(s); print('LT-5b part 2 inserted')
