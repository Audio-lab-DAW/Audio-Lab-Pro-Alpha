/* ===== task SM: the animated 4:2:1 Settings mark at the left end of the transport bar (prefix sm; the user's B9 design, 4 Dec 2026, "yes mark").
   One canvas in #bLogo, as wide as the slot and as tall as the transport bar; the button is drawn invisible (focus ring only). All real maths:
   orbits 3u, 5u, 7u; sun 0.9u; moons 0.5u (gold), 0.56u (ice), 0.72u (gold); clock phi: inner 4 phi, middle 240 + 2 phi, outer 120 + phi (degrees,
   counter-clockwise from the right); tilt S7: screen x = X, y = c Y - s Z (c = cos i, 1 -> 0.42), then turned 18 degrees counter-clockwise.
   Open: the sun lights (terminators cos a = s.v, umbra and penumbra of an extended sun on the outer orbits) and the mark zooms about the sun until the
   tilted outer orbit is 0.85 times the bar height (task PL: half of SM's 1.6), cut off where it reaches the bar's edges, faded at the slot's right edge. Theme colours: --tm-mark-gold,
   --tm-mark-ice, --tm-mark-ring when a theme sets them, else defaults by the ground's lightness. Source: tools/design-lab/sm/sm_block.js ===== */
const SM={cv:null,g:null,W:36,H:40,cy:20,bh:30,px:1,phiB:0,lapOff:0,laps:[],last:0,lastDraw:0,raf:0,draws:0,dirty:true,
  tw:{},val:{k:0,L:0,z:0,p:1},hov:false,open:false,tmr:[],fade:null,from:null,col:null,clash:null,hold:false,back:null,shd:[],geo:null,
  K:{R:[3,5,7],rm:[.5,.56,.72],Rs:.9,c1:.42,turn:18,lap:800,tilt:250,litOn:400,zIn:450,litOff:300,zOut:350,pIn:60,pOut:160,deg:15,fill:.85},ecl:[1,1,1]};
/* task PL (the user, 4 Dec): zoom about half of SM's (fill .85 of the bar height instead of 1.6), hover tilt 250 ms and quick lap 800 ms, the light glows up in 400 ms
   (ease-in-out), zoom in 450 ms (a gentle cubic ease-out, so it is seen to take longer), close: light off 300 ms, zoom out 350 ms; the press stays. The moons shade each other (plEclDraw, shared with the splash and About). */
function smEase(x){/* cubic-bezier(0.2, 0.9, 0.1, 1): solve x(t) by bisection, return y(t) */if(x<=0)return 0;if(x>=1)return 1;
  const bx=t=>3*(1-t)*(1-t)*t*.2+3*(1-t)*t*t*.1+t*t*t,by=t=>3*(1-t)*(1-t)*t*.9+3*(1-t)*t*t+t*t*t;let a=0,b=1;
  for(let i=0;i<26;i++){const m=(a+b)/2;if(bx(m)<x)a=m;else b=m}return by((a+b)/2)}
function smIO(x){/* ease-in-out (cubic): the light's slow glow-up */x=Math.max(0,Math.min(1,x));return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2}
function smSpring(a,x){/* release: from the pressed scale up to 1.03, settling at 1 (160 ms) */if(x>=1)return 1;if(x<.4){const q=x/.4;return a+(1.03-a)*(1-Math.pow(1-q,3))}
  const q=(x-.4)/.6;return 1.03-.03*(q*q*(3-2*q))}
function smStill(){let r=false;try{r=matchMedia('(prefers-reduced-motion: reduce)').matches}catch(e){}try{if(typeof aoStill==='function'&&aoStill())r=true}catch(e){}return r}
function smLite(){try{return!!UI.lite}catch(e){return false}}
function smRun(){return!SM.hold&&!smStill()&&!smLite()&&!document.hidden&&document.hasFocus()}
function smNow(){return performance.now()}
function smV(k,now){const t=SM.tw[k];if(!t)return SM.val[k];const x=Math.max(0,Math.min(1,(now-t.t0)/t.d));/* a frame's time can be a little before the event that started the tween */const v=t.sp?smSpring(t.a,x):t.a+(t.b-t.a)*(t.io===2?1-Math.pow(1-x,3):t.io?smIO(x):smEase(x));if(x>=1){SM.val[k]=t.b;delete SM.tw[k];SM.dirty=true}else SM.val[k]=v;return SM.val[k]}
function smP(now){return{k:smV('k',now),L:smV('L',now),z:smV('z',now),p:smV('p',now),phi:smPhi(now)}}
function smTo(k,b,d,sp,io){const now=smNow();if(smStill()&&k!=='p'){/* reduced motion: no movement, a 100 ms fade from the old picture to the new one */
    if(SM.val[k]===b&&!SM.tw[k])return;SM.from=Object.assign(SM.from&&SM.fade&&now-SM.fade<100?SM.from:smP(now),{});delete SM.tw[k];SM.val[k]=b;SM.fade=now;smKick();return}
  const a=smV(k,now);if(a===b&&!SM.tw[k])return;SM.tw[k]={a,b,t0:now,d,sp:!!sp,io:io||0};if(sp)SM.rel={a,t0:now};smKick()}
function smPhi(now){let p=SM.phiB+SM.lapOff;for(let i=SM.laps.length-1;i>=0;i--){const L=SM.laps[i],x=(now-L.t0)/SM.K.lap;
    if(x>=1){SM.lapOff=(SM.lapOff+360)%360;SM.laps.splice(i,1);p=SM.phiB+SM.lapOff}else p+=360*smEase(x)}return p}
function smLap(){if(smStill()||smLite()||SM.laps.length)return;SM.laps.push({t0:smNow()});smKick()}
function smClr(){for(const t of SM.tmr)clearTimeout(t);SM.tmr.length=0}
function smLater(fn,ms){const id=setTimeout(()=>{const i=SM.tmr.indexOf(id);if(i>=0)SM.tmr.splice(i,1);fn()},ms);SM.tmr.push(id)}
function smOpen(){if(SM.open)return;SM.open=true;smClr();const K=SM.K;smTo('k',1,K.tilt);smTo('L',1,K.litOn,false,true);smTo('z',1,K.zIn,false,2);smAria()}
function smClose(){if(!SM.open)return;SM.open=false;smClr();const K=SM.K,rm=smStill();smTo('L',0,K.litOff,false,true);smTo('z',0,K.zOut,false,2);
  const un=()=>{if(!SM.hov&&!SM.open)smTo('k',0,K.tilt)};
  if(rm)smLater(un,K.zOut);else{smLater(smLap,K.zOut);smLater(un,K.zOut+K.lap)}smAria()}
function smAria(){const b=document.getElementById('bLogo');if(b)b.setAttribute('aria-expanded',SM.open?'true':'false')}
function smToggle(){const s=document.getElementById('set');if(!s)return;if(s.hidden)openSettings();else closeSet()}
/* the colours: theme tokens when set, else the defaults (darker variants on a light ground) */
function smHex(c){c=String(c||'').trim();if(/^#[0-9a-f]{3}$/i.test(c))c='#'+c[1]+c[1]+c[2]+c[2]+c[3]+c[3];const m=/^#([0-9a-f]{6})$/i.exec(c);if(m){const n=parseInt(m[1],16);return[n>>16&255,n>>8&255,n&255]}
  const r=/rgba?\(([^)]+)\)/.exec(c);if(r){const v=r[1].split(',').map(parseFloat);return[v[0],v[1],v[2]]}return null}
function smMix(a,b,t){return[0,1,2].map(i=>a[i]+(b[i]-a[i])*t)}
function smCss(a,al){return'rgba('+Math.round(a[0])+','+Math.round(a[1])+','+Math.round(a[2])+','+(al==null?1:al)+')'}
function smColours(){const t=(typeof LOOK==='object'&&LOOK&&LOOK.tm)||{},cs=getComputedStyle(document.documentElement),tok=n=>smHex(cs.getPropertyValue(n));
  const ground=smHex(t.chrome)||smHex(t.panel)||[23,25,28],lum=(.2126*ground[0]+.7152*ground[1]+.0722*ground[2])/255,light=lum>.45;
  const gold=tok('--tm-mark-gold')||(light?[168,118,8]:[245,197,66]),ice=tok('--tm-mark-ice')||(light?[38,124,182]:[143,208,245]),ring=tok('--tm-mark-ring')||(light?[84,98,160]:[110,127,192]);
  SM.col={gold,ice,ring,ground,light,sun:light?[200,140,10]:[255,241,184]};SM.dirty=true;return SM.col}
/* the shadow edges of an extended sun (radius Rs) behind a moon (radius rm on orbit Rm), on an orbit Ro outside it: angular half-widths in radians */
function smShadow(rm,Rm,Ro,Rs){Rs=Rs==null?SM.K.Rs:Rs;const yP=-Rs+(rm+Rs)*Ro/Rm,yU=Rs+(rm-Rs)*Ro/Rm;return{pen:yP/Ro,umb:Math.max(0,yU)/Ro,yP,yU}}
/* the zoom target: the tilted outer orbit's height on screen is K.fill (0.85) times the bar height */
function smGeo(){const K=SM.K,T=K.turn*Math.PI/180,c=K.c1,R3=K.R[2],u0=(Math.min(SM.W,SM.bh)-2)/2/(R3+K.rm[2]*2),hh=R3*Math.sqrt(Math.sin(T)**2+(c*Math.cos(T))**2);
  return SM.geo={u0,u1:SM.K.fill*SM.H/(2*hh),hh}}
function smPaint(g,P,alpha){const K=SM.K,col=SM.col||smColours(),W=SM.W,H=SM.H,G=SM.geo||smGeo(),px=SM.px;
  const c=1+(K.c1-1)*P.k,s=Math.sqrt(Math.max(0,1-c*c)),T=K.turn*P.k*Math.PI/180,cT=Math.cos(T),sT=Math.sin(T),z=P.z,L=P.L;
  const u=G.u0*Math.pow(G.u1/G.u0,z)*P.p,em=2-z,es=1.5-.5*z,cx=W/2,cy=SM.cy;
  const pr=(X,Y,Z)=>{const x=X,y=c*Y-s*Z;return[cx+u*(x*cT+y*sT),cy+u*(-x*sT+y*cT)]};
  g.save();g.globalAlpha=alpha==null?1:alpha;g.lineCap='butt';
  const lw=Math.max(Math.round(px),.11*u*px)/px,ringC=smCss(col.ring),darkC=col.ground;
  const ph=[4*P.phi,240+2*P.phi,120+P.phi].map(d=>d*Math.PI/180),moonC=[col.gold,col.ice,col.gold];
  const arc=(R,t0,t1,st,w)=>{g.beginPath();g.ellipse(cx,cy,R*u,Math.max(1e-6,c*R*u),-T,-t1,-t0);g.strokeStyle=st;g.lineWidth=w||lw;g.stroke()};
  /* the shadows of this frame (recomputed every frame: the moons keep moving) */
  const sh=[];if(L>.004){for(let m=0;m<3;m++)for(let o=m+1;o<3;o++){const S=smShadow(K.rm[m],K.R[m],K.R[o]);sh.push({m,o,Ro:K.R[o],th:ph[m],pen:S.pen,umb:S.umb})}}
  SM.shd=sh;
  /* 1 the faint wedges on the ground between the orbits, along the same edges */
  if(sh.length){for(let m=0;m<2;m++){const Rm=K.R[m],rm=K.rm[m],th=ph[m],R3=K.R[2],N=14;for(const um of[0,1]){g.beginPath();let first=true;const pts=[];
      for(let i=0;i<=N;i++){const r=Rm+(R3-Rm)*i/N,y=um?Math.max(0,K.Rs+(rm-K.Rs)*r/Rm):-K.Rs+(rm+K.Rs)*r/Rm;pts.push([r,y/r])}
      if(um&&!(pts[1][1]>0))continue;
      for(const[r,a] of pts){const q=pr(r*Math.cos(th+a),-r*Math.sin(th+a),0);if(first){g.moveTo(q[0],q[1]);first=false}else g.lineTo(q[0],q[1])}
      for(let i=pts.length-1;i>=0;i--){const[r,a]=pts[i];const q=pr(r*Math.cos(th-a),-r*Math.sin(th-a),0);g.lineTo(q[0],q[1])}
      g.closePath();g.fillStyle=smCss([0,0,0],(um?.34:.26)*L*(col.light?.6:1));g.fill()}}}
  /* 2 the sun's halo */
  const rs=K.Rs*u*es;if(L>.004){const hr=rs*2.4,gr=g.createRadialGradient(cx,cy,rs*.7,cx,cy,hr);gr.addColorStop(0,smCss(col.gold,(col.light?.22:.45)*L));gr.addColorStop(1,smCss(col.gold,0));g.fillStyle=gr;g.beginPath();g.arc(cx,cy,hr,0,7);g.fill()}
  const half=b=>{/* b 0: the far halves (Y < 0, t in 0..pi), 1: the near halves */const lo=b?Math.PI:0,hi=lo+Math.PI;
    for(let o=0;o<3;o++){arc(K.R[o],lo,hi,ringC);
      for(const S of sh){if(S.o!==o)continue;const n=Math.max(6,Math.ceil(S.pen/.018));for(let i=0;i<n;i++){const d0=-S.pen+2*S.pen*i/n,d1=-S.pen+2*S.pen*(i+1)/n,dm=Math.abs((d0+d1)/2);
          let tm=((S.th+(d0+d1)/2)%(2*Math.PI)+2*Math.PI)%(2*Math.PI);if(tm<lo||tm>=hi)continue;
          const f=dm<=S.umb?0:Math.min(1,(dm-S.umb)/Math.max(1e-6,S.pen-S.umb));arc(K.R[o],S.th+d0-.002,S.th+d1+.002,smCss(smMix(darkC,col.ring,f),L),lw+1/px)}}}};
  const moon=m=>{const R=K.R[m],t=ph[m],q=pr(R*Math.cos(t),-R*Math.sin(t),0),r=K.rm[m]*u*em,base=moonC[m];
    if(L<=.004){g.fillStyle=smCss(base);g.beginPath();g.arc(q[0],q[1],r,0,7);g.fill();SM.ecl[m]=1;return}
    g.fillStyle=smCss(smMix(base,darkC,.82*L));g.beginPath();g.arc(q[0],q[1],r,0,7);g.fill();
    /* the terminator: s = unit vector from the moon to the sun, v = (0, sin i, cos i); cos a = s.v; half ellipse of half-width r |cos a| */
    const sx=-Math.cos(t),sy=Math.sin(t),ca=sy*s,dx0=sx,dy0=c*sy,dx=dx0*cT+dy0*sT,dy=-dx0*sT+dy0*cT,dl=Math.hypot(dx,dy)||1,an=Math.atan2(dy/dl,dx/dl);
    g.save();g.translate(q[0],q[1]);g.rotate(an);g.beginPath();g.arc(0,0,r,-Math.PI/2,Math.PI/2);const N=16;
    for(let j=0;j<=N;j++){const f=Math.PI/2-Math.PI*j/N;g.lineTo(-r*ca*Math.cos(f),r*Math.sin(f))}g.closePath();g.fillStyle=smCss(base);g.fill();g.restore();
    /* task PL: the other moons' umbra and penumbra on this moon (an extended sun of radius Rs), in its own night colour */
    const occ=[];for(let j=0;j<3;j++)if(j!==m)occ.push({c:[K.R[j]*Math.cos(ph[j]),-K.R[j]*Math.sin(ph[j]),0],r:K.rm[j]});
    SM.ecl[m]=plEclDraw(g,q[0],q[1],r,[R*Math.cos(t),-R*Math.sin(t),0],K.rm[m],[cT,sT*c,-sT*s],[-sT,cT*c,-cT*s],[0,s,c],occ,K.Rs,smMix(base,darkC,.82*L),1,px)};
  const order=[0,1,2].map(m=>({m,y:-Math.sin(ph[m])})).sort((a,b)=>a.y-b.y);
  half(0);for(const o of order)if(o.y<0)moon(o.m);
  /* 3 the sun: dim when the light is off, a bright disc when Settings is open */
  g.fillStyle=smCss(smMix(smMix(col.gold,col.ground,.45),col.sun,L));g.beginPath();g.arc(cx,cy,rs,0,7);g.fill();
  half(1);for(const o of order)if(o.y>=0)moon(o.m);
  g.restore()}
function smDraw(now){const g=SM.g;if(!g)return;const P=smP(now);g.setTransform(SM.px,0,0,SM.px,0,0);g.clearRect(0,0,SM.W,SM.H);
  const f=SM.fade!=null?Math.min(1,(now-SM.fade)/100):1;if(f>=1){SM.fade=null;SM.from=null}
  if(SM.from&&f<1){smPaint(g,SM.from,1-f);smPaint(g,P,f)}else smPaint(g,P,1);
  /* the soft fade at the slot's right edge, so the zoomed mark never covers the next transport control */
  const z=SM.from&&f<1?Math.max(P.z,SM.from.z):P.z;if(z>.01){const F=9,gr=g.createLinearGradient(SM.W-F,0,SM.W,0);gr.addColorStop(0,'rgba(0,0,0,0)');gr.addColorStop(1,'rgba(0,0,0,'+Math.min(1,z)+')');
    g.save();g.globalCompositeOperation='destination-out';g.fillStyle=gr;g.fillRect(SM.W-F,0,F,SM.H);
    const gl=g.createLinearGradient(0,0,4,0);gl.addColorStop(0,'rgba(0,0,0,'+Math.min(1,z)*.8+')');gl.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=gl;g.fillRect(0,0,4,SM.H);g.restore()}
  SM.draws++;SM.cur=P}
function smBusy(now){return Object.keys(SM.tw).length>0||SM.laps.length>0||(SM.fade!=null&&now-SM.fade<120)}
function smTick(now){SM.raf=0;if(!SM.cv||!SM.cv.isConnected)return;const dt=Math.max(0,Math.min(100,now-SM.last));SM.last=now;const run=smRun();
  if(run)SM.phiB=(SM.phiB+dt*SM.K.deg/1000)%360;if(smStill()||smLite()){SM.phiB=0;SM.lapOff=0;SM.laps.length=0}
  const busy=smBusy(now);if(busy||SM.dirty||(run&&now-SM.lastDraw>=29)){smDraw(now);SM.lastDraw=now;SM.dirty=false}
  if(busy||run)SM.raf=requestAnimationFrame(smTick)}
function smKick(){SM.dirty=true;if(!SM.raf)SM.raf=requestAnimationFrame(t=>{SM.last=t;smTick(t)})}
function smSize(){const b=document.getElementById('bLogo'),tr=document.getElementById('tr'),cv=SM.cv;if(!b||!tr||!cv)return;
  const br=b.getBoundingClientRect(),rr=tr.getBoundingClientRect(),sc=(b.offsetWidth?br.width/b.offsetWidth:1)||1;
  SM.W=b.offsetWidth||36;SM.bh=b.offsetHeight||30;SM.H=tr.clientHeight||40;const top=(br.top-rr.top)/sc-tr.clientTop;SM.cy=top+SM.bh/2;
  cv.style.top=(-top)+'px';cv.style.width=SM.W+'px';cv.style.height=SM.H+'px';SM.px=Math.min(4,(window.devicePixelRatio||1)*sc);
  const w=Math.round(SM.W*SM.px),h=Math.round(SM.H*SM.px);if(cv.width!==w)cv.width=w;if(cv.height!==h)cv.height=h;smGeo();smKick()}
function smMount(){const b=document.getElementById('bLogo');if(!b)return;if(SM.cv&&SM.cv.isConnected&&b.contains(SM.cv)){smSize();return}
  b.classList.add('sm');b.setAttribute('aria-label','Settings');b.setAttribute('aria-haspopup','dialog');smAria();
  const cv=document.createElement('canvas');cv.id='smC';cv.setAttribute('aria-hidden','true');b.replaceChildren(cv);SM.cv=cv;SM.g=cv.getContext('2d');smColours();smSize()}
renderLogo=function(){try{smMount()}catch(e){console.error('AudioLab Settings mark (SM)',e)}};
(function smInit(){try{
  smMount();const b=document.getElementById('bLogo'),set=document.getElementById('set');if(!b||!set)return;
  b.addEventListener('pointerenter',()=>{SM.hov=true;smTo('k',1,SM.K.tilt);smLap()});
  b.addEventListener('pointerleave',()=>{SM.hov=false;if(SM.val.p<1||SM.tw.p)smTo('p',1,SM.K.pOut,true);if(!SM.open&&!SM.tmr.length)smTo('k',0,SM.K.tilt)});
  b.addEventListener('pointerdown',e=>{if(e.button!==0||smStill())return;smTo('p',.94,SM.K.pIn)});
  const up=()=>{if(SM.val.p<1||SM.tw.p)smTo('p',1,SM.K.pOut,true)};b.addEventListener('pointerup',up);b.addEventListener('pointercancel',up);
  /* Settings open or closed, however it happened: the mark follows, aria-expanded follows, and closing puts the focus back where it was */
  const sync=()=>{if(!set.hidden){if(!SM.open){const a=document.activeElement;SM.back=a&&a!==document.body&&!set.contains(a)?a:null;smOpen()}}
    else if(SM.open){smClose();const a=document.activeElement,bk=SM.back;SM.back=null;if(bk&&bk.isConnected&&(!a||a===document.body||set.contains(a)))try{bk.focus({preventScroll:true})}catch(e){}}};
  new MutationObserver(sync).observe(set,{attributes:true,attributeFilter:['hidden']});sync();
  /* Cmd+, (Mac) / Ctrl+, (Windows) toggles Settings from anywhere, unless the user gave the Settings command another key or gave Mod+, to another command */
  /* the command list is defined after this block runs: patch it (and look for a clash) once it exists */
  const cmdFix=(n)=>{if(typeof SCA==='undefined'||typeof SCM==='undefined'){if(n<50)setTimeout(()=>cmdFix(n+1),100);return}const cmd=SCM.get('settings');
    if(cmd){cmd.run=smToggle;cmd.l='Settings (open or close)';try{XT_CMD.map=null}catch(e){}}const o=SCA.find(x=>x.id!=='settings'&&!x.lock&&scBind(x)==='Mod+,');SM.clash=o?o.id:null};setTimeout(()=>cmdFix(0),0);
  addEventListener('keydown',e=>{if(e.key!==','||!(e.metaKey||e.ctrlKey)||e.altKey||e.shiftKey)return;if(typeof SCA==='undefined'||typeof SCM==='undefined')return;const a=typeof SCM!=='undefined'&&SCM.get('settings');
    if(!a||scBind(a)!=='Mod+,')return;const other=SCA.find(x=>x!==a&&!x.lock&&scBind(x)==='Mod+,');if(other){SM.clash=other.id;return}
    e.preventDefault();e.stopImmediatePropagation();if(!e.repeat)smToggle()},true);
  for(const ev of['visibilitychange'])document.addEventListener(ev,smKick);addEventListener('focus',smKick);addEventListener('blur',smKick);
  try{const mq=matchMedia('(prefers-reduced-motion: reduce)');mq.addEventListener('change',smKick)}catch(e){}
  addEventListener('resize',()=>smSize());try{new ResizeObserver(()=>smSize()).observe(document.getElementById('tr'))}catch(e){}
  try{if(window.TM_HOOKS&&TM_HOOKS.applied)TM_HOOKS.applied(()=>{smColours();smKick()})}catch(e){}
  {const _al=applyLite;applyLite=function(){const r=_al.apply(this,arguments);try{smKick()}catch(e){}return r}}
  {const _as=applyScale;applyScale=function(){const r=_as.apply(this,arguments);try{setTimeout(smSize,60)}catch(e){}return r}}
  window.SM_HOOKS={rel:()=>SM.rel,state:()=>({...(()=>{const P=smP(smNow());return{phi:P.phi,k:P.k,L:P.L,z:P.z,p:P.p}})(),open:SM.open,hov:SM.hov,still:smStill(),lite:smLite(),run:smRun(),draws:SM.draws,W:SM.W,H:SM.H,cy:SM.cy,geo:SM.geo,clash:SM.clash}),
    shadow:smShadow,shadows:()=>SM.shd.map(x=>Object.assign({},x)),ecl:()=>SM.ecl.slice(),hold:v=>{SM.hold=!!v;smKick()},lap:smLap,toggle:smToggle,phi:()=>smPhi(smNow()),setPhi:v=>{SM.phiB=v;SM.lapOff=0;smKick()},K:SM.K}
}catch(e){console.error('AudioLab Settings mark (SM)',e)}})();
