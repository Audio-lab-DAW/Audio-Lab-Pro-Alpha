#!/usr/bin/env python3
"""Task UV-3b (lane O, view engine; the user's UX1 pick S11): coalesced points for freehand drawing, a predicted point for drag ghosts.
Run on a fresh index.html that already has UV-3a: python3 tools/design-lab/uv/uv_4.py [index.html]. Every anchor must occur exactly once.
No other lane's code is edited: one capture-phase listener on the piano roll replays the in-between points through lane A's own handler."""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
assert 'task UV-3a (lane O' in s, 'UV-3a must be in this file first'
assert 'task UV-3b (lane O' not in s, 'UV-3b is already in this file'
for a in ["let pd=null;", "const prPt=e=>{const r=prc.getBoundingClientRect()", "if(pd.k==='paint'){const s=sn?Math.floor(b/sn)*sn:b;",
          "if(pd.k==='cc'){const o=prClip();if(o)pd.last=ccEdit(", "if(pd.k==='vel'){velAt(x,y,h);return}",
          "if(pd.k==='erase'){const n=hitN(c,b,p);", "if(pd.k==='mute'){const n=hitN(c,b,p);", "UV_HOOKS.flinging=()=>!!UVF.f;"]:
    assert s.count(a) == 1, a[:80]
ANCHOR = "function askChoice(title,text,btns,icon){"
assert s.count(ANCHOR) == 1

JS = r"""/* ---------- task UV-3b (lane O, view engine; the user's UX1 pick S11): every pointer point for freehand drawing ----------
   A fast stroke delivers one pointermove per frame, but the browser keeps every point the mouse or pen reported in between
   (getCoalescedEvents). For the piano roll's freehand kinds (paint, erase, mute, velocity and CC drawing) the in-between points are
   handed, oldest first, to lane A's own pointermove handler before the frame's last point, so a quick stroke paints every step,
   erases every note it crosses and draws the CC curve it really made. One drawing per frame as before (the handler only sets dirty).
   Predicted points (getPredictedEvents) never touch a committed result: UV_HOOKS.ahead(e) gives the point the pointer is heading
   to, for a lane that draws a drag ghost (lanes A and F). Off with UVC.on=false. */
const UVC={on:true,max:24,rep:false,kinds:{paint:1,erase:1,mute:1,vel:1,cc:1},n:{ev:0,pts:0}};
function uvCoal(e){try{const a=e.getCoalescedEvents&&e.getCoalescedEvents();return a&&a.length?a:[e]}catch(err){return[e]}}
function uvAhead(e){if(!e)return null;try{const a=e.getPredictedEvents&&e.getPredictedEvents();if(a&&a.length){const q=a[a.length-1];return{clientX:q.clientX,clientY:q.clientY,predicted:true}}}catch(err){}return{clientX:e.clientX,clientY:e.clientY,predicted:false}}
prc.addEventListener('pointermove',e=>{if(UVC.rep||!UVC.on||!pd||!UVC.kinds[pd.k])return;const a=uvCoal(e);if(a.length<2)return;
  const from=Math.max(0,a.length-1-UVC.max);UVC.rep=true;UVC.n.ev++;
  try{for(let i=from;i<a.length-1;i++){const q=a[i];if(!pd||!UVC.kinds[pd.k])break;if(q.clientX===e.clientX&&q.clientY===e.clientY)continue;UVC.n.pts++;
    prc.dispatchEvent(new PointerEvent('pointermove',{clientX:q.clientX,clientY:q.clientY,screenX:q.screenX,screenY:q.screenY,buttons:e.buttons,button:-1,
      altKey:e.altKey,shiftKey:e.shiftKey,ctrlKey:e.ctrlKey,metaKey:e.metaKey,pointerId:e.pointerId,pointerType:e.pointerType,isPrimary:e.isPrimary,pressure:q.pressure,bubbles:false,cancelable:true}))}}
  catch(err){}finally{UVC.rep=false}},true);
UV_HOOKS.ahead=uvAhead;UV_HOOKS.replaying=()=>UVC.rep;
/* ===== end of lane O UV-3b ===== */
"""
s = s.replace(ANCHOR, JS + ANCHOR)
open(P, 'w', encoding='utf-8').write(s)
print('UV-3b applied')
