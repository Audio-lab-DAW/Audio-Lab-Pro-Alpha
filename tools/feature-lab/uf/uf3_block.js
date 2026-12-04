/* ===== v0.000 (task UF3, lane U, the user 3 Dec 22:51): a stereoscope in the track headers' pans. The user: "the pans, they still
   don't show a stereoscope. I wanted a stereoscope like you have on the mixer." Found: the header pans only had the faint fan of the
   stereo field behind the dial (12 % to 40 % opacity, about 30 by 18 px), which reads as nothing at 1.75x; the mixer strips show a
   goniometer (dots of every sample pair, mono up, left and right on the diagonals, an afterglow, the newest sample amber).
   Now every header pan draws the same goniometer inside its half dial: the front half (a sample pair below the centre line is folded
   up, as the mixer's polar view does), the L, M and R guides, dots in the theme's ink colour (out of phase, past the diagonals, in red),
   a short afterglow and the newest sample as the amber dot; a soft auto gain (at most 4x) so a quiet track still shows its shape.
   Fed by the same taps as the mixer strips (the track's N.aL and N.aR): with 421Brain on they answer with the engine's numbers
   (task NB's meter line: peak, RMS and correlation per track), so the scope shows the width there too.
   Drawn about 20 times a second for the headers on screen only while the song plays or keys sound; when it stops each scope fades
   once and is then left alone (nothing per frame while idle). The switch is the existing one: Mixer menu, "Stereo field behind pan".
   The old fan behind the header dial is hidden (the mixer keeps its own). UF_HOOKS.scope() reports what is drawn, for the tests. */
const UFS={t:0,n:0,on:0,col:null,colAt:0};
{const st=document.createElement('style');st.id='ufScCss';st.textContent=
 'html body #hdrin#hdrin .lfpw>.ufsc{position:absolute;left:0;top:0;pointer-events:none;z-index:0}'
 +'html body #hdrin#hdrin .lfpw .w9pf{display:none!important}'
 +'html body #hdrin#hdrin .lfpw .hpd svg{position:relative;z-index:1}';document.head.appendChild(st)}
function ufScCols(){const now=performance.now();if(UFS.col&&now-UFS.colAt<1500)return UFS.col;const cs=getComputedStyle(document.documentElement),v=(n,d)=>(cs.getPropertyValue(n)||'').trim()||d;
  let unit='#f5c84c';try{unit=INS.look().unit||unit}catch(e){}
  UFS.col={ink:v('--tm-ink','#ececf1'),mut:v('--tm-mut','#8b8b97'),line:v('--tm-line','#25252c'),unit};UFS.colAt=now;return UFS.col}
/* the canvas of one header pan: as large as the dial, its centre at the dial's centre (viewBox 0 0 48 28, centre 24,24) */
function ufScGeo(p){const sv=p.querySelector('.hpd svg')||p.querySelector('svg');if(!sv)return null;const Z=ZOOM||1,sr=sv.getBoundingClientRect(),pr=p.getBoundingClientRect();if(sr.width<4)return null;
  let cv=p._ufsc;if(!cv||!cv.isConnected){cv=document.createElement('canvas');cv.className='ufsc';cv.setAttribute('aria-hidden','true');p.prepend(cv);p._ufsc=cv;p._ufg=null}
  const w=sr.width/Z,h=sr.height/Z,k=w+'x'+h;let g=p._ufg;if(g&&g.k===k)return g;
  const vb=sv.viewBox.baseVal,s=Math.min(w/vb.width,h/vb.height),ox=(w-vb.width*s)/2-vb.x*s,oy=(h-vb.height*s)/2-vb.y*s,d=Math.min(2,devicePixelRatio||1)*Z;
  g={k,w,h,d,cx:ox+24*s,cy:oy+24*s,cv};g.R=Math.max(6,Math.min(g.cy-1,w/2-1));
  cv.style.left=(sr.left-pr.left)/Z+'px';cv.style.top=(sr.top-pr.top)/Z+'px';cv.style.width=w+'px';cv.style.height=h+'px';
  const W=Math.max(1,Math.round(w*d)),H=Math.max(1,Math.round(h*d));if(cv.width!==W||cv.height!==H){cv.width=W;cv.height=H}p._ufg=g;return g}
/* one frame of one scope: fade the afterglow, guides, dots, the newest sample */
function ufScDraw(p,g,L,R,n,col,fadeOnly){const c=g.cv.getContext('2d'),C=ufScCols(),hp=(typeof LOOK==='object'&&typeof LOOK.hair==='function')?LOOK.hair(g.d):1/g.d;
  c.setTransform(g.d,0,0,g.d,0,0);c.globalCompositeOperation='destination-out';c.fillStyle='rgba(0,0,0,'+(fadeOnly?.45:.38)+')';c.fillRect(0,0,g.w,g.h);c.globalCompositeOperation='source-over';
  const cx=g.cx,cy=g.cy,r=g.R;
  if(!fadeOnly){/* auto gain: the loudest sample of the last moments fills about 85 % of the half disc */let pk=0;for(let i=0;i<n;i++){const a=Math.abs(L[i])+Math.abs(R[i]);if(a>pk)pk=a}
    p._ufpk=Math.max(pk,(p._ufpk||0)*.9);const gain=Math.min(4,.85/Math.max(.05,p._ufpk*.7071)),K=r*gain;
    c.globalAlpha=.75;c.fillStyle=col;let st=Math.max(1,Math.floor(n/256));
    for(let i=0;i<n;i+=st){const l=L[i],rr=R[i];let m=(l+rr)*.7071,s=(rr-l)*.7071;if(m<0){m=-m;s=-s}if(m+Math.abs(s)<1e-5)continue;if(Math.abs(s)>m)continue;
      const x=cx+Math.max(-r,Math.min(r,s*K)),y=cy-Math.min(r,m*K);c.fillRect(x-.65,y-.65,1.3,1.3)}
    c.fillStyle='#ff4d6d';for(let i=0;i<n;i+=st){const l=L[i],rr=R[i];let m=(l+rr)*.7071,s=(rr-l)*.7071;if(m<0){m=-m;s=-s}if(Math.abs(s)<=m||Math.abs(s)<1e-5)continue;
      const x=cx+Math.max(-r,Math.min(r,s*K)),y=cy-Math.min(r,m*K);c.fillRect(x-.65,y-.65,1.3,1.3)}
    c.globalAlpha=1;const l=L[n-1],rr=R[n-1];if(Math.abs(l)+Math.abs(rr)>1e-5){let m=(l+rr)*.7071,s=(rr-l)*.7071;if(m<0){m=-m;s=-s}
      c.fillStyle=C.unit;c.beginPath();c.arc(cx+Math.max(-r,Math.min(r,s*K)),cy-Math.min(r,m*K),1.3,0,7);c.fill()}}
  /* the guides, faint (they settle at about 40 % in the afterglow) */
  if(!fadeOnly){c.globalAlpha=.2;c.strokeStyle=C.mut;c.lineWidth=hp;c.beginPath();c.moveTo(cx,cy);c.lineTo(cx,cy-r);c.moveTo(cx,cy);c.lineTo(cx-r*.7071,cy-r*.7071);c.moveTo(cx,cy);c.lineTo(cx+r*.7071,cy-r*.7071);c.moveTo(cx-r,cy);c.lineTo(cx+r,cy);c.stroke()}
  c.globalAlpha=1}
function ufScClear(p){const g=p._ufg;if(!g||!g.cv)return;const c=g.cv.getContext('2d');c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,g.cv.width,g.cv.height)}
function ufScTick(){try{if(document.hidden||UI.w9pf===false)return;const H=document.getElementById('hdrin');if(!H)return;/* every height: the pan shows at every height since UF2 */
  const nb=typeof nbMLive==='function'&&nbMLive(),web=!!(ctx&&ctx.state==='running'),keys=typeof LIVE==='object'&&LIVE&&LIVE.size>0,go=(play.on||keys)&&(web||nb);
  if(!go&&!UFS.on)return;/* idle: nothing at all */
  const hr=H.getBoundingClientRect();let any=false;UFS.n=0;
  for(const p of H.querySelectorAll('.zw>.lfpw')){const r=p.getBoundingClientRect();if(!r.width||r.bottom<hr.top||r.top>hr.bottom)continue;const N=NODES.get(p.dataset.id);
    const g=ufScGeo(p);if(!g)continue;const col=ufScCols().ink;
    if(go&&N&&N.aL&&N.aR){const B=UFS.b||(UFS.b=[new Float32Array(512),new Float32Array(512)]);N.aL.getFloatTimeDomainData(B[0]);N.aR.getFloatTimeDomainData(B[1]);
      const n=Math.min(N.aL.fftSize||512,512);let e=0;for(let i=0;i<n;i++)e+=Math.abs(B[0][i])+Math.abs(B[1][i]);
      if(e>n*1e-5){ufScDraw(p,g,B[0],B[1],n,col,false);p._ufq=0;any=true;UFS.n++;continue}}
    if((p._ufq|0)<8){p._ufq=(p._ufq|0)+1;ufScDraw(p,g,null,null,0,col,true);any=true;if(p._ufq>=8)ufScClear(p)}}
  UFS.on=go||any;UFS.t=performance.now()}catch(e){console.error('Fortuan 4:2:1 pan scope',e)}}
setInterval(ufScTick,50);
try{window.UF_HOOKS=window.UF_HOOKS||{};window.UF_HOOKS.scope=()=>({on:!!UFS.on,drawn:UFS.n,last:UFS.t,scopes:[...document.querySelectorAll('#hdrin .lfpw>.ufsc')].length})}catch(e){}
/* ===== end of task UF3 ===== */
