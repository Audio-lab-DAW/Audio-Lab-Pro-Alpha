#!/usr/bin/env python3
"""Task MD H33 step 1 (lane O, prefix md): the transient shaper's new core.
The app already has a Transient Shaper (fx 'trans', worklet 'al-trans' inside WLSRC: Attack, Sustain, Speed, Out). H33 replaces its
processor (same name, same class name Trn so the bundle's denormal guard still covers it) instead of adding a second device:
Attack time, Release time, Sensitivity that works, look-ahead reported as latency, three bands with two 24 dB crossovers and a Focus
(which band the detection listens to), Mix, output with an optional soft clip, every amount gliding over about 6 ms.
With the old settings (Speed, Attack, Sustain, Out) the envelopes and the gain law are the old ones.
Re-runnable on a fresh index.html:  python3 tools/engine-lab/md/md_h33.py [index.html]"""
import sys, json
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(F, encoding='utf-8').read()
MARK = '/* ==MDH33== */'
if MARK in s:
    print('md_h33: already applied'); sys.exit(0)
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, ('anchor count', n, old[:90])
    s = s.replace(old, new)

WL = r"""/* ---------- transient shaper (task MD H33, lane O; replaces the first one) ----------
   Two level followers on the detection signal. Fast: 0.8 ms up, Release time / 7 down. Slow: Attack time up, Release time down.
   Speed divides all of them. Their difference in dB does not depend on the level: above zero is the attack of a hit, below zero its tail.
   Gain = Attack x difference x 0.9 on the attack, Sustain x -difference x 0.5 on the tail (difference x Sensitivity, 50 % = 1),
   at most 18 dB either way, faded out between -74 and -80 dB, smoothed over 0.6 ms.
   Look-ahead: the audio waits Look ms (0 to 5), the detection does not; the wait is reported to delay compensation (fxLat).
   Bands: 24 dB crossovers (two Butterworth sections) at X1 and X2; the low band passes an all-pass at X2 so the three add up flat;
   only the ticked bands are shaped. Focus: the band the detection listens to (full, low, mid, high).
   Then Mix (the dry signal waits too), Output, optional soft clip (knee at -2 dB, never above 0 dBFS).
   Every amount glides (time constant 1.5 ms, settled in about 7 ms), crossovers per block over about 10 ms. */
const mdTrBq=(f,sr,hp)=>{const w=Math.tan(Math.PI*Math.min(f,sr*.45)/sr),r=Math.SQRT2,n=1/(1+r*w+w*w),a1=2*(w*w-1)*n,a2=(1-r*w+w*w)*n;return hp?[n,-2*n,n,a1,a2]:[w*w*n,2*w*w*n,w*w*n,a1,a2]};
const mdTrLr=(c,S,o,x)=>{let y=c[0]*x+S[o];S[o]=c[1]*x-c[3]*y+S[o+1];S[o+1]=c[2]*x-c[4]*y;const z=c[0]*y+S[o+2];S[o+2]=c[1]*y-c[3]*z+S[o+3];S[o+3]=c[2]*y-c[4]*z;return z};
const mdTrSc=x=>{const a=x<0?-x:x;if(a<=.8)return x;const y=.8+.2*Math.tanh((a-.8)/.2);return x<0?-y:y};
const MDTR_FO={full:0,low:1,mid:2,high:3};
class Trn extends B{constructor(o){super(o);this.f=0;this.s=0;this.g=1;this.c=0;this.mg=1;this.mx=1;this.S=new Float64Array(48);this.Q=new Float64Array(6);
  this.N=Math.ceil(.0055*sampleRate)+2;this.D=new Float64Array(this.N*8);this.w=0;this.u=0;this.f1=0;this.f2=0;this.C=null}
 sp3(x,o,j){const S=this.S,C=this.C,Q=this.Q,lo=mdTrLr(C[0],S,o,x),hi=mdTrLr(C[1],S,o+4,x);Q[j]=mdTrLr(C[2],S,o+16,lo)+mdTrLr(C[3],S,o+20,lo);Q[j+1]=mdTrLr(C[2],S,o+8,hi);Q[j+2]=mdTrLr(C[3],S,o+12,hi)}
 process(I,O){const x=io(I,O);if(!x)return true;const[L,R,oL,oR,n]=x,p=this.p,sr=sampleRate,sp=Math.max(.2,+p.speed||1),sens=.5+(p.sens??50)/100,
   At=(+p.attack||0)/100,St=(+p.sustain||0)/100,Gt=dB(+p.out||0),Mt=Math.max(0,Math.min(1,(p.mix??100)/100)),ta=Math.max(.5,+p.atime||12)/sp,tr=Math.max(5,+p.rtime||140)/sp,
   fa=1-Math.exp(-1/(.0008*sr/sp)),fr=1-Math.exp(-1/(tr/7*.001*sr)),sa=1-Math.exp(-1/(ta*.001*sr)),sr2=1-Math.exp(-1/(tr*.001*sr)),gc=1-Math.exp(-1/(.0006*sr)),ks=1-Math.exp(-1/(.0015*sr)),
   bands=!!p.bands,fo=MDTR_FO[p.focus]||0,split=bands||fo>0,clip=!!p.clip,N=this.N,La=Math.min(N-1,Math.max(0,Math.round(Math.min(5,p.look==null?2:+p.look||0)*sr/1000))),
   T0=p.bl===false?0:1,T1=p.bm===false?0:1,T2=p.bh===false?0:1,X1=Math.max(30,Math.min(1200,+p.x1||150)),X2=Math.max(X1*1.5,Math.min(14000,+p.x2||2500));
  if(!this.u){this.u=1;this.a=At;this.su=St;this.go=Gt;this.m=Mt;this.w0=T0;this.w1=T1;this.w2=T2;this.f1=X1;this.f2=X2;this.C=null}
  if(split){const kb=1-Math.exp(-n/(.003*sr));let ch=!this.C;for(const[k,t]of[['f1',X1],['f2',X2]]){const v=this[k];if(v!==t){this[k]=Math.abs(t-v)<t*1e-4?t:v+(t-v)*kb;ch=true}}
   if(ch)this.C=[mdTrBq(this.f1,sr,0),mdTrBq(this.f1,sr,1),mdTrBq(this.f2,sr,0),mdTrBq(this.f2,sr,1)]}
  const D=this.D,Q=this.Q;let w=this.w,f=this.f,s=this.s,g=this.g,a=this.a,su=this.su,go=this.go,m=this.m,w0=this.w0,w1=this.w1,w2=this.w2,mg=this.mg,mx=this.mx;
  for(let i=0;i<n;i++){a+=(At-a)*ks;su+=(St-su)*ks;go+=(Gt-go)*ks;m+=(Mt-m)*ks;w0+=(T0-w0)*ks;w1+=(T1-w1)*ks;w2+=(T2-w2)*ks;
   const xl=L[i],xr=R[i],o=w*8;D[o]=xl;D[o+1]=xr;let det;
   if(split){this.sp3(xl,0,0);this.sp3(xr,24,3);D[o+2]=Q[0];D[o+3]=Q[1];D[o+4]=Q[2];D[o+5]=Q[3];D[o+6]=Q[4];D[o+7]=Q[5];
    if(fo){const u=Q[fo-1],v=Q[fo+2];det=Math.max(u<0?-u:u,v<0?-v:v)}else det=Math.max(Math.abs(xl),Math.abs(xr))}else det=Math.max(Math.abs(xl),Math.abs(xr));
   f+=(det>f?fa:fr)*(det-f);s+=(det>s?sa:sr2)*(det-s);const ls=lg(s);let df=(lg(f)-ls)*sens,t=df>0?a*df*.9:su*(-df)*.5;const fl=(ls+80)/6;if(fl<1)t*=fl>0?fl:0;
   t=t>18?18:t<-18?-18:t;g+=(dB(t)-g)*gc;
   const r=(w>=La?w-La:w-La+N)*8;let dl,dr,yl,yr;
   if(bands){const g0=1+w0*(g-1),g1=1+w1*(g-1),g2=1+w2*(g-1);dl=D[r+2]+D[r+3]+D[r+4];dr=D[r+5]+D[r+6]+D[r+7];yl=D[r+2]*g0+D[r+3]*g1+D[r+4]*g2;yr=D[r+5]*g0+D[r+6]*g1+D[r+7]*g2}
   else{dl=D[r];dr=D[r+1];yl=dl*g;yr=dr*g}
   yl=(dl+(yl-dl)*m)*go;yr=(dr+(yr-dr)*m)*go;if(clip){yl=mdTrSc(yl);yr=mdTrSc(yr)}oL[i]=yl;oR[i]=yr;w=w+1===N?0:w+1;if(g<mg)mg=g;if(g>mx)mx=g}
  this.w=w;this.f=f;this.s=s;this.g=g;this.a=a;this.su=su;this.go=go;this.m=m;this.w0=w0;this.w1=w1;this.w2=w2;this.mg=mg;this.mx=mx;
  this.c+=n;if(this.c>=512){this.c=0;this.port.postMessage({f:this.f,s:this.s,g:this.g,lo:this.mg,hi:this.mx});this.mg=1;this.mx=1}return true}}
registerProcessor('al-trans',Trn);
"""
assert '`' not in WL and '${' not in WL

# 1. the new processor replaces the old one inside the worklet bundle (the bundle still names the class Trn for its denormal guard)
i = s.index('const WLSRC="') + len('const WLSRC='); j = s.index('\n', i)
d = json.loads(s[i:j].rstrip(';'))
a = d.index('/* ---------- transient shaper ---------- */')
b = d.index("registerProcessor('al-trans',Trn);\n") + len("registerProcessor('al-trans',Trn);\n")
enc = json.dumps(d[a:b], ensure_ascii=False)[1:-1]
rep(enc, '"+MDTR_WL+"')
rep('\nconst WLSRC="', '\n' + MARK + '\n/* task MD H33 (lane O): the transient shaper worklet, spliced into WLSRC below in place of the first one */\nconst MDTR_WL=String.raw`' + WL + '`;\nconst WLSRC="')

# 2. the device: new settings, the node passes them on, latency for delay compensation
rep("const trp=(att,sus,spd,sens,out)=>({attack:att,sustain:sus,speed:spd||1,sens:sens??50,out:out||0});",
    "const trp=(att,sus,spd,sens,out)=>({attack:att,sustain:sus,speed:spd||1,sens:sens??50,out:out||0,atime:12,rtime:140,look:2,mix:100,clip:false,bands:false,x1:150,x2:2500,bl:true,bm:true,bh:true,focus:'full'});/* task MD H33: the new settings at their neutral values */")
rep(" p:{attack:[-100,100,0,'%'],sustain:[-100,100,0,'%'],speed:[.5,2,1,'x'],sens:[0,100,50,'%'],out:[-12,12,0,'dB']},dial:['attack','sustain','speed','out'],lab:{speed:'Speed'},init:{},",
    " p:{attack:[-100,100,0,'%'],sustain:[-100,100,0,'%'],speed:[.5,2,1,'x'],sens:[0,100,50,'%'],out:[-12,12,0,'dB'],atime:[1,60,12,'ms'],rtime:[20,1000,140,'ms'],look:[0,5,2,'ms'],mix:[0,100,100,'%'],x1:[40,1000,150,'Hz'],x2:[600,12000,2500,'Hz']},dial:['attack','sustain','atime','rtime','look','mix','out'],lab:{speed:'Speed',sens:'Sensitivity',atime:'Attack time',rtime:'Release time',look:'Look-ahead',x1:'Low / mid',x2:'Mid / high'},init:{clip:false,bands:false,bl:true,bm:true,bh:true,focus:'full'},\n sel:[['focus','Detect from',[['full','Full range'],['low','Low band'],['mid','Mid band'],['high','High band']]],['bands','Split into bands',null,'chk'],['clip','Soft clip',null,'chk']],/* task MD H33 */")
rep("node:c=>{const x=wk(c,'al-trans');x.sp=p=>({attack:p.attack,sustain:p.sustain,speed:p.speed,sens:p.sens,out:p.out});",
    "node:c=>{const x=wk(c,'al-trans');x.sp=mdTrSp;")
BLOCK = r"""
/* task MD H33 (lane O): what the transient shaper's worklet gets; its look-ahead for delay compensation */
function mdTrSp(p){const o={};for(const k of['attack','sustain','speed','sens','out','atime','rtime','look','mix','clip','bands','x1','x2','bl','bm','bh','focus'])if(p[k]!==undefined)o[k]=p[k];return o}
function mdTrLat(p,sr){const l=p&&p.look;return Math.round(Math.min(5,Math.max(0,l==null?2:+l||0))*sr/1000)}
{const _fl=fxLat;fxLat=function(f,sr){if(f&&f.on&&f.type==='trans')return mdTrLat(f.p,sr);return _fl.apply(this,arguments)}}
"""
rep("\n/* ---------------- De-esser ---------------- */", BLOCK + "/* ---------------- De-esser ---------------- */")
open(F, 'w', encoding='utf-8').write(s)
print('md_h33: applied')
