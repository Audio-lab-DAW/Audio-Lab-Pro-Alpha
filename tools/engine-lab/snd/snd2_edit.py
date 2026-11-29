"""SND-2 (lane L): Compressor v2 edit script. Re-run on a fresh index.html: python3 tools/engine-lab/snd/snd2_edit.py [index.html]"""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
def rep(old, new, cnt=1):
    global s
    assert s.count(old) == cnt, (s.count(old), old[:80])
    s = s.replace(old, new)
if '==SND2-js==' in s: sys.exit('already applied')

# 1. the parameters (new ones get defaults that sound like the old device: knee 6 dB, mix 100 %, peak detector, key high-pass at 20 Hz)
rep("comp:{name:'Compressor',viz:1,p:{threshold:[-60,0,-18,'dB'],ratio:[1,20,4,':1'],attack:[1,200,10,'ms'],release:[20,1000,200,'ms'],makeup:[0,24,3,'dB']}},",
    "comp:{name:'Compressor',viz:1,p:{threshold:[-60,0,-18,'dB'],ratio:[1,20,4,':1'],attack:[1,200,10,'ms'],release:[20,1000,200,'ms'],makeup:[0,24,3,'dB'],knee:[0,24,6,'dB'],rms:[0,100,0,'%'],hpf:[20,500,20,'Hz',1],mix:[0,100,100,'%']}},")

# 2. the device: the worklet instead of the browser's compressor
old = "if(type==='comp'){const i=c.createGain(),an=c.createAnalyser(),k=c.createDynamicsCompressor(),g=c.createGain();an.fftSize=1024;i.connect(an);i.connect(k);k.connect(g);\n    return{in:i,out:g,mxG:g,an,k,set:p=>{k.threshold.value=p.threshold;k.ratio.value=p.ratio;k.knee.value=6;k.attack.value=p.attack/1000;k.release.value=p.release/1000;g.gain.value=Math.pow(10,p.makeup/20)}}}"
rep(old, "if(type==='comp')return sndCompNode(c);/* task SND-2: Compressor v2 */")

# 3. the display's curve follows the new gain computer (lane E's ingComp: a hook and the device's own knee)
rep("function ingRed(x,T,R,K){const c=ingCK(T,R,K)", "function ingRed(x,T,R,K){if(SND_HOOKS.compRed)return SND_HOOKS.compRed(x,T,R,K);const c=ingCK(T,R,K)")
rep("T=p.threshold,R=Math.max(1,p.ratio),K=INSG.KNEE,lw=INS.hair(g,L.lwGrid),now=performance.now(),st=ingSt(f.id,'c');",
    "T=p.threshold,R=Math.max(1,p.ratio),K=p.knee!=null?+p.knee:INSG.KNEE,lw=INS.hair(g,L.lwGrid),now=performance.now(),st=ingSt(f.id,'c');")
rep("if(!cv||cv.key!==T+'|'+R){cv=st.cv={key:T+'|'+R,y:new Float32Array(121)}", "if(!cv||cv.key!==T+'|'+R+'|'+K){cv=st.cv={key:T+'|'+R+'|'+K,y:new Float32Array(121)}")

# 3b. a saved Compressor has no knee, rms, hpf or mix: its knobs show the defaults (lane F's fxDevHtml, one token)
rep("specD(d),()=>f.p[k],v=>{f.p[k]=v;if(k==='time'){f.p.sync='free';", "specD(d),()=>f.p[k]??d[2],v=>{f.p[k]=v;if(k==='time'){f.p.sync='free';")

# 4. tooltips for the new knobs
rep("  for(const f of t.fx){if(f.type!=='filter2'&&f.type!=='afilt')continue;const D=fx.querySelector(`.dev[data-id=\"${f.id}\"]`);if(!D)continue;",
    "  for(const f of t.fx){if(f.type==='comp'){const D=fx.querySelector(`.dev[data-id=\"${f.id}\"]`);if(D)for(const k in SNDC_TIP){const e=D.querySelector(`[data-c=\"fx:${f.id}:${k}\"]`);if(e&&!e.title&&!e.dataset.tip)e.title=SNDC_TIP[k]}continue}\n   if(f.type!=='filter2'&&f.type!=='afilt')continue;const D=fx.querySelector(`.dev[data-id=\"${f.id}\"]`);if(!D)continue;")

block = r'''
/* ==SND2-js== v0.367 (task SND-2, lane L): Compressor v2 (B26). Replaces the browser's compressor node (R1: one sound, no v1 kept).
   One worklet processor, al-snd-comp: the Giannoulis, Massberg and Reiss design (JAES 2012): a soft-knee gain computer in dB, the reduction
   smoothed by the decoupled peak detector (release first, then attack, so a short peak is not over-compressed), stereo linked.
   Attack and release are the time to get 95 % of the way (a time constant of a third of the knob), which is how fast the old browser
   compressor felt (measured: its 63 % point sat at 0.2 to 0.4 of its release knob).
   Knobs: threshold, ratio, attack, release, makeup as before, plus knee (0 to 24 dB), rms (0 = peak detector, 100 = RMS, the in-between blends;
   the "styles"), hpf (a high-pass in front of the detector only, so bass does not pump the whole mix), mix (parallel compression, the dry sound
   delayed like the wet one). The device keeps the old automatic make-up (0.6 of the reduction at 0 dBFS, as the browser's compressor had)
   and its 6 ms look-ahead (fxLat unchanged: the sound is delayed, the detector is not).
   Key input: the worklet has a second input; lane K's sidechain source (mxScSync) feeds it through two small wrappers below (mxKeyUp and
   mxKeyDown handle a comp here; every other device goes to lane K's code). With nothing connected to the key the detector listens to the
   input. The core (sndCompCore) is plain arithmetic for NB: Math.exp, Math.log, Math.sqrt only, doubles, no FMA; the worklet and the main
   thread run the same code. Sleeps after 1 s of silence in and key. Own implementation from the paper; no code copied. */
function sndCompCore(K){
  const LOG20=8.685889638065035,EXP20=0.11512925464970229,TAU=6.283185307179586,FLOOR=-180;
  // reduction in dB (>= 0) for a level x dB: the paper's soft knee (width W dB; 0 = hard), T threshold, R ratio
  function red(x,T,R,W){const d=x-T,ir=1/R-1;
    if(W>0){if(2*d<-W)return 0;if(2*d<=W){const t=d+W*0.5;return -ir*t*t/(2*W)}}else if(d<=0)return 0;
    return -ir*d}
  // the make-up the device adds on its own: 0.6 of the reduction a full-scale signal gets
  const auto=(T,R,W)=>0.6*red(0,T,R,W);
  class Engine{
    constructor(sr){this.sr=sr;this.dl=Math.floor(0.006*sr+1e-6);this.sz=this.dl+1;this.b=[new Float64Array(this.sz),new Float64Array(this.sz)];this.w=0;
      this.T=new K.Smooth(20,sr,-18);this.M=new K.Smooth(20,sr,0);this.X=new K.Smooth(20,sr,1);
      this.first=true;this.pa=NaN;this.pr=NaN;this.ph=NaN;this.aA=0;this.aR=0;this.hc=0;this.cm=1-Math.exp(-1/(0.01*sr));
      this.y1=0;this.ys=0;this.ms=0;this.lp0=0;this.lp1=0;this.R=4;this.W=6;this.rms=0;this.quiet=0;this.sleep=false;this.mx=0;this.cnt=0}
    // the targets of this block (AudioParam values, k-rate, float32); the first block and the first one after a sleep jump
    targets(P){const th=P.threshold[0],ra=P.ratio[0],at=P.attack[0],rl=P.release[0],mk=P.makeup[0],kn=P.knee[0],mx=P.mix[0],rm=P.rms[0],hp=P.hpf[0],J=this.first||this.sleep;
      const R=ra<1?1:ra,W=kn<0?0:kn;this.R=R;this.W=W;this.rms=rm<0?0:(rm>1?1:rm);
      const m=mk+auto(th,R,W),x=mx<0?0:(mx>1?1:mx);
      if(J){this.T.jump(th);this.M.jump(m);this.X.jump(x)}else{this.T.to(th);this.M.to(m);this.X.to(x)}
      if(at!==this.pa||this.first){this.pa=at;this.aA=Math.exp(-3/((at<0.1?0.1:at)*0.001*this.sr))}
      if(rl!==this.pr||this.first){this.pr=rl;this.aR=Math.exp(-3/((rl<1?1:rl)*0.001*this.sr))}
      if(hp!==this.ph||this.first){this.ph=hp;const f=hp<5?5:(hp>this.sr*0.45?this.sr*0.45:hp);this.hc=1-Math.exp(-TAU*f/this.sr)}
      this.first=false}
    // one block. inL/inR may be null (nothing connected), kL/kR null = the detector listens to the input
    block(inL,inR,kL,kR,outL,outR,n,P){this.targets(P);
      let pk=0;if(inL)for(let i=0;i<n;i++){const a=inL[i]<0?-inL[i]:inL[i];if(a>pk)pk=a}
      if(inR&&inR!==inL)for(let i=0;i<n;i++){const a=inR[i]<0?-inR[i]:inR[i];if(a>pk)pk=a}
      if(kL)for(let i=0;i<n;i++){const a=kL[i]<0?-kL[i]:kL[i];if(a>pk)pk=a}
      if(kR&&kR!==kL)for(let i=0;i<n;i++){const a=kR[i]<0?-kR[i]:kR[i];if(a>pk)pk=a}
      if(this.sleep){if(pk===0){for(let i=0;i<n;i++){outL[i]=0;if(outR!==outL)outR[i]=0}return}this.sleep=false;this.quiet=0}
      const T=this.T,M=this.M,X=this.X,R=this.R,W=this.W,rm=this.rms,aA=this.aA,aR=this.aR,hc=this.hc,cm=this.cm,b0=this.b[0],b1=this.b[1],sz=this.sz;
      let w=this.w,y1=this.y1,ys=this.ys,ms=this.ms,l0=this.lp0,l1=this.lp1,mx=this.mx;
      for(let i=0;i<n;i++){
        const xl=inL?inL[i]:0,xr=inR?inR[i]:xl,sl=kL?kL[i]:xl,sr=kL?(kR?kR[i]:sl):xr;
        l0+=hc*(sl-l0);l1+=hc*(sr-l1);const dl=sl-l0,dr=sr-l1,al=dl<0?-dl:dl,ar=dr<0?-dr:dr,p=al>ar?al:ar;
        let d=p;if(rm>0){ms+=cm*(p*p-ms);d=p+rm*(Math.sqrt(ms+ms)-p)}
        const L=d>1e-9?LOG20*Math.log(d):FLOOR,g=red(L,T.next(),R,W),q=aR*y1+(1-aR)*g;y1=g>q?g:q;ys=aA*ys+(1-aA)*y1;if(ys>mx)mx=ys;
        b0[w]=xl;b1[w]=xr;const r=w+1===sz?0:w+1,gl=Math.exp((M.next()-ys)*EXP20),k=X.next();w=r;
        outL[i]=b0[r]*(1+k*(gl-1));if(outR!==outL)outR[i]=b1[r]*(1+k*(gl-1))}
      this.w=w;this.y1=y1<1e-30?0:y1;this.ys=ys<1e-30?0:ys;this.ms=ms<1e-30?0:ms;this.lp0=l0<1e-30&&l0>-1e-30?0:l0;this.lp1=l1<1e-30&&l1>-1e-30?0:l1;this.mx=mx;
      if(pk===0&&this.ys<1e-4){this.quiet+=n;if(this.quiet>=this.sr){this.sleep=true;b0.fill(0);b1.fill(0);this.y1=0;this.ys=0;this.ms=0;this.lp0=0;this.lp1=0;this.w=0}}else this.quiet=0;
      this.cnt+=n}
    // the deepest reduction since the last call, in dB (<= 0)
    report(){const v=-this.mx;this.mx=0;this.cnt=0;return v}}
  return{v:1,Engine,red,auto,LOG20,EXP20}}
// the worklet part: appended to the kit's module (SNDK must exist)
function sndCompWL(){return '\n/* ===== AudioLab Compressor v2 processor (task SND-2) ===== */\nconst SNDC=('+sndCompCore.toString()+')(SNDK);\n'+
  "registerProcessor('al-snd-comp',class extends AudioWorkletProcessor{static get parameterDescriptors(){const k=(name,d,a,b)=>({name,defaultValue:d,minValue:a,maxValue:b,automationRate:'k-rate'});return[k('threshold',-18,-80,0),k('ratio',4,1,20),k('attack',10,0.1,200),k('release',200,1,1000),k('makeup',3,-24,36),k('knee',6,0,24),k('mix',1,0,1),k('rms',0,0,1),k('hpf',20,5,500)]}"+
  "constructor(o){super();this.e=new SNDC.Engine(sampleRate);this.live=!!((o&&o.processorOptions)||{}).live;this.t=0}"+
  "process(ins,outs,P){const i=ins[0]||[],k=ins[1]||[],o=outs[0];if(!o||!o[0])return true;const n=o[0].length;this.e.block(i[0]||null,i[1]||i[0]||null,k.length?k[0]:null,k.length?(k[1]||k[0]):null,o[0],o[1]||o[0],n,P);"+
  "if(this.live){this.t+=n;if(this.t>=512){this.t=0;this.port.postMessage({g:this.e.report()})}}return true}});\n"}
{const _w=sndWL;sndWL=function(){return _w()+sndCompWL()}}
/* main thread: the node. o = {threshold, ratio, attack ms, release ms, makeup dB, knee dB, mix 0..1, rms 0..1, hpf Hz} */
const SNDC_P=['threshold','ratio','attack','release','makeup','knee','mix','rms','hpf'];
const SNDC_TIP={knee:'Knee|How gently the compression starts around the threshold. 0 dB is a hard corner, 6 dB the usual soft one, up to 24 dB for very smooth.',
 rms:'Detector|0 % reacts to peaks (tight, grabs drums), 100 % to the average level (smooth, like a vocal or a bus). In between blends the two.',
 hpf:'Sidechain high-pass|Cuts the lows from what the compressor listens to, so a big bass note does not make the whole sound pump. The sound itself is not filtered.',
 mix:'Mix|How much compressed sound you hear against the original. Under 100 % is parallel compression: punch stays, level is held.'};
let SNDC_K=null;
function sndCompNode(c){const i=c.createGain(),out=c.createGain(),an=c.createAnalyser();an.fftSize=1024;i.connect(an);
  const O={threshold:-18,ratio:4,attack:10,release:200,makeup:3,knee:6,mix:1,rms:0,hpf:20},P=v=>({value:v});
  const k={threshold:P(-18),ratio:P(4),knee:P(6),attack:P(.01),release:P(.2),reduction:0};
  const X={in:i,out,an,k,node:null,key:null,o:O,
   set(p){const v={threshold:+p.threshold,ratio:+p.ratio,attack:+p.attack,release:+p.release,makeup:+p.makeup,knee:p.knee==null?6:+p.knee,mix:(p.mix==null?100:+p.mix)/100,rms:(p.rms==null?0:+p.rms)/100,hpf:p.hpf==null?20:+p.hpf},n=this.node;
     for(const q of SNDC_P)if(v[q]===v[q]){O[q]=v[q];if(n){const a=n.parameters.get(q);try{a.setValueAtTime(v[q],c.currentTime)}catch(e){a.value=v[q]}}}
     k.threshold.value=O.threshold;k.ratio.value=O.ratio;k.knee.value=O.knee;k.attack.value=O.attack/1000;k.release.value=O.release/1000},
   sndC:{keyOn(key){X.key=key;if(X.node)key.connect(X.node,0,1)},keyOff(key){try{key.disconnect()}catch(e){}X.key=null}}};
  const mk=()=>{if(X.node)return;try{const pd={};for(const q of SNDC_P)pd[q]=O[q];
    const n=new AudioWorkletNode(c,'al-snd-comp',{numberOfInputs:2,numberOfOutputs:1,outputChannelCount:[2],channelCount:2,channelCountMode:'explicit',parameterData:pd,processorOptions:{live:c===ctx}});
    n.port.onmessage=e=>{if(e.data&&e.data.g!=null)k.reduction=e.data.g};try{i.disconnect(out)}catch(e){}i.connect(n);n.connect(out);X.node=n;if(X.key)X.key.connect(n,0,1)}catch(e){console.warn('AudioLab Compressor v2',e)}};
  i.connect(out);if(typeof OfflineAudioContext!=='undefined'&&c instanceof OfflineAudioContext){(c._pre=c._pre||[]).push(mk);if(!c._wl)wlLoad(c)}else if(c._wl)mk();else{(c._wlq=c._wlq||[]).push(mk);wlLoad(c)}return X}
/* the display's curve (lane E's ingRed asks): reduction in dB (<= 0) at input level x dBFS */
SND_HOOKS.compRed=function(x,T,R,K){return -(SNDC_K||(SNDC_K=sndCompCore(sndKitCore()))).red(x,T,Math.max(1,R),K)};
/* lane K's sidechain: a comp has its key input in the worklet, so the key goes straight in (the rest of lane K's code is unchanged) */
{const _ku=mxKeyUp,_kd=mxKeyDown;
 mxKeyUp=function(c,X,f){if(f&&f.type==='comp'&&X&&X.sndC){if(X.mxK)return X.mxK;const key=c.createGain(),M={key,c,type:'comp',st:[],gr:[0,0,0,0,0],on:false,src:null,E:null,f,snd:1};X.mxK=M;X.sndC.keyOn(key);return M}return _ku.apply(this,arguments)};
 mxKeyDown=function(X,f){const M=X&&X.mxK;if(M&&M.snd){try{if(M.src){try{M.src.disconnect(M.E?M.E.g:M.key)}catch(e){}}if(M.E){try{M.E.d.disconnect()}catch(e){}}}catch(e){}X.sndC.keyOff(M.key);X.mxK=null;return}return _kd.apply(this,arguments)}}
'''
anchor = "{const _w=sndWL;sndWL=function(){return _w()+sndFltWL()}}\n"
rep(anchor, anchor + block)
open(P, 'w', encoding='utf-8').write(s)
print('ok')
