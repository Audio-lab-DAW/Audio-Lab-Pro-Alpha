#!/usr/bin/env python3
"""Task UV H28 part 1 (lane O, the user's H23 and H28): what is inside the clips shows through every glass surface.
- The glass engine's arrangement picture (gleBuild, shared by the docked header glass and every floating glass layer) held only lanes
  and clip rectangles. It now also carries: MIDI notes (one rectangle each), audio waveforms (up to UVX.wBars bars per clip),
  automation hairlines over clips (lanes folded, as dsAutoOver draws them) and open automation lanes (row, curve and its fill).
  All in scene units (x in beats, y in px of the track stack), so scroll and zoom never rebuild it; per clip the rectangles are
  cached (UVX.C) and rebuilt only when that clip changed. A new list is made only when the song changed (changed(), at most
  every UVX.gap ms) or a slow check (once a second, only while the glass engine runs) sees other edits (recording, automation write).
- Device boxes (H28 a): a painted copy left a hole for every canvas that had once been a live display (_glfS), also after it
  dropped out of the 12 live displays glfSlow keeps; now only canvases that are live displays right now leave a hole, the others
  are painted into the copy, and the copies repaint when that set changes.
python3 tools/design-lab/uv/uv_h28a.py [index.html]"""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
assert 'task UV H28 part 1' not in s, 'already applied'
R = [
 ("if(tg==='CANVAS'){if(!big)continue;if(e._glfS){holes.push(r);continue}",
  "if(tg==='CANVAS'){if(!big)continue;if(e._glfS&&UVP.live&&UVP.live.has(e._glfS)){holes.push(r);continue}/* task UV H28 part 1: only live displays leave a hole */"),
 ("function uvPSlow(n){if(!UVP.on)return;const vw=innerWidth,vh=innerHeight;",
  "function uvPSlow(n){if(!UVP.on)return;{const ks=(GLF.disp||[]).map(d=>d.k).sort().join(',');if(ks!==UVP.liveK){UVP.liveK=ks;UVP.live=new Set((GLF.disp||[]).map(d=>d.k));for(const T of UVP.T)T.dirty=true}}/* task UV H28 part 1 */const vw=innerWidth,vh=innerHeight;"),
]
for a, b in R:
    assert s.count(a) == 1, ('anchor', s.count(a), a[:90])
    s = s.replace(a, b)
BLOCK = r"""/* ====================== task UV H28 part 1 (lane O, the user's H23 and H28): what is inside the clips shows through the glass ======================
   gleBuild's picture (the docked header glass and every floating glass layer blur it) gets notes, waveforms, automation hairlines over clips
   and open automation lanes, in scene units (x beats, y px): scroll and zoom never rebuild it. Rectangles cached per clip (UVX.C, key = what the
   clip draws); a new list only when the song changed: changed() (at most every UVX.gap ms) or a slow check once a second while the glass engine
   runs (recording, automation write). Nothing runs while the glass engine is off. Hook UV_HOOKS.glassContent(). */
const UVX={on:true,ver:0,vs:0,t:0,tm:0,pt:0,ps:'',gap:150,C:new Map(),wBars:160,max:60000,lw:1.5,n:{build:0,ms:0,rects:0,hit:0,miss:0,cut:0}};
{const _c=changed;changed=function(){UVX.ver++;return _c.apply(this,arguments)}}
/* a cheap check of what changes without changed(): counts and ends of notes and points, the open lanes */
function uvXQuick(){let h=0x1234;const m=x=>{h=(Math.imul(h^(x|0),0x9E3779B1)+0x7F4A7C15)|0};
  for(const t of S.tracks){m(t.lanes?t.lanes.length:0);if(t.lanes)for(const k of t.lanes)h=gleStr(h,k);for(const c of t.clips){const N=c.notes;if(N){m(N.length);if(N.length){m(N[0].s*997);m(N[N.length-1].s*991+N[N.length-1].p)}}
    if(c.env)for(const k in c.env){const p=c.env[k];if(p&&p.length){m(p.length);m(p[p.length-1].v*4096+p[p.length-1].b*64)}}}}
  if(S.pauto)for(const id in S.pauto){const p=S.pauto[id];if(p&&p.length){m(p.length);m(p[p.length-1].v*4096+p[p.length-1].b*64)}}return h}
function uvXSig(){const now=performance.now();if(UVX.ver!==UVX.vs){if(now-UVX.t>=UVX.gap){UVX.vs=UVX.ver;UVX.t=now}else if(!UVX.tm)UVX.tm=setTimeout(()=>{UVX.tm=0;dirty=true},UVX.gap)}
  if(now-UVX.pt>1000){UVX.pt=now;const q=uvXQuick();if(q!==UVX.ps){UVX.ps=q;UVX.vs=++UVX.ver;UVX.t=now}}return UVX.vs}
/* a line of points [b, v] from an envelope between e0 and e1 (curves in 14 steps, as envTrace) */
function uvXPoly(pts,def,e0,e1){const out=[[e0,envAt(pts,e0,def)]];for(let i=0;i<pts.length;i++){const q=pts[i],p=pts[i-1];
    if(p&&p.c&&q.b>e0&&p.b<e1){for(let k=1;k<14;k++){const t=k/14,b=p.b+(q.b-p.b)*t;if(b>e0&&b<e1)out.push([b,p.v+(q.v-p.v)*crvF(t,p.c)])}}
    if(q.b>e0&&q.b<e1)out.push([q.b,q.v])}out.push([e1,envAt(pts,e1,def)]);return out}
/* the line as rectangles: short steps lw px high (at most 32 per segment), a vertical piece where it jumps; fill = rectangles down to yb */
function uvXLine(out,P,yf,col,a,lw,yb,fa){for(let i=1;i<P.length;i++){const b0=P[i-1][0],b1=P[i][0],y0=yf(P[i-1][1]),y1=yf(P[i][1]),dy=y1-y0,db=b1-b0;
  if(db>1e-9){const n=Math.min(32,Math.max(1,Math.ceil(Math.abs(dy)/lw)));for(let k=0;k<n;k++){const x=b0+db*k/n,y=y0+dy*(k+.5)/n;out.push({x,y:y-lw/2,w:db/n,h:lw,color:col,alpha:a});if(fa&&yb>y)out.push({x,y,w:db/n,h:yb-y,color:col,alpha:fa})}}
  if(Math.abs(dy)>=6||db<=1e-9&&Math.abs(dy)>.5)out.push({x:b0,y:Math.min(y0,y1),w:lw,h:Math.abs(dy),color:col,alpha:a,mode:5})}}
/* one clip's rectangles (absolute scene units) */
function uvXClip(t,c,y,x0,ov,pk){const th=V.th,top=lfClipTop(th),by=y+2+top,bh=th-5-top,mu=c.mute||(t.mute&&!t.solo),col=mu?'#5b5f66':(TH.cmix?thMix(t.color):t.color),
  inkS=TH.wave==='dark'?shade(col,-.74):shade(col,.42),key=x0+'|'+y+'|'+th+'|'+top+'|'+inkS+'|'+clipSig(t,c)+'|'+(ov?pk:'-')+'|'+UVX.wBars;let e=UVX.C.get(c.id);
  if(e&&e.key===key){UVX.n.hit++;e.u=UVX.n.build;return e.r}UVX.n.miss++;const r=[],ink=gleCol(inkS);
  if(c.notes&&c.notes.length&&bh-6>=2){const h=bh-6,yy=by+3;let lo=127,hi=0;for(const n of c.notes){if(n.p<lo)lo=n.p;if(n.p>hi)hi=n.p}const span=hi-lo+1,nh=Math.max(1,Math.min(5,h/span));
    for(const n of c.notes){if(n.s+n.l<=c.off||n.s>=c.off+c.len)continue;const s=Math.max(n.s,c.off),e2=Math.min(n.s+n.l,c.off+c.len);
      r.push({x:x0+s-c.off,y:yy+(span===1?(h-nh)/2:(hi-n.p)/(span-1||1)*(h-nh)),w:Math.max(e2-s,.02),h:nh,color:ink,alpha:n.m?.4:.95})}}
  else if(!c.notes){const B=srcView(c);if(B&&B.peaks&&B.full>0&&bh>=8){const P=B.peaks,N=P.length/2,ga=Math.pow(10,(c.gain||0)/20),nb=Math.max(1,Math.min(UVX.wBars,Math.ceil(c.len*8))),bw=c.len/nb,mid=by+bh/2,hh=(bh-4)/2;
    for(let k=0;k<nb;k++){const a0=Math.floor((c.off+k*bw)/B.full*N),a1=Math.max(a0+1,Math.ceil((c.off+(k+1)*bw)/B.full*N));let mx=-9,mn=9;for(let q=Math.max(0,a0);q<Math.min(N,a1);q++){const L=P[2*q],H=P[2*q+1];if(H>mx)mx=H;if(L<mn)mn=L}
      if(mx<mn)continue;const y0=mid-Math.min(1,mx*ga)*hh,y1=mid-Math.max(-1,mn*ga)*hh;if(y1-y0>.3)r.push({x:x0+k*bw,y:y0,w:bw,h:y1-y0,color:ink,alpha:.9})}}}
  if(ov&&bh>=16){const yf=v=>by+3+(1-v)*(bh-6);
    if(c.env)for(const k of ENVK){const p=c.env[k];if(!p||!p.length||(c.envOff&&c.envOff[k]))continue;uvXLine(r,uvXPoly(p,ENVDEF[k],0,c.len).map(q=>[x0+q[0],q[1]]),yf,gleCol(dsAutoCol(k)),1,UVX.lw)}
    if(S.pauto)for(const id of dsAutoIds(t)){const p=S.pauto[id];if(p&&p.length)uvXLine(r,uvXPoly(p,.5,c.start,c.start+c.len).map(q=>[x0+q[0]-c.start,q[1]]),yf,gleCol(dsAutoCol('p:'+id)),1,UVX.lw)}}
  UVX.C.set(c.id,{key,r,u:UVX.n.build});return r}
/* everything for the scene: clip contents and the open lanes */
function uvXBuild(L){const t0=performance.now();UVX.n.build++;const ex=[],lanes=[],th=V.th,end=Math.max(songEnd(),loopEnd())+64;let cut=0;
  for(let i=0;i<S.tracks.length;i++){const t=S.tracks[i];if(HIDT.has(t))continue;const y=TRY[i],pm=PREVMAP&&(!PREVT||PREVT.has(t.id)),ov=!(t.lanes&&t.lanes.length);
    let pk='';if(ov&&S.pauto)for(const id of dsAutoIds(t)){const p=S.pauto[id];if(p&&p.length)pk+=id+':'+p.length+':'+p.map(q=>q.b+','+q.v+','+(q.c||0)).join(';')+'|'}
    for(const c of t.clips){if(BOOTF!=null&&hashU(c.id)>=BOOTF)continue;const r=uvXClip(t,c,y,pm?PREVMAP(c.start):c.start,ov,pk);if(ex.length+r.length>UVX.max){cut++;continue}for(const q of r)ex.push(q)}
    if(!ov)t.lanes.forEach((k,j)=>{const top=y+th+j*LH;lanes.push({y:top,h:LH,color:[0,0,0,.28]});if(/^tk:/.test(k))return;const LI=laneInfo(k),col=gleCol(LI.col),yf=v=>top+3+(1-v)*(LH-6),lw=Math.max(UVX.lw,lfAutoLine()*1.5);
      if(LI.id){if(LI.pts.length)uvXLine(ex,uvXPoly(LI.pts,LI.def,0,end),yf,col,1,lw,top+LH,.11)}
      else for(const c of t.clips){const p=c.env&&c.env[k];if(!p||!p.length)continue;const x0=pm?PREVMAP(c.start):c.start,off=c.envOff&&c.envOff[k];uvXLine(ex,uvXPoly(p,LI.def,0,c.len).map(q=>[x0+q[0],q[1]]),yf,col,off?.35:1,lw,top+LH,off?.04:.11)}})}
  if(UVX.C.size>64)for(const[k,e] of UVX.C)if(e.u!==UVX.n.build)UVX.C.delete(k);
  /* under the darker area after the song end, which stays the last rectangle */
  const last=L.clips.length?L.clips[L.clips.length-1]:null;L.clips=(last?L.clips.slice(0,-1):L.clips).concat(ex,last?[last]:[]);
  const ll=L.lanes.length?L.lanes[L.lanes.length-1]:null;L.lanes=(ll?L.lanes.slice(0,-1):L.lanes).concat(lanes,ll?[ll]:[]);
  UVX.n.rects=ex.length;UVX.n.cut=cut;UVX.n.ms=+(performance.now()-t0).toFixed(2)}
{const _sig=gleSig;gleSig=function(){let h=_sig.apply(this,arguments);if(UVX.on)h=gleStr(h,'uvx'+uvXSig()+'|'+LH+'|'+(TH.wave||'')+'|'+(TH.cmix||''));return h}}
{const _b=gleBuild;gleBuild=function(){const L=_b.apply(this,arguments);if(UVX.on&&L&&L.clips)try{uvXBuild(L)}catch(e){console.error('AudioLab glass content',e)}return L}}
UV_HOOKS.glassContent=()=>({...UVX.n,cached:UVX.C.size,ver:UVX.ver});
/* ===== end of lane O UV H28 part 1 ===== */
"""
A = 'function askChoice(title,text,btns,icon){'
assert s.count(A) == 1
s = s.replace(A, BLOCK + A)
open(P, 'w', encoding='utf-8').write(s)
print('uv_h28a applied')
