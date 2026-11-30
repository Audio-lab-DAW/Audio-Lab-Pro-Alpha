#!/usr/bin/env python3
"""Task UV H8 part 2 (lane O; heavy list H8): automation points snap to the zoomed grid; holding Cmd (Ctrl on Windows) moves them freely.
All automation editing keys live in one table, UV_AKEYS (the user's rule, 30 Nov 05:38). Needs H8 part 1.
python3 tools/design-lab/uv/uv_h8b.py [index.html]. Every anchor must occur exactly once."""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
assert 'task UV H8 part 1' in s, 'H8 part 1 first'
assert 'task UV H8 part 2' not in s, 'already applied'
R = [
 # parameter automation lanes (S.pauto): a new point lands on the grid; dragging snaps unless the free key is held
 ("if(!q){q={b:Math.max(0,V.x+(x-X0)/V.ppb),v:clamp(1-(y-H.LA.top-3)/(LH-6),0,1)};",
  "if(!q){q={b:Math.max(0,uvSnapB(V.x+(x-X0)/V.ppb,e)),v:clamp(1-(y-H.LA.top-3)/(LH-6),0,1)};"),
 ("PD={id:H.id,q,top:H.LA.top,x0:x,y0:y,grp};", "PD={id:H.id,q,top:H.LA.top,x0:x,y0:y,grp,qb0:q.b};"),
 ("if(PD.grp.length>1){const db=(x-PD.x0)/V.ppb,dv=-(y-PD.y0)/(LH-6);",
  "if(PD.grp.length>1){const db=uvSnapD(PD,x,e),dv=-(y-PD.y0)/(LH-6);"),
 ("else{q.b=Math.max(0,V.x+(x-X0)/V.ppb);q.v=clamp(1-(y-PD.top-3)/(LH-6),0,1)}S.pauto[PD.id].sort(",
  "else{q.b=uvHeld(PD,x)?PD.qb0:Math.max(0,uvSnapB(V.x+(x-X0)/V.ppb,e));q.v=clamp(1-(y-PD.top-3)/(LH-6),0,1)}S.pauto[PD.id].sort("),
 # clip envelope lanes (vol, pan, cut, res under the track)
 ("pushUndo();if(!q){q={b:clamp(b-c.start,0,c.len),v:vOf(y)};pts.push(q);pts.sort((a2,z)=>a2.b-z.b)}selC=c.id;arr.setPointerCapture(e.pointerId);ad={k:'lpt',c,q,pts,LA,pushed:true};",
  "pushUndo();if(!q){q={b:clamp(uvSnapB(b,e)-c.start,0,c.len),v:vOf(y)};pts.push(q);pts.sort((a2,z)=>a2.b-z.b)}selC=c.id;arr.setPointerCapture(e.pointerId);ad={k:'lpt',c,q,pts,LA,pushed:true,x0:x,qb0:q.b};"),
 ("if(ad.k==='lpt'){const c=ad.c,b=V.x+(x-X0)/V.ppb;ad.q.b=clamp(b-c.start,0,c.len);",
  "if(ad.k==='lpt'){const c=ad.c,b=V.x+(x-X0)/V.ppb;ad.q.b=uvHeld(ad,x)?ad.qb0:clamp(uvSnapB(b,e)-c.start,0,c.len);"),
 # the envelope drawn on a clip (envShow)
 ("const q={b:clamp((x-H.G.x)/V.ppb,0,c.len),v:clamp(1-(y-H.G.by-3)/(H.G.bh-6),0,1)};pts.push(q);",
  "const q={b:clamp(uvSnapB(c.start+(x-H.G.x)/V.ppb,e)-c.start,0,c.len),v:clamp(1-(y-H.G.by-3)/(H.G.bh-6),0,1)};pts.push(q);"),
 ("pushed:false,pt:H.pt,fc0:", "pushed:false,pt:H.pt,qb0:H.pt&&H.pt.b!=null?H.pt.b:null,fc0:"),
 ("ad.pt.b=clamp((x-G.x)/V.ppb,lo,hi);", "ad.pt.b=clamp(uvHeld(ad,x)&&ad.qb0!=null?ad.qb0:uvSnapB(c.start+(x-G.x)/V.ppb,e)-c.start,lo,hi);"),
]
for a, b in R:
    assert s.count(a) == 1, a[:70]; s = s.replace(a, b)
ANCHOR = "function askChoice(title,text,btns,icon){"
assert s.count(ANCHOR) == 1
JS = r"""/* ---------- task UV H8 part 2 (lane O; heavy list H8): automation points snap to the zoomed grid ----------
   UV_AKEYS: every automation editing key in one table (the user's rule, 30 Nov 05:38). To change a key, change its test here only.
   Shift means COPY; Cmd (Ctrl on Windows) means move freely, off the grid. The keys marked 'H8.3', 'H16' are used by later parts.
   The grid is the one drawn in the arrangement at this zoom (1/16 when the sixteenth lines show, else beats, doubled until
   the lines are at least 8 px apart). A point that is only nudged (less than 3 px sideways) keeps its time, so changing a recorded
   point's value never moves it onto the grid by accident. */
const UVMAC=/Mac|iPhone|iPad/.test(navigator.platform||navigator.userAgent||'');
const UV_AKEYS={
  free:{l:UVMAC?'Cmd':'Ctrl',d:'move points freely, without the grid',t:e=>UVMAC?e.metaKey:e.ctrlKey},
  copy:{l:'Shift',d:'drag or arrow a copy of the selection (H16)',t:e=>e.shiftKey},
  addSel:{l:'Shift (click)',d:'click adds a point to the selection, or takes it out',t:e=>e.shiftKey},
  withClips:{l:'Ctrl (right-drag)',d:'box select takes the automation along with the clips (H8.3)',t:e=>e.ctrlKey||e.altKey},
  nudgeL:{l:'Left arrow',d:'move the selection one grid step earlier (H16)',k:'ArrowLeft'},
  nudgeR:{l:'Right arrow',d:'move the selection one grid step later (H16)',k:'ArrowRight'},
  copyK:{l:UVMAC?'Cmd+C':'Ctrl+C',d:'copy the selection (H16)',k:'c'},
  pasteK:{l:UVMAC?'Cmd+V':'Ctrl+V',d:'paste at the playhead (H16)',k:'v'},
  del:{l:'Delete',d:'remove the selected points',k:'Delete'}};
const uvAk=(name,e)=>{const K=UV_AKEYS[name];return!!(K&&e&&K.t&&K.t(e))};
const UVAG={nudgePx:3,minPx:8};
function uvGridStep(){let st=UI.subTicks!==false&&V.ppb>=28?.25:1;while(st*V.ppb<UVAG.minPx)st*=2;return st}
function uvSnapB(b,e){if(uvAk('free',e))return b;const st=uvGridStep();return Math.round(b/st)*st}
function uvHeld(d,x){return d&&d.x0!=null&&Math.abs(x-d.x0)<UVAG.nudgePx}
/* a group of points moves so that the grabbed one lands on the grid; the others keep their distance to it */
function uvSnapD(D,x,e){if(uvHeld(D,x))return 0;const raw=(x-D.x0)/V.ppb;const g=D.grp.find(o=>o.o===D.q);if(!g||uvAk('free',e))return raw;return uvSnapB(g.b+raw,e)-g.b}
UV_HOOKS.akeys=()=>UV_AKEYS;UV_HOOKS.snapB=uvSnapB;
/* ===== end of lane O UV H8 part 2 ===== */
"""
s = s.replace(ANCHOR, JS + ANCHOR)
open(P, 'w', encoding='utf-8').write(s)
print('UV H8 part 2 applied')
