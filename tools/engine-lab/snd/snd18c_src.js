/* ==SND18c-js== task SND-18b part 2 (B18): the live Growl voice. One voice class (sndGrwMake) runs the Growl one output sample at a time:
   the offline render (grwRender, Hi-Fi 4x with the kit's Os4) and the worklet 'al-grw' use the same class, so a note sounds the same either way.
   Knobs act on sounding notes (setP: the derived settings are worked out again at the next control tick, every 16 inner samples).
   Plain arithmetic for the native engine: + - * /, sqrt, exp, log1p, tan, tanh, sin, cos, and one pow (the levelling). */
function sndGrwMake(K,RT,VW){
 const TAU=6.283185307179586,clamp=(x,a,b)=>x<a?a:x>b?b:x,lc=u=>{const a=u<0?-u:u;return a+Math.log1p(Math.exp(-2*a))-.6931471805599453};
 const lfo=(sh,x,rs)=>{switch(sh){case'tri':return x<.5?x*2:2-x*2;case'down':return 1-x;case'up':return x;case'sq':return x<.5?1:0;case'yoi':return x<.08?x/.08:Math.exp(-(x-.08)*4.2);case'rnd':return rs;default:return .5-.5*Math.cos(x*2*Math.PI)}};
 const vow=(p,o)=>{const x=clamp(p,0,1)*(VW.length-1),i=Math.min(VW.length-2,x|0),f=x-i,a=VW[i],b=VW[i+1];o[0]=a[0]+(b[0]-a[0])*f;o[1]=a[1]+(b[1]-a[1])*f;o[2]=a[2]+(b[2]-a[2])*f;return o};
 class GrwVoice{
  /* P: the knobs (GWP keys, rate, lsh, bpm). f0: note Hz. dur: the length the movement is shaped over (rise, squeal sweep), 0.02 to 10 s.
     dOff: when the note ends (seconds from its start; Infinity while a key is held). hq: 4x with ADAA. */
  constructor(P,f0,dur,sr0,hq,dOff){this.hq=hq?1:0;this.os=hq?4:1;this.sr=sr0*this.os;this.f0=f0;this.dur=clamp(dur,.02,10);this.dOff=dOff===undefined?this.dur:dOff;this.P=P;this.dirty=1;this.i=0;this.done=0;
   let seed=(Math.round(f0*100)^0x9e3779b9)|0||1;this.rnd=()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return(seed>>>0)/4294967296};const rnd=this.rnd;
   this.st=new Float64Array(16);this.co=new Float64Array(24);this.F=[0,0,0];this.pc=new Float64Array(16);this.fu=[0,0];this.fF=[-1,-1];this.gu0=0;this.gF0=0;this.pc[4]=.3;this.pc[12]=.3;
   this.ph1=rnd();this.ph2=rnd();this.phm=0;this.fb1=0;this.fb2=0;this.phs=0;this.sph=0;this.sj=1;this.drift=0;this.rs=rnd();this.lastL=-1;this.phq=0;this.idx=0;this.f=f0;this.env=0;this.l=0;this.sqf=P.sq1;this.nz=0;
   this.fsubDiv=f0>135?2:1;this.nch=1;this.y0=0;this.y1=0;this.o2=new Float64Array(2);
   if(this.os>1){this.b0=new Float64Array(4);this.b1=new Float64Array(4);this.q0=new K.Os4();this.q1=new K.Os4()}}
  setP(P){this.P=P;this.dirty=1}
  rel(){if(this.dOff>this.i/this.sr)this.dOff=this.i/this.sr}
  derive(){const P=this.P,sr=this.sr,os=this.os;
   this.mult=(RT.find(r=>r[0]===P.rate)||RT[4])[1];this.lfoHz=P.bpm/60*this.mult;this.ratio=Math.round(P.ratio*2)/2;this.fmA=P.fm/100*6;this.beta=P.shape/100*1.35;this.mfm=P.mfm/100;this.depth=P.depth/100;this.va=P.va/100;this.vb=P.vb/100;
   this.detR=Math.pow(2,P.det/1200);this.hasDet=P.det>0;this.scr=P.scr/100;this.sq=P.sq/100;this.pre=1+P.drive/100*9;this.fold=P.fold/100;this.mouth=P.mouth/100;this.sqsh=P.squash/100;this.sub=P.sub/100;this.wide=P.wide/100;
   this.crN=P.crush>0?Math.max(1,Math.round(1+P.crush/100*P.crush/100*40*sr/48000)):1;this.lpc=1-Math.exp(-TAU*Math.min(P.tone,sr*.45)/sr);this.hpc=1-Math.exp(-TAU*(this.sub>0?95:30)/sr);
   this.att=Math.max(.0005,P.a);this.qk=1/P.q;this.qS=1/Math.max(8,P.q*2.2);this.bpG=.55+Math.sqrt(P.q)*.5;this.nch=P.wide>0?2:1;this.dirty=0}
  setBand(c,b,fr,k){const sr=this.sr,co=this.co,g=Math.tan(Math.PI*Math.min(fr,sr*.45)/sr),a1=1/(1+g*(g+k)),o=(c*4+b)*3;co[o]=a1;co[o+1]=g*a1;co[o+2]=g*g*a1}
  /* one inner sample into this.y0 / this.y1 */
  tick(){const P=this.P,sr=this.sr,os=this.os,hq=this.hq,i=this.i,t=i/sr,rnd=this.rnd,TAU2=TAU,st=this.st,co=this.co,pc=this.pc,F=this.F,fu=this.fu,fF=this.fF;
   if(!(i&(16*os-1))){if(this.dirty)this.derive();
    const cyc=t*this.lfoHz,x=cyc-Math.floor(cyc);if(P.lsh==='rnd'&&Math.floor(cyc)!==this.lastL){this.lastL=Math.floor(cyc);this.rs=rnd()}
    const l=this.l=P.lsh==='rise'?Math.min(1,t/this.dur):lfo(P.lsh,x,this.rs);vow(this.va+(this.vb-this.va)*l*this.depth,F);
    this.idx=Math.max(0,this.fmA*(1+this.mfm*(l*2-1)));this.f=this.f0*Math.pow(2,P.gl/12*Math.exp(-t/P.gt));
    let env=t<this.att?t/this.att:1;if(t>this.dOff)env*=Math.exp(-(t-this.dOff)/(P.r/3+.002));this.env=env;if(t>this.dOff&&env<2e-4)this.done=1;
    this.drift=clamp(this.drift+(rnd()-.5)*.06,-1,1);const tn=Math.min(1,t/this.dur);this.sqf=P.sq1*Math.pow(P.sq2/P.sq1,tn)*(1+this.drift*.05*(.4+this.scr));
    const nch=this.nch,wide=this.wide,qk=this.qk,qS=this.qS,sqf=this.sqf;
    for(let c=0;c<nch;c++){const w=nch===2?(c?1+wide*.045:1-wide*.045):1;this.setBand(c,0,F[0]*w,qk);this.setBand(c,1,F[1]/w,qk);this.setBand(c,2,F[2]*w,qk);this.setBand(c,3,sqf*(c?1.012:1),qS)}}
   const f=this.f,idx=this.idx,ratio=this.ratio,beta=this.beta,scr=this.scr,sq=this.sq,pre=this.pre,fold=this.fold,mouth=this.mouth,sqsh=this.sqsh,sub=this.sub,qk=this.qk,qS=this.qS,bpG=this.bpG,crN=this.crN,lpc=this.lpc,hpc=this.hpc,nch=this.nch,env=this.env;
   const df=f/sr;this.ph1+=df;if(this.ph1>=1)this.ph1-=1;this.phm+=df*ratio;if(this.phm>=1)this.phm-=1;const m=Math.sin(TAU*this.phm);
   let x=Math.sin(TAU*this.ph1+idx*m+beta*this.fb1);this.fb1=x;
   if(this.hasDet){this.ph2+=df*this.detR;if(this.ph2>=1)this.ph2-=1;const y2=Math.sin(TAU*this.ph2+idx*m*.93+beta*this.fb2);this.fb2=y2;x=(x+y2)*.62}
   let sqm=1,pam=1;if(scr>0){this.sph+=P.scrR*this.sj/sr;if(this.sph>=1){this.sph-=1;this.sj=.7+rnd()*.6}const burst=Math.exp(-this.sph*3.6);x*=1-scr*.4+scr*.4*(.12+1.75*burst);pam=1-scr*.8+scr*.8*(.08+1.7*burst);sqm=.35+.65*burst*1.6}
   let whis=0;if(sq>0){this.phq+=this.sqf*(1+scr*.035*(sqm-1))/sr;if(this.phq>=1)this.phq-=1;whis=Math.sin(TAU*this.phq)*(scr>0?sqm:1)}
   if(hq&&pre>1){const u=x*pre,Fv=lc(u),du=u-this.gu0;x=Math.abs(du)>1e-4?(Fv-this.gF0)/du:Math.tanh((u+this.gu0)*.5);this.gu0=u;this.gF0=Fv}else x=Math.tanh(x*pre);const nz=rnd()*2-1;
   const o2=this.o2;
   for(let c=0;c<nch;c++){const so=c*8,bo=c*4;let y=0,sqv=0;
    for(let b=0;b<4;b++){const o=(bo+b)*3,s2=(bo+b)*2,inp=b<3?x:x*.5+whis*.9+nz*.2*(scr+.15),v3=inp-st[s2+1],v1=co[o]*st[s2]+co[o+1]*v3,v2=st[s2+1]+co[o+1]*st[s2]+co[o+2]*v3;st[s2]=2*v1-st[s2];st[s2+1]=2*v2-st[s2+1];
     if(b<3)y+=v1*qk*(b===0?1:b===1?.85:.5);else sqv=v1*qS}
    y=x*(1-mouth)+y*mouth*bpG;
    if(fold>0){const u=y*(1+fold*4.5)*1.15;if(hq){const Fv=-Math.cos(u),du=u-fu[c];y=Math.abs(du)>1e-4?(Fv-fF[c])/du:Math.sin((u+fu[c])*.5);fu[c]=u;fF[c]=Fv}else y=Math.sin(u)}
    if(crN>1){if(pc[so+6]<=0){pc[so+5]=y;pc[so+6]=crN}pc[so+6]--;y=pc[so+5]}
    const ay=y<0?-y:y;pc[so+4]+=(ay>pc[so+4]?.02/os:.0006/os)*(ay-pc[so+4]);if(sqsh>0)y*=Math.pow(pc[so+4]+.04,-sqsh*.8)*(1-sqsh*.45);
    y=y*pam*(1-sq*.3)+sqv*sq*2.4;
    pc[so+2]+=hpc*(y-pc[so+2]);y-=pc[so+2];pc[so+3]+=hpc*(y-pc[so+3]);y-=pc[so+3];
    pc[so]+=lpc*(y-pc[so]);pc[so+1]+=lpc*(pc[so]-pc[so+1]);y=Math.tanh(pc[so+1]*1.3)*.72;
    o2[c]=this.f32?Math.fround(y):y}
   this.phs+=df/this.fsubDiv;if(this.phs>=1)this.phs-=1;const s=Math.sin(TAU*this.phs)*sub*.85;
   this.y0=(o2[0]*(1-sub*.25)+s)*env;this.y1=nch===2?(o2[1]*(1-sub*.25)+s)*env:this.y0;this.i=i+1}
  /* one output sample into o[0], o[1] (mono notes give the same value twice) */
  next(o){if(this.os===1){this.tick();if(this.f32){o[0]=Math.fround(this.y0);o[1]=Math.fround(this.y1)}else{o[0]=this.y0;o[1]=this.y1}return}
   const b0=this.b0,b1=this.b1;for(let k=0;k<4;k++){this.tick();if(this.f32){b0[k]=Math.fround(this.y0);b1[k]=Math.fround(this.y1)}else{b0[k]=this.y0;b1[k]=this.y1}}
   o[0]=this.q0.down(b0);o[1]=this.nch===2?this.q1.down(b1):o[0]}}
 return GrwVoice}
/* the worklet: pooled voices with the same protocol as the other instruments (notes [start, length, Hz, velocity, parameter id, tag, pitch]) */
function sndGrwProc(MAKE,RT,VW){
 const GrwVoice=MAKE(SNDK,RT,VW),NV=8;
 class Grw extends AudioWorkletProcessor{
  constructor(o){super();this.pp=new Map();this.pend=[];this.vo=[];this.dead=0;this.cnt=0;this.o=new Float64Array(2);
   this.port.onmessage=e=>this.apply(e.data);const po=(o&&o.processorOptions)||{};for(const d of(po.msgs||[]))this.apply(d)}
  apply(d){
   if(d.P){this.pp.set(d.id,d.P);if(this.pp.size>64){const k=this.pp.keys().next().value;this.pp.delete(k)}if(d.sw)for(const v of this.vo)v.setP(d.P)}
   if(d.n)for(const q of d.n)this.pend.push(q);
   if(d.off){const tg=d.off[0];for(let k=this.pend.length-1;k>=0;k--)if(this.pend[k][5]===tg)this.pend.splice(k,1);for(const v of this.vo)if(v.tag===tg){v.rel();if(d.off[1])v.kill=1}}
   if(d.x){this.pend.length=0;for(const v of this.vo)v.kill=1}
   if(d.die){this.dead=1;this.vo.length=0;this.pend.length=0}}
  start(q,off){const P=this.pp.get(q[4]);if(!P)return;let act=0,old=null;
   for(const v of this.vo)if(!v.kill){act++;if(!old||v.born<old.born)old=v}
   if(act>=NV&&old)old.kill=1;
   const tag=q[5]||0,len=Math.max(.02,q[1]),v=new GrwVoice(P,q[2],tag?8:len,sampleRate,P.hq,tag?Infinity:len);
   v.tag=tag;v.vel=q[3];v.born=this.cnt++;v.off=off;v.kill=0;v.kg=1;v.gs=-1;this.vo.push(v)}
  process(ins,outs){const out=outs[0],L=out[0],R=out[1]||out[0],N=L.length,sr=sampleRate,f0=currentFrame,vo=this.vo,o=this.o;if(this.dead)return true;
   if(this.pend.length){const pd=this.pend;let due=null;for(let k=pd.length-1;k>=0;k--){const s0=Math.round(pd[k][0]*sr);if(s0<f0+N){(due||(due=[])).push([s0,pd[k]]);pd.splice(k,1)}}
    if(due){if(due.length>1)due.sort((a,b)=>a[0]-b[0]);for(const d of due)this.start(d[1],Math.max(0,Math.min(N-1,d[0]-f0)))}}
   if(vo.length){const kd=1/(sr*.005);
    for(const v of vo){const tg=v.vel*v.P.g;if(v.gs<0)v.gs=tg;let gs=v.gs,kg=v.kg;
     for(let j=v.off;j<N;j++){if(v.done)break;v.next(o);gs+=(tg-gs)*.003;if(v.kill){kg-=kd;if(kg<=0){kg=0;v.done=1}}const g=gs*kg;L[j]+=o[0]*g;if(R!==L)R[j]+=o[1]*g}
     v.gs=gs;v.kg=kg;v.off=0}
    for(let k=vo.length-1;k>=0;k--)if(vo[k].done)vo.splice(k,1);
    if(R===L)for(let i=0;i<N;i++)L[i]*=.5}
   return true}}
 registerProcessor('al-grw',Grw)}
function sndGrwWL(){return '/* ===== AudioLab Growl voice (task SND-18b part 2) ===== */\n('+sndGrwProc.toString()+')('+sndGrwMake.toString()+','+JSON.stringify(GWRT)+','+JSON.stringify(GWVW)+');\n'}
{const _w=sndWL;sndWL=function(){return _w()+sndGrwWL()}}
/* the page's own render (the reference, the cache and the fallback without worklets): same voice, inner samples rounded to 32 bits as the old buffer did */
let sndGrwV=null;
function grwSynth(c,I,dest,p,w,dur,v){if(c===ctx||c._wl){if(typeof PVCH!=='undefined'&&PVCH&&!CAPTS)grwPlay2(c,I,PVCH,p,w,dur,v);else grwPlay2(c,I,{triv:false,dest,in:dest,end:w+dur+9},p,w,dur,v,0,1);return}return grwPlay(c,I,dest,p,w,dur,v)}
/* main thread */
const GRWS=new WeakMap();
function grwOK(I){return!!I&&I.preset==='growl'}
function grwPW(I,og){const P=grwPar(I);P.g=P.gain*1.25*(og||1);delete P.gain;P.bpm=S.bpm;P.hq=sqHq(I)?1:0;return P}
function grwSendP(st,I,c,noOg){const P=grwPW(I,noOg||!I.og?1:Math.pow(10,I.og/20)),sig=JSON.stringify(P);if(sig!==st.sig){st.sig=sig;st.pid=st.nid++;pvSend(st,{P,id:st.pid,sw:c===ctx?1:0})}return st.pid}
function grwPlay2(c,I,ch,p,w,dur,v,tag,noOg){const key=ch.triv?ch.dest:ch.in,st=pvState(c,key,'al-grw',GRWS),id=grwSendP(st,I,c,noOg);if(!id)return null;
 if(c===ctx)st.I=I,st.noOg=noOg;
 if(!st.nb){st.nb=[];if(c===ctx)queueMicrotask(()=>pvFlush(st))}st.nb.push([w,Math.max(.005,dur),hz(p),Math.max(0,Math.min(1.5,v)),id,tag||0,p]);
 if(c===ctx){reg(c,st.stub||(st.stub={stop(){st.nb=null;pvSend(st,{x:1})},onended:null}));if(!ch.triv&&!st.tmo)st.tmo=setTimeout(()=>pvDrop(c,st),Math.max(0,(ch.end-c.currentTime)*1000)+20000)}
 hitMark(c,I,w,p,tag?.3:dur);return st}
function grwPush(I){if(!ctx)return;const m=GRWS.get(ctx);if(!m)return;for(const st of m.values())if(st.I===I)grwSendP(st,I,ctx,st.noOg)}
/* ==/SND18c-js== */
