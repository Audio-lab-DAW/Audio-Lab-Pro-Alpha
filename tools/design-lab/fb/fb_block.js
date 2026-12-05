/* task FB (Fortuan branding, the rest; the user, 4 Dec 05:13 Brussels): the 4:2:1 marks move.
   One clock phi in degrees: inner moon 4 phi, middle 240 + 2 phi, outer 120 + phi, counter-clockwise from the right; phi = 0 is the locked logo; one outer lap per 24 s
   (the orbit maths of the Settings mark, B9). Where the mark is small (the Settings card, the update window's tile, the small A0 marks) it is drawn from above, as the
   app icon of the lockup; the start screen band keeps the tilted lockup (lane F's ovLgMark, the same code with the moving angles); About draws the splash's gravity
   circles (SPLBG.FN.fw1, the same code, never changed) round the moving system.
   One frame loop for every mark: at most 30 pictures a second, only marks that are on screen (IntersectionObserver), nothing while the window is hidden or not focused;
   one still picture at phi = 0 with Reduce motion, animations off, the lighter looks and the comfort modes. */
/* art: the About artwork's own colours (lane F's OVLG.art, which is not reachable from here) */
const FBMK={rq:0,art:{bg:'#0b1322',ink:'#ececf1',sel:'#f5c84c',accent:'#4c8dff',unit:'#ffb547'},e:[],raf:0,last:0,lt:0,ph:0,blur:false,io:null,T:null,P:null,pv:0,n:0,mq:null};
function fbmAng(ph){return[4*ph,240+2*ph,120+ph]}
function fbmRGB(h){h=String(h||'').replace('#','');if(h.length===3)h=h.replace(/./g,c=>c+c);return[0,2,4].map(i=>parseInt(h.substr(i,2),16)||0).join(',')}
/* the colours: the theme's (TM_HOOKS.tokens); the default theme keeps the Settings mark's gold, ice and rings */
function fbmTok(){const T=nbFtTok();let id='orbit',mode='dark';try{id=TM_HOOKS.id();mode=TM_HOOKS.mode()}catch(e){}const df=id==='orbit'&&mode!=='light',lt=mode==='light';
  return{bg:T.bg,ink:T.ink,unit:T.unit||(window.LOOK&&LOOK.unit)||'#ffb547',gold:df?'#F5C542':T.sel,ice:df?'#8FD0F5':lt?T.accent:nbFtMix(T.accent,'#ffffff',.55),
    rings:df?'#6E7FC0':nbFtMix(T.ink,T.accent,.55),tile:nbFtMix(T.bg,df?'#6E7FC0':T.accent,.86)}}
/* About keeps its artwork's own colours (OVLG.art), in the splash drawings' palette shape (fpal) */
function fbmPal(){if(FBMK.P)return FBMK.P;const t=Object.assign({dis:'#7B7D88',grid:'255,255,255',gridK:1},FBMK.art),P={ver:'fb'+(++FBMK.pv)};
  P.bg=t.bg;P.ink=t.ink;P.sel=t.sel;P.acc=t.accent;P.unit=t.unit;P.dis=t.dis;P.gr=t.grid;P.gk=t.gridK;P.cShadow=nbFtMix(t.bg,t.ink,.62);P.uSel=nbFtMix(t.bg,t.sel,.6);P.uAcc=nbFtMix(t.bg,t.accent,.6);P.selRGB=fbmRGB(t.sel);
  return FBMK.P=P}
let _fbmRM=null;
function fbmStill(){const b=document.body.classList;let s=false;try{s=typeof aoStill==='function'?aoStill():!!AT.reduce}catch(e){s=false}
  try{_fbmRM=_fbmRM||matchMedia('(prefers-reduced-motion: reduce)');s=s||_fbmRM.matches}catch(e){}
  if(s||(typeof UI!=='undefined'&&UI.lite)||b.contains('lite')||b.contains('lkstill')||b.contains('lkm1')||b.contains('fxstill')||b.contains('fxmin'))return true;
  for(const c of b)if(/^cf(oled|night|focus|dim|care)/i.test(c))return true;return false}
/* the mark from above: three rings, the sun, three moons; small sizes get pixel-fitted weights (moons up to 2x, the sun 1.5x) */
function fbmTop(cv,px,ph,o){o=o||{};const T=FBMK.T||(FBMK.T=fbmTok()),dpr=Math.min(3,Math.max(1,window.devicePixelRatio||1)),W=o.w||px,H=o.h||px,pw=Math.round(W*dpr),pq=Math.round(H*dpr);
  if(cv.width!==pw||cv.height!==pq){cv.width=pw;cv.height=pq}if(cv.style.width!==W+'px'){cv.style.width=W+'px';cv.style.height=H+'px'}
  const c=cv.getContext('2d'),RD=Math.PI/180;c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,W,H);
  if(o.tile){c.fillStyle=T.tile;c.beginPath();if(c.roundRect)c.roundRect(0,0,W,H,px*.22);else c.rect(0,0,W,H);c.fill()}
  const u=o.u||px*(o.tile?.4:.47)/7.72,R=[3*u,5*u,7*u],SZ=[.5*u,.56*u,.72*u],k=Math.max(1,Math.min(2,2-(u-3)/5)),ks=1+(k-1)*.5,lw=Math.max(1/dpr,u*.12),A=fbmAng(ph),CO=[T.gold,T.ice,T.gold],g=fbmRGB(T.gold);
  c.translate(o.cx!=null?o.cx:W/2,o.cy!=null?o.cy:H/2);
  if(o.grid){c.lineWidth=1/dpr;c.strokeStyle=T.rings;for(let i=0;i<o.grid.length;i++){c.globalAlpha=.26*(1-i/o.grid.length);c.beginPath();c.arc(0,0,o.grid[i]*u,0,7);c.stroke()}c.globalAlpha=1}
  c.lineWidth=lw;c.strokeStyle=T.rings;for(let i=0;i<3;i++){c.beginPath();c.arc(0,0,R[i],0,7);c.stroke()}
  c.fillStyle='rgba('+g+',.16)';c.beginPath();c.arc(0,0,1.7*u*ks,0,7);c.fill();c.fillStyle=T.gold;c.beginPath();c.arc(0,0,.9*u*ks,0,7);c.fill();
  for(let i=0;i<3;i++){const a=A[i]*RD,x=R[i]*Math.cos(a),y=-R[i]*Math.sin(a),r=Math.max(SZ[i]*k,1.2);
    /* a small gap in the ring round each moon, so it reads as a body on its orbit */
    if(o.tile){c.fillStyle=T.tile;c.beginPath();c.arc(x,y,r+lw*1.6,0,7);c.fill()}else{c.globalCompositeOperation='destination-out';c.beginPath();c.arc(x,y,r+lw*1.6,0,7);c.fill();c.globalCompositeOperation='source-over'}
    c.fillStyle=CO[i];c.beginPath();c.arc(x,y,r,0,7);c.fill()}
  if(o.num){c.setTransform(dpr,0,0,dpr,0,0);const fs=Math.max(7,px*.25);c.font='500 '+fs.toFixed(1)+'px "JetBrains Mono",ui-monospace,Menlo,Consolas,monospace';c.textAlign='center';c.textBaseline='middle';c.fillStyle=T.unit;c.fillText('4:2:1',W/2,px+(H-px)/2+.5)}}
/*@TILT@*/
/* ---- the one loop ---- */
function fbmIO(){return FBMK.io||(FBMK.io=new IntersectionObserver(es=>{for(const x of es){const e=FBMK.e.find(q=>q.cv===x.target);if(e){e.vis=x.isIntersecting;if(e.vis)e.ph=null}}fbmKick()}))}
function fbmReg(cv,draw){if(!cv)return null;let e=FBMK.e.find(x=>x.cv===cv);if(!e){e={cv,draw,vis:false,ph:null};FBMK.e.push(e);try{fbmIO().observe(cv)}catch(x){e.vis=true}}else e.draw=draw;e.ph=null;fbmKick();return e}
/* a frame asked for while the app's frame gate (task AO) holds frames may never come: after 250 ms a kick asks again */
function fbmKick(){const t=performance.now();if(FBMK.raf&&t-FBMK.rq<250)return;if(FBMK.raf)try{cancelAnimationFrame(FBMK.raf)}catch(e){}FBMK.rq=t;FBMK.raf=requestAnimationFrame(fbmTick)}
function fbmPaint(e,ph){e.ph=ph;try{e.draw(ph)}catch(x){if(!e.warn){e.warn=1;console.warn('Fortuan mark',x)}}FBMK.n++}
function fbmTick(now){FBMK.raf=0;FBMK.e=FBMK.e.filter(e=>{if(e.cv.isConnected)return true;try{FBMK.io&&FBMK.io.unobserve(e.cv)}catch(x){}return false});
  const vis=FBMK.e.filter(e=>e.vis);if(!vis.length){FBMK.lt=0;return}
  if(fbmStill()){for(const e of vis)if(e.ph!==0)fbmPaint(e,0);FBMK.lt=0;return}
  if(document.hidden||FBMK.blur){FBMK.lt=0;for(const e of vis)if(e.ph==null)fbmPaint(e,FBMK.ph);return}
  if(now-FBMK.last>=33){const dt=FBMK.lt?Math.min(.1,(now-FBMK.lt)/1000):0;FBMK.lt=now;FBMK.last=now;FBMK.ph=(FBMK.ph+15*dt)%360;for(const e of vis)fbmPaint(e,FBMK.ph)}
  FBMK.rq=now;FBMK.raf=requestAnimationFrame(fbmTick)}
/* ---- the places ---- */
/* the Settings window's card (bottom left of the menu): the mark from above with faint circles, then Fortuan and 4 : 2 : 1 */
function fbmCard(){const el=document.querySelector('#setNav .navAtom');if(!el)return;el.classList.add('fbmOn');let cv=el.querySelector('canvas.fbmC');
  if(!cv){cv=document.createElement('canvas');cv.className='fbmC';cv.setAttribute('aria-hidden','true');el.insertBefore(cv,el.firstChild)}
  const G={w:0},fit=()=>{const w=el.clientWidth,h=el.clientHeight,b=el.querySelector('b.fbWm');if(!w||!h||!b)return false;const bt=b.offsetTop,ra=Math.max(8,Math.min(w/2-12,bt/2-6));
    G.w=w;G.h=h;G.cy=bt/2+3;G.u=ra*.9/7.72;return true};
  try{new ResizeObserver(()=>{G.w=0;const e=FBMK.e.find(x=>x.cv===cv);if(e)e.ph=null;fbmKick()}).observe(el)}catch(x){}
  fbmReg(cv,ph=>{if(!G.w&&!fit())return;fbmTop(cv,G.u*7.72/.47,ph,{w:G.w,h:G.h,cy:G.cy,u:G.u,grid:[9,11,13,15]})})}
/* the update window's tile: the app icon of the lockup, moving */
function fbmUpd(){const cv=document.querySelector('#updDlg .updh .nbftm canvas');if(cv)fbmReg(cv,ph=>fbmTop(cv,44,ph,{tile:true}))}
/* the start screen band: the tilted lockup, moving */
function fbmWs(root){(root||document).querySelectorAll('.ovLg.ovLgTh canvas.ovLgM').forEach(cv=>{const px=+cv.dataset.px||40;fbmReg(cv,ph=>fbmTilt(cv,px,ph,nbFtTok()))})}
/* the small A0 marks (empty states, About rows, the logo menu) */
function fbmA0(root){(root||document).querySelectorAll('canvas.scA0').forEach(cv=>{const px=+cv.dataset.px||24;fbmReg(cv,ph=>fbmTop(cv,px,ph,{h:Math.round(px*1.3),cy:px/2,num:true}))})}
/* About: the moving system with the splash's gravity circles (splash W1) where the still mark was; the wordmark under it with 4 : 2 : 1 in amber */
function fbmAbout(){const at=document.querySelector('#splash.ab2 .abC .abAtom');if(!at||typeof SPLBG==='undefined'||!SPLBG.FN||!SPLBG.FN.fw1)return false;const box=at.parentElement;
  let cv=box.querySelector('canvas.fbmAb');if(cv)return true;cv=document.createElement('canvas');cv.className='fbmAb';cv.setAttribute('aria-hidden','true');box.insertBefore(cv,box.firstChild);box.classList.add('fbmAbOn');
  const G={w:0,d:{}},fit=()=>{const w=box.clientWidth,hA=at.offsetHeight||184;if(!w)return false;G.w=Math.min(w,760);G.h=Math.round(hA+150);G.vh=hA*1.568;
    cv.style.left=((w-G.w)/2)+'px';cv.style.top=(at.offsetTop+hA/2-G.h/2)+'px';cv.style.width=G.w+'px';cv.style.height=G.h+'px';
    const z=cv.getBoundingClientRect().width/G.w,dpr=Math.min(2,(window.devicePixelRatio||1)*(z>.3&&z<4?z:1));G.dpr=dpr;cv.width=Math.round(G.w*dpr);cv.height=Math.round(G.h*dpr);G.d={dpr};return true};
  try{new ResizeObserver(()=>{G.w=0;const e=FBMK.e.find(x=>x.cv===cv);if(e)e.ph=null;fbmKick()}).observe(box)}catch(x){}
  fbmReg(cv,ph=>{if(!G.w&&!fit())return;const c=cv.getContext('2d'),W=G.w,H=G.h;c.setTransform(G.dpr,0,0,G.dpr,0,0);c.clearRect(0,0,W,H);
    c.translate(0,H/2-G.vh*250/720);G.d.dpr=G.dpr;G.d.still=false;G.d.prog=1;G.d.q=PL_ABQ;FBMK.abD=G.d;SPLBG.FN.fw1(c,W,G.vh,ph/15,fbmPal(),G.d);
    /* soft edges; the splash's own numbers (below the system) fade out: the wordmark under the picture carries 4 : 2 : 1 */
    c.setTransform(G.dpr,0,0,G.dpr,0,0);c.globalCompositeOperation='destination-out';
    let g=c.createLinearGradient(0,H*.54,0,H*.75);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,1)');c.fillStyle=g;c.fillRect(0,H*.54,W,H*.46);
    g=c.createLinearGradient(0,0,0,H*.14);g.addColorStop(0,'rgba(0,0,0,1)');g.addColorStop(1,'rgba(0,0,0,0)');c.fillStyle=g;c.fillRect(0,0,W,H*.14);
    g=c.createLinearGradient(0,0,W,0);g.addColorStop(0,'rgba(0,0,0,1)');g.addColorStop(.18,'rgba(0,0,0,0)');g.addColorStop(.82,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,1)');c.fillStyle=g;c.fillRect(0,0,W,H);
    c.globalCompositeOperation='source-over'});return true}
/* finding the places: their painters are set up inside their own blocks (a wrapper from here would not be seen by them), so the marks are found when a
   window lands in the page (About, the update window, the start screen; then the small A0 marks inside them as their pages change). Each place still draws
   its own still picture first; the mark then moves on top of it. */
function fbmAboutSoon(n){let ok=false;try{ok=fbmAbout()}catch(e){}if(!ok&&n>0)setTimeout(()=>fbmAboutSoon(n-1),50)}
function fbmLand(){try{fbmWs();fbmUpd();fbmA0()}catch(e){}const s=document.getElementById('splash');if(s&&!s.querySelector('canvas.fbmAb')&&!s.classList.contains('sp1'))fbmAboutSoon(30);
  for(const r of[s,document.getElementById('wsS')])if(r&&!r.__fbm){r.__fbm=1;try{new MutationObserver(()=>{try{fbmA0(r)}catch(e){}}).observe(r,{childList:true,subtree:true})}catch(e){}}}
try{new MutationObserver(fbmLand).observe(document.body,{childList:true})}catch(e){}
setTimeout(fbmLand,0);setTimeout(fbmLand,1500);setTimeout(fbmLand,6000);addEventListener('load',fbmLand);
/* the window hidden, minimised or not focused: the marks stand still (and draw nothing) */
addEventListener('blur',()=>{FBMK.blur=true});addEventListener('focus',()=>{FBMK.blur=false;fbmKick()});document.addEventListener('visibilitychange',fbmKick);
try{new MutationObserver(fbmKick).observe(document.body,{attributes:true,attributeFilter:['class']})}catch(e){}
try{matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change',()=>{for(const e of FBMK.e)e.ph=null;fbmKick()})}catch(e){}
try{if(window.TM_HOOKS&&TM_HOOKS.applied)TM_HOOKS.applied(()=>{FBMK.T=null;setTimeout(()=>{for(const e of FBMK.e)e.ph=null;fbmKick()},0)})}catch(e){}
{const st=document.createElement('style');st.textContent='#setNav .navAtom.fbmOn>canvas.nab{display:none!important}#setNav .navAtom.fbmOn>canvas.fbmC{position:absolute;left:0;top:0;pointer-events:none;z-index:0;display:block}'
  +'#setNav .navAtom.fbmOn,#setNav .navAtom.fbmOn.ab2c{background:radial-gradient(circle at 50% 34%,color-mix(in srgb,var(--tm-accent,#4c8dff) 10%,var(--tm-bg,#101214)) 0%,var(--tm-bg,#101214) 74%)!important;border-color:var(--tm-line,rgba(255,255,255,.08))!important}'
  +'#setNav .navAtom b.fbWm{display:flex!important;flex-direction:column;align-items:center;gap:6px;position:relative;z-index:1;margin-top:2px}'
  +'.fbWm .fbWmT{font:700 19px/1 Inter,system-ui,sans-serif;letter-spacing:-.01em;color:var(--tm-ink,#ececf1)}.fbWm .fbWmN{font:500 10px/1 "JetBrains Mono",ui-monospace,Menlo,monospace;letter-spacing:.32em;padding-left:.32em;color:var(--tm-unit,#ffb547)}'
  +'#splash.ab2 .abC.fbmAbOn .abAtom{visibility:hidden}#splash.ab2 .abC canvas.fbmAb{position:absolute;pointer-events:none;z-index:-1;display:block}'
  +'#splash.ab2 .abW .ovLg{flex-direction:column;gap:.2em}#splash.ab2 .abW .ovLgP{font-size:.36em;margin-left:0;padding-left:.32em}';document.head.appendChild(st)}
try{fbmCard()}catch(e){console.warn('Fortuan mark, Settings card',e)}
