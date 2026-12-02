#!/usr/bin/env python3
"""Task MD H33 step 2 (lane O, prefix md): the Transient Shaper's display, display first in the app's own look.
Built on step 1 (md_h33.py). No sound changes: the worklet only also reports the peak of the fast follower and the largest
detection value of each 512-sample block (for the picture). The picture:
  left, scrolling (about 2.8 s): the incoming envelope (fast follower, filled) and the slow follower (dashed) on a -60..0 dB scale,
  each detected hit as a hairline with a small marker, the gain applied (lowest to highest per block, +-12 dB) under it;
  right: one hit through the device's own law (Attack, Sustain, Attack time, Release time, Speed, Sensitivity, Look-ahead, Mix),
  computed once per setting (cached), with dots for Attack, Sustain, Attack time and Release time.
Theme: the display token LOOK.tm.display, INS.look() greys and amber units, hairlines one device pixel. Nothing extra runs while idle.
Re-runnable on a fresh index.html:  python3 tools/engine-lab/md/md_h33b.py [index.html]"""
import sys
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(F, encoding='utf-8').read()
MARK = '/* ==MDH33B== */'
if MARK in s:
    print('md_h33b: already applied'); sys.exit(0)
assert '/* ==MDH33== */' in s, 'md_h33.py (step 1) first'
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, ('anchor count', n, old[:90])
    s = s.replace(old, new)

# 1. the worklet reports the block's peak fast follower (pf) and largest detection (dm); the audio path is untouched
rep("this.D=new Float64Array(this.N*8);this.w=0;", "this.D=new Float64Array(this.N*8);this.pf=0;this.dm=-99;this.w=0;")
rep("mg=this.mg,mx=this.mx;\n  for(let i=0;i<n;i++){", "mg=this.mg,mx=this.mx,pf=this.pf,dm=this.dm;\n  for(let i=0;i<n;i++){")
rep("let df=(lg(f)-ls)*sens,t=df>0?a*df*.9:su*(-df)*.5;", "let df=(lg(f)-ls)*sens,t=df>0?a*df*.9:su*(-df)*.5;if(f>pf)pf=f;if(df>dm)dm=df;")
rep("this.mg=mg;this.mx=mx;\n", "this.mg=mg;this.mx=mx;this.pf=pf;this.dm=dm;\n")
rep("this.port.postMessage({f:this.f,s:this.s,g:this.g,lo:this.mg,hi:this.mx});this.mg=1;this.mx=1}",
    "this.port.postMessage({f:this.f,s:this.s,g:this.g,lo:this.mg,hi:this.mx,pf:this.pf,dm:this.dm});this.mg=1;this.mx=1;this.pf=0;this.dm=-99}")

BLOCK = MARK + r"""
/* task MD H33 step 2 (lane O): the Transient Shaper's display (display first, the app's own look). MDTR.strip is step 3's band strip. */
const MDTR={hit:new Map(),N:120,strip:null,thr:3};
function mdTrGeo(w,h,p){const T=18,band=!!(MDTR.strip&&p&&(p.bands||(p.focus&&p.focus!=='full'))),B=h-(band?44:16),PW=Math.max(120,w-150),M=T+Math.round((B-T)*.58),sx=PW+14,sw=Math.max(40,w-sx-10),sy=T+4,sh=h-16-sy;
  return{T,B,PW,M,GT:M+8,sx,sw,sy,sh,band,SY:B+24,SH:14}}
const mdTrDbv=v=>20*Math.log10(Math.max(1e-6,v));
/* one hit through the same law as the worklet (8 kHz, 1 s), on a square-root time axis, drawn from -40 to +15 dB; cached per setting */
function mdTrHit(p){const key=[p.attack,p.sustain,p.atime,p.rtime,p.speed,p.sens,p.look,p.mix].join('|');let r=MDTR.hit.get(key);if(r)return r;
  const sr=8000,n=8000,N=MDTR.N,sp=Math.max(.2,+p.speed||1),sens=.5+(p.sens??50)/100,At=(+p.attack||0)/100,St=(+p.sustain||0)/100,Mt=clamp((p.mix??100)/100,0,1),
   ta=Math.max(.5,+p.atime||12)/sp,tr=Math.max(5,+p.rtime||140)/sp,fa=1-Math.exp(-1/(.0008*sr/sp)),fr=1-Math.exp(-1/(tr/7*.001*sr)),sa=1-Math.exp(-1/(ta*.001*sr)),sr2=1-Math.exp(-1/(tr*.001*sr)),gc=1-Math.exp(-1/(.0006*sr)),
   La=Math.min(5,Math.max(0,p.look==null?2:+p.look||0))/1000,env=t=>{t-=.004;return t<0?0:t<.002?t/.002:Math.exp(-(t-.002)/.12)},inp=new Float32Array(N+1),out=new Float32Array(N+1);
  let f=0,s=0,g=1,k=0;
  for(let i=0;i<n&&k<=N;i++){const t=i/sr,det=env(t);f+=(det>f?fa:fr)*(det-f);s+=(det>s?sa:sr2)*(det-s);const ls=mdTrDbv(s);let df=(mdTrDbv(f)-ls)*sens,q=df>0?At*df*.9:St*(-df)*.5;const fl=(ls+80)/6;if(fl<1)q*=fl>0?fl:0;
   q=q>18?18:q<-18?-18:q;g+=(Math.pow(10,q/20)-g)*gc;while(k<=N&&Math.round((k/N)*(k/N)*(n-1))<=i){const d=env(t-La);inp[k]=d;out[k]=d+(d*g-d)*Mt;k++}}
  r={inp,out};if(MDTR.hit.size>64)MDTR.hit.clear();MDTR.hit.set(key,r);return r}
const mdTrTx=(G,ms)=>G.sx+G.sw*Math.sqrt(clamp(ms,0,1000)/1000);
function mdTrDraw(g,w,h,f,X){const p=f.p,L=INS.look(),hr=1/INS.dpr(g),G=mdTrGeo(w,h,p),{T,B,PW,M,GT,sx,sw,sy,sh}=G,H=(X&&X.H)||[],n=H.length,OR='#ff9a3c',CY='#4cc9f0',mid=(GT+B)/2,sc=(B-GT)/2/12,
   Ye=v=>T+(1-clamp((mdTrDbv(v)+60)/60,0,1))*(M-T),Yg=v=>mid-clamp(mdTrDbv(v),-12,12)*sc,dx=PW/260,x0=PW-n*dx,HL=(y,a,b,c)=>{const yy=INS.px(g,y);g.strokeStyle=c;g.beginPath();g.moveTo(a,yy);g.lineTo(b,yy);g.stroke()};
  vbg(g,w,h,(LOOK.tm&&LOOK.tm.display)||'#07080c');g.lineWidth=hr;g.font='7px '+L.mono;g.textBaseline='top';g.textAlign='left';
  /* scales: input -60..0 dB, gain +-12 dB */
  for(const db of[0,-12,-24,-36,-48])HL(T+(-db/60)*(M-T),0,PW,db?L.gMid:L.gMaj);
  for(const db of[12,6,0,-6,-12])HL(mid-db*sc,0,PW,db?L.gMid:L.gMaj);
  if(n>1){/* incoming envelope (peak of the fast follower per block), the slow follower dashed */
   g.beginPath();g.moveTo(x0,M);for(let i=0;i<n;i++)g.lineTo(x0+i*dx,Ye(H[i].pf??H[i].f));g.lineTo(x0+(n-1)*dx,M);g.closePath();g.fillStyle='rgba(76,201,240,.15)';g.fill();
   g.beginPath();for(let i=0;i<n;i++){const y=Ye(H[i].pf??H[i].f);i?g.lineTo(x0+i*dx,y):g.moveTo(x0,y)}g.strokeStyle=CY;g.lineWidth=1;g.stroke();
   g.beginPath();for(let i=0;i<n;i++){const y=Ye(H[i].s);i?g.lineTo(x0+i*dx,y):g.moveTo(x0,y)}g.strokeStyle=L.lab;g.lineWidth=hr;g.setLineDash([3,2]);g.stroke();g.setLineDash([]);
   /* detected hits: the detection rises past 3 dB */
   const hx=[];for(let i=1;i<n;i++){const a=H[i].dm,b=H[i-1].dm;if(a!=null&&a>MDTR.thr&&!(b>MDTR.thr))hx.push(INS.px(g,x0+i*dx))}
   g.strokeStyle='rgba(255,154,60,.45)';g.lineWidth=hr;g.beginPath();for(const x of hx){g.moveTo(x,T);g.lineTo(x,B)}g.stroke();g.fillStyle=OR;for(const x of hx){g.beginPath();g.moveTo(x-3,T);g.lineTo(x+3,T);g.lineTo(x,T+4);g.fill()}
   /* gain applied: lowest to highest of each block, the end value as a line */
   g.beginPath();for(let i=0;i<n;i++)g.lineTo(x0+i*dx,Yg(H[i].hi??H[i].g));for(let i=n-1;i>=0;i--)g.lineTo(x0+i*dx,Yg(H[i].lo??H[i].g));g.closePath();g.fillStyle='rgba(255,154,60,.3)';g.fill();
   g.beginPath();for(let i=0;i<n;i++){const y=Yg(H[i].g);i?g.lineTo(x0+i*dx,y):g.moveTo(x0,y)}g.strokeStyle=OR;g.lineWidth=1.25;g.stroke()}
  else{g.fillStyle=L.mut;g.textAlign='center';g.font='8px '+L.mono;g.fillText('MOVES WHILE SOUND PASSES',PW/2,(T+M)/2-4);g.textAlign='left';g.font='7px '+L.mono}
  g.lineWidth=hr;g.textBaseline='top';g.font='7px '+L.mono;g.fillStyle=L.mut;for(const db of[0,-12,-24,-36,-48])g.fillText(db?String(db):'0',3,T+(-db/60)*(M-T)+1);
  for(const db of[12,0,-12]){const y=mid-db*sc;g.fillText(db>0?'+'+db:String(db),3,db<0?y-8:y+1)}
  /* header: legend and the gain now (value in ink, unit in amber) */
  g.textBaseline='middle';const lg=[['INPUT',CY],['HITS',OR],['GAIN',OR]];let lx=Math.max(140,PW-250);for(const[t,c]of lg){g.fillStyle=c;g.fillRect(lx,8,6,hr*2);g.fillStyle=L.lab;g.fillText(t,lx+9,9);lx+=g.measureText(t).width+22}
  {const last=H[n-1],gd=last?mdTrDbv(last.g):0,[v,u]=INS.parts(gd,'dB',{d:1,plus:true});g.font='600 11px '+L.mono;g.textAlign='right';const uw=(g.font='8px '+L.mono,g.measureText(u).width);g.fillStyle=L.unit;g.fillText(u,PW-4,9);g.font='600 11px '+L.mono;g.fillStyle=L.ink;g.fillText(v,PW-7-uw,9);g.textAlign='left'}
  g.font='7px '+L.mono;
  /* one hit through the device */
  g.strokeStyle=L.gMid;g.lineWidth=hr;g.strokeRect(INS.px(g,sx),INS.px(g,sy),Math.round(sw),Math.round(sh));
  for(const ms of[10,100,500]){const x=INS.px(g,mdTrTx(G,ms));g.beginPath();g.moveTo(x,sy);g.lineTo(x,sy+sh);g.stroke();g.fillStyle=L.mut;g.textBaseline='top';g.fillText(ms<1000?ms+'':'',x+2,sy+sh+3)}
  g.fillStyle=L.unit;g.fillText('MS',sx+sw-12,sy+sh+3);g.fillStyle=L.lab;g.textBaseline='middle';g.fillText('ONE HIT',sx,9);
  {const R=mdTrHit(p),N=MDTR.N,Yh=v=>sy+sh-2-clamp((mdTrDbv(v)+40)/55,0,1)*(sh-4),line=(A,c,lw)=>{g.beginPath();for(let k=0;k<=N;k++){const x=sx+sw*k/N,y=Yh(A[k]);k?g.lineTo(x,y):g.moveTo(x,y)}g.strokeStyle=c;g.lineWidth=lw;g.stroke()};
   g.lineWidth=hr;HL(Yh(1),sx,sx+sw,L.gMaj);g.fillStyle=L.mut;g.textBaseline='top';g.fillText('0',sx+sw-8,Yh(1)+1);line(R.inp,L.lab,hr);line(R.out,OR,1.6)}
  /* the times as text in the corner */
  g.textBaseline='top';INS.corner(g,'ATK '+INS.num(+p.atime||12,0)+' MS  REL '+INS.num(+p.rtime||140,0)+' MS  LOOK '+INS.num(p.look==null?2:+p.look,1)+' MS'+((p.mix??100)<100?'  MIX '+Math.round(p.mix)+'%':'')+(p.clip?'  CLIP':''),3,B+3);
  if(G.band)MDTR.strip(g,w,h,p,G,L,hr)}
function mdTrHnd(p,w,h){const G=mdTrGeo(w,h,p),{sx,sw,sy,sh}=G,pc=v=>(v>0?'+':'')+Math.round(v)+'%',ms=v=>Math.round(v)+' ms',Y=a=>sy+sh*(1-(.5+a/200));
  const o=[{x:sx+sw*.05,y:Y(p.attack),c:'#ff9a3c',l:'Attack',v:pc(p.attack),drag:(x,y)=>{p.attack=clamp(Math.round((1-(y-sy)/sh-.5)*200/5)*5,-100,100)}},
   {x:sx+sw*.8,y:Y(p.sustain),c:'#4cc9f0',l:'Sustain',v:pc(p.sustain),drag:(x,y)=>{p.sustain=clamp(Math.round((1-(y-sy)/sh-.5)*200/5)*5,-100,100)}},
   {x:mdTrTx(G,+p.atime||12),y:sy+sh-10,c:'#fff',l:'Attack time',v:ms(+p.atime||12),sm:1,drag:(x)=>{const t=Math.pow(clamp((x-sx)/sw,0,1),2)*1000;p.atime=clamp(Math.round(t),1,60)}},
   {x:mdTrTx(G,+p.rtime||140),y:sy+sh-10,c:'#fff',l:'Release time',v:ms(+p.rtime||140),sm:1,drag:(x)=>{const t=Math.pow(clamp((x-sx)/sw,0,1),2)*1000;p.rtime=clamp(Math.round(t/5)*5,20,1000)}}];
  if(G.band&&MDTR.stripH)o.push(...MDTR.stripH(p,w,h,G));return o}
/* the picture moves only while sound passes: silent blocks after a silent block are not added */
{const _n=NDN.trans;NDN.trans=function(c,t){const x=_n.apply(this,arguments);if(x&&x.H){const q=v=>v&&(v.pf??v.f)>1e-5;x.onmsg=m=>{const H=x.H;if(!q(m)&&H.length&&!q(H[H.length-1]))return;H.push(m);if(H.length>260)H.shift()}}return x}}
VIZX.trans=mdTrDraw;HND.trans=mdTrHnd;
vizHelp.trans='Drag the orange dot for the attack, the blue dot for the sustain, the small dots for Attack time and Release time; the picture moves while sound passes';
DVANC.trans=Object.assign(DVANC.trans||{},{atime:2,rtime:3});
DVSTART.trans={open:true};/* devices-display-first section 11: more than eight controls start with the rail open (a device already in a project keeps its state) */
DVTXT.trans={skip:[],clear:(w,h,p)=>{const G=mdTrGeo(w,h,p||{});return[[0,0,G.PW,18],[G.sx,0,G.sw,18],[0,G.B,G.PW,14],[G.sx,G.sy+G.sh,G.sw,14]]}};
"""
assert '—' not in BLOCK
rep("\n/* ---------------- De-esser ---------------- */", "\n" + BLOCK + "/* ---------------- De-esser ---------------- */")
open(F, 'w', encoding='utf-8').write(s)
print('md_h33b: applied')
