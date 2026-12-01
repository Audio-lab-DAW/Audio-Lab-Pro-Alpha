#!/usr/bin/env python3
"""Task UV H16 part 2 (lane O; heavy list H16): move an automation selection with the arrow keys, one grid step per press.
Dragging already moves a selection (a group of points across lanes since H8 part 3, a range since H8 part 3). New:
- Left/Right arrow (UV_AKEYS.nudgeL/nudgeR) move the selected automation points one grid step (uvGridStep, the drawn grid) per press;
  held keys make one undo step.
- A range (Ctrl right-drag) moved with the arrow keys takes its automation along: with clips through the clips' arrow move (ajMove),
  a range with automation only by one grid step per press.
Shift + arrows (copy) is part 3. python3 tools/design-lab/uv/uv_h16b.py [index.html]."""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
assert 'task UV H8 part 3' in s, 'H8 part 3 first'
assert 'task UV H16 part 2' not in s, 'already applied'
R = [
 ("e.stopImmediatePropagation();e.preventDefault();UVAS.pt=1;", "e.stopImmediatePropagation();e.preventDefault();UVAS.pt=1;focusArea='arr';"),
 ("  if(SELR){const nr=S.tracks.length-1;SELR={...SELR,b0:Math.max(0,SELR.b0+dx)",
  "  if(SELR&&!stay&&(dx||dr))uvARangeBy(SELR,dx,dr);/* task UV H16 part 2: the range's automation goes along */\n  if(SELR){const nr=S.tracks.length-1;SELR={...SELR,b0:Math.max(0,SELR.b0+dx)"),
 # gather once, used by the drag and by the arrow keys
 ("function uvABlockMove(a,dB,dR){if(!a.R||a.rip)return;if(!a.uvA){a.uvA=[];for(const t of rowsOf(a.R.r0,a.R.r1))for(const id of uvAOwned(t)){const L=S.pauto[id];if(!L||!L.length)continue;a.uvA.push({id,t,L,o:L.filter(q=>q.b>=a.R.b0-1e-6&&q.b<=a.R.b1+1e-6).map(q=>({q,b:q.b}))})}}",
  "function uvAGather(R){const o=[];for(const t of rowsOf(R.r0,R.r1))for(const id of uvAOwned(t)){const L=S.pauto[id];if(!L||!L.length)continue;o.push({id,t,L,o:L.filter(q=>q.b>=R.b0-1e-6&&q.b<=R.b1+1e-6).map(q=>({q,b:q.b}))})}return o}\n"
  "function uvABlockMove(a,dB,dR){if(!a.R||a.rip)return;if(!a.uvA)a.uvA=uvAGather(a.R);"),
]
for a, b in R:
    assert s.count(a) == 1, a[:80]
    s = s.replace(a, b)
ANCHOR = "function askChoice(title,text,btns,icon){"
assert s.count(ANCHOR) == 1
JS = r"""/* ---------- task UV H16 part 2 (lane O; heavy list H16): move an automation selection with the arrow keys ----------
   Left/Right (UV_AKEYS.nudgeL/nudgeR): the selected points move one grid step (uvGridStep) per press; a held key is one undo step.
   A range moved with the arrows (ajMove for its clips) takes its automation (uvARangeBy); a range with only automation moves here.
   Shift + arrows are left to the clips' bigger step until part 3 (copy). */
const UVK={top:null,t:0,cT:0};
function uvARangeBy(R,dx,dr){const g=uvAGather(R);if(g.length)uvABlockEnd({R:{...R},uvA:g,uvD:{dB:dx,dR:dr}})}
function uvAUndo(rep){const now=performance.now();if(!(rep&&now-UVK.t<700&&UNDO.length&&UNDO[UNDO.length-1]===UVK.top))pushUndo();UVK.top=UNDO[UNDO.length-1];UVK.t=now}
function uvADone(rep){dirty=true;clearTimeout(UVK.cT);if(rep)UVK.cT=setTimeout(()=>changed(false),90);else changed(false)}
/* moves the selected points by d beats (not before 0); returns how many moved */
function uvAPtsBy(d){let n=0;const ids=uvASelIds();for(const id of ids){const L=(S.pauto||{})[id];if(!L)continue;for(const q of L)if(PSEL.set.has(q)){q.b=Math.max(0,Math.round((q.b+d)*1e6)/1e6);n++}L.sort((a,z)=>a.b-z.b);uvATouch('p:'+id)}return n}
addEventListener('keydown',e=>{const K=UV_AKEYS,k=e.key;const dir=k===K.nudgeL.k?-1:k===K.nudgeR.k?1:0;if(!dir||e.altKey||e.metaKey||e.ctrlKey||uvAk('copy',e))return;
  if(PD||focusArea!=='arr'||(typeof ad!=='undefined'&&ad)||(typeof ajBlock==='function'&&ajBlock(e)))return;
  const st=uvGridStep();
  if(SELR){if(SELCS.size)return;/* the clips' arrow move (ajMove) takes the automation along */
    const g=uvAGather(SELR);if(!g.length)return;e.preventDefault();e.stopImmediatePropagation();const d=dir<0?-Math.min(st,SELR.b0):st;if(d===0)return;
    uvAUndo(e.repeat);uvABlockEnd({R:{...SELR},uvA:g,uvD:{dB:d,dR:0}});SELR={...SELR,b0:SELR.b0+d,b1:SELR.b1+d};uvADone(e.repeat);return}
  if(!PSEL.set.size||!(UVAS.pt||!(SELCS.size||selC)))return;/* points clicked last, or no clip selected */
  let has=false;for(const id of uvASelIds()){const L=(S.pauto||{})[id];if(L&&L.some(q=>PSEL.set.has(q))){has=true;break}}if(!has)return;
  e.preventDefault();e.stopImmediatePropagation();let d=dir*st;if(d<0){let m=1e9;for(const id of uvASelIds())for(const q of(S.pauto||{})[id]||[])if(PSEL.set.has(q))m=Math.min(m,q.b);d=Math.max(d,-m)}if(Math.abs(d)<1e-9)return;
  uvAUndo(e.repeat);uvAPtsBy(d);uvADone(e.repeat)},true);
/* for other lanes (a menu or a controller): move the selected points by d beats as one undo step */
UV_HOOKS.nudgeAuto=d=>{uvAUndo(false);const n=uvAPtsBy(d);uvADone(false);return n};
/* ===== end of lane O UV H16 part 2 ===== */
"""
s = s.replace(ANCHOR, JS + ANCHOR)
open(P, 'w', encoding='utf-8').write(s)
print('UV H16 part 2 applied')
