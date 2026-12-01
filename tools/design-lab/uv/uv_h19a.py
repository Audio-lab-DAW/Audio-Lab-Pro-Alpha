#!/usr/bin/env python3
"""Task UV H19 part 1 (lane O; moved from lane A by the user, 1 Dec 01:46): clips and the grid behind the glass track headers.
What v0.415 left: the header glass showed the clips only as a heavily frosted colour wash (the glass engine's backdrop has the clip
rectangles but no grid, and every docked panel samples the fully blurred picture), and the ruler numbers ran on under the header column.
- Glass engine: a panel option `clear` (0 to 1) mixes the backdrop before the blur (the quarter-size picture the engine already draws)
  into that panel, so it is frosted only lightly. The Gaussian of GV H4 now writes into a third target so the sharp level stays.
  One more texture lookup per pixel of that panel, one quarter-size texture; no new pass.
- Glass engine: scene rectangles of mode 5 = a line placed in beats with a width in screen px (the grid).
- App: the scene gets the grid (bar lines, phrases stronger, beats when zoomed in), rebuilt only when the grid step changes (gleSig);
  the header glass gets clear = UVG.clr x Glass transparency (`uvHgClr`).
- drawArr: the ruler numbers, the loop label and the section bar are clipped to the grid area (`uvGridClip`), never under the
  header column (Tracks, Controls, Compact) on either side.
python3 tools/design-lab/uv/uv_h19a.py [index.html]"""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
assert 'task UV H19 part 1' not in s, 'already applied'
R = [
 # engine: sharp level kept beside the Gaussian result
 ("        if (i < pl.length - 1 || pl.length === 1) { b = target(L.w, L.h); L.t2 = b.t; L.f2 = b.f; }\n",
  "        if (i < pl.length - 1 || pl.length === 1) { b = target(L.w, L.h); L.t2 = b.t; L.f2 = b.f; }\n"
  "        if (pl.length === 1) { b = target(L.w, L.h); L.t3 = b.t; L.f3 = b.f; } /* task UV H19 part 1: the Gaussian's result, so L.t keeps the sharp backdrop */\n"),
 ("if (L.t2) { gl.deleteTexture(L.t2); gl.deleteFramebuffer(L.f2); } });",
  "if (L.t2) { gl.deleteTexture(L.t2); gl.deleteFramebuffer(L.f2); } if (L.t3) { gl.deleteTexture(L.t3); gl.deleteFramebuffer(L.f3); } });"),
 ("        gl.bindFramebuffer(gl.FRAMEBUFFER, l0.f); gl.bindTexture(gl.TEXTURE_2D, l0.t2); gl.uniform2f(G2.u.px, 0, 0.66 / l0.h); each(rs, l0, tri);\n"
  "        P.out = l0.t; P.ready = true;\n",
  "        gl.bindFramebuffer(gl.FRAMEBUFFER, l0.f3 || l0.f); gl.bindTexture(gl.TEXTURE_2D, l0.t2); gl.uniform2f(G2.u.px, 0, 0.66 / l0.h); each(rs, l0, tri);\n"
  "        P.out = l0.t3 || l0.t; P.sharp = l0.t3 ? l0.t : null; P.ready = true;\n"),
 ("      P.out = L[0].t2; P.ready = true;\n",
  "      P.out = L[0].t2; P.sharp = L[0].t; P.ready = true;\n"),
 # engine: panel option clear
 ("['radius', 'opacity', 'visible', 'over', 'tint', 'solid', 'tintAmount', 'shadow', 'lens', 'edges', 'corners', 'lensX', 'lensY']",
  "['radius', 'opacity', 'visible', 'over', 'tint', 'solid', 'tintAmount', 'shadow', 'lens', 'edges', 'corners', 'lensX', 'lensY', 'clear']"),
 ("uniform sampler2D t;uniform vec2 res;uniform vec4 rc,tint,rimp,ed;uniform vec3 face,shd;uniform vec2 md;uniform float rad,band,amt,dpr,sq,lr;",
  "uniform sampler2D t,t0;uniform vec2 res;uniform vec4 rc,tint,rimp,ed;uniform vec3 face,shd;uniform vec2 md;uniform float rad,band,amt,dpr,sq,lr,clr;"),
 ("    'vec2 sp=p-dv*amt*lk;c=texture(t,vec2(sp.x/res.x,1.-sp.y/res.y)).rgb;') +\n"
  "    'float L=dot(c,vec3(.2126,.7152,.0722));",
  "    'vec2 sp=p-dv*amt*lk;c=texture(t,vec2(sp.x/res.x,1.-sp.y/res.y)).rgb;') +\n"
  "    'if(clr>0.)c=mix(c,texture(t0,vec2(sp.x/res.x,1.-sp.y/res.y)).rgb,clr);' +\n"
  "    'float L=dot(c,vec3(.2126,.7152,.0722));"),
 ("        if (t && t !== bound) { gl.bindTexture(gl.TEXTURE_2D, t); bound = t; }\n",
  "        if (t && t !== bound) { gl.bindTexture(gl.TEXTURE_2D, t); bound = t; }\n"
  "        /* task UV H19 part 1: clear = how much of the unblurred backdrop this panel shows (unit 1) */\n"
  "        if (u.clr) { var t0 = t && p.clear > 0 ? ((useB ? pyrB.sharp : pyrA.sharp) || t) : null; if (t0) { gl.uniform1i(u.t0, 1); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, t0); gl.activeTexture(gl.TEXTURE0); } gl.uniform1f(u.clr, t0 ? Math.min(1, +p.clear) : 0); }\n"),
 # engine: mode 5 = a line placed in scene units with a width in px
 ("Wd=cl?r.z*view.z:r.z,",
  "Wd=cl&&m<4.5?r.z*view.z:r.z,"),
 ("        put(sc, c.x, c.y, c.w, c.h, col, c.alpha != null ? c.alpha : sc.bodyAlpha, 0);\n"
  "        th = c.titleH != null ? c.titleH : sc.titleH;",
  "        put(sc, c.x, c.y, c.w, c.h, col, c.alpha != null ? c.alpha : sc.bodyAlpha, c.mode || 0); if (c.mode) continue;\n"
  "        th = c.titleH != null ? c.titleH : sc.titleH;"),
 # drawArr: the section bar and the ruler numbers stay in the grid area
 ("  {const sy=TY+RUL;SECTXT.length=0;g.fillStyle=TH.secBg||TH.sep;",
  "  g.save();uvGridClip(g,w,h);/* task UV H19 part 1: the section bar and the ruler numbers start at the grid edge */\n"
  "  {const sy=TY+RUL;SECTXT.length=0;g.fillStyle=TH.secBg||TH.sep;"),
 ("  if(UI.tempoLane)drawTempoLane(g,w);if(NI_arcH())NI_arcDraw(g,w);\n"
  "  let lb=1;",
  "  g.restore();\n"
  "  if(UI.tempoLane)drawTempoLane(g,w);if(NI_arcH())NI_arcDraw(g,w);\n"
  "  g.save();uvGridClip(g,w,h);let lb=1;"),
 ("  drawLoopLabel(g,w);g.restore();g.fillStyle='#25252c';",
  "  drawLoopLabel(g,w);g.restore();g.restore();g.fillStyle='#25252c';"),
]
for a, b in R:
    assert s.count(a) == 1, ('anchor', s.count(a), a[:90])
    s = s.replace(a, b)

BLOCK = r"""/* ====================== task UV H19 part 1 (lane O, heavy list H19): clips and the grid behind the glass track headers ======================
   The header glass mixes the glass engine's backdrop before its blur (panel option clear) into its frosted picture: UVG.clr at Glass
   transparency 100 %, less below it. The engine's scene carries the grid (mode 5 lines), rebuilt only when the grid step changes.
   The arrangement canvas stays cut away under the header column (gbClip), so nothing more is painted per frame. */
const UVG={clr:.72,gk:2.2,minPx:22};
function uvGridClip(g,w,h){const x=UI.tracksRight?0:HDRW;g.beginPath();g.rect(x,0,Math.max(0,arrW),h);g.clip()}
function uvHgClr(){try{if(fxLevel()==='zero')return 0}catch(e){}const t=Math.max(0,Math.min(1,(UI.trans??100)/100));return +(UVG.clr*t).toFixed(3)}
/* the grid step the scene's lines use: bars where a bar is at least UVG.minPx wide (every 2, 4, ... bars when zoomed out), beats when a beat is */
function uvGlStep(){let lb=1;const bw=4*V.ppb;while(lb*bw<UVG.minPx&&lb<4096)lb*=2;return{lb,beats:V.ppb>=UVG.minPx}}
function uvGlLines(){const out=[],st=uvGlStep(),LKG=lkGrid(1),gk=(UI.gridB??30)/50*(TH.grk||1)*UVG.gk,rgb=(TH.gr||'255,255,255').split(',').map(v=>+v/255),BIG=1e6,
  end=Math.max(songEnd(),loopEnd())+256,b0=-64,col=a=>[rgb[0],rgb[1],rgb[2],Math.min(1,a)];
  const add=(b,a)=>{if(out.length<6000&&a>0)out.push({x:b,y:-BIG,w:1,h:2*BIG,color:col(a),alpha:1,mode:5})};
  if(sigFlat()){for(let bar=Math.ceil(b0/4/st.lb)*st.lb;bar*4<=end;bar+=st.lb){const big=UI.bars4!==false&&bar%4===0;add(bar*4,(big?LKG.phrase:LKG.bar)*gk);if(st.beats&&bar>=0)for(let k=1;k<4*st.lb;k++)add(bar*4+k,LKG.beat*gk)}}
  else{for(let bar=0;bar<4000;bar+=st.lb){const bb=barStart(bar);if(bb>end)break;add(bb,(UI.bars4!==false&&bar%4===0?LKG.phrase:LKG.bar)*gk);if(st.beats){const nb=barStart(bar+st.lb);for(let b=bb+1;b<nb-1e-6;b++)add(b,LKG.beat*gk)}}}
  return out}
{const _sig=gleSig;gleSig=function(){let h=_sig.apply(this,arguments);const st=uvGlStep();h=gleStr(h,st.lb+'|'+st.beats+'|'+(UI.gridB??30)+'|'+(UI.bars4!==false)+'|'+(TH.gr||'')+'|'+(TH.grk||1)+'|'+(sigFlat()?'f':sigList().length));return h}}
{const _b=gleBuild;gleBuild=function(){const L=_b.apply(this,arguments);try{if(L&&L.clips)L.clips.unshift(...uvGlLines())}catch(e){}return L}}
{const _f=gleFeed;gleFeed=function(){const r=_f.apply(this,arguments);try{if(GLE.g&&GLE.g.hasPanel('hglass'))GLE.g.updatePanel('hglass',{clear:uvHgClr()})}catch(e){}return r}}
{const _s=gleSync;gleSync=function(){const r=_s.apply(this,arguments);try{if(GLE.g&&GLE.g.hasPanel('hglass'))GLE.g.updatePanel('hglass',{clear:uvHgClr()})}catch(e){}return r}}
UV_HOOKS.hgClear=uvHgClr;
"""
A = 'function askChoice(title,text,btns,icon){'
assert s.count(A) == 1
s = s.replace(A, BLOCK + A)
open(P, 'w', encoding='utf-8').write(s)
print('task UV H19 part 1 applied')
