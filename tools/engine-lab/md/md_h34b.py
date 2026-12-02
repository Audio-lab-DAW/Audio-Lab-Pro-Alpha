#!/usr/bin/env python3
"""Task MD H34 step 2 (lane O, prefix md): the Clipper's display, handles and presets.
Built on step 1 (md_h34.py). No sound changes.
  The display, display first in the app's own look (theme display token, INS hairlines, amber units, no canvas glow):
  left, the transfer curve on linear axes (driven input across, output up, the unity line dashed, the ceiling and the knee start
  marked, Mix drawn into the curve), with the live input dot of lane E's IND.clip on it and the amount cut now (CUT, dB, the largest
  reduction of the last 0.3 s from the worklet's own {i,o,r} messages); right, a strip of what was cut (per 512-sample block, 0 to
  12 dB, hanging down) above lane E's scrolling in and out scope (IND.clip, reused as it is: grey in, amber out, red full-scale
  marks, the scale bar, PEAK). The strip and the read-out move only while sound passes (silent blocks after a silent block are not
  kept). The settings in the corner under the curve.
  Presets: the md presets of H34 and H33 showed as hidden in an 'Other' group (fxLib marks keys it does not know as old copies);
  they now get their group and a tip; the old clipper presets that are near copies or lost their meaning with the new knobs
  (asymmetry, fold) are hidden from the menu (they still load). The preset summary reads the new knobs.
Re-runnable on a fresh index.html:  python3 tools/engine-lab/md/md_h34b.py [index.html]"""
import sys
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(F, encoding='utf-8').read()
MARK = '/* ==MDH34B== */'
if MARK in s:
    print('md_h34b: already applied'); sys.exit(0)
assert '/* ==MDH34== */' in s, 'md_h34.py (step 1) first'
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, ('anchor count', n, old[:90])
    s = s.replace(old, new)

# 1. the history keeps only blocks while sound passes
rep("pg.gain.value=dbA(p.gain||0)/4;return s0.call(this,p)};x.H=[];x.onmsg=m=>{x.H.push(m);if(x.H.length>260)x.H.shift()};return x}",
    "pg.gain.value=dbA(p.gain||0)/4;return s0.call(this,p)};x.H=[];x.onmsg=m=>{const H=x.H,q=v=>v&&v.i>1e-5;if(!q(m)&&H.length&&!q(H[H.length-1]))return;H.push(m);if(H.length>260)H.shift()};return x}")

# 2. the device's draw and hnd point at the new functions
a = s.index("ND('clip',{name:'Clipper'"); b = s.index('/* ---------------- Auto Filter ---------------- */')
D = s[a:b]
i = D.index(' draw:(g,w,h,f,X)=>{'); j = D.index(' hnd:(p,w,h)=>{'); k = D.index('\n', j)
assert D[k - 4:k] == '}});', D[k - 6:k]
D = D[:i] + " draw:mdClDraw,/* task MD H34 step 2 */\n hnd:mdClHnd});" + D[k:]
s = s[:a] + D + s[b:]

BLOCK = MARK + r"""
/* task MD H34 step 2 (lane O): the Clipper's display (display first, the app's own look), its handles, and the md presets' menu data */
function mdClGeo(w,h){const S2=Math.min(h-22,170),ox=10,oy=6,cx=ox+S2/2,cy=oy+S2/2,R=1.5,wx=ox+S2+16;return{S2,ox,oy,cx,cy,R,wx,ww:Math.max(40,w-wx-8),sx:v=>cx+v/R*S2/2,sy:v=>cy-v/R*S2/2}}
const mdClSr=()=>(typeof ctx!=='undefined'&&ctx&&ctx.sampleRate)||48000;
/* the largest reduction (dB) of the last n blocks; null while nothing passes */
function mdClCut(X,n){const H=(X&&X.H)||[];if(!H.length||!(H[H.length-1].i>1e-5))return null;let m=0;for(let i=Math.max(0,H.length-n);i<H.length;i++)if(H[i].r>m)m=H[i].r;return m}
function mdClDraw(g,w,h,f,X){const p=f.p,L=INS.look(),hr=1/INS.dpr(g),G=mdClGeo(w,h),{S2,ox,oy,sx,sy,R,wx,ww}=G,OR='#ff9a3c',RD='#ff6b6b',T=mdClT(p),C=dbA(p.ceil??-.3),m=clamp((p.mix??100)/100,0,1),
   N=Math.max(8,Math.round(.3*mdClSr()/512)),VL=(x,c)=>{const xx=INS.px(g,x);g.strokeStyle=c;g.beginPath();g.moveTo(xx,oy);g.lineTo(xx,oy+S2);g.stroke()},HL=(y,c,x0,x1)=>{const yy=INS.px(g,y);g.strokeStyle=c;g.beginPath();g.moveTo(x0??ox,yy);g.lineTo(x1??ox+S2,yy);g.stroke()};
  vbg(g,w,h,(LOOK.tm&&LOOK.tm.display)||'#07080c');g.lineWidth=hr;
  /* graticule: every quarter of full scale, full scale and zero stronger; the frame */
  for(let q=-6;q<=6;q++){const v=q*.25;if(q%4===0)continue;VL(sx(v),L.gMid);HL(sy(v),L.gMid)}
  for(const v of[-1,0,1]){VL(sx(v),L.gMaj);HL(sy(v),L.gMaj)}
  g.strokeStyle=L.gMaj;g.strokeRect(INS.px(g,ox),INS.px(g,oy),Math.round(S2),Math.round(S2));
  g.setLineDash([3,3]);g.strokeStyle=L.lab;g.beginPath();g.moveTo(sx(-R),sy(-R));g.lineTo(sx(R),sy(R));g.stroke();
  /* the ceiling (amber, dashed) and the knee start (short red ticks on the curve's axis) */
  HL(sy(C),L.unit);HL(sy(-C),L.unit);g.setLineDash([]);
  g.strokeStyle=RD;g.beginPath();for(const v of[T,-T]){const xx=INS.px(g,sx(v));g.moveTo(xx,oy+S2-6);g.lineTo(xx,oy+S2)}g.stroke();
  /* the curve, Mix drawn into it */
  g.beginPath();for(let i=0;i<=240;i++){const x=(i/120-1)*R,c=x>=0?clipF(x,p):-clipF(-x,p),y=clamp(x+(c-x)*m,-R,R);i?g.lineTo(sx(x),sy(y)):g.moveTo(sx(x),sy(y))}g.strokeStyle=OR;g.lineWidth=1.6;g.stroke();g.lineWidth=hr;
  /* labels: axes, the ceiling's value (ink, unit amber) */
  g.font='7px '+L.mono;g.fillStyle=L.mut;g.textAlign='right';g.textBaseline='bottom';g.fillText('IN ACROSS · OUT UP',ox+S2-3,oy+S2-8);
  {const[v,u]=INS.parts(+(p.ceil??-.3),'dB',{d:1}),yc=sy(C)+4;g.textAlign='left';g.textBaseline='top';g.font='7px '+L.mono;g.fillStyle=L.mut;g.fillText('CEILING',ox+3,yc+1);let xx=ox+6+g.measureText('CEILING').width;
   g.font='600 9px '+L.mono;g.fillStyle=L.ink;g.fillText(v,xx,yc);xx+=g.measureText(v).width+3;g.font='7px '+L.mono;g.fillStyle=L.unit;g.fillText(u,xx,yc+1)}
  /* CUT now: the largest reduction of the last 0.3 s (worklet), value in ink, unit amber */
  {const r=mdClCut(X,N),[v,u]=r==null?['0.0','dB']:INS.parts(r>.05?-r:0,'dB',{d:1});g.textAlign='left';g.textBaseline='top';g.font='7px '+L.mono;g.fillStyle=L.mut;g.fillText('CUT',ox+3,oy+4);
   g.font='600 11px '+L.mono;g.fillStyle=r!=null&&r>.05?L.ink:L.mut;g.fillText(v,ox+3,oy+13);const vw=g.measureText(v).width;g.font='8px '+L.mono;g.fillStyle=L.unit;g.fillText(u,ox+6+vw,oy+15)}
  /* lane E's scope (in grey, out amber, full-scale marks, scale bar, PEAK) and the live dot on the curve, under the cut strip */
  if(X&&X.anI)IND.clip(g,w,h,{id:f.id,type:f.type,p:Object.assign({},p,{thr:toDb(mdClT(p))})},X,{ox:ox+18,oy:oy+18,S2:S2-18,R,sx,sy,b:0});/* IN-D: D1 */
  /* what was cut: one bar per 512-sample block over the scope's 0.3 s, hanging down, 0 to 12 dB */
  {const y0=oy,sh=13,H=(X&&X.H)||[],n=Math.min(N,H.length),bw=ww/N,live=mdClCut(X,1)!=null;g.lineWidth=hr;g.strokeStyle=L.gMaj;g.strokeRect(INS.px(g,wx),INS.px(g,y0),Math.round(ww),sh);
   if(live&&n){g.fillStyle='rgba(255,107,107,.8)';for(let q=0;q<n;q++){const r=H[H.length-n+q].r||0;if(r<.05)continue;g.fillRect(wx+ww-(n-q)*bw,y0,Math.max(bw-.5,.75),Math.min(1,r/12)*sh)}}
   g.font='6.5px '+L.mono;g.textBaseline='middle';g.textAlign='left';g.fillStyle=L.mut;g.fillText(live?'CUT':'CUT · MOVES WHILE SOUND PASSES',wx+3,y0+sh/2+.5);g.textAlign='right';g.fillText('12',wx+ww-3,y0+sh/2+.5);
   g.fillStyle=L.unit;g.textAlign='left';g.fillText(' DB',wx+ww-3,y0+sh/2+.5)}
  /* the settings in the corner under the curve */
  INS.corner(g,String(p.os||'4x').toUpperCase()+(mdClN0(p)>1?(p.ph==='lin'?' LIN':' MIN'):'')+' · SHAPE '+Math.round(p.knee??25)+'%'+(p.tp!==false?' · TP SAFE':'')+(p.match?' · MATCHED':'')+((p.mix??100)<100?' · MIX '+Math.round(p.mix)+'%':''),ox,oy+S2+4);
  if(p.delta){g.font='600 8px '+L.mono;g.fillStyle=OR;g.textAlign='left';g.textBaseline='top';g.fillText('HEARING WHAT IS CUT',ox+3,oy+S2-24)}g.textAlign='left';g.textBaseline='alphabetic'}
const mdClN0=p=>{const o=String(p.os||'4x');return o==='8x'?8:o==='4x'?4:o==='2x'?2:1};
function mdClHnd(p,w,h){const G=mdClGeo(w,h),{cx,cy,S2,sx,sy,R}=G,T=mdClT(p),C=dbA(p.ceil??-.3);return[
  {x:sx(T),y:sy(T+(clipF(T,p)-T)*clamp((p.mix??100)/100,0,1)),c:'#ff6b6b',l:'Shape',v:Math.round(p.knee??25)+'%',drag:(x)=>{const v=Math.max(.01,(x-cx)/(S2/2)*R);p.knee=clamp(Math.round(((p.ceil??-.3)-toDb(v))/.12),0,100)}},
  {x:sx(R*.97),y:sy(C),c:'#ffd27a',l:'Ceiling',v:(+(p.ceil??-.3)).toFixed(1)+' dB',drag:(x,y)=>{p.ceil=Math.round(clamp(toDb(Math.max(.06,(cy-y)/(S2/2)*R)),-24,0)*10)/10}}]}
vizHelp.clip='Drag the yellow dot up or down for the ceiling, the red dot sideways for the shape; the dot on the curve, the cut strip and the scope move while sound passes';
DVSTART.clip={open:true};/* devices-display-first section 11: ten controls, the rail starts open (a device already in a project keeps its state) */
DVTXT.clip={skip:[],clear:(w,h)=>{const G=mdClGeo(w,h);return[[G.ox,G.oy,60,36],[G.ox,G.oy+G.S2,G.S2,14],[G.wx,G.oy,G.ww,14]]}};
/* the md presets' menu data: fxLib marks preset keys it does not know as hidden old copies in 'Other'; give them their group and a tip */
const MDCL_TIP={mdedm:['About 4 dB clipped with a round corner, 8x linear phase: a loud, clean dance master.'],
 mdpsy:['About 5 dB clipped nearly hard at -0.2 dB, 8x linear phase: dense and loud, before the limiter.',1],
 mdprelim:['Clips 2 dB softly to -1 dB so the limiter after it works less.'],
 mdkick:['A hard clip on the kick, about 6 dB: more punch with the same peak.'],
 mdtok:['Harder: 8 dB off the kick at 8x for the tok of a psy kick.',1],
 mddrum:['Soft clipping on the drum group, 80 % mixed in so hats stay crisp.'],
 mdbass:['Round clipping at -3 dB keeps a rolling bass even.',1],
 mdlead:['Clips the edge of a lead, 70 % mixed in: bite without fizz.']};
const MDTR_TIP={mdkick:['More click on the kick, less tail.',1],mdroom:['Shortens the kick tail and the room, lows only.',1],
 mdroll:['Tighter rolling bass notes: more attack, shorter tails, highs left alone.',1],mdlead:['More bite at the start of each lead note, the lows left alone.'],
 mddrum:['More punch on the whole drum group, the lows drive it.'],mdhats:['Shorter, tighter hats: only the highs are shaped.'],
 mdclap:['A clap with more room: a little attack, a longer tail.'],mdmast:['A light lift of the attacks on the master, 60 % mixed in, the soft clip on.']};
function mdPreMeta(){for(const[t,T]of[['clip',MDCL_TIP],['trans',MDTR_TIP]]){const P=FXPRE[t];if(!P)continue;const M=FXMETA[t]||(FXMETA[t]={});
  for(const k in T){if(!P[k])continue;if(t==='clip'&&P[k][0].startsWith('Master|'))P[k][0]='Mastering|'+P[k][0].slice(7);M[k]={g:P[k][0].split('|')[0],t:T[k][0]};if(T[k][1])M[k].psy=1}}
 /* old clipper presets that are near copies of the new ones or lost their meaning (asymmetry, fold): out of the menu, they still load */
 for(const k of['sine','edm','kick','drumbus','warm','tube','fold'])if(FXMETA.clip&&FXMETA.clip[k])FXMETA.clip[k].h=1}
{const _fx=fxLib;fxLib=function(){const r=_fx.apply(this,arguments);try{mdPreMeta()}catch(e){console.warn('mdPreMeta',e)}return r}}
FXSUM.clip=p=>p.gain+' dB in, ceiling '+p.ceil+' dB, shape '+Math.round(p.knee??25)+' %'+(p.mix<100?', '+p.mix+' % mixed in':'');
"""
assert '—' not in BLOCK
rep("\n/* ---------------- Soft clipper ---------------- */", "\n" + BLOCK + "/* ---------------- Soft clipper ---------------- */")
open(F, 'w', encoding='utf-8').write(s)
print('md_h34b: applied')
