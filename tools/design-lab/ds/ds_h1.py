# task DS H1 (lane A, design round 2; the user's heavy list, window design rule): the channel window's grab bar is its own part above the
# window (like the mixer's tab), and the window sizes itself to its devices (wider = a row, taller = a stack, snaps to the smallest fit, never
# bigger than all the devices). Re-run on the fresh file: every anchor is asserted.
p='index.html';s=open(p,encoding='utf8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:70],s.count(a));s=s.replace(a,b)
# 1. CSS: the bar is its own part above the window
rep("#devWin>.fwh .fwc{width:26px;padding:0!important;justify-content:center}\n",
"#devWin>.fwh .fwc{width:26px;padding:0!important;justify-content:center}\n"
"/* DS H1: the grab bar is its own part above the window, like the mixer's tab (outline shared, nothing of it over the devices) */\n"
"#devWin,#devWin>.fwb{transition:none!important}\n#devWin{overflow:visible!important;border-top-right-radius:0!important;border-color:rgba(255,255,255,.24)!important;min-width:240px;min-height:150px}#devWin>.fwb{border-radius:11px 0 11px 11px;overflow:hidden}\n"
"#devWin>.fwh{top:-34px!important;right:-1px!important;height:34px!important;padding:4px 4px 4px 12px!important;gap:6px;border-radius:10px 10px 0 0;background:rgb(var(--gtr2))!important;border:1px solid rgba(255,255,255,.24)!important;border-bottom:0!important}#devWin>.fwh button{opacity:1}\n")
# 2. the fit
rep("function devAutoSize(w){",
"""/* DS H1: the window sizes itself to its devices. dsDevMeas lays the devices out at a width and reports the widest row and the stack's height;
   the window never gets bigger than that (rowW = all devices in a row, fitH = all rows), and on a drag it snaps to the smallest size that keeps the same layout. */
function dsDevMeas(w,W){const f=fxin;w.style.width=Math.round(W)+'px';const ks=[...f.children].filter(k=>k.tagName!=='svg'&&k.offsetWidth);let r=0,b=0;for(const k of ks){const q=k.getBoundingClientRect(),o=f.getBoundingClientRect(),z=ZOOM||1,l=(q.left-o.left+f.scrollLeft)/z-f.clientLeft,t=(q.top-o.top+f.scrollTop)/z-f.clientTop;r=Math.max(r,l+q.width/z);b=Math.max(b,t+q.height/z)}r=Math.ceil(r);b=Math.ceil(b);
  const cs=getComputedStyle(f);return{n:ks.length,r:r+2+(parseFloat(cs.paddingRight)||0)+(w.offsetWidth-f.offsetWidth),b:b+(parseFloat(cs.paddingBottom)||0)+(w.offsetHeight-f.offsetHeight)}}
function dsDevFit(w,W,H){/* W,H wanted (null = as big as the devices): returns [width,height] of the smallest fit, never bigger than all devices */
  const z=ZOOM,vw=innerWidth/z,vh=innerHeight/z,all=dsDevMeas(w,vw-8);if(!all.n)return[W||w.offsetWidth,H||w.offsetHeight];
  let ww=Math.min(W==null?vw*.94:W,all.r,vw-8);const m=dsDevMeas(w,ww);ww=Math.min(ww,m.r);
  const hh=Math.min(H==null?vh:H,m.b,vh-48);return[Math.max(240,Math.round(ww)),Math.max(150,Math.round(hh))]}
function dsDevApply(w,W,H){const z=ZOOM,vw=innerWidth/z,vh=innerHeight/z,q=dsDevFit(w,W,H);w.style.width=q[0]+'px';w.style.height=q[1]+'px';w._dsSig=dsDevSig();
  const l=parseFloat(w.style.left)||0,t=parseFloat(w.style.top)||0;w.style.left=clamp(l,4,Math.max(4,vw-q[0]-4))+'px';w.style.top=clamp(t,40,Math.max(40,vh-q[1]-4))+'px';setTimeout(drawChain,30);return q}
function dsDevSig(){return(curT()&&curT().id)+':'+[...fxin.children].filter(k=>k.tagName!=='svg').map(k=>k.dataset&&(k.dataset.id||k.dataset.d)||k.className).join(',')}
function dsDevAuto(){const w=$('#devWin');if(!w||w.hidden||!UI.devPop)return;const sig=dsDevSig();
  if(w._dsSig===sig)return;w._dsSig=sig;if(UI.devFitAuto===false)return;requestAnimationFrame(()=>{if(!w.hidden&&UI.devFitAuto!==false)dsDevApply(w,null,null)})}
function dsDevRzFit(w,W,H,k){/* live while the window is dragged: a width drag of a fitted window keeps the height fitted too (the devices stack or line up); a height drag is the user's */const hv=/[ns]/.test(k||'')||UI.devFitAuto===false,q=dsDevFit(w,W,hv?H:null);return[Math.min(W,q[0]),hv?Math.min(H,q[1]):q[1]]}
function dsDevRzEnd(w){const W=w.offsetWidth,H=w.offsetHeight,m=dsDevMeas(w,W);w.style.width=W+'px';const cap=Math.min(m.b,innerHeight/ZOOM-48);UI.devFitAuto=W>=m.r-3&&H>=cap-3;if(UI.devFitAuto)w.style.height=Math.round(cap)+'px';saveUI()}
function devAutoSize(w){dsDevApply(w,null,null)}\nfunction devAutoSizeOld(w){""")
i=s.index('function devAutoSizeOld(w){');j=s.index('const DXI={dockUp:');s=s[:i]+s[j:]  # the old sizing function goes
# 3. pop: fit again unless the user left it smaller; the bar is above the window now
rep("if(!(UI.winSized&&UI.winSized.devWin))requestAnimationFrame(()=>devAutoSize(w))}",
    "if(UI.devFitAuto!==false||!(UI.winSized&&UI.winSized.devWin))requestAnimationFrame(()=>devAutoSize(w))}")
rep("devPop(true);const w=$('#devWin');w._grab(e,Math.min(160,w.offsetWidth/2),14)});",
    "devPop(true);const w=$('#devWin');w._grab(e,Math.min(160,w.offsetWidth/2),-18)});")
rep("w._hooked=1;{const x=w.querySelector('.fwx');","w._hooked=1;w._rzFit=(a,b,k)=>dsDevRzFit(w,a,b,k);w._rzEnd=()=>dsDevRzEnd(w);{const x=w.querySelector('.fwx');")
# 4. the generic resize calls the window's hooks
rep("w=clamp(w,d.mw,vw);hh=clamp(hh,d.mh,vh);\n",
    "w=clamp(w,d.mw,vw);hh=clamp(hh,d.mh,vh);if(el._rzFit){const q=el._rzFit(w,hh,k);w=Math.max(d.mw,q[0]);hh=Math.max(d.mh,q[1])}\n")
rep("document.addEventListener('pointerup',()=>{if(!d)return;const el=d.el;d=null;document.body.classList.remove('rzing');document.body.style.cursor='';",
    "document.addEventListener('pointerup',()=>{if(!d)return;const el=d.el;d=null;document.body.classList.remove('rzing');document.body.style.cursor='';if(el._rzEnd)try{el._rzEnd()}catch(x){}")
# 5. when the track or its devices change the window follows
rep("dw.querySelector('.fwt').textContent=DEVT==='Devices'?'Devices':'Channel · '+t.name}VIZ=",
    "dw.querySelector('.fwt').textContent=DEVT==='Devices'?'Devices':'Channel · '+t.name;dsDevAuto()}VIZ=")
# 6. dragging the window keeps its bar on screen
rep("dy=Math.max(-d.t,(e.clientY-d.y0)/z);d.dx=dx;",
    "dy=Math.max((w.id==='devWin'?38:0)-d.t,(e.clientY-d.y0)/z);d.dx=dx;")
rep("w.style.top=Math.max(0,d.t+d.dy)+'px'}w.style.translate='';",
    "w.style.top=Math.max(w.id==='devWin'?38:0,d.t+d.dy)+'px'}w.style.translate='';")
open(p,'w',encoding='utf8').write(s)
