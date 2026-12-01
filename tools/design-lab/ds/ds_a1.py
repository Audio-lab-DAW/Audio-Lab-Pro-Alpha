#!/usr/bin/env python3
"""Task DS-A1 (lane A, design round 2 AG2 with GL1, picks L5 R3 P1 S0 T2 Z2): one shared grid function for the arrangement and the piano roll
(levels fade over one octave of spacing, no pop), bar bands (1, 4, 16 bars cross-faded) with hairline beats and 4-bar lines, the dual ruler
(bars on the top edge, min:sec in 1-2-5 steps on the bottom edge), engraved track separators, a crisp 2 or 3 device pixel playhead by default,
and Auto snap = the finest line you see. Nothing draws per frame: all of it is in the cached picture.
   python3 tools/design-lab/ds/ds_a1.py index.html"""
import sys
F = sys.argv[1]; s = open(F, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)

# 1. token: the L5 strengths (added, nothing else of LOOK changes)
rep("  gr:{phrase:.30,bar:.16,beat:.08,six:.04,row:.028},",
    "  gr:{phrase:.30,bar:.16,beat:.08,six:.04,row:.028},\n  /* task DS-A1 (L5): 4-bar hairline, beat, sixteenth and the bar band (alpha of white, times Grid brightness and the theme's factor) */\n  gl:{phrase:.22,beat:.092,six:.053,band:.05},")

# 2. the shared grid functions (before drawArr)
FUNCS = r"""/* ==DSA1-js== task DS-A1 (lane A, L5 R3 Z2): the shared grid. dsA1Fade: a level of lines fades in over one octave of spacing (8 to 16 px), never pops. */
function dsA1Fade(sp){const t=Math.max(0,Math.min(1,Math.log2(Math.max(sp,1e-3)/8)));return t*t*(3-2*t)}
/* the line step Auto snap uses: the finest level that is at least half faded in (you snap to what you see); beats, as Math.round(v/q)*q */
function dsA1Snap(){const p=V.ppb,sub=UI.subTicks!==false;if(sub&&dsA1Fade(p*.25)>=.5)return .25;if(dsA1Fade(p*.5)>=.5)return .5;if(dsA1Fade(p)>=.5)return 1;return 4}
/* bar bands: alternate groups of 1, 4, 16, 64 bars, each level cross-faded with the finer one. o: {b0,b1,ppb,x(beat)->px,bi(beat)->bar,bs(bar)->beat,y,h,dpr,rgb,a} */
function dsA1Bands(g,o){const N=[1,4,16,64,256,1024],fin=N.map(n=>dsA1Fade(n*4*o.ppb/3));
  for(let q=0;q<N.length;q++){const wt=fin[q]*(1-(q?fin[q-1]:0));if(wt<.01)continue;const n=N[q];g.fillStyle='rgba('+o.rgb+','+Math.min(1,o.a*wt).toFixed(4)+')';
    let k=Math.max(0,Math.floor(o.bi(Math.max(0,o.b0))/n));if(!(k&1))k++;for(let c=0;c<6000;k+=2,c++){const b0=o.bs(k*n);if(b0>o.b1)break;const x0=Math.round(o.x(b0)*o.dpr)/o.dpr,x1=Math.round(o.x(o.bs((k+1)*n))*o.dpr)/o.dpr;g.fillRect(x0,o.y,x1-x0,o.h)}}}
/* the lines: 4-bar (and coarser) hairlines, beat hairlines, eighths and sixteenths, each × the fade of its own spacing. o adds: hp, ph, bar (alpha of a plain bar start), beat, six, sub, flat */
function dsA1Lines(g,o){const rgb=o.rgb,f1=dsA1Fade(o.ppb),f2=dsA1Fade(o.ppb*.5),f3=o.sub?dsA1Fade(o.ppb*.25):0,bp=4*o.ppb,fb=dsA1Fade(bp);
  const ln=(b,a)=>{if(a<.004)return;g.fillStyle='rgba('+rgb+','+Math.min(1,a).toFixed(4)+')';g.fillRect(Math.round(o.x(b)*o.dpr)/o.dpr,o.y,o.hp,o.h)};
  const nOf=i=>i%256===0?256:i%64===0?64:i%16===0?16:i%4===0?4:0;
  if(f1>.01){const st=f3>.01?.25:f2>.01?.5:1;
    for(let b=Math.floor(o.b0/st)*st;b<=o.b1;b+=st){const bar=o.flat?Math.abs(b/4-Math.round(b/4))<1e-6:isBarB(b);
      if(bar){const i=o.flat?Math.round(b/4):barPos(b+1e-6).bar,n=nOf(i);ln(b,n?o.ph*dsA1Fade(n*bp):o.bar*f1)}
      else if(Math.abs(b-Math.round(b))<1e-6)ln(b,o.beat*f1);else if(Math.abs(b*2-Math.round(b*2))<1e-6)ln(b,o.six*1.3*f2);else ln(b,o.six*f3)}}
  else{let sB=1;while(sB<16384&&dsA1Fade(sB*bp)<=.01)sB=sB<4?4:sB*4;
    let i=o.flat?Math.floor(Math.max(0,o.b0)/4/sB)*sB:Math.floor(o.bi(Math.max(0,o.b0))/sB)*sB;
    for(let c=0;c<8000;c++,i+=sB){const b=o.bs(i);if(b>o.b1)break;const n=nOf(i);ln(b,n?o.ph*dsA1Fade(n*bp):o.bar*fb)}}}
/* the dual ruler (R3): bars on the top edge (ticks 9, beats 6, sixteenths 3.5 px), min:sec in 1-2-5 steps on the bottom edge */
function dsA1Ruler(g,w,b0,b1){const hp=1/DPX,ppb=V.ppb,bp=4*ppb,ink=TH.rulerLine,txt=TH.rulerTxt,tk=(x,y,hh,a)=>{if(a<.01)return;g.globalAlpha=a;g.fillRect(Math.round(x*DPX)/DPX,y,hp,hh)};
  g.fillStyle=ink;{const f1=dsA1Fade(ppb),f2=dsA1Fade(ppb*.5),f3=UI.subTicks!==false?dsA1Fade(ppb*.25):0;
    if(f1>.01){const st=f3>.01?.25:f2>.01?.5:1;for(let b=Math.floor(Math.max(0,b0)/st)*st;b<=b1;b+=st){const x=X0+(b-V.x)*ppb,bar=sigFlat()?Math.abs(b/4-Math.round(b/4))<1e-6:isBarB(b);if(bar)continue;if(Math.abs(b-Math.round(b))<1e-6)tk(x,TY,6,f1);else if(Math.abs(b*2-Math.round(b*2))<1e-6)tk(x,TY,4.5,f2);else tk(x,TY,3.5,f3)}}
    g.globalAlpha=1}
  let lb=1;while(lb*bp<44)lb*=2;g.font='10px Inter,system-ui,sans-serif';g.textBaseline='alphabetic';
  const flat=sigFlat();let i=flat?Math.max(0,Math.floor(b0/4/(lb>1?lb/2:1))*(lb>1?lb/2:1)):Math.max(0,Math.floor(barPos(Math.max(0,b0)).bar/(lb>1?lb/2:1))*(lb>1?lb/2:1));const hs=lb>1?lb/2:1;
  for(let c=0;c<6000;c++,i+=hs){const bb=flat?i*4:barStart(i);if(bb>b1)break;const x=X0+(bb-V.x)*ppb,full=i%lb===0,a=full?1:Math.max(0,Math.min(1,(hs*bp-28)/16));if(a<.02)continue;
    g.fillStyle=ink;g.globalAlpha=a;g.fillRect(Math.round(x*DPX)/DPX,TY,hp,9);g.fillStyle=txt;g.fillText(i+1,x+4,TY+10);g.globalAlpha=1}
  if(ppb>=46){g.fillStyle=txt;g.globalAlpha=.55;g.font='9px Inter,system-ui,sans-serif';const a=Math.max(0,Math.floor(b0));for(let b=a;b<=b1;b++){if(flat?b%4===0:isBarB(b))continue;const x=X0+(b-V.x)*ppb,P=flat?null:barPos(b+1e-6);g.fillText(flat?(Math.floor(b/4)+1)+'.'+(b%4+1):(P.bar+1)+'.'+(Math.floor(P.inBar/(4/P.sig.d))+1),x+3,TY+10)}g.globalAlpha=1}
  /* bottom edge: minutes and seconds */
  {const s0=secOf(Math.max(0,b0)),s1=secOf(Math.max(b1,b0+.01)),pps=Math.max(1e-6,(Math.max(b1,b0+.01)-Math.max(0,b0))*ppb/Math.max(1e-6,s1-s0));
    const L=[[.1,.02],[.2,.05],[.5,.1],[1,.2],[2,.5],[5,1],[10,2],[15,5],[30,5],[60,10],[120,30],[300,60],[600,120],[1200,300],[1800,300],[3600,600]];let q=L[L.length-1];for(const e of L)if(e[0]*pps>=56){q=e;break}
    const step=q[0],mn=q[1],ratio=Math.round(step/mn),fm=dsA1Fade(mn*pps),by=TY+RUL;g.fillStyle=ink;g.font='9px ui-monospace,Menlo,Consolas,monospace';
    for(let m=Math.max(0,Math.ceil(s0/mn-1e-9)),c=0;c<1200;m++,c++){const t=m*mn;if(t>s1)break;const x=X0+(beatOf(t)-V.x)*ppb,major=m%ratio===0;
      g.fillStyle=ink;if(major)tk(x,by-5,5,1);else tk(x,by-3,3,fm);g.globalAlpha=1;
      if(major){const sec=Math.round(t*10)/10,h=Math.floor(sec/3600),mi=Math.floor(sec/60)%60,sc=sec%60,fr=step<1,str=(h?h+':'+String(mi).padStart(2,'0'):mi)+':'+(fr?(sc<10?'0':'')+sc.toFixed(1):String(Math.round(sc)).padStart(2,'0'));g.fillStyle=txt;g.globalAlpha=.6;g.fillText(str,x+3,by-3);g.globalAlpha=1}}}
  g.globalAlpha=1}
/* ==/DSA1-js== */
function drawArr(phOnly){"""
rep("function drawArr(phOnly){", FUNCS)

# 3. the grid inside drawArr
a = s.index("  const gk=(UI.gridB??30)/50,sub=UI.subTicks!==false&&V.ppb>=28;let step=sub?.25:1;")
e = s.index("\n", s.index("g.fillRect(Math.round((X0+(b-V.x)*V.ppb)*DPX)/DPX,AY,LKG.hp,h)}", a))
new = """  {const gk=(UI.gridB??30)/50*(TH.grk||1)*LKG.kd,G5=lkT().gl,fl=sigFlat(),o={b0,b1,ppb:V.ppb,x:b=>X0+(b-V.x)*V.ppb,bi:b=>fl?Math.floor(b/4+1e-9):barPos(b+1e-6).bar,bs:i=>fl?i*4:barStart(i),y:AY,h:h-AY,dpr:DPX,hp:LKG.hp,rgb:TH.gr||'255,255,255',flat:fl,sub:UI.subTicks!==false,ph:UI.bars4!==false?G5.phrase*gk:G5.beat*gk,bar:G5.beat*gk,beat:G5.beat*gk,six:G5.six*gk,a:G5.band*gk};/* task DS-A1 (L5): bands, then hairlines */dsA1Bands(g,o);dsA1Lines(g,o)}"""
s = s[:a] + new + s[e:]

# 4. T2 engraved separators: a faint light pixel under the dark one
rep("g.fillStyle=TH.sep;g.fillRect(0,Math.round((y+V.th)*DPX)/DPX-LKG.hp,w,LKG.hp)});g.restore();",
    "g.fillStyle=TH.sep;g.fillRect(0,Math.round((y+V.th)*DPX)/DPX-LKG.hp,w,LKG.hp);g.fillStyle=TH.gr?'rgba(255,255,255,.3)':'rgba(255,255,255,.05)';g.fillRect(0,Math.round((y+V.th)*DPX)/DPX,w,LKG.hp)/* task DS-A1 (T2): engraved */});g.restore();")

# 5. R3 ruler
a = s.index("let lb=1;while(lb*4*V.ppb<44)lb*=2;g.font='11px Inter,system-ui,sans-serif';")
e = s.index("\n  drawLoopLabel(g,w);", a)
s = s[:a] + "dsA1Ruler(g,w,b0,b1);" + s[e:]

# 6. snap = what you see
rep("return V.ppb<10?Math.round(v/4)*4:V.ppb>120?Math.round(v*4)/4:Math.round(v)}", "const q=dsA1Snap();return Math.round(v/q)*q/* task DS-A1: Auto snap is the finest line you see */}")

# 7. P1 playhead: 2 device px at 1x, 3 at 1.75x and above, unless the thickness was set
rep("if(s==='hair'){const k=(window.devicePixelRatio||1)*ZOOM,lw=1/k+(wd-1);", "if(s==='hair'){const k=(window.devicePixelRatio||1)*ZOOM,lw=(wd<=1&&!(UI.ph&&UI.ph.w)?(k>=1.5?3:2):1)/k+(wd-1);/* task DS-A1 (P1): crisp 2 or 3 device pixels until the thickness is set */")

# 8. piano roll shares the same lines
a = s.index("let st=PR.snap||.25;while(st*PR.ppb<7)st*=2;", s.index("function drawPR()"))
e = s.index("\n", a)
line = s[a:e]
new = "const LKP=lkPR();dsA1Lines(g,{b0,b1,ppb:PR.ppb,x:b=>KEYW+(b-PR.x)*PR.ppb,bi:b=>Math.floor(b/4+1e-9),bs:i=>i*4,y:PRUL,h:gh,dpr:LKP.d,hp:LKP.hp,rgb:'255,255,255',flat:true,sub:true,ph:LKP.a.bar,bar:LKP.a.bar,beat:LKP.a.beat,six:LKP.a.six});/* task DS-A1: the arrangement's grid function */"
# keep the b0,b1 declaration part
pre = line[:line.index("let st=")]
s = s[:a] + pre + new + s[a+len(line):]
rep("return{d,hp:L.hair(d),bar:c(L.pr.bar),beat:c(L.pr.beat),six:c(L.pr.six),oct:c(L.pr.oct)}", "return{d,hp:L.hair(d),bar:c(L.pr.bar),beat:c(L.pr.beat),six:c(L.pr.six),oct:c(L.pr.oct),a:{bar:L.pr.bar*kd,beat:L.pr.beat*kd,six:L.pr.six*kd}}")
a = s.index("  const LKP=lkPR();for(let b=Math.floor(b0/st)*st;b<=b1;b+=st){"); e = s.index("\n", a); s = s[:a] + s[e+1:]
open(F, 'w', encoding='utf-8').write(s)
