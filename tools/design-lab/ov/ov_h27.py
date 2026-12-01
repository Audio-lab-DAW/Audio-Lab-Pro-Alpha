# task OV H27 (lane F): the Mixer window snaps while resizing, with a ghost preview.  python3 tools/design-lab/ov/ov_h27.py  (re-run on a fresh file)
import re,sys
p='index.html';s=open(p,encoding='utf-8').read()
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(old[:60],s.count(old));s=s.replace(old,new)
# 1. lfMxAuto: remember the thresholds, and leave the decision to the drag while the edge is dragged
rep("const on=!!UI.mxCompact,user=!!(UI.winSized&&UI.winSized.mixWin),natW=ms.scrollWidth+w.offsetWidth-ms.clientWidth,lim=on&&UI.mxCmpAt?UI.mxCmpAt:{w:Math.min(needW+24,natW-4),nat:natW,h:Math.max(needH,minH)+36};",
    "const on=!!UI.mxCompact,user=!!(UI.winSized&&UI.winSized.mixWin),natW=ms.scrollWidth+w.offsetWidth-ms.clientWidth,lim=on&&UI.mxCmpAt?UI.mxCmpAt:{w:Math.min(needW+24,natW-4),nat:natW,h:Math.max(needH,minH)+36};\n  w._ovT={lim,on,natW,minH,n,cw:chrome0(w,ms)+M.offsetWidth+Math.min(n,6)*52,sw:mxsO().w};if(OVH27.on){const m=w.querySelector('.lfThr');if(m)m.hidden=true;return}")
rep("function lfMxAuto(){","function chrome0(w,ms){return w.offsetWidth-ms.clientWidth}\nfunction lfMxAuto(){")
# 2. the snap block, after the ResizeObserver line
anchor="function fxAddPop(x,y,t){"
blk=r'''/* task OV H27 (lane F, the user's live session 1 Dec): the Mixer window snaps while it is resized. Two sizes pull the edge: the full mixer's smallest
   size (where the channels still have their effect rows) and the compact mixer's size. Near one, the window takes that layout at that size before the
   button is let go, and a ghost (a faint picture of the strips, dashed edge, its name) shows it. A band of 40 points between going compact and going full
   (hysteresis) stops it flipping at the edge. Runs only on pointer moves of a dragged edge of #mixWin: nothing is drawn per frame, nothing when not dragging. */
var OVH27={on:false,cur:null,hold:false,T:null};
function ovH27Ghost(w){let g=w.querySelector('.ovGh');if(!g){g=document.createElement('div');g.className='ovGh';g.innerHTML='<i></i><b></b>';w.appendChild(g)}return g}
function ovH27Set(w,cmp){const T=OVH27.T;UI.mxCompact=cmp;UI.mxCmpMan=null;if(cmp&&T)UI.mxCmpAt=T.lim;w.classList.toggle('mxcmp',cmp);try{mxsApply();s1PanBuild(w);s1Pin(w);mxFit()}catch(e){console.error('AudioLab mixer snap',e)}try{mxsSync()}catch(e){}dirty=true}
function ovH27Fit(w,rw,rh,k){const T=OVH27.T;if(!T||!OVH27.on)return[rw,rh];const dW=/[ew]/.test(k),dH=/[ns]/.test(k),Z=36,B=50;
  let m=OVH27.cur;if(m==='full'){if(rw<T.fw-B||rh<T.dh)m='cmp'}else if(rw>=T.fw-10&&rh>=T.fh-10)m='full';
  if(m!==OVH27.cur){OVH27.cur=m;ovH27Set(w,m==='cmp')}
  let ow=rw,oh=rh;
  if(m==='full'){if(dW)ow=Math.max(rw,T.fw);if(dH)oh=Math.max(rh,T.fh)}
  else{if(dW&&T.cw>0&&Math.abs(rw-T.cw)<Z)ow=T.cw;if(dH&&Math.abs(rh-T.minH)<Z)oh=T.minH}
  const hold=ow!==rw||oh!==rh,g=ovH27Ghost(w);g.hidden=false;g.dataset.m=m;g.querySelector('b').textContent=m==='cmp'?'Compact mixer':'Full mixer';
  const sw=m==='cmp'?46:T.sw;g.style.setProperty('--ovgs',sw+'px');g.classList.toggle('on',hold);OVH27.hold=hold;return[ow,oh]}
document.addEventListener('pointerdown',e=>{const h=e.target.closest&&e.target.closest('#mixWin>.rzh');if(!h||e.button!==0)return;const w=document.getElementById('mixWin');if(!w)return;
  try{lfMxAuto()}catch(x){}const T=w._ovT;if(!T)return;const fw=T.on?Math.min(T.lim.w+12,T.natW-1):T.lim.w+12,fh=T.lim.h+12;
  OVH27.T={lim:T.lim,fw,fh,dh:T.minH+Math.max(6,Math.min(fh-50-T.minH,(fh-T.minH)/2)),cw:T.cw<fw-70?T.cw:-1,minH:T.minH,sw:T.sw};OVH27.cur=T.on?'cmp':'full';OVH27.on=true;w._rzFit=(a,b,k)=>ovH27Fit(w,a,b,k)},true);
document.addEventListener('pointerup',()=>{if(!OVH27.on)return;OVH27.on=false;const w=document.getElementById('mixWin');if(w){const g=w.querySelector('.ovGh');if(g){g.classList.remove('on');setTimeout(()=>{if(!OVH27.on)g.hidden=true},200)}delete w._rzFit;saveUI();setTimeout(()=>{try{lfMxAuto()}catch(e){}},40)}},true);
'''
rep(anchor,blk+anchor)
css="#mixWin .ovGh{position:absolute;inset:0;pointer-events:none;z-index:49;border-radius:inherit;border:1.5px dashed rgba(255,224,138,.7);opacity:0;transition:opacity .14s ease;background:linear-gradient(rgba(255,255,255,.05),rgba(255,255,255,.02))}#mixWin .ovGh.on{opacity:1}#mixWin .ovGh i{position:absolute;left:10px;right:calc(var(--ovgs,46px) + 24px);top:34px;bottom:12px;border-radius:6px;background:repeating-linear-gradient(90deg,rgba(255,255,255,.13) 0 var(--ovgs,46px),transparent var(--ovgs,46px) calc(var(--ovgs,46px) + 6px));box-shadow:inset 0 0 0 1px rgba(255,255,255,.1)}#mixWin .ovGh b{position:absolute;right:10px;top:6px;font:var(--fw6) var(--fs1) var(--ffu);color:#ffe08a;background:rgba(0,0,0,.55);padding:2px 8px;border-radius:5px;backdrop-filter:blur(6px)}\n"
a2="#mixWin .lfThr{position:absolute;"
rep(a2,css+a2)
open(p,'w',encoding='utf-8').write(s);print('ok')
