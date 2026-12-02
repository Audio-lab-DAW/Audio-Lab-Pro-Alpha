#!/usr/bin/env python3
"""Task MD H34 step 1 (lane O, prefix md): the Clipper's core, its oversampling and its true-peak-safe output.
The app already has a clipper (fx 'clip', 'Soft Clipper': a browser WaveShaper node with threshold, six fixed shapes, asymmetry, the
browser's own 2x or 4x). H34 rebuilds that device in place (R1: the improvement replaces the old sound, no second clipper):
a worklet 'al-mdclip' with Drive, Ceiling, Shape (a knee from hard to soft, one continuous curve), oversampling 1x 2x 4x 8x with
linear-phase (windowed-sinc halfband FIR) or minimum-phase (the shared kit's polyphase IIR halfband coefficients, SND-0) filters,
a true-peak-safe output stage at the ceiling (18 samples of look-ahead, reported to delay compensation), Output, Gain match, Mix and
a delta listen (hear only what is cut). Every amount glides over about 6 ms.
Re-runnable on a fresh index.html:  python3 tools/engine-lab/md/md_h34.py [index.html]"""
import sys, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(F, encoding='utf-8').read()
MARK = '/* ==MDH34== */'
if MARK in s:
    print('md_h34: already applied'); sys.exit(0)
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, ('anchor count', n, old[:90])
    s = s.replace(old, new)

# the kit's halfband coefficients, read from the kit so there is one source (sndKitCore, task SND-0)
HB2 = re.search(r'const HB2=\[([^\]]+)\]', s).group(1).replace('\n', '').replace(' ', '')
HB4 = re.search(r'const HB4=\[([^\]]+)\]', s).group(1).replace('\n', '').replace(' ', '')

WL = r"""/* ---------- clipper (task MD H34, lane O; replaces the soft clipper's browser node) ----------
   Drive, then the curve at the oversampled rate: y = x below the knee start T, above it T + (C - T) tanh((|x| - T) / (C - T)), never above
   the ceiling C. Shape sets the knee: T = C - Shape x 0.12 dB (0 % = a hard clip at C, 100 % = soft from 12 dB under it).
   Oversampling 2x, 4x, 8x by halfband stages. Linear phase: windowed-sinc halfband FIR (Kaiser), stage delays 35, 12 and 8 samples at
   each stage's low rate, so the whole delay is 35, 41 or 43 samples, reported to delay compensation. Minimum phase: the shared kit's
   polyphase IIR halfband (12 then 6 coefficients), no delay reported.
   The dry signal goes through the same filters without the curve, so Mix and the delta (what was cut = dry - out) line up exactly.
   True peak safe: lane N's true-peak stage SQTP (task SQ4: BS.1770 4x detection, 0.5 ms look-ahead, a 4x clip as an error signal) at the
   ceiling; its delay (look-ahead + 18 samples) is reported. The delta (what was cut) waits the same time in a plain delay.
   Then Output and Gain match (minus Drive). Amounts glide (time constant 1.5 ms, settled in about 7 ms). */
const MDCL_HB2=[""" + HB2 + r"""],MDCL_HB4=[""" + HB4 + r"""];
class MdClAp{constructor(c){this.c=c;this.x=new Float64Array(c.length);this.y=new Float64Array(c.length)}
 t(v){const c=this.c,X=this.x,Y=this.y;for(let i=0;i<c.length;i++){const y=c[i]*(v-Y[i])+X[i];X[i]=v;Y[i]=y;v=y}return v}}
class MdClIir{constructor(co){const e=[],o=[];for(let i=0;i<co.length;i++)(i&1?o:e).push(co[i]);this.a=new MdClAp(e);this.b=new MdClAp(o)}
 up(x,O,k){O[k]=this.a.t(x);O[k+1]=this.b.t(x)} down(p,q){return .5*(this.a.t(q)+this.b.t(p))}}
const mdClI0=x=>{let s=1,t=1;for(let k=1;k<40;k++){t*=x/(2*k);t*=x/(2*k);s+=t}return s};
const mdClHb=(c,be)=>{const g=new Float64Array(2*c+1),i0=mdClI0(be);for(let j=0;j<=2*c;j++){const k=j-c;if(k===0){g[j]=.5;continue}if(!(k&1))continue;
  const r=k/c;g[j]=Math.sin(Math.PI*k/2)/(Math.PI*k)*mdClI0(be*Math.sqrt(Math.max(0,1-r*r)))/i0}return g};
class MdClFir{constructor(c,be){const g=mdClHb(c,be);this.c=c;this.P=[[],[]];this.D=[];for(let j=0;j<=2*c;j++)if(g[j]){this.P[j&1].push([2*g[j],j>>1]);this.D.push([g[j],j])}
  this.M=64;while(this.M<2*c+4)this.M*=2;this.h=new Float64Array(this.M);this.d=new Float64Array(this.M);this.w=0;this.v=0}
 up(x,O,k){const M=this.M-1,h=this.h;this.w=(this.w+1)&M;h[this.w]=x;for(let f=0;f<2;f++){const L=this.P[f];let y=0;for(let i=0;i<L.length;i++)y+=L[i][0]*h[(this.w-L[i][1])&M];O[k+f]=y}}
 down(p,q){const M=this.M-1,d=this.d;this.v=(this.v+1)&M;d[this.v]=p;const a=this.v;this.v=(this.v+1)&M;d[this.v]=q;const L=this.D;let y=0;for(let i=0;i<L.length;i++)y+=L[i][0]*d[(a-L[i][1])&M];return y}}
const MDCL_LIN=[[35,9],[12,10],[8,10]];
const mdClStage=(i,lin)=>lin?new MdClFir(MDCL_LIN[i][0],MDCL_LIN[i][1]):new MdClIir(i?MDCL_HB4:MDCL_HB2);
const mdClN=p=>{const o=String(p.os||'4x');return o==='8x'?8:o==='4x'?4:o==='2x'?2:1};
const mdClF=(u,T,C)=>{const a=u<0?-u:u;let y;if(a<=T)y=a;else{const k=C-T;y=k<1e-9?C:T+k*Math.tanh((a-T)/k)}return u<0?-y:y};
class MdClip extends B{constructor(o){super(o);this.u=0;this.key='';this.c=0;this.pi=0;this.po=0;this.pr=0;this.U=new Float64Array(8);this.V=new Float64Array(8);this.W=new Float64Array(8);this.Tt=new Float64Array(8);
  this.dl=new Float64Array(2048);this.dr=new Float64Array(2048);this.dw=0;this.bl=new Float32Array(128);this.br=new Float32Array(128);this.zl=new Float32Array(128);this.zr=new Float32Array(128)}
 mk(p){const N=mdClN(p),lin=p.ph==='lin',ns=N===8?3:N===4?2:N===2?1:0,ch=()=>{const up=[],dw=[],dt=[];for(let i=0;i<ns;i++){up.push(mdClStage(i,lin));dw.push(mdClStage(i,lin));dt.push(mdClStage(i,lin))}return{up,dw:dw.reverse(),dt:dt.reverse()}};
  this.N=N;this.ch=[ch(),ch()]}
 one(u,c,T,C){/* one base-rate sample of one channel through the oversampled curve: [out, dry through the same filters] */
  const N=this.N;if(N===1)return this.o2(mdClF(u,T,C),u);let A=this.U,Bf=this.V,n=1;A[0]=u;
  for(const s of c.up){for(let k=0;k<n;k++)s.up(A[k],Bf,2*k);n*=2;const t=A;A=Bf;Bf=t}
  const W=this.W,Tt=this.Tt;for(let k=0;k<n;k++){Tt[k]=A[k];W[k]=mdClF(A[k],T,C)}
  for(let i=0;i<c.dw.length;i++){const s=c.dw[i],t=c.dt[i];n>>=1;for(let k=0;k<n;k++){W[k]=s.down(W[2*k],W[2*k+1]);Tt[k]=t.down(Tt[2*k],Tt[2*k+1])}}
  return this.o2(W[0],Tt[0])}
 o2(a,b){this.ra=a;this.rb=b;return a}
 process(I,O){const x=io(I,O);if(!x)return true;const[L,R,oL,oR,n]=x,p=this.p,sr=sampleRate,ks=1-Math.exp(-1/(.0015*sr)),
   Dt=dB(Math.max(0,Math.min(24,+p.gain||0))),Ct=dB(Math.max(-24,Math.min(0,p.ceil==null?-.3:+p.ceil))),Kt=Math.max(0,Math.min(100,p.knee==null?25:+p.knee)),
   Mt=Math.max(0,Math.min(1,(p.mix??100)/100)),Ot=dB(+p.out||0)*(p.match?1/Dt:1),tp=p.tp!==false,dl=!!p.delta,key=mdClN(p)+'|'+(p.ph==='lin'?1:0);
  if(key!==this.key){this.key=key;this.mk(p)}
  if(!this.u){this.u=1;this.d=Dt;this.cc=Ct;this.kn=Kt;this.m=Mt;this.og=Ot}
  if(this.bl.length<n){this.bl=new Float32Array(n);this.br=new Float32Array(n);this.zl=new Float32Array(n);this.zr=new Float32Array(n)}
  const st=tp&&typeof SQTP==='function'?(this.sqt||(this.sqt=new SQTP(sr))):null,Pq={gain:0,ceil:lg(Ct),look:.5,rel:50,out:0},la=st?Math.max(1,Math.min(Math.round(.01*sr),Math.round(.5*sr/1000)))+18:0;
  let d=this.d,cc=this.cc,kn=this.kn,m=this.m,og=this.og,pi=this.pi,po=this.po,pr=this.pr;const c0=this.ch[0],c1=this.ch[1],DL=this.dl,DR=this.dr,bl=this.bl,br=this.br,zl=this.zl,zr=this.zr;
  for(let i=0;i<n;i++){d+=(Dt-d)*ks;cc+=(Ct-cc)*ks;kn+=(Kt-kn)*ks;m+=(Mt-m)*ks;const T=cc*Math.pow(10,-kn*.006);
   const ul=L[i]*d,ur=R[i]*d,wl=this.one(ul,c0,T,cc),tl=this.rb,wr=this.one(ur,c1,T,cc),tr=this.rb;
   let vl=tl+(wl-tl)*m,vr=tr+(wr-tr)*m;const au=Math.max(ul<0?-ul:ul,ur<0?-ur:ur);if(au>pi)pi=au;
   {const a=Math.max(tl<0?-tl:tl,tr<0?-tr:tr),b=Math.max(vl<0?-vl:vl,vr<0?-vr:vr);if(a>1e-6){const r=lg(a)-lg(b);if(r>pr)pr=r}}
   bl[i]=vl;br[i]=vr;zl[i]=tl-vl;zr[i]=tr-vr}
  if(st)st.run(bl,br,oL,oR,n,Pq);else for(let i=0;i<n;i++){oL[i]=bl[i];oR[i]=br[i]}
  for(let i=0;i<n;i++){const w=this.dw;DL[w]=zl[i];DR[w]=zr[i];if(dl){const r=(w-la)&2047;oL[i]=DL[r];oR[i]=DR[r]}this.dw=(w+1)&2047}
  let o0=this.og;for(let i=0;i<n;i++){o0+=(Ot-o0)*ks;const yl=oL[i]*o0,yr=oR[i]*o0;oL[i]=yl;oR[i]=yr;const ao=Math.max(yl<0?-yl:yl,yr<0?-yr:yr);if(ao>po)po=ao}og=o0;
  this.d=d;this.cc=cc;this.kn=kn;this.m=m;this.og=og;this.pi=pi;this.po=po;this.pr=pr;
  this.c+=n;if(this.c>=512){this.c=0;this.port.postMessage({i:pi,o:po,r:pr});this.pi=0;this.po=0;this.pr=0}return true}}
registerProcessor('al-mdclip',MdClip);
"""
assert '`' not in WL and '${' not in WL

# 1. the processor joins the worklet bundle right after the transient shaper's (task MD H33)
rep('"+MDTR_WL+"', '"+MDTR_WL+MDCL_WL+"')
rep('\nconst WLSRC="', '\n' + MARK + '\n/* task MD H34 (lane O): the Clipper worklet, joined into WLSRC after the transient shaper */\nconst MDCL_WL=String.raw`' + WL + '`;\nconst WLSRC="')

# 2. the device (fx 'clip') rebuilt in place
a = s.index('/* ---------------- Soft clipper ---------------- */'); b = s.index('/* ---------------- Auto Filter ---------------- */')
D = s[a:b]
def drep(old, new):
    global D
    assert D.count(old) == 1, ('device anchor', D.count(old), old[:80])
    D = D.replace(old, new)
D = re.sub(r"function clipF\(a,p\)\{.*?\n", "function clipF(a,p){return mdClF(a,mdClT(p),dbA(p.ceil??-.3))}/* task MD H34: the Clipper's curve (the display and lane E's scope read it) */\n", D, count=1, flags=re.S)
drep("ND('clip',{name:'Soft Clipper',vw:520,grp:['Dynamics','#ff9a3c'],desc:'Oversampled soft clipper with adjustable knee, shape and asymmetry',hint:'Drag the knee dot sideways for threshold · drag the ceiling dot up/down · drag the left dot for asymmetry',",
     "ND('clip',{name:'Clipper',vw:520,grp:['Dynamics','#ff9a3c'],desc:'Cuts peaks at a ceiling, hard or soft, oversampled up to 8x, true peak safe',hint:'Drag the ceiling dot up or down · drag the knee dot sideways for the shape',")
drep(" p:{gain:[0,24,0,'dB'],thr:[-24,0,-6,'dB'],ceil:[-12,0,-.3,'dB'],bias:[-50,50,0,'%'],mix:[0,100,100,'%'],out:[-12,12,0,'dB']},dial:['gain','thr','ceil','bias','mix','out'],lab:{thr:'Threshold',ceil:'Ceiling',bias:'Asymmetry'},init:{shape:'tanh',os:'4x'},",
     " p:{gain:[0,24,0,'dB'],ceil:[-24,0,-.3,'dB'],knee:[0,100,25,'%'],mix:[0,100,100,'%'],out:[-12,12,0,'dB']},dial:['gain','ceil','knee','mix','out'],lab:{gain:'Drive',ceil:'Ceiling',knee:'Shape'},init:{os:'4x',ph:'min',tp:true,match:false,delta:false},/* task MD H34 */")
drep(" sel:[['shape','Shape',[['tanh','Tanh'],['cubic','Cubic'],['sine','Sine'],['atan','Arctan'],['hard','Hard'],['fold','Fold']]],['os','Oversample',[['none','Off'],['2x','2×'],['4x','4×']]]],",
     " sel:[['os','Oversample',[['1x','1x'],['2x','2x'],['4x','4x'],['8x','8x']]],['ph','Filters',[['min','Minimum phase'],['lin','Linear phase']]],['tp','True peak safe',null,'chk'],['match','Gain match',null,'chk'],['delta','Hear what is cut',null,'chk']],")
i = D.index(' pre:mergePre('); j = D.index('\n', i)
D = D[:i] + " pre:mergePre(PRS('Master',[['gentle','Gentle peak trim',mdClP(1,-.3,40,100,'4x','lin')],['mdedm','Loud EDM master',mdClP(4,-.3,20,100,'8x','lin')],['mdpsy','Psytrance master clip',mdClP(5,-.2,10,100,'8x','lin')],['mdprelim','Before the limiter',mdClP(2,-1,30,100,'4x','min')]]),PRS('Drums and bass',[['mdkick','Kick punch',mdClP(6,-1,0,100,'4x','min')],['mdtok','Psy kick tok',mdClP(8,-1,5,100,'8x','min')],['mddrum','Drum group glue',mdClP(4,-1,35,80,'4x','min')],['mdbass','Rolling bass clamp',mdClP(5,-3,60,100,'4x','min')]]),PRS('Leads',[['mdlead','Lead edge',mdClP(7,-2,50,70,'4x','min')]])),/* task MD H34 */" + D[j:]
i = D.index(' node:c=>{const i=c.createGain(),pre=c.createGain(),hp='); j = D.index(' draw:(g,w,h,f,X)=>{')
D = D[:i] + " node:mdClNode,/* task MD H34: the worklet */\n" + D[j:]
drep("const b=p.bias/100*.35;", "const b=0;")
drep("if(X&&X.anI)IND.clip(g,w,h,f,X,{ox,oy,S2,R,sx,sy,b});", "if(X&&X.anI)IND.clip(g,w,h,{id:f.id,type:f.type,p:Object.assign({},p,{thr:toDb(mdClT(p))})},X,{ox,oy,S2,R,sx,sy,b});")
drep("txt(g,p.shape+' · '+p.os,", "txt(g,'shape '+Math.round(p.knee??25)+'% · '+(p.os||'4x')+(p.ph==='lin'?' linear':''),")
i = D.index(' hnd:(p,w,h)=>{'); j = D.index('\n', i)
D = D[:i] + " hnd:(p,w,h)=>{const S2=Math.min(h-12,170),ox=10,oy=6,cx=ox+S2/2,cy=oy+S2/2,R=1.5,sx=v=>cx+v/R*S2/2,sy=v=>cy-v/R*S2/2,T=mdClT(p),C=dbA(p.ceil);return[{x:sx(T),y:sy(T),c:'#ff6b6b',l:'Shape',v:Math.round(p.knee)+'%',drag:(x)=>{const v=Math.max(.01,(x-cx)/(S2/2)*R);p.knee=clamp(Math.round((p.ceil-toDb(v))/.12),0,100)}},{x:sx(R*.97),y:sy(C),c:'#ffd27a',l:'Ceiling',v:p.ceil.toFixed(1)+' dB',drag:(x,y)=>{p.ceil=clamp(toDb(Math.max(.06,(cy-y)/(S2/2)*R)),-24,0)}}]}});" + D[j:]
BLOCK = r"""/* task MD H34 (lane O): the Clipper's main-thread side: the knee start, presets, the node, its delay for delay compensation */
function mdClT(p){return dbA((p.ceil??-.3)-(p.knee??25)*.12)}
function mdClF(u,T,C){const a=u<0?-u:u;let y;if(a<=T)y=a;else{const k=C-T;y=k<1e-9?C:T+k*Math.tanh((a-T)/k)}return u<0?-y:y}
function mdClP(gain,ceil,knee,mix,os,ph){return{gain,ceil,knee,mix,out:0,os,ph,tp:true,match:false,delta:false}}
function mdClSp(p){const o={};for(const k of['gain','ceil','knee','mix','out','os','ph','tp','match','delta'])if(p[k]!==undefined)o[k]=p[k];return o}
function mdClLat(p,sr){p=p||{};const N=p.os==='8x'?8:p.os==='2x'?2:p.os==='1x'?1:4;return(p.ph==='lin'?(N===8?43:N===4?41:N===2?35:0):0)+(p.tp!==false?Math.max(1,Math.min(Math.round(.01*sr),Math.round(.5*sr/1000)))+18:0)}
function mdClNode(c){const x=wk(c,'al-mdclip');x.sp=mdClSp;const pg=c.createGain(),anI=c.createAnalyser(),anO=c.createAnalyser();anI.fftSize=anO.fftSize=1024;x.in.connect(pg);pg.connect(anI);x.out.connect(anO);x.anI=anI;x.anO=anO;
 const s0=x.set;x.set=function(p){pg.gain.value=dbA(p.gain||0)/4;return s0.call(this,p)};x.H=[];x.onmsg=m=>{x.H.push(m);if(x.H.length>260)x.H.shift()};return x}
{const _fl=fxLat;fxLat=function(f,sr){if(f&&f.on&&f.type==='clip')return mdClLat(f.p,sr);return _fl.apply(this,arguments)}}
DVANC.clip={knee:0,ceil:1};
/* lane K's Dual Path Latency stand-in for the Clipper while you play (MX-5): no oversampling and no true-peak stage, so nothing waits */
{const _ds=mxDplStand;mxDplStand=function(type,p){if(type==='clip'&&p)return Object.assign({},p,{os:'1x',tp:false});return _ds.apply(this,arguments)}}
/* the preset library's older clipper presets (threshold, shape, asymmetry) mapped once onto the new knobs: the knee starts at their threshold */
function mdClOld(){const P=typeof FXPRE!=='undefined'&&FXPRE.clip;if(!P)return;for(const k in P){const p=P[k]&&P[k][1];if(!p||p.thr==null)continue;
 p.knee=p.shape==='hard'?0:clamp(Math.round(((p.ceil??-.3)-p.thr)/.12),0,100);if(p.os==='none')p.os='1x';delete p.thr;delete p.shape;delete p.bias}}
{const _fx=fxLib;fxLib=function(){const r=_fx.apply(this,arguments);try{mdClOld()}catch(e){}return r}}
"""
s = s[:a] + BLOCK + D + s[b:]
open(F, 'w', encoding='utf-8').write(s)
print('md_h34: applied')
