# task SC H31 g: the A0 / C2 placements and the eight splash drawings in 'Start screen drawings…'. Edit script with asserted anchors.
import re
p='index.html';s=open(p,encoding='utf8').read()
def rep(old,new,cnt=1):
    global s
    assert s.count(old)==cnt,(old[:70],s.count(old))
    s=s.replace(old,new)
# --- the eight drawings join WS.SET, BAND, NAME
rep("  SET:WSR4.SET.slice(),\n  BAND:Object.assign({moons:.8,interf:.8,liss:.56,trap:.78},WSR4.BAND),\n  NAME:Object.assign({moons:'Moons in resonance',interf:'Wave interference',liss:'Lissajous figure',trap:'TRAPPIST-1'},WSR4.NAME)};",
"""  SET:WSR4.SET.concat(window.SPLBG&&SPLBG.KINDS?SPLBG.KINDS:[]),/* task SC H31 g: the eight Fortuan splash drawings (fg1 to fg6, fw1, fw2) are on the list too */
  BAND:Object.assign({moons:.8,interf:.8,liss:.56,trap:.78,fg1:.78,fg2:.78,fg3:.78,fg4:.78,fg5:.78,fg6:.78,fw1:.78,fw2:.78},WSR4.BAND),
  NAME:Object.assign({moons:'Moons in resonance',interf:'Wave interference',liss:'Lissajous figure',trap:'TRAPPIST-1',fg1:'Fortuan G1: circles and spokes',fg2:'Fortuan G2: lowered circles and spokes',fg3:'Fortuan G3: fading circles',fg4:'Fortuan G4: octave circles',fg5:'Fortuan G5: lowered circles',fg6:'Fortuan G6: moon markers',fw1:'Fortuan splash W1: moons bend the circles',fw2:'Fortuan splash W2: a wave on the circles'},WSR4.NAME)};""")
rep("WSR4.FN[k]||WSR2.FN[k]}","WSR4.FN[k]||WSR2.FN[k]||(window.SPLBG&&SPLBG.FN[k])}")
# still = time 0 for the Fortuan drawings; their hairline scale, still flag and all signs lit
rep("const t=WS.still?(WSR4.STILL[WS.kind]||40):","const fk=window.SPLBG&&SPLBG.FS&&SPLBG.FS[WS.kind];if(fk){WS.d.dpr=d*sc;WS.d.still=WS.still;WS.d.prog=1}/* H31 g: hairlines one device pixel, all five signs lit, the still is time 0 */const t=WS.still?(fk?0:(WSR4.STILL[WS.kind]||40)):")
# the splash's own picture carries over into the start screen when that drawing is on
rep("WS.spl=sp&&sp.k!=='spec'&&!(SPLBG.FS&&SPLBG.FS[sp.k])?sp:null;","WS.spl=sp&&sp.k!=='spec'&&(!(SPLBG.FS&&SPLBG.FS[sp.k])||wsDrawOn().includes(sp.k))?sp:null;")
# a theme change while the start screen shows one of them
rep("TM_HOOKS.applied(function(){try{SPLBG.retheme()}catch(e){}});","TM_HOOKS.applied(function(){try{SPLBG.retheme()}catch(e){}try{if(WS.on&&!WS.hand&&WS.still&&SPLBG.FS[WS.kind]){wsColours();wsFinal()}}catch(e){}});")
# --- About, Sound engine page: A0 beside the heading, C2 under the list
rep("P.innerHTML='<div class=\"ab2dTop\"><span class=\"ab2dH\">Sound engine</span></div>'+grp}",
"P.innerHTML='<div class=\"ab2dTop\"><canvas class=\"scA0\" data-px=\"26\" aria-hidden=\"true\"></canvas><span class=\"ab2dH\">Sound engine</span></div>'+grp+scC2Html();scFgPaint(P)}")
# --- start screen: empty list gets the A0 mark
rep("function wsMy(){","""{const _f=wsFill;wsFill=function(){const r=_f.apply(this,arguments);try{scFgEmpty()}catch(e){}return r}}
function wsMy(){""")
blk=r"""
/* ===== task SC H31 g (lane G): the Fortuan marks inside the software (docs/fortuan-brief.md). A0 = the top view of the three orbits with the numbers 4:2:1, a small mark for empty states
   and About rows; C2 = the projection drawing in two views (from above, and tilted 0.42 and turned 18 degrees as the logo), a decoration, not an icon. Drawn once per size and once per theme
   change (TM_HOOKS.applied), never per frame. Colours from the theme tokens (nbFtTok). The moons' layout is the logo's arrangement, not a real one. */
const SCFG={un:null};
function scA0(cv,px,tok){const T=tok||nbFtTok(),dpr=Math.min(3,Math.max(1,window.devicePixelRatio||1)),H=Math.round(px*1.3);cv.width=Math.round(px*dpr);cv.height=Math.round(H*dpr);cv.style.width=px+'px';cv.style.height=H+'px';
  const c=cv.getContext('2d'),u=px*.46/7.7,R=[3*u,5*u,7*u],SZ=[.5*u,.56*u,.72*u],A0=[0,240,120],RD=Math.PI/180,hw=Math.max(1/dpr,u*.16),fa=nbFtMix(T.bg,T.ink,.5);
  c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,px,H);c.translate(px/2,px/2);c.rotate(-18*RD);c.lineWidth=hw;c.strokeStyle=T.ink;
  for(let i=0;i<3;i++){c.beginPath();c.arc(0,0,R[i],0,7);c.stroke()}
  const sr=nbFtMix(T.sel,T.sel,1).slice(4,-1);c.fillStyle='rgba('+sr+',.14)';c.beginPath();c.arc(0,0,1.7*u,0,7);c.fill();c.fillStyle=T.sel;c.beginPath();c.arc(0,0,.85*u,0,7);c.fill();
  for(let i=0;i<3;i++){const a=A0[i]*RD,x=R[i]*Math.cos(a),y=-R[i]*Math.sin(a),r=Math.max(SZ[i],1.2),col=i<2?T.sel:T.accent,un=nbFtMix(T.bg,col,.6);
    c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,7);c.fill();c.fillStyle=un;c.beginPath();c.arc(x,y,r,-a-Math.PI/2,-a+Math.PI/2);c.closePath();c.fill()}void fa;
  c.setTransform(dpr,0,0,dpr,0,0);const fs=Math.max(7,px*.25);c.font='500 '+fs.toFixed(1)+'px "JetBrains Mono",ui-monospace,Menlo,Consolas,monospace';c.textAlign='center';c.textBaseline='middle';c.fillStyle=T.unit||T.sel;c.fillText('4:2:1',px/2,px+(H-px)/2+.5)}
function scC2(cv,w,h,tok){const T=tok||nbFtTok(),dpr=Math.min(3,Math.max(1,window.devicePixelRatio||1)),c=cv.getContext('2d'),RD=Math.PI/180,Q=.42,SI=Math.sqrt(1-Q*Q),A0=[0,240,120],hr=1/dpr;
  cv.width=Math.round(w*dpr);cv.height=Math.round(h*dpr);cv.style.width=w+'px';cv.style.height=h+'px';c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,w,h);
  const u=Math.min(w/2/9.2,(h-26)/2/7.9)*.98,R=[3*u,5*u,7*u],cy=(h-22)/2,mk=(cx,flat)=>{c.save();c.translate(cx,cy);c.rotate(-18*RD);c.lineWidth=hr*1.4;c.strokeStyle=T.ink;
    for(let i=0;i<3;i++){c.beginPath();c.ellipse(0,0,R[i],R[i]*(flat?1:Q),0,0,7);c.stroke()}
    c.fillStyle=T.sel;c.beginPath();c.arc(0,0,.7*u,0,7);c.fill();
    for(let i=0;i<3;i++){const a=A0[i]*RD;c.fillStyle=i<2?T.sel:T.accent;c.beginPath();c.arc(R[i]*Math.cos(a),-R[i]*Math.sin(a)*(flat?1:Q),(i===2?.62:.5)*u,0,7);c.fill()}
    if(!flat){c.setLineDash([2,3]);c.lineWidth=hr;c.strokeStyle=T.dis;c.beginPath();c.moveTo(-R[2]*1.1,0);c.lineTo(R[2]*1.1,0);c.stroke()}c.restore()};
  mk(w*.25,true);mk(w*.75,false);
  c.fillStyle=T.dis;c.font='500 9.5px "JetBrains Mono",ui-monospace,Menlo,Consolas,monospace';c.textAlign='center';c.textBaseline='alphabetic';
  c.fillText('from above',w*.25,h-12);c.fillText('tilted 24.8°, turned 18°',w*.75,h-12);c.fillStyle=T.unit||T.sel;c.fillText('y = 0.42 Y − 0.9075 Z',w*.5,h-1);
  c.setLineDash([]);c.strokeStyle=T.dis;c.lineWidth=hr;c.beginPath();c.moveTo(w*.5-14,cy);c.lineTo(w*.5+14,cy);c.moveTo(w*.5+9,cy-4);c.lineTo(w*.5+14,cy);c.lineTo(w*.5+9,cy+4);c.stroke()}
function scC2Html(){return'<figure class="scC2f"><canvas class="scC2" data-w="320" data-h="132" role="img" aria-label="The Fortuan mark in two views: from above, and tilted and turned as in the logo"></canvas><figcaption>The logo in two views. The three orbits are 3, 5 and 7 units; the moons turn 4 : 2 : 1. Their places in the logo are an arrangement, not a real one.</figcaption></figure>'}
function scFgPaint(root){try{const T=nbFtTok();(root||document).querySelectorAll('canvas.scA0').forEach(cv=>scA0(cv,+cv.dataset.px||24,T));(root||document).querySelectorAll('canvas.scC2').forEach(cv=>scC2(cv,+cv.dataset.w||320,+cv.dataset.h||132,T))}catch(e){}}
function scFgEmpty(){const n=document.querySelector('#wsList .wsNone');if(!n||n.querySelector('.scA0'))return;const cv=document.createElement('canvas');cv.className='scA0 scA0e';cv.dataset.px='44';cv.setAttribute('aria-hidden','true');n.insertBefore(cv,n.firstChild);scFgPaint(n)}
function scFgInit(){if(!SCFG.un&&window.TM_HOOKS&&TM_HOOKS.applied)SCFG.un=TM_HOOKS.applied(()=>scFgPaint())}
{const st=document.createElement('style');st.textContent='canvas.scA0{display:inline-block;vertical-align:middle;margin-right:8px;flex:none}canvas.scA0e{display:block;margin:0 auto 8px;opacity:.9}.ab2dTop{display:flex;align-items:center}.scC2f{margin:22px 0 6px;text-align:center}.scC2f canvas{max-width:100%}.scC2f figcaption{font:var(--fw5) var(--fs1)/1.4 var(--ffu);color:var(--ddim);max-width:34em;margin:6px auto 0}.wsNone{text-align:center}';document.head.appendChild(st);scFgInit()}
/* ===== end of task SC H31 g ===== */
"""
a="/* ===== lane F (task OV7 part c): device racks show where a dragged device lands ====="
rep(a,blk.lstrip('\n')+a)
rep("const VERSION='0.494'","const VERSION='0.495'")
open(p,'w',encoding='utf8').write(s);print('ok')
