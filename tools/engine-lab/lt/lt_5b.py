"""Task LT-5b, part 1 (lane J): render ahead keeps tracks whose devices are automated (L9). docs/latency-build.md
Before, any parameter automation on a track left it live. Now automation of the track's own devices (f:<track>:<device>:<knob>) is
rendered into its windows: the knobs are set on an absolute 256-sample grid of the song (values from envAt at that grid point), so
two windows back to back give the same samples as one long render. The automation points are part of the track's signature: an
automation edit gives the track back to live and it is refilled. Other automation (instrument knobs, macros, controls) still
leaves the track live. Exports are not touched (mxPaPlan unchanged).
Edit script with unique, asserted anchors; safe to re-run. Needs LT-5a.
Run from the repository root: python3 tools/engine-lab/lt/lt_5b.py"""
import os,sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
def load(p):return open(os.path.join(ROOT,p),encoding='utf-8').read()
def save(p,s):open(os.path.join(ROOT,p),'w',encoding='utf-8').write(s)
def rep(s,a,b):
    n=s.count(a);assert n==1,(n,a[:90]);return s.replace(a,b)
s=load('index.html')
if 'task LT-5b (lane J)' in s:
    print('LT-5b already in index.html');sys.exit(0)
# ltRaOk: device automation is allowed, other automation is not
s=rep(s," const A=S.pauto;if(A)for(const id in A){if(!A[id]||!A[id].length||/^t:[^:]+:(vol|pan)$/.test(id))continue;let o=null;try{o=paOwner(id)}catch(e){}if(o===t||(!o&&id.indexOf(t.id)>=0))return false}\n return true}catch(e){return false}}",
      " if(ltRaPa(t)===null)return false;\n return true}catch(e){return false}}")
# the signature holds the automation points
s=rep(s,"const ltRaSig=t=>{try{return JSON.stringify([t.clips,t.fx,t.inst,t.width,t.phase,t.trim,t.bmono,S.bpm,tmapKey()])}",
      "const ltRaSig=t=>{try{const P=ltRaPa(t)||[];return JSON.stringify([t.clips,t.fx,t.inst,t.width,t.phase,t.trim,t.bmono,S.bpm,tmapKey(),P.map(id=>[id,S.pauto[id]])])}")
# the renderer: keep the device nodes, plan the automation
s=rep(s," const tin=oc.createGain();let prev=tin;for(const f of t.fx){if(!f.on)continue;const x=mkFxNode(oc,f.type);x.set(f.p);prev.connect(x.in);prev=x.out}\n prev=mxBmOff(oc,t,mxUtilOff(oc,t,prev));",
      " const tin=oc.createGain(),FXN=new Map();let prev=tin;for(const f of t.fx){if(!f.on)continue;const x=mkFxNode(oc,f.type);x.set(f.p);prev.connect(x.in);prev=x.out;FXN.set(f.id,{x,f})}\n prev=mxBmOff(oc,t,mxUtilOff(oc,t,prev));")
s=rep(s,"PVCH=ch;try{synthB(oc,t.inst,ch.in,n.p,secSpan(bs,nb),secSpan(nb,nb+Math.min(n.l,c.off+c.len-n.s)),n.v,c,n.s,60/bpmAt(nb))}finally{PVCH=null}}}\n const buf=await oc.startRendering();",
      "PVCH=ch;try{synthB(oc,t.inst,ch.in,n.p,secSpan(bs,nb),secSpan(nb,nb+Math.min(n.l,c.off+c.len-n.s)),n.v,c,n.s,60/bpmAt(nb))}finally{PVCH=null}}}\n ltRaPaPlan(oc,bs,t,FXN);const buf=await oc.startRendering();")
JS=r"""/* ===== lane J, task LT-5b (lane J): render ahead keeps tracks whose devices are automated (L9). docs/latency-build.md =====
   The automation of a track's own devices is rendered into its windows; anything else automated on the track leaves it live. */
/* devices whose automated knobs were measured to join without a seam (tools/ui-tests/taskLT_5b.py, an Acid line, 29 Nov: -59 dB or lower,
   the rest exact): Bitcrusher's rate, the delays (their wow LFO and the drive curve) and the rest leave an automated track live */
const LTRA_PA=new Set(['eq','comp','drive','filter','filter2','ott','spec','loud','limit','gate','ftrot','mutil','tuner','imager','mband','trans','deess']);
/* the automation ids of a track's devices, sorted; null when something else of the track is automated */
function ltRaPa(t){const A=S.pauto,ids=[];if(!A)return ids;for(const id in A){if(!A[id]||!A[id].length||/^t:[^:]+:(vol|pan)$/.test(id))continue;let o=null;try{o=paOwner(id)}catch(e){}
  if(!(o===t||(!o&&id.indexOf(t.id)>=0)))continue;if(o&&o.read===false)continue;const pp=id.split(':');if(pp[0]!=='f'||pp[1]!==t.id)return null;
  const f=t.fx.find(x=>x.id===pp[2]);if(!f||!f.on)continue;if(!LTRA_PA.has(f.type))return null;const G=FXDEF[f.type],k=pp.slice(3).join(':');if(!G||!G.p||!G.p[k]||typeof(f.p||{})[k]!=='number')return null;ids.push(id)}
 return ids.sort()}
/* the knobs follow their lanes on the song's absolute 256-sample grid (the window starts on the 128 grid), so every window sets the same
   value at the same sample: windows join without a seam */
function ltRaPaPlan(oc,bs,t,FXN){const ids=ltRaPa(t);if(!ids||!ids.length)return 0;mxSuspWrap(oc);const sr=oc.sampleRate,GR=256,L=oc.length,f0=Math.round(secOf(bs)*sr),J=new Map();
 for(const id of ids){const pp=id.split(':'),X=FXN.get(pp[2]);if(!X)continue;const k=pp.slice(3).join(':');let j=J.get(pp[2]);if(!j){j={X,ks:[],last:null};J.set(pp[2],j)}j.ks.push([k,specD(FXDEF[X.f.type].p[k]),S.pauto[id]])}
 if(!J.size)return 0;const val=fr=>{const b=beatOf((f0+fr)/sr),o=[];for(const j of J.values())o.push(j.ks.map(([k,sp,pts])=>envAt(pts,b,.5)));return o};
 const put=V=>{let i=0;for(const j of J.values()){const vs=V[i++];if(j.last&&vs.every((v,m)=>v===j.last[m]))continue;j.last=vs;const p=Object.assign({},j.X.f.p);j.ks.forEach(([k,sp],m)=>{p[k]=sp.v(vs[m])});try{j.X.x.set(p)}catch(e){}}};
 const g0=Math.floor(f0/GR)*GR-f0;put(val(g0));let prev=JSON.stringify(val(g0)),n=0;
 for(let fr=g0+GR;fr<L;fr+=GR){if(fr<=0)continue;const V=val(fr),k=JSON.stringify(V);if(k===prev)continue;prev=k;n++;try{oc.suspend(fr/sr).then(()=>{put(V);return oc.resume()}).catch(()=>{})}catch(e){}}
 return n}
/* ===== end of lane J LT-5b ===== */
"""
s=rep(s,"/* ===== end of lane J LT-5a ===== */\n","/* ===== end of lane J LT-5a ===== */\n"+JS)
save('index.html',s)
print('LT-5b applied')
