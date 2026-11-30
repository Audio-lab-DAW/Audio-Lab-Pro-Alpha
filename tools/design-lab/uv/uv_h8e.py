#!/usr/bin/env python3
"""Task UV H8 part 5 (lane O; heavy list H8, the user's 'drawing lag', 30 Nov 07:42): moving or drawing an automation point repaints only
that automation lane (the tile cache's edit path, UV-2a), not the whole arrangement, and the drag's side work runs at most once per frame.
Also adds "Measure automation drawing" next to task GV's measurement (Settings > General > Developer).
python3 tools/design-lab/uv/uv_h8e.py [index.html]. Every anchor must occur exactly once."""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
assert 'task UV H8 part 2' in s, 'H8 part 2 first'
assert 'task UV H8 part 5' not in s, 'already applied'
R = [
 # parameter lanes: a move repaints only the lane; the preview of the value skips changed() (pointerup calls it) and repaints controls 30 times a second
 ("S.pauto[PD.id].sort((a,z)=>a.b-z.b);paPrev(PD.id,q.v);dirty=true});",
  "S.pauto[PD.id].sort((a,z)=>a.b-z.b);uvAPrev(PD.id,q.v);uvATouch('p:'+PD.id)});"),
 ("addEventListener('pointerup',()=>{if(PD){PD=null;changed(false)}});",
  "addEventListener('pointerup',()=>{if(PD){uvAEnd();PD=null;changed(false)}});"),
 # curve handle and clip envelope lanes
 ("arr.style.cursor='ns-resize';dirty=true;return}\n  if(ad.k==='lpt'){",
  "arr.style.cursor='ns-resize';uvATouch(ad.LA.k,ad.LA.t);return}\n  if(ad.k==='lpt'){"),
 ("ad.q.v=clamp(1-(y-ad.LA.top-3)/(LH-6),0,1);ad.pts.sort((a2,z)=>a2.b-z.b);dirty=true;return}",
  "ad.q.v=clamp(1-(y-ad.LA.top-3)/(LH-6),0,1);ad.pts.sort((a2,z)=>a2.b-z.b);uvATouch(ad.LA.k,ad.LA.t);return}"),
 # the tile cache (lane O's own uvPrep): the touched lanes are painted again, nothing else
 ("function uvPrep(){UVT.last={mode:'full',dx:0,dy:0,rects:null};",
  "function uvPrep(){const UAL=uvATake();UVT.last={mode:'full',dx:0,dy:0,rects:null};"),
 # the boxes painted again start clear: with a see-through background (TH.bg, the glass looks) lane A's first fill does not cover the old
 # picture, and the automation lanes' see-through fills and lines would pile up on the old ones
 ("g.beginPath();for(const r of R)g.rect(r[0],r[1],r[2],r[3]);g.clip();UVT.clip=1;",
  "g.beginPath();for(const r of R)g.rect(r[0],r[1],r[2],r[3]);g.clip();if(!uvOpaque())for(const r of R)g.clearRect(r[0],r[1],r[2],r[3]);UVT.clip=1;"),
 ("for(const[id,b] of B.cl)if(!cl.has(id)){ch++;box(b,pvx,pvy)}",
  "for(const[id,b] of B.cl)if(!cl.has(id)){ch++;box(b,pvx,pvy)}\n  if(UAL)ch+=uvALanes(UAL,R,w,h,D,W,H);/* task UV H8 part 5: automation lanes that changed */"),
]
for a, b in R:
    assert s.count(a) == 1, a[:70]; s = s.replace(a, b)
ANCHOR = "function askChoice(title,text,btns,icon){"
assert s.count(ANCHOR) == 1
JS = r"""/* ---------- task UV H8 part 5 (lane O; heavy list H8, the user's 'drawing lag', 30 Nov 07:42) ----------
   Moving or drawing an automation point used to draw the whole arrangement on every pointer move (the tile cache saw no clip change, so it drew
   in full) and, for parameter lanes, ran changed() (overview estimate, warp sync, save timer) and repainted every control in the window.
   Now a move marks only its lane (uvATouch); the tile cache (uvPrep, UV-2a) paints just that lane's box under a clip region, the rest of the
   picture is kept. Chromium hands pointer moves to the page once per frame (coalesced), and the drawing waits for the frame (dirty), so a drag
   costs at most one lane repaint per frame. The value preview sets the parameter on every move and repaints only the controls that show it (found once
   per drag; else all controls, at most 30 times a second, UVA.paintMs) and leaves changed() to pointerup. Anything else that changes while dragging still draws in full, as before.
   uvAMeasure(): "Measure automation drawing" in Settings > General > Developer: drags a point on a temporary lane for 4 s, one move per frame,
   then puts everything back (lane, points, undo, the parameter's value). */
var UVA=null;
function uvAInit(){return UVA||(UVA={k:new Map(),pt:0,pend:0,paintMs:33,meas:0})}
/* a lane's picture changed: key ('p:<id>' or 'vol', 'pan', 'cut', 'res'), optionally only on track t */
function uvATouch(k,t){const A=uvAInit();if(!A.k.has(k))A.k.set(k,new Set());const s=A.k.get(k);s.add(t||null);dirty=true}
function uvATake(){if(!UVA||!UVA.k.size)return null;const m=UVA.k;UVA.k=new Map();return m}
/* the touched lanes' boxes on screen (device px), for the tile cache's edit path; returns how many */
function uvALanes(M,R,w,h,D,W,H){let n=0;const T=S.tracks;
  for(let i=0;i<T.length;i++){const t=T[i];if(!t.lanes||!t.lanes.length||HIDT.has(t))continue;
    t.lanes.forEach((k,j)=>{const s=M.get(k);if(!s||!(s.has(null)||s.has(t)))return;const top=AY+TRY[i]+V.th+j*LH-V.y;if(top>h||top+LH<AY)return;uvR(R,X0,top,w-X0,LH,D,W,H);n++})}
  return n}
/* paPrev without changed() and with the controls repainted at most 30 times a second (uvAEnd paints the last value) */
/* the controls showing this parameter are found once per drag (the ones whose value changes when it is set) and only they are repainted */
function uvAPrev(id,n){if(play.on)return;const e=PAREG.get(id);if(!e)return;const A=uvAInit(),cv=el=>{const C=CT.get(el.dataset.c);try{return C?C.get():undefined}catch(err){return undefined}};
  if(A.id!==id){A.id=id;A.els=null;A.snap=[...document.querySelectorAll('[data-c]')].map(el=>[el,cv(el)])}
  try{e.set(e.spec.v(n))}catch(err){return}PALAST.set(id,n);PASESS.set(id,{b:curDisp(),t:performance.now()});
  if(!A.els&&A.snap){const ch=A.snap.filter(z=>cv(z[0])!==z[1]).map(z=>z[0]);if(ch.length){A.els=ch;A.snap=null}}
  if(A.els){for(const el of A.els)if(el.isConnected)paintCtl(el);A.pend=1;return}
  const t=performance.now();if(t-A.pt>=A.paintMs){A.pt=t;A.pend=0;paintAll(document)}else A.pend=1}
function uvAEnd(){const A=uvAInit();A.id=null;A.els=null;A.snap=null;if(A.pend){A.pend=0;paintAll(document)}}
/* the measurement */
function uvAMeasure(o){o=o||{};const A=uvAInit();if(A.meas)return Promise.resolve('A measurement is already running.');
  if(play.on)return Promise.resolve('Stop playback first: the measurement drags an automation point.');
  const T=S.tracks,i0=T.findIndex((t,i)=>i===selT&&!HIDT.has(t)),i=i0>=0?i0:T.findIndex(t=>!HIDT.has(t));if(i<0)return Promise.resolve('Open a song with tracks first.');
  const t=T[i],E=paEnum(),e=E.find(q=>q.owner===t)||E.find(q=>!q.id.startsWith('x:'))||E[0];if(!e)return Promise.resolve('No parameter to automate in this song.');
  const p=typeof curP==='function'?curP():null,sv={lanes:t.lanes?t.lanes.slice():undefined,had:S.pauto&&S.pauto[e.id]?S.pauto[e.id].map(q=>Object.assign({},q)):null,hadP:!!S.pauto,
    V:{x:V.x,y:V.y,th:V.th,ppb:V.ppb},U:UNDO.slice(),Rd:REDO.slice(),dirty:p&&p.dirty,chg:p&&p.chg,sel:{id:PSEL.id,set:PSEL.set},raw:(()=>{try{return e.get()}catch(err){return null}})()};
  const secs=o.secs||4;let n0={...UVT.n};A.meas=1;
  S.pauto=S.pauto||{};S.pauto[e.id]=[{b:0,v:.2},{b:8,v:.8},{b:16,v:.3},{b:24,v:.6}];t.lanes=['p:'+e.id];V.th=Math.max(V.th,90);V.x=0;V.ppb=Math.max(V.ppb,24);layoutRows();V.y=Math.max(0,TRY[i]-40);clampV();layoutRows();renderHeaders();dirty=true;
  const ev=(type,x,y,tg)=>{const r=arr.getBoundingClientRect(),z=ZOOM;(tg||arr).dispatchEvent(new PointerEvent(type,{bubbles:true,cancelable:true,clientX:r.left+x*z,clientY:r.top+y*z,button:0,buttons:type==='pointerup'?0:1,pointerId:1,pointerType:'mouse',isPrimary:true}))};
  return new Promise(res=>{const fr=[],wk=[],da=[];let last=0,k=0,moved=0,t0=0,x0=0,y0=0,lh=LH;const f0=frame0,d0=drawArr;
    drawArr=function(ph){const a=performance.now();try{return d0.apply(this,arguments)}finally{if(t0&&!ph)da.push(performance.now()-a)}};
    frame0=function(now){const a=performance.now();try{return f0.apply(this,arguments)}finally{if(t0)wk.push(performance.now()-a)}};
    const fin=()=>{try{ev('pointerup',x0,y0,window)}catch(err){}frame0=f0;drawArr=d0;
      t.lanes=sv.lanes;if(sv.had)S.pauto[e.id]=sv.had;else{delete S.pauto[e.id];if(!sv.hadP&&!Object.keys(S.pauto).length)delete S.pauto}
      UNDO.splice(0,UNDO.length,...sv.U);REDO=sv.Rd;PSEL.id=sv.sel.id;PSEL.set=sv.sel.set;if(sv.raw!=null)try{e.set(sv.raw);PALAST.set(e.id,e.spec.n(sv.raw))}catch(err){}
      Object.assign(V,sv.V);clampV();layoutRows();renderHeaders();if(p){p.dirty=sv.dirty;p.chg=sv.chg;try{renderTabs()}catch(err){}}paintAll(document);dirty=true;A.meas=0;
      const q=a=>{a=a.slice().sort((x,y)=>x-y);return p2=>a.length?a[Math.min(a.length-1,Math.floor(a.length*p2))]:0},F=q(fr),Wq=q(wk),Dq=q(da),dt=secs,f2=v=>v.toFixed(2);
      const n1=UVT.n,full=n1.full-n0.full,edit=n1.edit-n0.edit,shift=n1.shift-n0.shift;
      const txt='AudioLab '+VERSION+', Measure automation drawing, '+new Date().toISOString().slice(0,16).replace('T',' ')+' UTC\n'+
        'Song: '+(S.name||'untitled')+', '+T.length+' tracks. Window '+innerWidth+'x'+innerHeight+' CSS px at '+devicePixelRatio+'x, arrangement canvas '+arr.width+'x'+arr.height+'. Screen updates cap: '+(+UI.fpsCap||'none')+'.\n'+
        'Dragging one point on a '+Math.round(lh)+' px parameter lane ('+paLabel(e.id)+'), one pointer move per frame, '+dt+' s:\n'+
        '  '+fr.length+' frames, '+(fr.length/dt).toFixed(0)+' fps; frame interval median '+f2(F(.5))+' ms, worst 1 % '+f2(F(.99))+' ms\n'+
        '  points moved: '+(moved/dt).toFixed(0)+' a second\n'+
        '  AudioLab\'s own work per frame: median '+f2(Wq(.5))+' ms, worst 1 % '+f2(Wq(.99))+' ms; arrangement drawing median '+f2(Dq(.5))+' ms\n'+
        '  arrangement drawn: '+edit+' times only the changed lane, '+full+' times in full'+(shift?', '+shift+' scroll frames':'')+'\n';
      res(txt)};
    let phase=0;const step=now=>{if(phase===0){phase=1;requestAnimationFrame(step);return}
      if(phase===1){const top=AY+TRY[i]+V.th-V.y;lh=LH;x0=X0+(4-V.x)*V.ppb+7;y0=top+LH/2;ev('pointerdown',x0,y0);phase=2;requestAnimationFrame(step);return}
      if(phase===2){phase=3;t0=now;last=now;n0={...UVT.n};requestAnimationFrame(step);return}
      if(now-t0>=secs*1000){fin();return}fr.push(now-last);last=now;k++;const ph=k*.11,q=PD&&PD.q,o2=q?q.b+','+q.v:'';
      ev('pointermove',x0+Math.min(300,arrW/3)+Math.min(260,arrW/4)*Math.sin(ph),y0+(lh/2-8)*Math.sin(ph*.7));if(q&&q.b+','+q.v!==o2)moved++;requestAnimationFrame(step)};
    requestAnimationFrame(step)})}
/* the button next to task GV's in Settings > General > Developer; it writes into the same read-out, so Copy copies it */
function uvAMeasureInit(){const go=document.getElementById('gvGo');if(!go||document.getElementById('uvAGo'))return;const b=document.createElement('button');b.type='button';b.id='uvAGo';b.textContent='Measure automation drawing';go.after(b);
  b.onclick=async()=>{b.disabled=true;const o=document.getElementById('gvOut');if(o){o.hidden=false;o.textContent='Dragging an automation point for about 4 seconds. Please do not touch the mouse or keyboard.'}
    const setO=!$('#set').hidden;try{if(setO)$('#set').hidden=true;await new Promise(r=>setTimeout(r,400));const t=await uvAMeasure();if(typeof GVX==='object'){GVX.txt=t;gvShow()}else if(o)o.textContent=t}finally{if(setO)$('#set').hidden=false;b.disabled=false}}}
try{uvAMeasureInit()}catch(e){console.warn('UV H8.5',e)}
UV_HOOKS.laneTouch=uvATouch;UV_HOOKS.measureAuto=uvAMeasure;
/* ===== end of lane O UV H8 part 5 ===== */
"""
s = s.replace(ANCHOR, JS + ANCHOR)
open(P, 'w', encoding='utf-8').write(s)
print('UV H8 part 5 applied')
