#!/usr/bin/env python3
"""task SND-5a (lane L): the Pro EQ's dynamic bands move into the audio thread (al-snd-eq). Re-runnable on a fresh index.html."""
import sys
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(F, encoding='utf-8').read()
if '==SND5-js==' in s: print('already applied'); sys.exit(0)
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
# 1. core: detector + smoothing inside the Chain
rep("constructor(sr,n){this.sr=sr;this.n=n;this.c=new Float64Array(n*5);this.k=new Float64Array(n*4).fill(NaN);this.z=new Float64Array(n*4);this.nt=new Float64Array(5);this.idle=0}\n    block(inp,out,len,P){",
"constructor(sr,n){this.sr=sr;this.n=n;this.c=new Float64Array(n*5);this.k=new Float64Array(n*4).fill(NaN);this.z=new Float64Array(n*4);this.nt=new Float64Array(5);this.idle=0;this.dy=[];this.dv=new Float64Array(n);this.dch=false}\n"
"    // dynamic bands (task SND-5a): d = [[stage, range dB, threshold dB, detector Hz, detector Q, band]...]; the detector is a band-pass of the key (input 2) or of the chain's input, the level follows the old 30 ms stepping (fast 0.55, slow 0.18 per step)\n"
"    setDyn(a){const old=this.dy,r=[];for(const d of a){let e=null;for(const o of old)if(o.i===d[0]&&o.bi===d[5]){e=o;break}if(!e)e={nv:0,ms:0,z:new Float64Array(4),bf:NaN,bq:NaN,co:new Float64Array(4)};e.i=d[0];e.dr=+d[1]||0;e.th=+d[2];e.f=+d[3];e.q=+d[4];e.bi=d[5];r.push(e)}this.dy=r;this.dv.fill(0);for(const e of r)this.dv[e.i]=e.nv}\n"
"    detect(inp,key,len){const sr=this.sr,src=(key&&key[0])?key:inp,nc=Math.min(src.length,2),ce=1-Math.exp(-1/(.004*sr)),fa=1-Math.exp(Math.log(.45)*len/(.03*sr)),sl=1-Math.exp(Math.log(.82)*len/(.03*sr));\n"
"      for(const e of this.dy){if(e.f!==e.bf||e.q!==e.bq){e.bf=e.f;e.bq=e.q;const f=Math.min(Math.max(e.f,20),sr*.49),q=Math.max(e.q,.5),w=2*Math.PI*f/sr,al=Math.sin(w)/(2*q),a0=1+al;e.co[0]=al/a0;e.co[1]=-2*Math.cos(w)/a0;e.co[2]=(1-al)/a0}\n"
"        const b0=e.co[0],a1=e.co[1],a2=e.co[2];let m=e.ms;\n"
"        for(let j=0;j<len;j++){let acc=0;for(let c=0;c<nc;c++){const x=src[c][j],zi=c*2,v=b0*x+e.z[zi];e.z[zi]=-a1*v+e.z[zi+1];e.z[zi+1]=-b0*x-a2*v;acc+=v*v}m+=(acc/nc-m)*ce}\n"
"        if(m<1e-30)m=0;e.ms=m;for(let k=0;k<4;k++)if(e.z[k]<1e-30&&e.z[k]>-1e-30)e.z[k]=0;\n"
"        const lv=4.342944819032518*Math.log(m+1e-12)+3,u=(lv-e.th)/8,tg=e.dr*(u<0?0:u>1?1:u),fast=(tg<e.nv)===(e.dr<0),nv=e.nv+(tg-e.nv)*(fast?fa:sl);if(Math.abs(nv-e.nv)>1e-6)this.dch=true;e.nv=nv;this.dv[e.i]=nv}}\n"
"    block(inp,out,len,P,key){",
)
rep("      for(let i=0;i<n;i++){const t=P[0][i],f=P[1][i],g=P[2][i],q=P[3][i],K=this.k,o=i*5,kk=i*4;let ramp=false;",
    "      if(this.dy.length)this.detect(inp,key,len);\n      for(let i=0;i<n;i++){const t=P[0][i],f=P[1][i],g=P[2][i]+(t<=2?this.dv[i]:0),q=P[3][i],K=this.k,o=i*5,kk=i*4;let ramp=false;")
# 2. worklet: second input, dyn options and messages
rep("registerProcessor('al-snd-eq',class extends AudioWorkletProcessor{", "registerProcessor('al-snd-eq',class extends AudioWorkletProcessor{")
rep("this.e=new SNDE.Chain(sampleRate,this.n);this.P=[[],[],[],[]];",
    "this.e=new SNDE.Chain(sampleRate,this.n);if(q.dyn)this.e.setDyn(q.dyn);this.rc=0;this.port.onmessage=m=>{if(m.data&&m.data.dyn)this.e.setDyn(m.data.dyn)};this.P=[[],[],[],[]];")
rep("this.e.block(i,o,len,this.P);return true}});",
    "this.e.block(i,o,len,this.P,ins[1]);if(this.e.dy.length&&++this.rc>=8){this.rc=0;if(this.e.dch){this.e.dch=false;this.port.postMessage({dyn:this.e.dy.map(d=>[d.bi,d.nv])})}}return true}});")
rep("process(ins,outs,P){const i=ins[0],o=outs[0];", "process(ins,outs,P){const i=ins[0],o=outs[0];")
# 3. main thread: stage response includes the live offset; chain node with key input, config, reports
rep("getFrequencyResponse(fr,mg,ph){K.coef(S.tn(),c.sampleRate,S.frequency.value,S.Q.value,S.gain.value,co,0)",
    "getFrequencyResponse(fr,mg,ph){K.coef(S.tn(),c.sampleRate,S.frequency.value,S.Q.value,S.gain.value+(S.dg||0),co,0)")
rep("const n=new AudioWorkletNode(c,'al-snd-eq',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[nch],channelCount:nch,channelCountMode:'explicit',parameterData:pd,processorOptions:{n:sts.length}});\n    gi.disconnect(go);gi.connect(n);n.connect(go);X.nodes.push(n);H.node=n;",
    "const n=new AudioWorkletNode(c,'al-snd-eq',{numberOfInputs:2,numberOfOutputs:1,outputChannelCount:[nch],channelCount:nch,channelCountMode:'explicit',parameterData:pd,processorOptions:{n:sts.length,dyn:sndEqDyn(X,H)}});H.dl=JSON.stringify(sndEqDyn(X,H));\n"
    "    n.port.onmessage=m=>{const a=m.data&&m.data.dyn;if(!a)return;for(const[bi,v] of a){X.dyn[bi]=v;for(const s2 of X.stages)if(s2.bi===bi)s2.q.dg=v}};\n"
    "    gi.disconnect(go);gi.connect(n);n.connect(go);X.nodes.push(n);H.node=n;if(X.mxK&&X.mxK.key&&sts.some(s=>s.bi!=null&&X.p&&X.p.bands[s.bi]&&X.p.bands[s.bi].dyn)){try{X.mxK.key.connect(n,0,1);H.keyed=1}catch(e){}}")
rep("function sndEqPush(X,c){const now=c.currentTime;for(const H of X.holds||[]){if(H.dead||!H.node)continue;",
    "/* task SND-5a: the dynamic bands of one chain as [stage, range, threshold, detector Hz, detector Q, band] */\n"
    "function sndEqDyn(X,H){const p=X.p,a=[];if(!p)return a;const solo=p.bands.findIndex(b=>b.on&&b.solo);H.sts.forEach((s,i)=>{const b=s.bi!=null&&p.bands[s.bi];if(b&&b.dyn&&solo<0&&/shelf|peak|tilt/.test(b.t))a.push([i,b.dr??-6,b.th??-24,clamp(b.f,20,c0sr(X)/2-60),Math.max(.5,b.q),s.bi])});return a}\n"
    "const c0sr=X=>X.sr||48000;\n"
    "function sndEqPush(X,c){const now=c.currentTime;X.sr=c.sampleRate;for(const H of X.holds||[]){if(H.dead||!H.node)continue;const dj=JSON.stringify(sndEqDyn(X,H));if(dj!==H.dl){H.dl=dj;try{H.node.port.postMessage({dyn:JSON.parse(dj)})}catch(e){}}")
# stage knows its band
rep("const q=mk();sts.push(q);X.stages.push({bi:i,q,k,n,ch})", "const q=mk();q.bi=i;sts.push(q);X.stages.push({bi:i,q,k,n,ch})")
# 4. remove main-thread detectors
rep("X.stages=[];X.dets=[];const mk=()", "X.stages=[];const mk=()")
rep("    for(const[b,i] of act)if(b.dyn){const bp=c.createBiquadFilter();X.nodes.push(bp);bp.type='bandpass';inp.connect(bp);const a=c.createAnalyser();a.fftSize=512;X.nodes.push(a);bp.connect(a);X.dets.push({bi:i,bp,a,buf:new Float32Array(512)})}\n    if(X.dets.length)DYNEQ.add(X);else DYNEQ.delete(X)};",
    "    };")
rep("const gg=b.g*gs+(X.dyn[S2.bi]||0);", "const gg=b.g*gs;")
rep("    for(const d of X.dets){const b=p.bands[d.bi];d.bp.frequency.value=clamp(b.f,20,ny);d.bp.Q.value=Math.max(.5,b.q)}\n", "")
i = s.index("setInterval(()=>{if(!ctx)return;const now=ctx.currentTime;for(const X of DYNEQ)")
j = s.index("function eqResp(X,f,w)", i); s = s[:i] + s[j:]
rep("const DYNEQ=new Set();\n", "")
rep("const X={in:inp,out:og,an,pre,stages:[],sig:'',dets:[],nodes:[]", "const X={in:inp,out:og,an,pre,stages:[],sig:'',nodes:[]")
# 5. lane K's key hook
rep("function mxEqKey(X){const M=X.mxK;if(!M)return;for(const d of X.dets||[]){if(d.mxk)continue;try{X.in.disconnect(d.bp)}catch(e){}M.key.connect(d.bp);d.mxk=1}}",
    "function mxEqKey(X){const M=X.mxK;if(!M)return;for(const H of X.holds||[]){if(H.keyed||!H.node||!X.p||!H.sts.some(s=>s.bi!=null&&X.p.bands[s.bi]&&X.p.bands[s.bi].dyn))continue;try{M.key.connect(H.node,0,1);H.keyed=1}catch(e){}}}/* task SND-5a (lane L): the key now enters input 2 of the EQ worklet; the detector runs in the audio thread */")
rep("   - The EQ's dynamic bands measure their band on the main thread (DYNEQ): with a source set, the band's detector listens to the key instead.\n     The export does not render dynamic EQ movement (before MX-3 too), so a keyed dynamic band is heard while playing only; see the log.",
    "   - The EQ's dynamic bands are measured inside the EQ worklet (task SND-5a): with a source set, the band's detector listens to the key (input 2) instead.\n     The export renders the dynamic EQ movement too.")
s = s.replace("/* ==SND4-end== */", "/* ==SND5-js== task SND-5a: dynamic bands in the worklet (Chain.setDyn, Chain.detect, sndEqDyn) */\n/* ==SND4-end== */", 1)
open(F, 'w', encoding='utf-8').write(s); print('applied')
