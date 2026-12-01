/* ==SND4-js== task SND-4 (lane L): Pro EQ on matched second-order filters (Vicanek style) and true Butterworth cuts.
   One worklet, al-snd-eq, runs a chain of biquad stages; every stage is designed from its analog prototype with the poles matched
   (e^(sT)) and the magnitude matched at DC, at the centre frequency and at Nyquist, so a bell at 12 to 20 kHz no longer droops
   (the browser biquad is 2 to 3 dB low at 18 kHz). Pass filters use Butterworth stage Qs (the handle is the -3 dB point).
   Plain arithmetic (exp, cos, sqrt, sin) so the native engine can port it as it is. */
const SNDEQ_T={peaking:0,lowshelf:1,highshelf:2,lowpass:3,highpass:4,bandpass:5,notch:6,allpass:7},SNDEQ_N=64;
function sndEqCore(){
  const PI=Math.PI;
  // coefficients of one stage: type t (0..7), sample rate fs, centre f (Hz), q, gain g (dB); writes b0 b1 b2 a1 a2 into o[k..k+4] (a0 = 1)
  function coef(t,fs,f,q,g,o,k){
    f=Math.min(Math.max(f,5),fs*.49);q=Math.max(q,.05);const W=2*PI*f/fs,A=Math.pow(10,(t<=2?g:0)/40);let n2,n1,n0,d2,d1,d0;
    switch(t){
      case 1:{const r=Math.sqrt(A)/.70710678118654752;n2=A;n1=A*r;n0=A*A;d2=A;d1=r;d0=1;break}
      case 2:{const r=Math.sqrt(A)/.70710678118654752;n2=A*A;n1=A*r;n0=A;d2=1;d1=r;d0=A;break}
      case 3:n2=0;n1=0;n0=1;d2=1;d1=1/q;d0=1;break;
      case 4:n2=1;n1=0;n0=0;d2=1;d1=1/q;d0=1;break;
      case 5:n2=0;n1=1/q;n0=0;d2=1;d1=1/q;d0=1;break;
      case 6:n2=1;n1=0;n0=1;d2=1;d1=1/q;d0=1;break;
      case 7:n2=1;n1=-1/q;n0=1;d2=1;d1=1/q;d0=1;break;
      default:n2=1;n1=A/q;n0=1;d2=1;d1=1/(A*q);d0=1}
    const wp=Math.sqrt(d0/d2),z=d1/(2*Math.sqrt(d0*d2)),th=wp*W;let a1,a2;
    if(z<1){const e=Math.exp(-z*th);a1=-2*e*Math.cos(th*Math.sqrt(1-z*z));a2=e*e}
    else{const s=Math.sqrt(z*z-1),r1=Math.exp(-th*(z-s)),r2=Math.exp(-th*(z+s));a1=-(r1+r2);a2=r1*r2}
    const mag2=w=>{const w2=w*w,nr=n0-n2*w2,ni=n1*w,dr=d0-d2*w2,di=d1*w;return(nr*nr+ni*ni)/(dr*dr+di*di)};
    const M0=mag2(0),M1=mag2(1),M2=mag2(PI/W),Ad0=(1+a1+a2)*(1+a1+a2),Ad1=(1-a1+a2)*(1-a1+a2),Ad2=-4*a2;
    const s=Math.sin(W/2),p1=s*s,p0=1-p1,p2=4*p0*p1,Dw=Ad0*p0+Ad1*p1+Ad2*p2,A0=M0*Ad0,A1=M2*Ad1,A2=(M1*Dw-A0*p0-A1*p1)/p2;
    const R0=Math.sqrt(A0>0?A0:0),R1=Math.sqrt(A1>0?A1:0),S=(R0+R1)/2,disc=S*S+A2,c0=(S+Math.sqrt(disc>0?disc:0))/2;
    o[k]=c0;o[k+1]=(R0-R1)/2;o[k+2]=S-c0;o[k+3]=a1;o[k+4]=a2}
  // Butterworth stage k (0-based) of n biquads (order 2n): the Q of that stage, the highest last
  const butter=(k,n)=>1/(2*Math.cos(PI*(2*k+1)/(4*n)));
  // magnitude (linear) and phase (rad) of coefficients c[k..k+4] at frequencies fr (Hz)
  function resp(c,k,fs,fr,mg,ph){const b0=c[k],b1=c[k+1],b2=c[k+2],a1=c[k+3],a2=c[k+4];
    for(let j=0;j<fr.length;j++){const w=2*PI*fr[j]/fs,c1=Math.cos(w),s1=Math.sin(w),c2=Math.cos(2*w),s2=Math.sin(2*w);
      const nr=b0+b1*c1+b2*c2,ni=-(b1*s1+b2*s2),dr=1+a1*c1+a2*c2,di=-(a1*s1+a2*s2),d=dr*dr+di*di,hr=(nr*dr+ni*di)/d,hi=(ni*dr-nr*di)/d;
      if(mg)mg[j]=Math.hypot(hr,hi);if(ph)ph[j]=Math.atan2(hi,hr)}}
  // the processor's engine: n stages, per-stage parameters read each block (t f g q), coefficients glide over the block when they change
  class Chain{constructor(sr,n){this.sr=sr;this.n=n;this.c=new Float64Array(n*5);this.k=new Float64Array(n*4).fill(NaN);this.z=new Float64Array(n*4);this.nt=new Float64Array(5);this.idle=0}
    block(inp,out,len,P){const n=this.n,nc=Math.min(out.length,2);let any=false;
      for(let c=0;c<nc;c++){const x=inp[c]||inp[0],y=out[c];if(x){y.set(x);for(let j=0;j<len;j++)if(x[j]!==0){any=true;break}}else y.fill(0)}
      if(any)this.idle=0;else this.idle+=len;
      if(this.idle>2*this.sr){if(this.idle<2*this.sr+len)this.z.fill(0);for(let c=0;c<nc;c++)out[c].fill(0);return}
      for(let i=0;i<n;i++){const t=P[0][i],f=P[1][i],g=P[2][i],q=P[3][i],K=this.k,o=i*5,kk=i*4;let ramp=false;const c0=this.c,nt=this.nt;
        if(K[kk]!==t||K[kk+1]!==f||K[kk+2]!==g||K[kk+3]!==q){const first=K[kk]!==K[kk];K[kk]=t;K[kk+1]=f;K[kk+2]=g;K[kk+3]=q;coef(t,this.sr,f,q,g,nt,0);
          if(first){for(let m=0;m<5;m++)c0[o+m]=nt[m]}else ramp=true}
        if(!ramp){const b0=c0[o],b1=c0[o+1],b2=c0[o+2],a1=c0[o+3],a2=c0[o+4];
          for(let c=0;c<nc;c++){const y=out[c];let z1=this.z[i*4+c*2],z2=this.z[i*4+c*2+1];for(let j=0;j<len;j++){const x=y[j],v=b0*x+z1;z1=b1*x-a1*v+z2;z2=b2*x-a2*v;y[j]=v}this.z[i*4+c*2]=z1;this.z[i*4+c*2+1]=z2}}
        else{const d0=(nt[0]-c0[o])/len,d1=(nt[1]-c0[o+1])/len,d2=(nt[2]-c0[o+2])/len,d3=(nt[3]-c0[o+3])/len,d4=(nt[4]-c0[o+4])/len;
          for(let c=0;c<nc;c++){const y=out[c];let z1=this.z[i*4+c*2],z2=this.z[i*4+c*2+1],b0=c0[o],b1=c0[o+1],b2=c0[o+2],a1=c0[o+3],a2=c0[o+4];
            for(let j=0;j<len;j++){b0+=d0;b1+=d1;b2+=d2;a1+=d3;a2+=d4;const x=y[j],v=b0*x+z1;z1=b1*x-a1*v+z2;z2=b2*x-a2*v;y[j]=v}this.z[i*4+c*2]=z1;this.z[i*4+c*2+1]=z2}
          for(let m=0;m<5;m++)c0[o+m]=nt[m]}}
      const z=this.z;for(let m=0;m<z.length;m++)if(z[m]<1e-30&&z[m]>-1e-30)z[m]=0}}
  return{v:1,coef,butter,resp,Chain}}
function sndEqWL(){let a=[];for(let i=0;i<SNDEQ_N;i++)a.push('t'+i+':'+0,'f'+i,'g'+i,'q'+i);
  return '\n/* ===== AudioLab Pro EQ chain (task SND-4) ===== */\nconst SNDE=('+sndEqCore.toString()+')();\nconst SNDEN='+SNDEQ_N+';\n'+
  "registerProcessor('al-snd-eq',class extends AudioWorkletProcessor{static get parameterDescriptors(){const a=[];for(let i=0;i<SNDEN;i++)a.push({name:'t'+i,defaultValue:0,minValue:0,maxValue:7,automationRate:'k-rate'},{name:'f'+i,defaultValue:1000,minValue:5,maxValue:24000,automationRate:'k-rate'},{name:'g'+i,defaultValue:0,minValue:-60,maxValue:60,automationRate:'k-rate'},{name:'q'+i,defaultValue:1,minValue:.05,maxValue:80,automationRate:'k-rate'});return a}"+
  "constructor(o){super();const q=(o&&o.processorOptions)||{};this.n=Math.max(0,Math.min(SNDEN,q.n|0));this.e=new SNDE.Chain(sampleRate,this.n);this.P=[[],[],[],[]];this.nm=[[],[],[],[]];['t','f','g','q'].forEach((c,m)=>{for(let i=0;i<this.n;i++)this.nm[m].push(c+i)})}"+
  "process(ins,outs,P){const i=ins[0],o=outs[0];if(!o||!o[0])return true;const len=o[0].length;if(!i||!i[0]){for(const c of o)c.fill(0);return true}for(let m=0;m<4;m++)for(let s=0;s<this.n;s++)this.P[m][s]=P[this.nm[m][s]][0];this.e.block(i,o,len,this.P);return true}});\n"}
{const _w=sndWL;sndWL=function(){return _w()+sndEqWL()}}
let SNDEQ_K=null;const sndEqK=()=>SNDEQ_K||(SNDEQ_K=sndEqCore());
/* main thread: a stage looks like a BiquadFilterNode to the Pro EQ code (type, frequency, Q, gain, getFrequencyResponse) and feeds the processor */
function sndEqStage(X,c){const K=sndEqK(),co=new Float64Array(5),S={type:'peaking',frequency:{value:1000},Q:{value:1},gain:{value:0,_t:0,setTargetAtTime(v,now,tc){const dt=Math.min(.1,Math.max(0,now-this._t));this._t=now;this.value+=(v-this.value)*(1-Math.exp(-dt/Math.max(1e-3,tc)));X.push()}},
  tn(){return SNDEQ_T[S.type]??0},
  getFrequencyResponse(fr,mg,ph){K.coef(S.tn(),c.sampleRate,S.frequency.value,S.Q.value,S.gain.value,co,0);K.resp(co,0,c.sampleRate,fr,mg,ph)}};return S}
function sndEqChain(c,X,src,sts,nch){const gi=c.createGain(),go=c.createGain(),H={sts,node:null,dead:false,last:null};src.connect(gi);gi.connect(go);X.nodes.push(gi,go);(X.holds=X.holds||[]).push(H);
  const mk=()=>{if(H.dead||H.node)return;try{const pd={};sts.forEach((s,i)=>{pd['t'+i]=s.tn();pd['f'+i]=s.frequency.value;pd['g'+i]=s.gain.value;pd['q'+i]=s.Q.value});
    const n=new AudioWorkletNode(c,'al-snd-eq',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[nch],channelCount:nch,channelCountMode:'explicit',parameterData:pd,processorOptions:{n:sts.length}});
    gi.disconnect(go);gi.connect(n);n.connect(go);X.nodes.push(n);H.node=n;H.last=sts.map(s=>[s.tn(),s.frequency.value,s.gain.value,s.Q.value])}catch(e){console.warn('AudioLab Pro EQ',e)}};
  if(typeof OfflineAudioContext!=='undefined'&&c instanceof OfflineAudioContext){(c._pre=c._pre||[]).push(mk);if(!c._wl)wlLoad(c)}else if(c._wl)mk();else{(c._wlq=c._wlq||[]).push(mk);wlLoad(c)}
  return go}
function sndEqPush(X,c){const now=c.currentTime;for(const H of X.holds||[]){if(H.dead||!H.node)continue;H.sts.forEach((s,i)=>{const v=[s.tn(),s.frequency.value,s.gain.value,s.Q.value],l=H.last[i];if(l&&v[0]===l[0]&&v[1]===l[1]&&v[2]===l[2]&&v[3]===l[3])return;H.last[i]=v;
    ['t','f','g','q'].forEach((k,m)=>{if(l&&l[m]===v[m])return;const a=H.node.parameters.get(k+i);try{a.setValueAtTime(v[m],now)}catch(e){a.value=v[m]}})})}}
/* ==SND4-end== */
