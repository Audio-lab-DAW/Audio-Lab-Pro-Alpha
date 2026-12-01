#!/usr/bin/env python3
"""Task UV H23 part 1 (lane O; moved from lane A by the user, 1 Dec 01:46): glass windows show the page elements behind them.
What the user saw: with Settings open and Glass transparency on, a window over the app shows the clips and the black device display
boxes, but not the device dials and values, the transport bar buttons, the tab row on top of the device chain or the track headers:
they are ordinary page elements and the floating glass (GLF) only samples the arrangement scene and some canvases.
- Painted copies (`UVP`, `uvPPaint`): the transport bar (#tr), the device chain's title and tab row (#fxTitle), the device panels
  (#fxin) and the track header column (#hdrcol) are painted onto small 2D canvases (half size; the engine reduces them to a quarter
  before the upload anyway): box colours, borders, text, input values, SVG icons and dials (Path2D with the computed stroke,
  fill and dashes) and the meters' canvases. The device displays keep their own live copies (holes are left for them).
- Cost: nothing while no window covers them (no observer, no painting). While covered, a copy is painted again only when its
  page content changes (MutationObserver, scroll), at most UVP.dt apart; meters' canvases while playing at most twice a second.
  A window moving over them does not repaint them. Painting is capped at UVP.max elements per copy.
- The floating glass sees the docked panels as glass: their flat colour follows Glass transparency (the header column almost clear,
  as the headers are on screen since v0.415; the transport and the devices half clear), and the window faces get the engine's
  `clear` option from H19 (UVP.clr x Glass transparency), so at 100 % what is behind is only lightly frosted.
- glfSlow, glfFlats and glfTick (lane F's floating glass) get one hook line each; no other lane's code is rewritten.
python3 tools/design-lab/uv/uv_h23a.py [index.html]"""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
assert 'task UV H23 part 1' not in s, 'already applied'
R = [
 # glfSlow: the docked panels' flat colour follows Glass transparency
 ("col=[c[0],c[1],c[2],el.classList.contains('glsol')?1:.85],R=glfR(r);dock.push(",
  "col=[c[0],c[1],c[2],el.classList.contains('glsol')?1:uvPDockA(id)],R=glfR(r);dock.push("),
 # glfSlow: the painted copies' places (read with the docked panels, a few times a second)
 ("disp.sort((a,b)=>b.a-a.a);if(disp.length>12)disp.length=12;GLF.dock=dock;GLF.disp=disp}",
  "disp.sort((a,b)=>b.a-a.a);if(disp.length>12)disp.length=12;GLF.dock=dock;GLF.disp=disp;uvPSlow(n)}"),
 # glfFlats: the painted copies go in before the unused flats are removed
 ("  for(const k of [...L.flats.keys()])if(!seen.has(k)){L.flats.delete(k);g.removeFlat(k)}}\n/* the docked panels and the canvases under the floating glass",
  "  uvPFlats(L,items,seen);\n  for(const k of [...L.flats.keys()])if(!seen.has(k)){L.flats.delete(k);g.removeFlat(k)}}\n/* the docked panels and the canvases under the floating glass"),
 # glfTick: window faces only lightly frosted at Glass transparency 100 %
 ("kind:it.k==='tab'?'window':it.k,opacity:it.op,z:it.k==='tab'?-1:j,visible:true,over:'flats'};",
  "kind:it.k==='tab'?'window':it.k,opacity:it.op,z:it.k==='tab'?-1:j,visible:true,over:'flats',clear:uvPClr(it.k)};"),
 # glfTick: copies no window covers stop watching the page
 ("  GLF.act=any}\n/* the frame: after the docked engine",
  "  GLF.act=any;uvPAfter(now)}\n/* the frame: after the docked engine"),
 ("function glfTick(now){const on=GLE.on&&!!GLE.g&&!GLF.fail;if(!on){if(GLF.act||GLF.L.length)glfKill();return}",
  "function glfTick(now){const on=GLE.on&&!!GLE.g&&!GLF.fail;if(!on){if(GLF.act||GLF.L.length)glfKill();uvPAfter(now);return}"),
 ("  GLF.n.tick++;\n  if(!vis&&!GLF.act)return;",
  "  GLF.n.tick++;\n  if(!vis&&!GLF.act){uvPAfter(now);return}"),
]
for a, b in R:
    if a == b: continue
    assert s.count(a) == 1, ('anchor', s.count(a), a[:90])
    s = s.replace(a, b)

BLOCK = r"""/* ====================== task UV H23 part 1 (lane O, the user's H23): glass windows show the page elements behind them ======================
   The floating glass (GLF) samples the arrangement scene, the device displays and flat colours. The transport bar, the device chain's
   title and tab row, the device panels and the track header column are page elements: they get painted copies on small 2D canvases,
   passed to each floating layer as flats (source = canvas). Nothing runs while no window covers them; while covered, a copy is painted
   again only when its content changes (MutationObserver, scroll; meters' canvases while playing), at most UVP.dt apart.
   Paint: box colours, borders, text, input values, SVG shapes (computed stroke, fill, dashes) and canvases. The device displays keep
   their own live flats (GLF disp): the copy leaves holes for them. UVP.n counts paints and their time (Developer measurements). */
const UVP={on:true,s:.5,max:1600,dt:150,dtPlay:500,keep:10000,clr:.55,q:0,partW:320,partH:64,fullEvery:4000,dtCv:1000,
  T:[{k:'tr',q:'#tr'},{k:'ft',q:'#fxTitle'},{k:'fi',q:'#fxin'},{k:'hd',q:'#hdrcol'}],
  n:{paint:0,ms:0,maxMs:0,els:0,obs:0,cut:0,by:{}}};
/* the docked panels' flat colour under a window: the header column is almost clear (the headers are see-through since v0.415), the transport
   bar and the devices half clear at Glass transparency 100 %; 0 % stays the old 0.85 */
function uvPDockA(id){let t=Math.max(0,Math.min(1,(UI.trans??100)/100));try{if(fxLevel()==='zero')t=0}catch(e){}const lo=id==='hglass'?.12:.45;return +(.85-(.85-lo)*t).toFixed(3)}
/* window faces: the backdrop before its blur mixed in (H19's panel option clear); menus stay frosted */
function uvPClr(k){if(k==='menu')return 0;try{if(fxLevel()==='zero')return 0}catch(e){}const t=Math.max(0,Math.min(1,(UI.trans??100)/100));return +(UVP.clr*t).toFixed(3)}
/* where each copy sits (engine units), read with GLF's docked panels a few times a second */
function uvPSlow(n){if(!UVP.on)return;const vw=innerWidth,vh=innerHeight;for(const T of UVP.T){const el=T.el&&T.el.isConnected?T.el:(T.el=document.querySelector(T.q));
  if(!el||!el.getClientRects().length){T.R=null;continue}const r=el.getBoundingClientRect();if(r.width<8||r.height<8||r.right<0||r.bottom<0||r.left>vw||r.top>vh){T.R=null;continue}
  const x0=Math.max(0,r.left),y0=Math.max(0,r.top),x1=Math.min(vw,r.right),y1=Math.min(vh,r.bottom),R=glfR({left:x0,top:y0,width:x1-x0,height:y1-y0});
  if(!T.R||R.join(',')!==T.R.join(',')){T.R=R;T.dirty=true}}}
function uvPWatch(T){if(T.mo)return;const f=()=>{T.dirty=true};T.parts||(T.parts=new Set());
  T.mo=new MutationObserver(L=>{if(T.dirty)return;for(const m of L){if(m.type==='attributes'?m.target.getAttribute(m.attributeName)===m.oldValue:m.type==='characterData'&&m.target.data===m.oldValue)continue;/* the same value written again */
    if(m.target===T.el&&m.attributeName==='style')continue;/* the panel's own glow and variables: caught by the full repaint every UVP.fullEvery ms */
    const e=m.type==='characterData'?m.target.parentElement:m.target;if(e&&e.nodeType===1)T.parts.add(e);else{T.dirty=true;return}}if(T.parts.size>200)T.dirty=true});T.mo.observe(T.el,{subtree:true,childList:true,attributes:true,characterData:true,attributeOldValue:true,characterDataOldValue:true});
  T.sc=f;T.el.addEventListener('scroll',f,true);T.dirty=true;UVP.n.obs++}
function uvPUnwatch(T){if(!T.mo)return;T.mo.disconnect();T.mo=null;if(T.parts)T.parts.clear();if(T.el&&T.sc)T.el.removeEventListener('scroll',T.sc,true);T.sc=null;T.dirty=true}
const uvPRgba=c=>{const m=/rgba?\(([^)]+)\)/.exec(c||'');if(!m)return null;const p=m[1].split(/[ ,/]+/).filter(Boolean).map(parseFloat);return p.length<3?null:[p[0],p[1],p[2],p.length>3?p[3]:1]};
function uvPRR(g,x,y,w,h,r){g.beginPath();if(r>.5&&g.roundRect)g.roundRect(x,y,w,h,Math.min(r,w/2,h/2));else g.rect(x,y,w,h)}
/* one SVG: each shape with its computed paint, through its own matrix (getCTM) */
function uvPSvg(g,sv,r,op){const k=r.width/(sv.clientWidth||r.width||1);let n=0;
  for(const e of sv.querySelectorAll('path,circle,ellipse,rect,line,polyline,polygon')){if(++n>40)break;const m=e.getCTM&&e.getCTM();if(!m)continue;const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden')continue;
    const st=cs.stroke,fi=cs.fill,so=uvPRgba(st),fo=uvPRgba(fi);if(!so&&!fo)continue;let p;
    try{const tg=e.tagName,A=a=>+(e.getAttribute(a)||0);
      if(tg==='path')p=new Path2D(e.getAttribute('d')||'');
      else{p=new Path2D();if(tg==='circle')p.arc(A('cx'),A('cy'),A('r'),0,7);else if(tg==='ellipse')p.ellipse(A('cx'),A('cy'),A('rx'),A('ry'),0,0,7);else if(tg==='rect'){if(p.roundRect)p.roundRect(A('x'),A('y'),A('width'),A('height'),A('rx'));else p.rect(A('x'),A('y'),A('width'),A('height'))}
        else if(tg==='line'){p.moveTo(A('x1'),A('y1'));p.lineTo(A('x2'),A('y2'))}else{const q=(e.getAttribute('points')||'').trim().split(/[ ,]+/).map(Number);for(let i=0;i+1<q.length;i+=2)i?p.lineTo(q[i],q[i+1]):p.moveTo(q[i],q[i+1]);if(tg==='polygon')p.closePath()}}}catch(er){continue}
    g.save();g.translate(r.left,r.top);g.scale(k,k);g.transform(m.a,m.b,m.c,m.d,m.e,m.f);const o=op*(+cs.opacity||1);
    if(fo&&fo[3]>0){g.globalAlpha=o*fo[3]*(+cs.fillOpacity||1);g.fillStyle='rgb('+fo[0]+','+fo[1]+','+fo[2]+')';g.fill(p)}
    if(so&&so[3]>0){g.globalAlpha=o*so[3]*(+cs.strokeOpacity||1);g.strokeStyle='rgb('+so[0]+','+so[1]+','+so[2]+')';g.lineWidth=parseFloat(cs.strokeWidth)||1;g.lineCap=cs.strokeLinecap||'butt';g.lineJoin=cs.strokeLinejoin||'miter';
      const da=cs.strokeDasharray;if(da&&da!=='none'){g.setLineDash(da.split(/[ ,]+/).map(parseFloat).filter(v=>v>=0));g.lineDashOffset=parseFloat(cs.strokeDashoffset)||0}g.stroke(p)}
    g.restore()}}
/* paint one copy: a walk of the element's boxes in page order, the parts outside the screen or a clipping parent skipped */
/* regs: null = the whole copy; or a few page rectangles (small parts that changed): only those are cleared and painted again */
function uvPPaint(T,regs){const t0=performance.now(),z=ZOOM||1,s=UVP.s,R=T.R,w=Math.max(2,Math.ceil(R[2]*s)),h=Math.max(2,Math.ceil(R[3]*s));
  let cv=T.cv;if(!cv){cv=T.cv=document.createElement('canvas');T.g=cv.getContext('2d');regs=null}if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h;regs=null}if(T.pR!==R.join(',')){T.pR=R.join(',');regs=null}
  const g=T.g;g.setTransform(1,0,0,1,0,0);if(!regs)g.clearRect(0,0,w,h);g.setTransform(s/z,0,0,s/z,-R[0]*s,-R[1]*s);g.textBaseline='alphabetic';
  if(regs){g.save();g.beginPath();for(const q of regs){g.clearRect(q[0],q[1],q[2]-q[0],q[3]-q[1]);g.rect(q[0],q[1],q[2]-q[0],q[3]-q[1])}g.clip()}
  const holes=[],rg=document.createRange(),c0=[R[0]*z,R[1]*z,(R[0]+R[2])*z,(R[1]+R[3])*z],st=[[T.el,c0,1]],cvs=regs?T.cvs:[];let n=0,cut=0;if(!regs)T.hasCv=false;
  const inR=r=>{for(const q of regs)if(r.right>q[0]&&r.left<q[2]&&r.bottom>q[1]&&r.top<q[3])return true;return false};
  while(st.length){const[e,cl,op]=st.pop();if(n>=UVP.max){cut=1;break}
    const r=e.getBoundingClientRect(),big=r.width>0&&r.height>0;if(big&&(r.right<=cl[0]||r.left>=cl[2]||r.bottom<=cl[1]||r.top>=cl[3]||regs&&!inR(r)))continue;
    const cs=getComputedStyle(e);if(cs.display==='none'||cs.visibility==='hidden')continue;const o=op*(+cs.opacity);if(!(o>.02))continue;n++;
    if(big){const bg=uvPRgba(cs.backgroundColor),rad=(parseFloat(cs.borderTopLeftRadius)||0)*z;
      if(bg&&bg[3]>.02){g.globalAlpha=o*bg[3];g.fillStyle='rgb('+bg[0]+','+bg[1]+','+bg[2]+')';uvPRR(g,r.left,r.top,r.width,r.height,rad);g.fill()}
      else if(cs.backgroundImage&&cs.backgroundImage.includes('gradient')){const c=uvPRgba(cs.backgroundImage);if(c&&c[3]>.02){g.globalAlpha=o*c[3]*.7;g.fillStyle='rgb('+c[0]+','+c[1]+','+c[2]+')';uvPRR(g,r.left,r.top,r.width,r.height,rad);g.fill()}}
      const bw=parseFloat(cs.borderTopWidth)||0,bc=bw>0&&uvPRgba(cs.borderTopColor);if(bc&&bc[3]>.04){g.globalAlpha=o*bc[3];g.strokeStyle='rgb('+bc[0]+','+bc[1]+','+bc[2]+')';g.lineWidth=bw*z;uvPRR(g,r.left+bw*z/2,r.top+bw*z/2,r.width-bw*z,r.height-bw*z,rad);g.stroke()}}
    const tg=e.tagName;
    if(tg==='CANVAS'){if(!big)continue;if(e._glfS){holes.push(r);continue}if(/Cv$/.test(e.className)||!e.width||!e.height)continue;T.hasCv=true;if(!regs)cvs.push(e);try{g.globalAlpha=o;g.drawImage(e,r.left,r.top,r.width,r.height)}catch(er){}continue}
    if(tg==='svg'){if(big)uvPSvg(g,e,r,o);continue}
    const col=uvPRgba(cs.color),font=()=>cs.fontStyle+' '+cs.fontWeight+' '+(parseFloat(cs.fontSize)||11)*z+'px '+cs.fontFamily;
    if(col&&(tg==='INPUT'||tg==='SELECT')&&big){const v=tg==='SELECT'?(e.selectedOptions[0]||{}).text:(/^(text|number|search|)$/.test(e.type)?e.value:'');
      if(v){g.globalAlpha=o*col[3];g.fillStyle='rgb('+col[0]+','+col[1]+','+col[2]+')';g.font=font();g.fillText(v,r.left+(parseFloat(cs.paddingLeft)||2)*z,r.top+r.height*.5+(parseFloat(cs.fontSize)||11)*z*.35,r.width)}continue}
    if(col&&col[3]>.02){let f=0;for(let c=e.firstChild;c;c=c.nextSibling)if(c.nodeType===3){const tx=c.data.trim();if(!tx)continue;rg.selectNodeContents(c);const q=rg.getBoundingClientRect();if(!q.width)continue;
      if(!f){f=1;g.globalAlpha=o*col[3];g.fillStyle='rgb('+col[0]+','+col[1]+','+col[2]+')';g.font=font()}g.fillText(tx,q.left,q.top+q.height*.76,q.width+1)}}
    let nc=cl;if(big&&cs.overflow!=='visible'){nc=[Math.max(cl[0],r.left),Math.max(cl[1],r.top),Math.min(cl[2],r.right),Math.min(cl[3],r.bottom)];if(nc[0]>=nc[2]||nc[1]>=nc[3])continue}
    for(let c=e.lastElementChild;c;c=c.previousElementSibling)st.push([c,nc,o])}
  /* the device displays have their own live flats underneath */
  g.globalAlpha=1;for(const r of holes)g.clearRect(r.left,r.top,r.width,r.height);if(regs)g.restore();else{T.cvs=cvs;T.full=t0}
  const ms=performance.now()-t0;T.dirty=false;T.t=t0;T.ver=(T.ver||0)+1;UVP.n.paint++;UVP.n.ms+=ms;UVP.n.els+=n;UVP.n.cut+=cut;if(ms>UVP.n.maxMs)UVP.n.maxMs=ms;
  const b=UVP.n.by[T.k]||(UVP.n.by[T.k]={paint:0,part:0,ms:0});b.paint++;if(regs)b.part++;b.ms=+(b.ms+ms).toFixed(1)}
/* painting runs after the frame (a task queued from the frame loop), when the page's layout is clean, so its reads never force an extra layout */
function uvPRun(){UVP.q=0;const now=performance.now();for(const T of UVP.T)if(T.want){T.want=false;if(!(T.R&&T.el&&T.el.isConnected&&T.mo))continue;
  let regs=null;if(T.cv&&!T.dirty){regs=[];const z=ZOOM||1,A=T.R[2]*T.R[3]*z*z,c0=[T.R[0]*z,T.R[1]*z,(T.R[0]+T.R[2])*z,(T.R[1]+T.R[3])*z],cells=new Set();const add=(e,cvp)=>{if(!e.isConnected)return false;let r=e.getBoundingClientRect();const p=e.parentElement;
      if(cvp){const x0=Math.max(r.left,c0[0]),y0=Math.max(r.top,c0[1]),x1=Math.min(r.right,c0[2]),y1=Math.min(r.bottom,c0[3]);if(x1<=x0||y1<=y0)return true;r={left:x0,top:y0,right:x1,bottom:y1,width:x1-x0,height:y1-y0}}else{if(p&&p!==T.el){const q=p.getBoundingClientRect();if(q.width<=UVP.partW&&q.height<=UVP.partH)r=q}if(r.width>UVP.partW||r.height>UVP.partH)return false}if(!r.width||!r.height)return true;
      regs.push([r.left-1,r.top-1,r.right+1,r.bottom+1]);/* the area that changed, as 16 px cells (parts overlap) */
      for(let y=Math.floor((r.top-c0[1])/16);y*16<r.bottom-c0[1];y++)for(let x=Math.floor((r.left-c0[0])/16);x*16<r.right-c0[0];x++)cells.add(y*4096+x);return true};
    for(const e of T.parts)if(!add(e)){regs=null;break}
    if(regs&&T.cvDue)for(const e of T.cvs||[])if(!add(e,1)){regs=null;break}
    if(regs&&(cells.size*256>A*.5||now-(T.full||0)>UVP.fullEvery))regs=null;if(regs&&!regs.length){T.parts.clear();T.cvDue=false;T.dirty=false;T.t=now;continue}}
  T.parts&&T.parts.clear();T.cvDue=false;try{uvPPaint(T,regs)}catch(e){T.dirty=false;T.t=now;console.error('AudioLab glass copies',e)}}}
/* per floating layer, from glfFlats: copies its faces cover are painted if their content changed and passed on as flats */
function uvPFlats(L,items,seen){if(!UVP.on)return;const now=performance.now(),W=items.filter(it=>it.lv===L.i&&!it.opaque);if(!W.length)return;L.uvpv||(L.uvpv=new Map());
  for(const T of UVP.T){if(!T.R||!T.el)continue;if(!W.some(it=>glfOvl(it.R,T.R)))continue;T.hit=true;T.covT=now;uvPWatch(T);
    if(play.on&&T.hasCv&&now-(T.tc||0)>=UVP.dtCv){T.cvDue=true;T.tc=now}
    if((T.dirty||!T.cv||T.cvDue||T.parts&&T.parts.size)&&!T.want&&now-(T.t||0)>=(play.on&&T.cv?UVP.dtPlay:UVP.dt)){T.want=true;if(!UVP.q)UVP.q=setTimeout(uvPRun,0)}if(!T.cv)continue;
    const key='p:'+T.k;glfFlat(L,key,{rect:T.R,radius:0,source:T.cv},T.R.join(',')+'|'+T.cv.width+'x'+T.cv.height,seen);
    if(L.uvpv.get(key)!==T.ver){if(L.uvpv.has(key))L.g.markFlatDirty(key);L.uvpv.set(key,T.ver)}}}
/* after GLF's tick: copies no window covered this frame stop watching the page; their canvases go after UVP.keep ms */
function uvPAfter(now){for(const T of UVP.T){if(T.hit){T.hit=false;continue}if(T.mo)uvPUnwatch(T);if(T.cv&&now-(T.covT||0)>UVP.keep){T.cv=null;T.g=null}}}
UV_HOOKS.paintStats=()=>({...UVP.n,watching:UVP.T.filter(T=>T.mo).map(T=>T.k)});
/* ===== end of lane O UV H23 part 1 ===== */
"""
A = 'function askChoice(title,text,btns,icon){'
assert s.count(A) == 1
s = s.replace(A, BLOCK + A)
open(P, 'w', encoding='utf-8').write(s)
print('UV H23 part 1 applied')
