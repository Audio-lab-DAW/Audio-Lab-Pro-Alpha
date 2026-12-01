#!/usr/bin/env python3
"""Task UV H16 part 3 (lane O; heavy list H16): copy an automation selection with Shift (the user's KEYS rule: Shift means COPY).
- Shift + drag on selected automation points drops a copy: the copies stay where the points were, the selection travels.
  A Shift-click that does not move still adds or removes the point from the selection (UV_AKEYS.addSel), as before.
- Shift + drag on a range with automation only (Ctrl right-drag, no clips in it) copies the range's automation (ranges with clips keep
  their Shift = ripple move, task AK).
- Shift + Left/Right copies the selected points (or an automation-only range) one grid step (uvGridStep) over; each press one more copy.
Cmd+C / Cmd+V were done in H8 part 3. python3 tools/design-lab/uv/uv_h16c.py [index.html]."""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
assert 'task UV H16 part 2' in s, 'H16 part 2 first'
assert 'task UV H16 part 3' not in s, 'already applied'
R = [
 # point drag: Shift on a selected point waits to see whether it is a copy drag or a click that takes it out of the selection
 ("if(!uvAInSel(H.id)){PSEL.id=H.id;PSEL.ids=null;PSEL.set=new Set()}if(uvAk('addSel',e)){if(PSEL.set.has(q)&&H.i>=0)PSEL.set.delete(q);else PSEL.set.add(q)}",
  "if(!uvAInSel(H.id)){PSEL.id=H.id;PSEL.ids=null;PSEL.set=new Set()}let uvT=0;const uvCp=H.i>=0&&uvAk('copy',e);/* task UV H16 part 3 */if(uvAk('addSel',e)){if(PSEL.set.has(q)&&H.i>=0){if(uvCp)uvT=1;else PSEL.set.delete(q)}else PSEL.set.add(q)}"),
 ("  PD={id:H.id,q,top:H.LA.top,x0:x,y0:y,grp,qb0:q.b};paPrev(H.id,q.v);dirty=true},true);",
  "  PD={id:H.id,q,top:H.LA.top,x0:x,y0:y,grp,qb0:q.b,uvT,cp:uvCp?1:0};paPrev(H.id,q.v);dirty=true},true);"),
 ("addEventListener('pointermove',e=>{if(!PD)return;const{x,y}=arrPt(e),q=PD.q;",
  "addEventListener('pointermove',e=>{if(!PD)return;const{x,y}=arrPt(e),q=PD.q;if(PD.cp===1&&Math.hypot(x-PD.x0,y-PD.y0)>=UVAG.nudgePx)uvACopyStart(PD);"),
 ("addEventListener('pointerup',()=>{if(PD){uvAEnd();PD=null;changed(false)}});",
  "addEventListener('pointerup',()=>{if(PD){if(PD.cp===1&&PD.uvT){PSEL.set.delete(PD.q);dirty=true}if(PD.cp===2){arr.style.cursor='';toast(PD.grp.length===1?'Point copied':PD.grp.length+' points copied')}uvAEnd();PD=null;changed(false)}});"),
 # range drag: Shift on a range without clips copies its automation (with clips Shift stays the ripple move)
 ("R,rip:e.shiftKey,pushed:true,moved:false};SELCS=new Set(items.map(q=>q.c.id));",
  "R,rip:e.shiftKey&&!!items.length,uvCopy:!items.length&&uvAk('copy',e),pushed:true,moved:false};if(ad.uvCopy)arr.style.cursor='copy';SELCS=new Set(items.map(q=>q.c.id));"),
 ("function uvABlockMove(a,dB,dR){if(!a.R||a.rip)return;if(!a.uvA)a.uvA=uvAGather(a.R);",
  "function uvABlockMove(a,dB,dR){if(!a.R||a.rip)return;if(!a.uvA){a.uvA=uvAGather(a.R);if(a.uvCopy)a.uvCl=uvACloneAt(a.uvA)}"),
 ("function uvABlockEnd(a){if(!a||!a.uvA||!a.uvA.length||!a.uvD)return;const R=a.R,",
  "function uvABlockEnd(a){if(!a||!a.uvA||!a.uvA.length||!a.uvD)return;if(a.uvCl){for(const c of a.uvCl){const i=c.L.indexOf(c.q);if(i>=0)c.L.splice(i,1)}a.uvCl=null}const R=a.R,"),
 ("for(const{g} of G)uvAClear(g.L,R.b0,R.b1,uvADef(g.id));let lanes=0;",
  "if(!(a.copy||a.uvCopy))for(const{g} of G)uvAClear(g.L,R.b0,R.b1,uvADef(g.id));let lanes=0;"),
 # arrow keys: Shift no longer hands the keys to the clips when automation is what is selected
 ("const dir=k===K.nudgeL.k?-1:k===K.nudgeR.k?1:0;if(!dir||e.altKey||e.metaKey||e.ctrlKey||uvAk('copy',e))return;",
  "const dir=k===K.nudgeL.k?-1:k===K.nudgeR.k?1:0;if(!dir||e.altKey||e.metaKey||e.ctrlKey)return;const cp=uvAk('copy',e);/* task UV H16 part 3: Shift copies */"),
 ("uvAUndo(e.repeat);uvABlockEnd({R:{...SELR},uvA:g,uvD:{dB:d,dR:0}});SELR=",
  "uvAUndo(e.repeat);uvABlockEnd({R:{...SELR},uvA:g,uvD:{dB:d,dR:0},copy:cp});SELR="),
 ("  uvAUndo(e.repeat);uvAPtsBy(d);uvADone(e.repeat)},true);",
  "  uvAUndo(e.repeat);if(cp)uvACloneAt(null);uvAPtsBy(d);uvADone(e.repeat)},true);"),
 ("  copy:{l:'Shift',d:'drag or arrow a copy of the selection (H16)',t:e=>e.shiftKey},",
  "  copy:{l:'Shift',d:'Shift + drag drops a copy of the selected points or of an automation-only range; Shift + arrows copy it one grid step over (H16)',t:e=>e.shiftKey},"),
]
for a, b in R:
    assert s.count(a) == 1, a[:90]
    s = s.replace(a, b)
ANCHOR = "function askChoice(title,text,btns,icon){"
assert s.count(ANCHOR) == 1
JS = r"""/* ---------- task UV H16 part 3 (lane O; heavy list H16): copy an automation selection (Shift means COPY, UV_AKEYS.copy) ----------
   Points: Shift + drag leaves copies where the selected points were (uvACopyStart) and the selection moves on; Shift + arrows copy one grid step over.
   Ranges with automation only: Shift + drag or Shift + arrows write the range's curve at the new place and keep the old one (uvABlockEnd copy). */
/* copies left in place: of a range's gathered points (g = uvAGather) or, with null, of the selected points; returns [{L,q}] */
function uvACloneAt(g){const o=[];if(g){for(const x of g){for(const z of x.o){const k={...z.q,b:z.b};x.L.push(k);o.push({L:x.L,q:k})}x.L.sort((p,q)=>p.b-q.b);uvATouch('p:'+x.id)}return o}
  for(const id of uvASelIds()){const L=(S.pauto||{})[id];if(!L)continue;for(const q of L.slice())if(PSEL.set.has(q)){const k={...q};L.push(k);o.push({L,q:k})}L.sort((p,q)=>p.b-q.b);uvATouch('p:'+id)}return o}
function uvACopyStart(D){D.cp=2;for(const g of D.grp){const L=(S.pauto||{})[g.id||D.id];if(!L)continue;L.push({...g.o,b:g.b,v:g.v});L.sort((p,q)=>p.b-q.b);uvATouch('p:'+(g.id||D.id))}arr.style.cursor='copy'}
/* for other lanes: copy the selected points d beats over as one undo step */
UV_HOOKS.copyAuto=d=>{uvAUndo(false);uvACloneAt(null);const n=uvAPtsBy(d);uvADone(false);return n};
/* ===== end of lane O UV H16 part 3 ===== */
"""
s = s.replace(ANCHOR, JS + ANCHOR)
open(P, 'w', encoding='utf-8').write(s)
print('UV H16 part 3 applied')
