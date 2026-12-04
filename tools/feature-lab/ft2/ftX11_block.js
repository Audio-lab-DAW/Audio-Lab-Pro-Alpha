/* v0.6xx (task FT-X11, lane I2): the Routing map (AE3 pick X11). The command mix.routing (button Routing under Fit to headroom on the master,
   or FT_HOOKS.routing.open()) opens a window that draws every link of the project once, read through lane K's hooks (MX_HOOKS.links, canLink,
   outOf, setOut, lat, pathLat, setPre, outMenu): tracks on the left, groups and returns in the middle by depth, the master on the right.
   Outputs are solid lines, sends dashed (yellow after the fader, blue before it, as the mixer's rings), sidechain triggers dotted with the
   device's name. Each track shows its own latency, each link the delay compensation adds to it, and the head line names the longest path.
   Drag a track (or its output dot) onto a group, a return, another track or the master to re-route it; a loop is refused with the reason.
   Click the dot: the output menu. Click a track: selects it in the arrangement and lights its links. Right-click a send: before or after the
   fader. Nothing new is saved (outputs and sends already are). Nothing draws while idle: a redraw follows a change, a resize or a drag. */
const FTX11={el:null,cv:null,nodes:[],links:[],sel:null,drag:null,hov:null,mv:null,msg:'',W:0,H:0};
function ftX11Col(n,d){try{const v=getComputedStyle(FTX11.el).getPropertyValue(n).trim();return v||d}catch(e){return d}}
function ftX11Css(){const st=document.createElement('style');st.textContent=`
.ftx11{position:fixed;z-index:45;left:50%;top:8vh;transform:translateX(-50%);width:960px;max-width:96vw;max-height:84vh;display:flex;flex-direction:column;background:var(--tm-panel,#121216);border:1px solid var(--tm-line,rgba(255,255,255,.13));border-radius:12px;box-shadow:0 24px 70px rgba(0,0,0,.6);color:var(--tm-ink,#ececf1);font:400 12px Inter,system-ui,sans-serif}
.ftx11[hidden]{display:none}.ftx11h{display:flex;align-items:center;gap:8px;padding:8px 12px;border-bottom:1px solid var(--tm-line,rgba(255,255,255,.08));cursor:move;touch-action:none}.ftx11h b{font-size:13px;font-weight:600}.ftx11h small{color:var(--tm-mut,#9f9fab);flex:1}
.ftx11 button{min-height:24px;padding:0 10px;border-radius:6px;border:1px solid var(--tm-line,rgba(255,255,255,.14));background:transparent;color:inherit;font:inherit;cursor:pointer}
.ftx11k{display:flex;align-items:center;gap:14px;padding:7px 12px;flex-wrap:wrap;color:var(--tm-mut,#9f9fab);font-size:11px}.ftx11k i{display:inline-block;width:22px;height:0;border-top:2px solid currentColor;vertical-align:middle;margin-right:5px}
.ftx11k .lp{margin-left:auto;color:var(--tm-ink,#ececf1);font-variant-numeric:tabular-nums}
.ftx11s{overflow:auto;min-height:120px;padding:0 12px}.ftx11 canvas{display:block;width:100%;touch-action:none;border-radius:7px}
.ftx11m{color:var(--tm-mut,#9f9fab);min-height:16px;padding:6px 12px 9px}.ftx11m.bad{color:var(--tm-bad,#ff7b72)}`;document.head.appendChild(st)}
function ftX11Build(){if(FTX11.el)return FTX11.el;ftX11Css();const el=document.createElement('div');el.className='ftx11';el.hidden=true;el.setAttribute('role','dialog');el.setAttribute('aria-label','Routing map');el.tabIndex=-1;
  el.innerHTML=`<div class="ftx11h"><b>Routing map</b><small data-a="sub">where every track plays into</small><button data-a="x" title="Close (Esc)" aria-label="Close">✕</button></div>
<div class="ftx11k"><span><i></i>Output</span><span style="color:#f5c84c"><i style="border-top-style:dashed"></i>Send after the fader</span><span style="color:#4cc9f0"><i style="border-top-style:dashed"></i>Send before the fader</span><span><i style="border-top-style:dotted"></i>Sidechain trigger</span><span class="lp" data-a="lp"></span></div>
<div class="ftx11s"><canvas data-a="cv" aria-label="Map of tracks, groups, returns and the master with their links"></canvas></div><div class="ftx11m" data-a="msg"></div>`;
  document.body.appendChild(el);FTX11.el=el;FTX11.cv=el.querySelector('canvas');
  el.addEventListener('click',e=>{const b=e.target.closest('button');if(b&&b.dataset.a==='x')ftX11Close()});
  el.addEventListener('keydown',e=>{if(e.key==='Escape'){ftX11Close();e.stopPropagation()}});
  const h=el.querySelector('.ftx11h');h.addEventListener('pointerdown',e=>{if(e.target.closest('button'))return;const r=el.getBoundingClientRect(),z=ZOOM||1;el.style.transform='none';el.style.left=r.left/z+'px';el.style.top=r.top/z+'px';FTX11.mv={x:e.clientX/z-r.left/z,y:e.clientY/z-r.top/z};h.setPointerCapture(e.pointerId)});
  h.addEventListener('pointermove',e=>{if(!FTX11.mv)return;const z=ZOOM||1;el.style.left=Math.max(0,e.clientX/z-FTX11.mv.x)+'px';el.style.top=Math.max(0,e.clientY/z-FTX11.mv.y)+'px'});h.addEventListener('pointerup',()=>{FTX11.mv=null});
  const cv=FTX11.cv;cv.addEventListener('pointerdown',ftX11Down);cv.addEventListener('pointermove',ftX11Move);cv.addEventListener('pointerup',ftX11Up);cv.addEventListener('pointercancel',()=>{FTX11.drag=null;ftX11Draw()});
  cv.addEventListener('pointerleave',()=>{if(!FTX11.drag&&FTX11.hov){FTX11.hov=null;ftX11Draw()}});cv.addEventListener('contextmenu',ftX11Ctx);
  new ResizeObserver(()=>{if(!el.hidden)ftX11Paint()}).observe(el.querySelector('.ftx11s'));return el}
function ftX11Open(){ftX11Build().hidden=false;FTX11.msg='';ftX11Paint();try{FTX11.el.focus({preventScroll:true})}catch(e){}return true}
function ftX11Close(){if(FTX11.el)FTX11.el.hidden=true;FTX11.drag=null}
function ftX11Toggle(){if(FTX11.el&&!FTX11.el.hidden)ftX11Close();else ftX11Open()}
/* the graph: every link once (lane K's hooks), columns by depth */
function ftX11Links(){try{return MX_HOOKS.links()||[]}catch(e){return[]}}
function ftX11Graph(){const L=ftX11Links(),T=S.tracks,lv=new Map();for(const t of T)lv.set(t,t.kind==='group'||t.kind==='return'?1:0);
  for(let k=0;k<T.length+1;k++){let ch=false;for(const l of L){if(l.k==='sc'||l.b==='master'||!lv.has(l.b))continue;const v=lv.get(l.a)+1;if(v>lv.get(l.b)){lv.set(l.b,Math.min(v,T.length));ch=true}}if(!ch)break}
  const cols=[];for(const t of T){const c=lv.get(t);(cols[c]=cols[c]||[]).push(t)}cols.push(['master']);return{L,cols:cols.filter(c=>c&&c.length)}}
function ftX11Lat(t){try{return t==='master'?0:(MX_HOOKS.lat(t).ms||0)}catch(e){return 0}}
function ftX11Layout(){const{L,cols}=ftX11Graph(),sc=FTX11.el.querySelector('.ftx11s'),z=ZOOM||1,W=Math.max(320,(sc.getBoundingClientRect().width/z)-24),nh=28,gy=9,padT=10,n=cols.length,
    nw=Math.max(110,Math.min(190,(W-20)/n-46)),gx=n>1?(W-20-nw*n)/(n-1):0,H=Math.max(140,padT*2+Math.max(...cols.map(c=>c.length))*(nh+gy)),nodes=[],by=new Map();
  cols.forEach((c,ci)=>{const x=10+ci*(nw+gx),hh=c.length*(nh+gy)-gy,y0=Math.max(padT,(H-hh)/2);c.forEach((t,ri)=>{const N={t,x,y:y0+ri*(nh+gy),w:nw,h:nh,ci};nodes.push(N);by.set(t,N)})});
  const links=[];for(const l of L){const A=by.get(l.a),B=by.get(l.b);if(A&&B)links.push({l,A,B})}
  /* several links leaving or reaching one node spread a little so they stay apart */
  const fan=(key,get)=>{const m=new Map();for(const k of links){const N=get(k);if(!m.has(N))m.set(N,[]);m.get(N).push(k)}for(const[N,a] of m){a.sort((p,q)=>(key==='o'?p.B.y-q.B.y:p.A.y-q.A.y));a.forEach((k,i)=>k[key]=(i-(a.length-1)/2)*Math.min(6,(N.h-8)/Math.max(1,a.length-1)))}};
  fan('o',k=>k.A);fan('i',k=>k.B);FTX11.nodes=nodes;FTX11.links=links;FTX11.W=W;FTX11.H=H;return{nodes,links,W,H}}
function ftX11Ends(k){const{A,B,l}=k;if(l.k==='sc'){const x0=A.x+A.w,y0=A.y+A.h/2+(k.o||0);if(B.ci<=A.ci)return{x0,y0,x1:B.x+B.w+3,y1:B.y+7,sc:2};const up=B.y+B.h/2<y0,x1=B.x+B.w*.82,y1=up?B.y+B.h:B.y;return{x0,y0,x1,y1,sc:up?1:-1}}
  return{x0:A.x+A.w,y0:A.y+A.h/2+(k.o||0),x1:B.x,y1:B.y+B.h/2+(k.i||0)}}
function ftX11Pt(E,u){if(E.sc){const c1x=E.x0+60,c1y=E.y0,c2x=E.sc===2?E.x1+60:E.x1,c2y=E.sc===2?E.y1:E.y1+40*E.sc;const v=1-u;return[v*v*v*E.x0+3*v*v*u*c1x+3*v*u*u*c2x+u*u*u*E.x1,v*v*v*E.y0+3*v*v*u*c1y+3*v*u*u*c2y+u*u*u*E.y1]}
  const dx=Math.max(30,(E.x1-E.x0)*.5),back=E.x1<E.x0+10,c1x=E.x0+dx,c2x=E.x1-dx,c1y=E.y0,c2y=E.y1,v=1-u;
  if(back){const yy=Math.max(E.y0,E.y1)+46;return[v*v*v*E.x0+3*v*v*u*(E.x0+70)+3*v*u*u*(E.x1-70)+u*u*u*E.x1,v*v*v*E.y0+3*v*v*u*yy+3*v*u*u*yy+u*u*u*E.y1]}
  return[v*v*v*E.x0+3*v*v*u*c1x+3*v*u*u*c2x+u*u*u*E.x1,v*v*v*E.y0+3*v*v*u*c1y+3*v*u*u*c2y+u*u*u*E.y1]}
function ftX11Name(t){return t==='master'?'Master':String(t.name||'Track')}
function ftX11Ms(ms){return ms>=10?ms.toFixed(0):ms>=1?ms.toFixed(1):ms.toFixed(2)}
/* drawing (only on a change, a resize, a hover or a drag) */
function ftX11Draw(){const cv=FTX11.cv;if(!cv||FTX11.el.hidden)return;const{nodes,links,W,H}=FTX11,dpr=(window.devicePixelRatio||1)*(ZOOM||1),PW=Math.max(1,Math.round(W*dpr)),PH=Math.max(1,Math.round(H*dpr));
  cv.style.height=H+'px';if(cv.width!==PW||cv.height!==PH){cv.width=PW;cv.height=PH}const g=cv.getContext('2d'),s=PW/W,hr=(typeof LOOK==='object'&&typeof LOOK.hair==='function')?LOOK.hair(s):1/s;g.setTransform(s,0,0,s,0,0);
  const ink=ftX11Col('--tm-ink','#ececf1'),mut=ftX11Col('--tm-mut','#9f9fab'),bg=ftX11Col('--tm-panel2','#18181d'),ln=ftX11Col('--tm-line','#2a2a33'),bad=ftX11Col('--tm-bad','#ff7b72'),okc=ftX11Col('--tm-good','#5bd68a'),
    post=`color-mix(in srgb,#f5c84c 64%,${ink})`,pre=`color-mix(in srgb,#4cc9f0 70%,${ink})`;
  g.clearRect(0,0,W,H);g.fillStyle=bg;g.fillRect(0,0,W,H);const sel=FTX11.sel,D=FTX11.drag,hov=FTX11.hov;
  const lit=k=>sel&&(k.l.a===sel||k.l.b===sel)||hov&&hov.k==='link'&&hov.v===k;
  for(const pass of[0,1])for(const k of links){const on=lit(k);if(!!on!==!!pass)continue;if(D&&D.go&&k.l.k==='out'&&k.l.a===D.N.t)continue;const E=ftX11Ends(k),l=k.l;
    g.strokeStyle=l.k==='send'?(l.pre?pre:post):l.k==='sc'?mut:ink;g.globalAlpha=sel&&!on?.28:on?1:.78;g.lineWidth=(on?2:1.25)*(l.k==='out'?1.15:1);
    g.setLineDash(l.k==='send'?[6,4]:l.k==='sc'?[1.5,3.5]:[]);g.beginPath();for(let j=0;j<=32;j++){const[x,y]=ftX11Pt(E,j/32);j?g.lineTo(x,y):g.moveTo(x,y)}g.stroke();g.setLineDash([]);
    /* arrow head and the delay compensation adds on this link */
    const[ax,ay]=ftX11Pt(E,1),[bx,by]=ftX11Pt(E,.94),an=Math.atan2(ay-by,ax-bx);g.fillStyle=g.strokeStyle;g.beginPath();g.moveTo(ax,ay);g.lineTo(ax-7*Math.cos(an-.4),ay-7*Math.sin(an-.4));g.lineTo(ax-7*Math.cos(an+.4),ay-7*Math.sin(an+.4));g.closePath();g.fill();
    const tag=(l.k==='sc'&&l.fx?String((FXDEF[l.fx.type]&&FXDEF[l.fx.type].name)||l.fx.type||'')+' ':'')+(l.lat>0.005?'+'+ftX11Ms(l.lat)+' ms':'');
    if(tag&&(on||!sel)){const[mx,my]=ftX11Pt(E,.5);g.font='10px Inter,system-ui,sans-serif';const tw=g.measureText(tag).width;g.globalAlpha=on?1:.85;g.fillStyle=bg;g.fillRect(mx-tw/2-3,my-7,tw+6,13);g.fillStyle=l.lat>0.005?ink:mut;g.textAlign='center';g.textBaseline='middle';g.fillText(tag,mx,my);g.textAlign='left'}
    g.globalAlpha=1}
  /* the line being dragged */
  if(D&&D.go){const N=D.N,ok=D.tg?D.ok:true;g.strokeStyle=D.tg?(ok?okc:bad):ink;g.lineWidth=2;g.setLineDash([4,3]);const E={x0:N.x+N.w,y0:N.y+N.h/2,x1:D.x,y1:D.y};g.beginPath();for(let j=0;j<=24;j++){const[x,y]=ftX11Pt(E,j/24);j?g.lineTo(x,y):g.moveTo(x,y)}g.stroke();g.setLineDash([])}
  const crit=(()=>{try{return MX_HOOKS.pathLat()}catch(e){return null}})();
  g.textBaseline='middle';for(const N of nodes){const t=N.t,m=t==='master',col=m?'#cfd3db':(t.color||'#8a8f9c'),isSel=sel===t,isTg=D&&D.go&&D.tg===N;
    g.fillStyle=`color-mix(in srgb,${col} ${isSel?26:12}%,${bg})`;g.beginPath();g.roundRect(N.x,N.y,N.w,N.h,6);g.fill();
    g.lineWidth=isTg||isSel?2:hr*1.2;g.strokeStyle=isTg?(D.ok?okc:bad):isSel?ink:`color-mix(in srgb,${col} 55%,${ln})`;g.stroke();
    g.fillStyle=col;g.fillRect(N.x+1,N.y+5,3,N.h-10);
    const lat=ftX11Lat(t),lt=lat>0.005?ftX11Ms(lat)+' ms':'',kind=m?'':t.kind==='group'?'group':t.kind==='return'?'return':'';
    g.font='10px Inter,system-ui,sans-serif';const lw=lt?g.measureText(lt).width+6:0,kw=kind?g.measureText(kind).width+6:0;
    g.save();g.beginPath();g.rect(N.x+8,N.y,N.w-16-lw-kw,N.h);g.clip();g.fillStyle=ink;g.font=(m?'700':'600')+' 11.5px Inter,system-ui,sans-serif';g.fillText(ftX11Name(t),N.x+9,N.y+N.h/2);g.restore();
    g.font='10px Inter,system-ui,sans-serif';g.fillStyle=mut;if(kind)g.fillText(kind,N.x+N.w-10-lw-kw+3,N.y+N.h/2);
    if(lt){g.fillStyle=crit&&crit.track===t?`color-mix(in srgb,#f5c84c 70%,${ink})`:ink;g.fillText(lt,N.x+N.w-10-lw+3,N.y+N.h/2)}
    if(!m){const hp=hov&&hov.k==='port'&&hov.v===N;g.fillStyle=hp?ink:col;g.beginPath();g.arc(N.x+N.w,N.y+N.h/2,hp?5:4,0,Math.PI*2);g.fill();g.strokeStyle=bg;g.lineWidth=1.5;g.stroke()}}}
function ftX11Paint(){const el=FTX11.el;if(!el||el.hidden)return;ftX11Layout();const q=a=>el.querySelector(`[data-a="${a}"]`),L=FTX11.links;
  if(FTX11.sel&&FTX11.sel!=='master'&&!S.tracks.includes(FTX11.sel))FTX11.sel=null;
  const no=L.filter(k=>k.l.k==='out').length,ns=L.filter(k=>k.l.k==='send').length,nk=L.filter(k=>k.l.k==='sc').length;
  q('sub').textContent=S.tracks.length+' track'+(S.tracks.length===1?'':'s')+', '+no+' output'+(no===1?'':'s')+', '+ns+' send'+(ns===1?'':'s')+(nk?', '+nk+' sidechain'+(nk===1?'':'s'):'');
  let lp='';try{const P=MX_HOOKS.pathLat();if(P&&P.ms>0.005){lp='Longest path '+ftX11Ms(P.ms)+' ms'+(P.track?': '+ftX11Name(P.track):'');if(P.dev){const d=FXDEF[P.dev.type];lp+=' › '+((d&&d.name)||P.dev.type)}}else lp='No delay compensation needed'}catch(e){}
  q('lp').textContent=lp;ftX11Msg();ftX11Draw()}
function ftX11Msg(t,isBad){const m=FTX11.el&&FTX11.el.querySelector('[data-a="msg"]');if(!m)return;if(t!==undefined){FTX11.msg=t;m.classList.toggle('bad',!!isBad)}else m.classList.remove('bad');
  m.textContent=FTX11.msg||'Fortuan 4:2:1 draws every link once. Drag a track onto a group, a return, another track or the Master to change its output; click its dot for the menu; right-click a send to take it before or after the fader.'}
/* pointer: hits, drag to re-route */
function ftX11At(e){const r=FTX11.cv.getBoundingClientRect(),z=ZOOM||1;return{x:(e.clientX-r.left)/z*(FTX11.W/(r.width/z||1)),y:(e.clientY-r.top)/z*(FTX11.H/(r.height/z||1))}}
function ftX11Hit(p){for(const N of FTX11.nodes)if(N.t!=='master'&&Math.hypot(p.x-(N.x+N.w),p.y-(N.y+N.h/2))<8)return{k:'port',v:N};
  for(const N of FTX11.nodes)if(p.x>=N.x&&p.x<=N.x+N.w&&p.y>=N.y&&p.y<=N.y+N.h)return{k:'node',v:N};
  let best=null,bd=6;for(const k of FTX11.links){const E=ftX11Ends(k);for(let j=0;j<=32;j++){const[x,y]=ftX11Pt(E,j/32),d=Math.hypot(p.x-x,p.y-y);if(d<bd){bd=d;best=k}}}return best?{k:'link',v:best}:null}
function ftX11Down(e){if(e.button)return;const p=ftX11At(e),H=ftX11Hit(p);if(!H||H.k==='link'){if(FTX11.sel){FTX11.sel=null;ftX11Draw()}return}
  const N=H.v;FTX11.cv.setPointerCapture(e.pointerId);FTX11.drag={N,port:H.k==='port',x0:p.x,y0:p.y,x:p.x,y:p.y,go:false,tg:null,ok:false}}
function ftX11Move(e){const p=ftX11At(e),D=FTX11.drag;if(!D){const H=ftX11Hit(p),k=H?H.k+':'+(H.k==='link'?FTX11.links.indexOf(H.v):FTX11.nodes.indexOf(H.v)):'';
    FTX11.cv.style.cursor=H?(H.k==='port'?'crosshair':H.k==='node'&&H.v.t!=='master'?'grab':'pointer'):'default';
    if(k!==(FTX11.hov?FTX11.hov.key:'')){FTX11.hov=H?{...H,key:k}:null;if(H&&H.k==='link'){const l=H.v.l;ftX11Msg(ftX11Name(l.a)+(l.k==='out'?' plays into ':l.k==='send'?' sends '+(l.pre?'before':'after')+' its fader to ':' triggers '+((l.fx&&FXDEF[l.fx.type]&&FXDEF[l.fx.type].name)||'a device')+' on ')+ftX11Name(l.b)+(l.lat>0.005?'; delay compensation adds '+ftX11Ms(l.lat)+' ms on this link':'')+'.')}else ftX11Msg('');ftX11Draw()}return}
  if(D.N.t==='master')return;D.x=p.x;D.y=p.y;if(!D.go&&Math.hypot(p.x-D.x0,p.y-D.y0)<4)return;D.go=true;FTX11.cv.style.cursor='grabbing';
  const H=ftX11Hit(p),T=H&&H.k!=='link'&&H.v!==D.N?H.v:null;D.tg=T;
  if(T){let c={ok:false,why:''};try{c=MX_HOOKS.canLink(D.N.t,T.t,'out')||c}catch(er){}D.ok=!!c.ok;ftX11Msg(c.ok?'Drop: '+ftX11Name(D.N.t)+' plays into '+ftX11Name(T.t)+'.':c.why,!c.ok)}else ftX11Msg('Drop on a group, a return, another track or the Master.');ftX11Draw()}
function ftX11Up(e){const D=FTX11.drag;FTX11.drag=null;if(!D)return;FTX11.cv.style.cursor='';
  if(!D.go){if(D.port){const r=FTX11.cv.getBoundingClientRect(),z=ZOOM||1,k=(r.width/z)/FTX11.W;try{MX_HOOKS.outMenu(D.N.t,(r.left/z)+(D.N.x+D.N.w)*k,(r.top/z)+(D.N.y+D.N.h)*k+2)}catch(er){}return}
    FTX11.sel=FTX11.sel===D.N.t?null:D.N.t;if(D.N.t!=='master'){try{selectTrack(D.N.t.id)}catch(er){}}ftX11Draw();return}
  const T=D.tg;if(T&&D.ok){const cur=(()=>{try{return MX_HOOKS.outOf(D.N.t)}catch(er){return null}})();if(cur!==T.t){try{MX_HOOKS.setOut(D.N.t,T.t==='master'?'master':T.t.id)}catch(er){console.error('Fortuan 4:2:1 routing map',er)}}FTX11.msg=''}
  else if(T)toast(FTX11.msg||'That would make a loop.');ftX11Paint()}
function ftX11Ctx(e){const p=ftX11At(e),H=ftX11Hit(p);if(!H)return;e.preventDefault();e.stopPropagation();const z=ZOOM||1,x=e.clientX/z,y=e.clientY/z;
  if(H.k==='link'&&H.v.l.k==='send'){const l=H.v.l;openMenu(x,y,[{head:'Send from '+ftX11Name(l.a)+' to '+ftX11Name(l.b)},
    {label:'After the fader',sub:'fading the track fades the send (yellow)',check:!l.pre,act:()=>{try{MX_HOOKS.setPre(l.a,l.b.id,false)}catch(er){}ftX11Paint()}},
    {label:'Before the fader',sub:'the send keeps its level when the track fades (blue)',check:!!l.pre,act:()=>{try{MX_HOOKS.setPre(l.a,l.b.id,true)}catch(er){}ftX11Paint()}}]);return}
  const t=H.k==='link'?H.v.l.a:H.v.t;if(t&&t!=='master')try{MX_HOOKS.outMenu(t,x,y)}catch(er){}}
/* a change (undo, a new track, a re-route anywhere) redraws the open map once */
{const _c=changed;changed=function(){const r=_c.apply(this,arguments);try{if(FTX11.el&&!FTX11.el.hidden&&!FTX11.drag&&!FTX11.q){FTX11.q=1;requestAnimationFrame(()=>{FTX11.q=0;ftX11Paint()})}}catch(e){}return r}}
/* the master strip's button, next to Fit to headroom */
function ftX11Mount(){const w=document.getElementById('mixWin');if(!w||w.hidden)return;const m=w.querySelector('.mx.master');if(!m)return;const row=m.querySelector(':scope>.fhrow');if(!row||row.querySelector('[data-ftx11]'))return;
  const b=document.createElement('button');b.type='button';b.dataset.ftx11='1';b.textContent='Routing';b.title='Routing map: every output, send and sidechain at once, with latency; drag to re-route';b.onclick=e=>{e.stopPropagation();ftX11Open()};row.appendChild(b)}
{const _rm=renderMixer;renderMixer=function(){const x=_rm.apply(this,arguments);try{ftX11Mount()}catch(e){console.error('Fortuan 4:2:1 routing map',e)}return x}}
/* its control id (lane H's list): the button and the map */
try{for(const c of[['mixer.master.routing','.fhrow [data-ftx11]','Routing map button']]){if(!XTCI.has(c[0])){CONTROLS.push(c);XTCI.set(c[0],c)}}}catch(e){}
FT_HOOKS.routing={open:ftX11Open,close:ftX11Close,toggle:ftX11Toggle,graph:ftX11Graph,layout:ftX11Layout,state:()=>FTX11};