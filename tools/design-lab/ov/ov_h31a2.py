# task OV H31 a part 2: the Fortuan main logo in About and on the start screen band. Re-run on a fresh file.
import re,sys
p='index.html';s=open(p,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global s
    assert s.count(a)==cnt,(s.count(a),a[:70]);s=s.replace(a,b)
m=re.search(r"const VERSION='0\.(\d+)'",s);v=int(m.group(1))+1
rep(m.group(0),"const VERSION='0.%03d'"%v)
BLOCK=r'''/* task OV H31 a part 2: the main logo in About and on the start screen band (the user, 2 Dec 04:57; docs/fortuan-brief.md). The mark (three orbits
   3u, 5u, 7u, tilted 0.42, turned -18 degrees, moons at 0, 240, 120 degrees = time 0, lit from the centre) with "Fortuan" in Inter Semibold and
   "PRO" in letter-spaced JetBrains Mono in the amber unit colour. On the start screen it follows the theme tokens (TM_HOOKS.tokens, redrawn once per
   theme change); in About the artwork keeps its own colours (OVLG.art). Drawn once, never per frame. */
const OVLG={un:null,art:{bg:'#0b1322',ink:'#ececf1',sel:'#f5c84c',accent:'#4c8dff',unit:'#ffb547'}};
function ovLgMark(cv,px,tok){const T=tok||nbFtTok(),dpr=Math.min(3,Math.max(1,window.devicePixelRatio||1)),W=Math.round(px*dpr);if(cv.width!==W||cv.height!==W){cv.width=W;cv.height=W}cv.style.width=cv.style.height=px+'px';const c=cv.getContext('2d');
  const u=29,Q=.42,SI=Math.sqrt(1-Q*Q),R=[3*u,5*u,7*u],SZ=[.5*u,.56*u,.72*u],A0=[0,240,120],DC=3*R[2],RD=Math.PI/180,pf=Y=>DC/(DC-Y*SI),s=W*.96/(15.2*u);
  const uSel=nbFtMix(T.bg,T.sel,.6),uAcc=nbFtMix(T.bg,T.accent,.6),shd=nbFtMix(T.bg,T.ink,.62);
  c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,W,W);c.translate(W/2,W/2);c.rotate(-18*RD);c.scale(s,s);c.lineCap='round';
  const orb=side=>{c.strokeStyle=T.ink;for(let i=0;i<3;i++)for(let j=0;j<60;j++){const a=(side?180:0)+j*3,b=a+3,ar=a*RD,br=b*RD,Ym=-R[i]*Math.sin((ar+br)/2);
      c.lineWidth=Math.max(4*pf(Ym)*s,.9*dpr)/s;c.beginPath();c.moveTo(R[i]*Math.cos(ar),-Q*R[i]*Math.sin(ar));c.lineTo(R[i]*Math.cos(br),-Q*R[i]*Math.sin(br));c.stroke()}
    c.strokeStyle=shd;for(let i=0;i<3;i++){const hw=Math.asin(SZ[i]/R[i]),m=A0[i]*RD;if((Math.sin(m)>0)!==!side)continue;for(let q=i+1;q<3;q++){
      c.lineWidth=Math.max(4*pf(-R[2]*Math.sin(m))*s,.9*dpr)/s;c.beginPath();for(let k=0;k<=8;k++){const a=m-hw+2*hw*k/8;k?c.lineTo(R[q]*Math.cos(a),-Q*R[q]*Math.sin(a)):c.moveTo(R[q]*Math.cos(a),-Q*R[q]*Math.sin(a))}c.stroke()}}};
  const moon=(i,back)=>{const a=A0[i]*RD,Y=-R[i]*Math.sin(a);if((Y<-1)!==back)return;const x=R[i]*Math.cos(a),y=Q*Y,r=SZ[i]*pf(Y);
    let ex=-Math.cos(a),ey=Q*Math.sin(a);const kph=Math.sin(a)*SI,n=Math.hypot(ex,ey);ex/=n;ey/=n;const nx=-ey,ny=ex;
    c.fillStyle=i<2?T.sel:T.accent;c.beginPath();c.arc(x,y,r,0,Math.PI*2);c.fill();c.fillStyle=i<2?uSel:uAcc;c.beginPath();
    for(let j=0;j<=36;j++){const p=Math.PI*j/36,qx=x+r*(Math.cos(p)*nx-Math.sin(p)*ex),qy=y+r*(Math.cos(p)*ny-Math.sin(p)*ey);j?c.lineTo(qx,qy):c.moveTo(qx,qy)}
    for(let j=36;j>=0;j--){const p=Math.PI*j/36;c.lineTo(x+r*(Math.cos(p)*nx-kph*Math.sin(p)*ex),y+r*(Math.cos(p)*ny-kph*Math.sin(p)*ey))}c.closePath();c.fill()};
  orb(0);for(let i=0;i<3;i++)moon(i,true);
  const sr=nbFtMix(T.sel,T.sel,1).slice(4,-1);c.fillStyle='rgba('+sr+',.07)';c.beginPath();c.arc(0,0,2.2*u,0,7);c.fill();c.fillStyle='rgba('+sr+',.14)';c.beginPath();c.arc(0,0,1.5*u,0,7);c.fill();
  c.fillStyle=T.sel;c.beginPath();c.arc(0,0,.85*u,0,7);c.fill();orb(1);for(let i=0;i<3;i++)moon(i,false)}
function ovLgHtml(mark){return'<span class="ovLg" role="img" aria-label="Fortuan Pro">'+(mark?'<canvas class="ovLgM" aria-hidden="true"></canvas>':'')+'<span class="ovLgT">Fortuan</span><span class="ovLgP">PRO</span></span>'}
function ovLgPaint(root){try{const T=nbFtTok();(root||document).querySelectorAll('.ovLg.ovLgTh').forEach(e=>{const cv=e.querySelector('.ovLgM');if(cv)ovLgMark(cv,+cv.dataset.px||40,T);const p=e.querySelector('.ovLgP');if(p)p.style.color=T.unit||''})}catch(e){}}
function ovLgInit(){if(!OVLG.un&&window.TM_HOOKS&&TM_HOOKS.applied)OVLG.un=TM_HOOKS.applied(()=>ovLgPaint())}
{const st=document.createElement('style');st.textContent='.ovLg{display:inline-flex;align-items:center;gap:.28em;line-height:1;white-space:nowrap}.ovLgT{font:600 1em/1 Inter,system-ui,sans-serif;letter-spacing:-.01em}.ovLgP{font:500 .34em/1 "JetBrains Mono",ui-monospace,Menlo,monospace;font-style:normal;letter-spacing:.32em;align-self:center;margin-left:.2em;color:#ffb547}.ovLgM{flex:none;display:block}'
  +'.ws .wsLogo{font-size:30px}.ws .wsLogo .ovLgT{color:var(--wsink)}.ws .wsLogo .ovLg{gap:.3em}#splash.ab2 .abW{font-size:44px;font-weight:600}#splash.ab2 .abW .ovLgT{color:#eef2fb}#splash.ab2 .ab2eTag .ovLg{font-size:11px;gap:.25em}#splash.ab2 .ab2eTag .ovLgT{color:#e8eef9}#splash.ab2 .ab2eTag .ovLgP{font-size:.62em}';document.head.appendChild(st)}
'''
rep("function askChoice(title,text,btns,icon){",BLOCK+"function askChoice(title,text,btns,icon){")
# start screen band
rep('<div class="wsLogo" aria-hidden="true"><span class="wsA">Audio</span><span class="wsLb">Lab</span><span class="wsP">PRO</span></div>',"<div class=\"wsLogo\" aria-hidden=\"true\">${ovLgHtml(true).replace('class=\"ovLg\"','class=\"ovLg ovLgTh\"').replace('class=\"ovLgM\"','class=\"ovLgM\" data-px=\"40\"')}</div>")
rep("document.body.appendChild(el);WS.el=el;WS.cv=el.querySelector('.wsCv');","document.body.appendChild(el);ovLgInit();ovLgPaint(el);WS.el=el;WS.cv=el.querySelector('.wsCv');")
# About
rep('<div class="abW"><span class="wm"><span class="wmA">Audio</span><span class="wmL">Lab</span><span class="wmP">PRO</span></span></div>','<div class="abW">\'+ovLgHtml(false)+\'</div>')
rep("rc('.abW .wm')","rc('.abW .ovLg')")
rep("function drawAtom(ts){const A=S;if(!A.w)return;FATOM.canvas(A.at,ATOM,A.st?7.4:(ts-A.t0)/1000+A.off,{scale:A.asc,k:1.12})/* live fix: bigger, with its lines and dots kept fine */;n.atom++}",
 "function drawAtom(ts){const A=S;if(!A.w)return;/* task OV H31 a: the Fortuan mark at time 0, drawn once per size (the artwork's own colours) */const key=A.w+'x'+A.asc;if(A.mk===key)return;A.mk=key;ovLgMark(A.at,184,OVLG.art);const p=A.el.querySelector('.abW .ovLgP');if(p)p.style.color=OVLG.art.unit;n.atom++}")
rep("""const WM='<span class="wm"><span class="wmA">Audio</span><span class="wmL">Lab</span><span class="wmP">PRO</span></span>';""","const WM=ovLgHtml(false);")
open(p,'w',encoding='utf-8').write(s);print('v0.%03d'%v)
