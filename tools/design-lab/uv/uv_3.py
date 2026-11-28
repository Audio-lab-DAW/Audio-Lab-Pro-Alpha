#!/usr/bin/env python3
"""Task UV-3a (lane O, view engine; the user's UX1 pick S10): grab and fling.
Run on a fresh index.html that already has UV-2: python3 tools/design-lab/uv/uv_3.py [index.html]. Every anchor must occur exactly once.
No other lane's code is edited: the block listens in the capture phase and moves the view the way the existing drags do."""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
assert 'task UV-2 (lane O' in s, 'UV-2 must be in this file first'
assert 'task UV-3a (lane O' not in s, 'UV-3a is already in this file'
for a in ["let ad=null,lastEnv=null;", "const FLOCK=()=>!!(UI.follow&&play.on);", "function ovwPan(dx,dy){if(!OVW.on)return;const G=ovwGeo();",
          "if(ad.k==='pan'){if(FLOCK()){", "function uvStill(){"]:
    assert s.count(a) == 1, a[:80]
ANCHOR = "function askChoice(title,text,btns,icon){"
assert s.count(ANCHOR) == 1

JS = r"""/* ---------- task UV-3a (lane O, view engine; the user's UX1 pick S10): grab and fling ----------
   The middle mouse button grabs the arrangement (and the song overview) anywhere and moves it with the pointer; let go while moving
   and the view glides on, slowing by 0.998 per ms (UIScrollView's normal deceleration), as it does after the background drag
   (left button on empty space) and the overview drag that already existed. Any click, wheel or key stops the glide at once; at the
   start or the end of the song (or the last track) the glide stops there. None with reduced motion, none while Follow holds the view.
   Velocity: the pointer's points of the last 100 ms; a pointer held still for 60 ms before letting go does not fling.
   Nothing of lane A's drawing or of the existing drags is changed: the block only listens (capture phase) and moves V or the overview
   the way those drags do. Hooks: UV_HOOKS.flinging() (true while a glide runs), UV_HOOKS.stopFling(). */
const UVF={k:0.998,min:0.02,start:0.25,win:100,still:60,g:null,f:null,pts:[],n:{fling:0,grab:0}};
function uvFlPt(e){const p=arrPt(e),t=e.timeStamp||performance.now(),q=UVF.pts;q.push([t,p.x,p.y]);while(q.length>2&&t-q[0][0]>UVF.win)q.shift()}
function uvFlVel(t){const q=UVF.pts;if(q.length<2)return null;const a=q[0],b=q[q.length-1];if(t-b[0]>UVF.still||b[0]-a[0]<8)return null;return[(b[1]-a[1])/(b[0]-a[0]),(b[2]-a[2])/(b[0]-a[0])]}
/* move one target by dx, dy CSS px of content (positive: later in time, lower tracks); returns [moved in x, moved in y] */
function uvFlMove(key,dx,dy){
  if(key==='ovw'){if(!OVW.on)return[0,0];const a=ovwGeo();ovwPan(dx,dy);const b=ovwGeo();return[Math.abs(b.x-a.x)*b.ppb>.01,Math.abs(b.y-a.y)>.01]}
  if(OVW.on||OVW.a)return[0,0];const x0=V.x,y0=V.y;V.x+=dx/V.ppb;V.y+=dy;clampV();dirty=true;return[Math.abs(V.x-x0)*V.ppb>.01,Math.abs(V.y-y0)>.01]}
function uvFlStop(){if(UVF.f){cancelAnimationFrame(UVF.f.raf);UVF.f=null}}
/* vx, vy: pointer px per ms (the content follows the pointer, so the view moves the other way) */
function uvFling(key,vx,vy){uvFlStop();if(uvStill()||Math.hypot(vx,vy)<UVF.start)return false;if(key==='arr'&&FLOCK())return false;
  const F={key,vx:-vx,vy:-vy,t:performance.now(),raf:0};UVF.f=F;UVF.n.fling++;const L=Math.log(UVF.k);
  const step=now=>{if(UVF.f!==F)return;const dt=Math.min(50,Math.max(0,now-F.t));F.t=now;const k=Math.exp(L*dt),m=(1-k)/-L;/* the distance of the glide over dt */
    const ddx=F.vx*m,ddy=F.vy*m;if(Math.abs(ddx)+Math.abs(ddy)>.02){const r=uvFlMove(key,ddx,ddy);if(!r[0]&&Math.abs(ddx)>.01)F.vx=0;if(!r[1]&&Math.abs(ddy)>.01)F.vy=0}/* an axis that cannot move any more (the song start or end) stops */F.vx*=k;F.vy*=k;
    if(Math.hypot(F.vx,F.vy)<UVF.min){UVF.f=null;return}F.raf=requestAnimationFrame(step)};
  F.raf=requestAnimationFrame(step);return true}
/* the middle button: grab the arrangement or the overview */
addEventListener('pointerdown',e=>{uvFlStop();UVF.pts.length=0;if(e.button!==1)return;
  const L=document.getElementById('ovwL'),onO=OVW.on&&L&&L.contains(e.target),onA=e.target===arr&&!OVW.on&&!OVW.a;if(!onO&&!onA)return;
  e.preventDefault();e.stopImmediatePropagation();const p=arrPt(e);UVF.g={key:onO?'ovw':'arr',id:e.pointerId,x:p.x,y:p.y,vx:V.x,vy:V.y,el:onO?L:arr};UVF.n.grab++;
  try{UVF.g.el.setPointerCapture(e.pointerId)}catch(err){}UVF.g.el.style.cursor='grabbing';uvFlPt(e)},true);
addEventListener('mousedown',e=>{if(e.button===1&&(e.target===arr||(OVW.on&&e.target&&e.target.closest&&e.target.closest('#ovwL'))))e.preventDefault()},true);/* no autoscroll */
addEventListener('pointermove',e=>{const G=UVF.g;
  if(G&&e.pointerId===G.id){const p=arrPt(e);if(G.key==='arr'){if(!FLOCK())V.x=G.vx-(p.x-G.x)/V.ppb;V.y=G.vy-(p.y-G.y);clampV();dirty=true}else{uvFlMove('ovw',-(p.x-G.x),-(p.y-G.y));G.x=p.x;G.y=p.y}uvFlPt(e);return}
  if((ad&&ad.k==='pan')||(OVW.on&&OVW.d&&OVW.d.moved))uvFlPt(e)},true);
const uvFlUp=e=>{const G=UVF.g,t=e.timeStamp||performance.now();
  if(G&&e.pointerId===G.id){UVF.g=null;G.el.style.cursor='';try{G.el.releasePointerCapture(e.pointerId)}catch(err){}e.stopImmediatePropagation();const v=e.type==='pointerup'&&uvFlVel(t);if(v)uvFling(G.key,v[0],v[1]);UVF.pts.length=0;return}
  if(e.type!=='pointerup'||e.button!==0){UVF.pts.length=0;return}
  const k=ad&&ad.k==='pan'?'arr':OVW.on&&OVW.d&&OVW.d.moved?'ovw':null;if(k){const v=uvFlVel(t);if(v)uvFling(k,v[0],v[1])}UVF.pts.length=0};
addEventListener('pointerup',uvFlUp,true);addEventListener('pointercancel',uvFlUp,true);
addEventListener('wheel',()=>uvFlStop(),{capture:true,passive:true});addEventListener('keydown',()=>uvFlStop(),true);
UV_HOOKS.flinging=()=>!!UVF.f;UV_HOOKS.stopFling=uvFlStop;
/* ===== end of lane O UV-3a ===== */
"""
s = s.replace(ANCHOR, JS + ANCHOR)
open(P, 'w', encoding='utf-8').write(s)
print('UV-3a applied')
