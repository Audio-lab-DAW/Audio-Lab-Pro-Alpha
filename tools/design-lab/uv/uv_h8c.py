#!/usr/bin/env python3
"""Task UV H8 part 3 (lane O; heavy list H8): box selections take automation along.
- Ctrl right-drag (Control-drag on a Mac, Alt as before) draws a range (SELR): copy, cut, Delete and dragging the range now take the
  parameter automation of those rows with the clips (clip envelopes already went along, they live in the clips). The range's edges keep the
  curve: values at the edges are written as points, so what is left outside does not change.
- A plain right-drag box picks the automation points inside it too (several lanes at once), next to the clips it touches. Cmd+C / Cmd+V copy
  and paste them at the playhead (into the same lanes; with clips, into the rows the clips land on).
- PSEL (the one point selection, PSEL.id + PSEL.set) learns several lanes (PSEL.ids); no second selection system.
python3 tools/design-lab/uv/uv_h8c.py [index.html]."""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
assert 'task UV H8 part 5' in s, 'H8 part 5 first'
assert 'task UV H8 part 3' not in s, 'already applied'
R = [
 # PSEL across lanes
 ("const SL=PSEL.id===LI.id?PSEL.set:null;", "const SL=uvAInSel(LI.id)?PSEL.set:null;"),
 ("let h=-1;const SL=PSEL.id===id?PSEL.set:null;", "let h=-1;const SL=uvAInSel(id)?PSEL.set:null;"),
 ("e.stopImmediatePropagation();e.preventDefault();\n  if(H.h>0){pushUndo();",
  "e.stopImmediatePropagation();e.preventDefault();UVAS.pt=1;\n  if(H.h>0){pushUndo();"),
 ("if(PSEL.id!==H.id){PSEL.id=H.id;PSEL.set=new Set()}if(e.shiftKey){if(PSEL.set.has(q)&&H.i>=0)PSEL.set.delete(q);else PSEL.set.add(q)}else if(!PSEL.set.has(q)){PSEL.set=new Set([q])}",
  "if(!uvAInSel(H.id)){PSEL.id=H.id;PSEL.ids=null;PSEL.set=new Set()}if(uvAk('addSel',e)){if(PSEL.set.has(q)&&H.i>=0)PSEL.set.delete(q);else PSEL.set.add(q)}else if(!PSEL.set.has(q)){PSEL.id=H.id;PSEL.ids=null;PSEL.set=new Set([q])}"),
 ("const grp=[...PSEL.set].filter(o=>(S.pauto[H.id]||[]).includes(o)).map(o=>({o,b:o.b,v:o.v}));", "const grp=uvAGrp(H.id);"),
 ("S.pauto[PD.id].sort((a,z)=>a.b-z.b);uvAPrev(PD.id,q.v);uvATouch('p:'+PD.id)});", "uvASortGrp(PD);uvAPrev(PD.id,q.v)});"),
 ("function paDelSel(){if(!PSEL.id||!PSEL.set.size)return false;const L=(S.pauto||{})[PSEL.id];if(!L)return false;pushUndo();S.pauto[PSEL.id]=L.filter(q=>!PSEL.set.has(q));",
  "function paDelSel(){if(!PSEL.id||!PSEL.set.size)return false;const L=(S.pauto||{})[PSEL.id];if(!L&&!PSEL.ids)return false;pushUndo();for(const id of uvASelIds())if(S.pauto[id])S.pauto[id]=S.pauto[id].filter(q=>!PSEL.set.has(q));"),
 ("arr.addEventListener('contextmenu',e=>{const{x,y}=arrPt(e);const H=paHit(x,y);if(!H)return;if(H.i>=0&&!(PSEL.id===H.id&&PSEL.set.has(H.pts[H.i]))){PSEL.id=H.id;PSEL.set=new Set([H.pts[H.i]])}if(PSEL.id===H.id&&PSEL.set.size)",
  "arr.addEventListener('contextmenu',e=>{if((RS&&!RS.fake)||performance.now()-RSEND<450)return;/* task UV H8 part 3: a right-drag box is not a right-click */const{x,y}=arrPt(e);const H=paHit(x,y);if(!H)return;if(H.i>=0&&!(uvAInSel(H.id)&&PSEL.set.has(H.pts[H.i]))){PSEL.id=H.id;PSEL.ids=null;PSEL.set=new Set([H.pts[H.i]])}if(uvAInSel(H.id)&&PSEL.set.size)"),
 ("PSEL.set.size&&!/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)){if(paDelSel()){e.preventDefault();e.stopImmediatePropagation()}}",
  "PSEL.set.size&&!/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)){if(paDelSel()&&!SELR&&(UVAS.pt||!(SELCS.size||selC))){e.preventDefault();e.stopImmediatePropagation()}}"),
 # box select: the key from UV_AKEYS, points in the plain box
 ("alt:e.altKey||e.ctrlKey,", "alt:uvAk('withClips',e),"),
 ("dirty=true;if(!AKA)AKA=requestAnimationFrame(akAuto)}", "uvAMarq(R);dirty=true;if(!AKA)AKA=requestAnimationFrame(akAuto)}"),
 # dragging a range
 ("r1:clamp(ad.R.r1+dR,0,S.tracks.length-1)}}dirty=true;return}", "r1:clamp(ad.R.r1+dR,0,S.tracks.length-1)}}uvABlockMove(ad,dB,dR);dirty=true;return}"),
 ("{const a=ad;ad=null;const nb=a.rip?0:akCommit(a.items,a.dup);", "{const a=ad;ad=null;uvABlockEnd(a);const nb=a.rip?0:akCommit(a.items,a.dup);"),
 # Delete on a range
 ("pushUndo();if(SELR){for(const{t,c} of rangeLift(SELR))t.clips=t.clips.filter(q=>q!==c)}else for(const t of S.tracks)",
  "pushUndo();if(SELR){uvAClearR(SELR);for(const{t,c} of rangeLift(SELR))t.clips=t.clips.filter(q=>q!==c)}else for(const t of S.tracks)"),
 # copy, cut, paste
 ("  if(SELR){const snap=", "  if(UVAS.pt&&!SELR){const P=uvACollectP(null,[]);if(P)return P}/* task UV H8 part 3: points clicked last */\n  if(SELR){const snap="),
 ("dirty=true;return base(items)}", "dirty=true;return uvACollectR(base(items),items,SELR)}"),
 ("if(ids.length){const items=[];S.tracks.forEach((t,ri)=>t.clips.forEach(c=>{if(ids.includes(c.id))items.push({ri,c:cj(c)})}));return base(items)}",
  "if(ids.length){const items=[];S.tracks.forEach((t,ri)=>t.clips.forEach(c=>{if(ids.includes(c.id))items.push({ri,c:cj(c)})}));return uvACollectP(base(items),items)}\n  if(PSEL.set.size&&!SELR){const P=uvACollectP(null,[]);if(P)return P}"),
 ("const n=P.kind==='clips'?P.rows.length:", "const n=P.kind==='auto'?uvACount(P):P.kind==='clips'?P.rows.length:"),
 ("P.kind==='notes'?'note'+(n>1?'s':''):'clip'", "P.kind==='notes'?'note'+(n>1?'s':''):P.kind==='auto'?'automation point'+(n>1?'s':''):'clip'"),
 ("if(cut){pushUndo();if(P.kind==='notes')", "if(cut){pushUndo();uvACut(P);if(P.kind==='notes')"),
 ("const at=Math.max(0,Math.round(curDisp()*4)/4),ti0=",
  "if(P.kind==='auto'){const at=Math.max(0,Math.round(curDisp()*4)/4),n=uvAPaste(P,at,0,null);changed(false);dirty=true;toast(n?'Pasted '+n+' automation point'+(n>1?'s':'')+' at bar '+(Math.floor(at/4)+1):'Nothing to paste here: those parameters are gone.');return true}\n  const at=Math.max(0,Math.round(curDisp()*4)/4),ti0="),
 ("if(a2l.length)a2dCommit(a2l);SELR=null;SELCS=new Set(ids);", "const uvN=P.auto?uvAPaste(P,at,ti0,rowMap):0;if(a2l.length)a2dCommit(a2l);SELR=null;SELCS=new Set(ids);"),
 ("' to audio…':''));return true}", "' to audio…':'')+(uvN?' · with automation':''));return true}"),
]
for a, b in R:
    assert s.count(a) == 1, a[:80]
    s = s.replace(a, b)
ANCHOR = "function askChoice(title,text,btns,icon){"
assert s.count(ANCHOR) == 1
JS = r"""/* ---------- task UV H8 part 3 (lane O; heavy list H8): box selections take automation along ----------
   Ctrl right-drag (UV_AKEYS.withClips) draws a range: copy, cut, Delete and dragging it take the parameter automation of its rows with the clips
   (clip envelopes go along inside the clips). The value at each edge is written as a point, so the curve outside the range keeps its shape.
   A plain right-drag box also picks the automation points inside it, on several lanes at once (PSEL.ids next to PSEL.id; no second selection).
   Copy and paste: points go back into their own lanes at the playhead; with clips, into the rows the clips land on (the track part of the
   parameter's id follows the row; a parameter the row does not have is skipped). Clipboard: P.auto = [{ri,tid,id,a,len,pts}] next to P.rows,
   or P.kind 'auto' for points alone. UVAS.pt: the last click was on an automation point (copy and Delete then mean the points). */
const UVAS={pt:0};
addEventListener('pointerdown',()=>{UVAS.pt=0},true);
function uvAInSel(id){return PSEL.id===id||!!(PSEL.ids&&PSEL.ids.has(id))}
function uvASelIds(){return PSEL.ids?[...PSEL.ids]:PSEL.id?[PSEL.id]:[]}
function uvAOwned(t){const o=[];for(const id of Object.keys(S.pauto||{}))if(paOwner(id)===t)o.push(id);return o}
function uvADef(id){const e=PAREG.get(id);try{return e?e.spec.n(e.get()):.5}catch(err){return .5}}
function uvACount(P){let n=0;for(const e of P.auto||[])n+=e.pts.length;return n}
/* the selected points of every selected lane, for a group drag */
function uvAGrp(id0){const o=[];for(const id of uvASelIds()){const L=(S.pauto||{})[id];if(L)for(const q of L)if(PSEL.set.has(q))o.push({o:q,b:q.b,v:q.v,id})}
  if(!o.length){const L=(S.pauto||{})[id0]||[];for(const q of L)if(PSEL.set.has(q))o.push({o:q,b:q.b,v:q.v,id:id0})}return o}
function uvASortGrp(D){const ids=new Set([D.id]);for(const g of D.grp)if(g.id)ids.add(g.id);for(const id of ids){const L=S.pauto[id];if(L)L.sort((a,z)=>a.b-z.b);uvATouch('p:'+id)}}
/* the curve between b0 and b1 as points relative to b0, with a point at each edge */
function uvAGrab(L,b0,b1,def){const e=1e-6,o=L.filter(q=>q.b>=b0-e&&q.b<=b1+e).map(q=>({b:q.b-b0,v:q.v,...(q.c!=null?{c:q.c}:{})}));
  if(!o.length||o[0].b>e)o.unshift({b:0,v:envAt(L,b0,def)});if(o[o.length-1].b<b1-b0-e)o.push({b:b1-b0,v:envAt(L,b1,def)});return o}
/* remove the points between b0 and b1; the values at the edges stay, so nothing outside changes */
function uvAClear(L,b0,b1,def){if(!L||!L.length)return;const e=1e-6,va=envAt(L,b0,def),vb=envAt(L,b1,def),lf=L.filter(q=>q.b<b0-e),rt=L.filter(q=>q.b>b1+e);
  L.splice(0,L.length,...(lf.length||rt.length?[...lf,{b:b0,v:va},{b:b1,v:vb},...rt]:[]))}
function uvAClearR(R){for(const t of rowsOf(R.r0,R.r1))for(const id of uvAOwned(t))uvAClear(S.pauto[id],R.b0,R.b1,uvADef(id));for(const id of Object.keys(S.pauto||{}))uvATouch('p:'+id)}
/* write pts (relative to s) over s..s+len of a lane; the lane keeps its values just outside */
function uvAPut(id,s,len,pts,def){S.pauto=S.pauto||{};const L=S.pauto[id]=S.pauto[id]||[],e=1e-6,va=envAt(L,s,def),vb=envAt(L,s+len,def),has=L.length>0,lf=L.filter(q=>q.b<s-e),rt=L.filter(q=>q.b>s+len+e);
  for(const q of pts)q.b=Math.max(0,s+q.b);const o=[...lf];
  if(has&&!(pts.length&&Math.abs(pts[0].b-s)<e&&Math.abs(pts[0].v-va)<1e-4))o.push({b:Math.max(0,s),v:va});o.push(...pts);
  if(has&&!(pts.length&&Math.abs(pts[pts.length-1].b-s-len)<e&&Math.abs(pts[pts.length-1].v-vb)<1e-4))o.push({b:Math.max(0,s+len),v:vb});o.push(...rt);
  L.splice(0,L.length,...o);uvATouch('p:'+id)}
function uvAWrap(P,E){if(!E.length)return P;if(P){P.auto=E;return P}return{v:1,kind:'auto',rows:[],auto:E,len:Math.max(...E.map(e=>e.a+e.len))}}
/* a range: the automation of its rows, relative to where the copied clips start */
function uvACollectR(P,items,R){const b0o=items.length?Math.min(...items.map(i=>i.c.start)):R.b0,r0o=items.length?Math.min(...items.map(i=>i.ri)):Math.min(R.r0,R.r1),E=[];
  for(const t of rowsOf(R.r0,R.r1)){const ri=S.tracks.indexOf(t);for(const id of uvAOwned(t)){const L=S.pauto[id];if(!L||!L.length)continue;E.push({ri:ri-r0o,tid:t.id,id,a:R.b0-b0o,len:R.b1-R.b0,pts:uvAGrab(L,R.b0,R.b1,uvADef(id))})}}
  return uvAWrap(P,E)}
/* the selected points (a box or clicks), with the clips of the same box when there are any */
function uvACollectP(P,items){if(!PSEL.set.size)return P;const by=[];for(const id of uvASelIds()){const L=(S.pauto||{})[id];if(!L)continue;const q=L.filter(o=>PSEL.set.has(o));if(q.length)by.push({id,q})}
  if(!by.length)return P;const mb=Math.min(...by.map(x=>x.q[0].b)),b0o=P&&items.length?Math.min(...items.map(i=>i.c.start)):mb,r0o=P&&items.length?Math.min(...items.map(i=>i.ri)):0;
  return uvAWrap(P,by.map(({id,q})=>{const t=paOwner(id),a=q[0].b;return{ri:t?S.tracks.indexOf(t)-r0o:0,tid:t?t.id:null,id,a:a-b0o,len:q[q.length-1].b-a,pts:q.map(o=>({b:o.b-a,v:o.v,...(o.c!=null?{c:o.c}:{})}))}}))}
/* paste: own lanes for points alone; with clips, the row the clips land on. The pasted points become the selection. */
function uvAPaste(P,at,ti0,rowMap){if(!P||!P.auto||!P.auto.length)return 0;let ok=null;try{ok=new Set(paEnum().map(e=>e.id))}catch(err){ok=new Set()}const nid=new Set(),ns=new Set();let n=0,lanes=0;
  for(const en of P.auto){let id=en.id,t=en.tid?S.tracks.find(q=>q.id===en.tid):null;
    if(P.kind!=='auto'&&en.tid){const tt=(rowMap&&rowMap.get(en.ri))||S.tracks[ti0+en.ri];if(!tt)continue;if(tt.id!==en.tid){id=en.id.split(':').map(p=>p===en.tid?tt.id:p).join(':');t=tt}}
    if(!ok.has(id)&&!(S.pauto&&S.pauto[id]))continue;const pts=en.pts.map(o=>({...o}));uvAPut(id,at+en.a,en.len,pts,uvADef(id));for(const o of pts)ns.add(o);nid.add(id);n+=pts.length;
    if(t){t.lanes=t.lanes||[];if(!t.lanes.includes('p:'+id)){t.lanes.push('p:'+id);lanes++}}}
  if(nid.size){PSEL.ids=nid;PSEL.id=[...nid][0];PSEL.set=ns}if(lanes)renderHeaders();return n}
function uvACut(P){if(!P||!P.auto)return;if(SELR){uvAClearR(SELR);return}for(const id of uvASelIds())if(S.pauto&&S.pauto[id]){S.pauto[id]=S.pauto[id].filter(q=>!PSEL.set.has(q));uvATouch('p:'+id)}PSEL.set=new Set()}
/* dragging a range: the points inside follow in time while dragging; on release the range's curve is written where it landed (another row:
   the same parameter of that row, when it has it) */
function uvABlockMove(a,dB,dR){if(!a.R||a.rip)return;if(!a.uvA){a.uvA=[];for(const t of rowsOf(a.R.r0,a.R.r1))for(const id of uvAOwned(t)){const L=S.pauto[id];if(!L||!L.length)continue;a.uvA.push({id,t,L,o:L.filter(q=>q.b>=a.R.b0-1e-6&&q.b<=a.R.b1+1e-6).map(q=>({q,b:q.b}))})}}
  a.uvD={dB,dR};for(const g of a.uvA){for(const z of g.o)z.q.b=Math.max(0,z.b+dB);g.L.sort((p,q)=>p.b-q.b)}}
function uvABlockEnd(a){if(!a||!a.uvA||!a.uvA.length||!a.uvD)return;const R=a.R,len=R.b1-R.b0,{dB,dR}=a.uvD;for(const g of a.uvA){for(const z of g.o)z.q.b=z.b;g.L.sort((p,q)=>p.b-q.b)}
  if(Math.abs(dB)<1e-9&&!dR)return;let ok=null;try{ok=new Set(paEnum().map(e=>e.id))}catch(err){ok=new Set()}
  const G=a.uvA.map(g=>({g,pts:uvAGrab(g.L,R.b0,R.b1,uvADef(g.id))}));for(const{g} of G)uvAClear(g.L,R.b0,R.b1,uvADef(g.id));let lanes=0;
  for(const{g,pts} of G){let id=g.id;if(dR){const tt=S.tracks[S.tracks.indexOf(g.t)+dR];if(tt){const nid=g.id.split(':').map(p=>p===g.t.id?tt.id:p).join(':');if(ok.has(nid)||(S.pauto[nid])){id=nid;tt.lanes=tt.lanes||[];if(!tt.lanes.includes('p:'+id)){tt.lanes.push('p:'+id);lanes++}}}}
    uvAPut(id,R.b0+dB,len,pts,uvADef(id))}if(lanes)renderHeaders()}
/* a plain right-drag box: the automation points inside it (Shift keeps what was selected) */
function uvAMarq(R){const r=R.rect;if(!r)return;if(R.psb===undefined)R.psb=R.sh?{ids:uvASelIds(),set:new Set(PSEL.set)}:null;
  const set=new Set(R.psb?R.psb.set:[]),ids=new Set(R.psb?R.psb.ids:[]);
  S.tracks.forEach((t,i)=>{if(HIDT.has(t)||!t.lanes)return;t.lanes.forEach((k,j)=>{if(!k.startsWith('p:'))return;const top=AY+TRY[i]+V.th+j*LH-V.y;if(top>r.y1||top+LH<r.y0)return;const id=k.slice(2);
    for(const q of(S.pauto||{})[id]||[]){const px=X0+(q.b-V.x)*V.ppb,py=top+3+(1-q.v)*(LH-6);if(px>=r.x0&&px<=r.x1&&py>=r.y0&&py<=r.y1){set.add(q);ids.add(id)}}})});
  const old=PSEL.set,same=old.size===set.size&&[...set].every(q=>old.has(q));UVAS.pt=0;if(same)return;
  for(const id of new Set([...uvASelIds(),...ids]))uvATouch('p:'+id);PSEL.set=set;PSEL.ids=ids.size?ids:null;PSEL.id=ids.size?[...ids][0]:PSEL.id}
UV_HOOKS.autoSel=()=>({ids:uvASelIds(),n:PSEL.set.size});
/* ===== end of lane O UV H8 part 3 ===== */
"""
s = s.replace(ANCHOR, JS + ANCHOR)
open(P, 'w', encoding='utf-8').write(s)
print('UV H8 part 3 applied')
