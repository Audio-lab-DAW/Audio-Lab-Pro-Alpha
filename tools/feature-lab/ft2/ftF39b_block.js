/* v0.6xx (task FT-F39b, lane I2): OSC remote control (Open Sound Control over the network, UDP), in the Fortuan 4:2:1 desktop app.
   A phone or tablet app (TouchOSC, Open Stage Control, Lemur and similar) or another program sends OSC messages to this computer's
   port; Fortuan 4:2:1 answers with the state (feedback) to the address and port given. The shell's side is desktop/ft-osc.js
   (one UDP socket, bytes only, through window.audiolabOsc); coding, decoding and the address map live here, so they also work with
   421Brain on (they act through the same transport, track and command functions as the mouse).
   Addresses (track numbers from 1; faders 0 to 1; buttons act on a value above 0 or no value, switches take 1 or 0):
   /play /stop /toggle /record /home, /loop i, /metronome i, /tempo f (BPM), /bar i (go to bar), /beat f (go to beat, from 0),
   /track/N/volume f, /track/N/pan f, /track/N/mute i, /track/N/solo i, /track/N/arm i, /master/volume f,
   /scene/N (launch scene N), /clip/N/S (launch track N's slot in scene S), /stopall, /undo, /redo,
   /cmd s (run a command of the command list by its id), /control s f (set any control id, 0 to 1), /refresh (send everything back).
   Feedback (when a send address is set): /play /record /loop /metronome i, /tempo f, /tracks i, /track/N/name s and the track values
   above, /master/volume f; while playing /beat f and /time s ("bar.beat.sixteenth"), at most 10 times a second. Nothing runs while
   OSC is off; while on and stopped only a change sends anything.
   Machine settings in UI.ftOsc = {on, port (listen), host, out (send to host:out), fb}; no song data.
   Ableton Link is left: its SDK is GPL (or a paid licence), and the app takes no GPL code (docs/streamline-2026-11-28.md, N7).
   NB needs: nothing for OSC itself (it acts through the page). Later: OSC time stamps of bundles placed on the engine's clock.
   Hook FT_HOOKS.osc = {open, close, toggle, cfg, set, start, stop, enc, dec, inject(address, args), state, routes}. */
const FT39B={el:null,host:null,on:false,off:null,addrs:[],err:'',last:new Map(),t:0,bt:0,n:{in:0,out:0,bad:0},lastA:'',pt:0,
  R:['/play','/stop','/toggle','/record','/home','/loop i','/metronome i','/tempo f','/bar i','/beat f','/track/N/volume f','/track/N/pan f','/track/N/mute i','/track/N/solo i','/track/N/arm i','/master/volume f','/scene/N','/clip/N/S','/stopall','/undo','/redo','/cmd s','/control s f','/refresh']};
const ftF39bBr=()=>window.audiolabOsc&&typeof window.audiolabOsc.open==='function'?window.audiolabOsc:null;
function ftF39bCfg(){const d={on:false,port:9000,host:'',out:9001,fb:true};const c=UI.ftOsc&&typeof UI.ftOsc==='object'?UI.ftOsc:(UI.ftOsc={});
  for(const k in d)if(c[k]==null)c[k]=d[k];c.port=clamp(Math.round(+c.port)||9000,1024,65535);c.out=clamp(Math.round(+c.out)||9001,1,65535);c.host=String(c.host||'').trim().slice(0,253);return c}
function ftF39bSet(k,v){const c=ftF39bCfg();c[k]=v;ftF39bCfg();try{saveUI()}catch(e){}
  if(k==='on'){if(v)ftF39bStart();else ftF39bStop()}else if(k==='port'&&FT39B.on)ftF39bStart();else if(k==='host'||k==='out'||k==='fb'){FT39B.last.clear();ftF39bFb(true)}ftF39bPaint();return c}
/* ---- the OSC 1.0 codec (strings padded to 4 bytes, big-endian numbers, bundles) ---- */
function ftF39bEnc(addr,args){const parts=[],str=s=>{const b=new TextEncoder().encode(String(s)),n=(b.length+4)&~3,o=new Uint8Array(n);o.set(b);return o};
  let tt=',';for(const x of args||[]){if(typeof x==='boolean'){tt+=x?'T':'F'}else if(typeof x==='string'){tt+='s';parts.push(str(x))}
    else if(x&&typeof x==='object'&&'i' in x){tt+='i';const o=new Uint8Array(4);new DataView(o.buffer).setInt32(0,x.i|0);parts.push(o)}
    else{tt+='f';const o=new Uint8Array(4);new DataView(o.buffer).setFloat32(0,+x||0);parts.push(o)}}
  const all=[str(addr),str(tt),...parts],n=all.reduce((a,b)=>a+b.length,0),u=new Uint8Array(n);let p=0;for(const b of all){u.set(b,p);p+=b.length}return u}
function ftF39bDec(u,out,depth){out=out||[];depth=depth||0;if(!(u instanceof Uint8Array))u=new Uint8Array(u||[]);if(depth>4||u.length<4)return out;
  const dv=new DataView(u.buffer,u.byteOffset,u.byteLength);let p=0;
  const rs=()=>{let e=p;while(e<u.length&&u[e])e++;if(e>=u.length)throw 0;const s=new TextDecoder().decode(u.subarray(p,e));p=(e+4)&~3;return s};
  try{const a=rs();
    if(a==='#bundle'){p+=8;while(p+4<=u.length){const n=dv.getInt32(p);p+=4;if(n<0||p+n>u.length)break;ftF39bDec(u.subarray(p,p+n),out,depth+1);p+=n}return out}
    if(a[0]!=='/')return out;let tt=p<u.length?rs():',';if(tt[0]!==',')tt=',';const v=[];
    for(const t of tt.slice(1)){if(t==='i'){v.push(dv.getInt32(p));p+=4}else if(t==='f'){v.push(dv.getFloat32(p));p+=4}else if(t==='d'){v.push(dv.getFloat64(p));p+=8}
      else if(t==='h'){v.push(Number(dv.getBigInt64(p)));p+=8}else if(t==='s'||t==='S'){v.push(rs())}else if(t==='T')v.push(true);else if(t==='F')v.push(false);else if(t==='N'||t==='I')v.push(null);
      else if(t==='b'){const n=dv.getInt32(p);p+=4+((n+3)&~3);v.push(null)}else break}
    out.push({a,v})}catch(e){FT39B.n.bad++}return out}
/* ---- incoming: the address map ---- */
const ftF39bOn=v=>v.length===0||v[0]===true||(typeof v[0]==='number'&&v[0]>0);
const ftF39bNum=v=>typeof v[0]==='number'&&Number.isFinite(v[0])?v[0]:(typeof v[0]==='string'&&v[0].trim()!==''&&Number.isFinite(+v[0])?+v[0]:(v[0]===true?1:v[0]===false?0:null));
function ftF39bRun(id){const a=SCM.get(id);if(a&&!a.lock){a.run();return true}return false}
function ftF39bCtl(id,n){const C=CT.get(id);if(!C||n==null)return false;C.set(C.spec.v(clamp(n,0,1)));try{ctlPaintId(id)}catch(e){}return true}
function ftF39bGo(b){b=Math.max(0,b);if(play.on){stop();pos=b;start()}else{pos=b;dirty=true}}
function ftF39bSw(cur,v,flip){const n=ftF39bNum(v),want=v.length===0?!cur:n>0;if(want!==!!cur)flip();return true}
function ftF39bIn(a,v){FT39B.n.in++;FT39B.lastA=a;v=v||[];const p=a.split('/').filter(Boolean),n=ftF39bNum(v);let ok=true;
  try{
    if(p[0]==='play'&&p.length===1){if(ftF39bOn(v)&&!play.on)toggle()}
    else if(a==='/stop'){if(ftF39bOn(v))ftF39bRun('stop')}
    else if(a==='/toggle'){if(ftF39bOn(v))toggle()}
    else if(a==='/record'){if(ftF39bOn(v))ftF39bRun('rec')}
    else if(a==='/home'){if(ftF39bOn(v))ftF39bGo(0)}
    else if(a==='/loop')ftF39bSw(S.loop,v,()=>$('#bLoop').click());
    else if(a==='/metronome')ftF39bSw(S.click,v,()=>$('#bClick').click());
    else if(a==='/tempo'){if(n!=null&&n>=20)setBpm(n);else ok=false}
    else if(a==='/bar'){if(n!=null)ftF39bGo(barStart(Math.max(0,Math.round(n)-1)));else ok=false}
    else if(a==='/beat'){if(n!=null)ftF39bGo(n);else ok=false}
    else if(p[0]==='track'&&p.length===3){const t=S.tracks[(+p[1]|0)-1];if(!t)ok=false;
      else if(p[2]==='volume')ok=ftF39bCtl('hd:'+t.id,n);else if(p[2]==='pan')ok=ftF39bCtl('hp:'+t.id,n);
      else if(p[2]==='mute'||p[2]==='solo'){const k=p[2];ftF39bSw(t[k],v,()=>{pushUndo();t[k]=!t[k];changed(true)})}
      else if(p[2]==='arm')ftF39bSw(t.arm,v,()=>armTrack(t));else ok=false}
    else if(a==='/master/volume')ok=ftF39bCtl('ms',n);
    else if(p[0]==='scene'&&p.length===2){if(ftF39bOn(v)){const H=FT_HOOKS.clipSlots,sc=H&&H.scenes()[(+p[1]|0)-1];if(sc)H.launchScene(sc.id);else ok=false}}
    else if(p[0]==='clip'&&p.length===3){if(ftF39bOn(v)){const H=FT_HOOKS.clipSlots,t=S.tracks[(+p[1]|0)-1],sc=H&&H.scenes()[(+p[2]|0)-1];if(t&&sc)H.launch(t.id,sc.id);else ok=false}}
    else if(a==='/stopall'){if(ftF39bOn(v)&&FT_HOOKS.clipSlots)FT_HOOKS.clipSlots.stopAll()}
    else if(a==='/undo'){if(ftF39bOn(v))undo()}else if(a==='/redo'){if(ftF39bOn(v))redo()}
    else if(a==='/cmd'){ok=typeof v[0]==='string'&&ftF39bRun(v[0])}
    else if(a==='/control'){ok=typeof v[0]==='string'&&ftF39bCtl(v[0],ftF39bNum(v.slice(1)))}
    else if(a==='/refresh'){FT39B.last.clear();ftF39bFb(true)}
    else ok=false}catch(e){ok=false;console.error('Fortuan 4:2:1 OSC',a,e)}
  if(!ok)FT39B.n.bad++;ftF39bSoon();ftF39bFb(false);return ok}
function ftF39bPacket(x){if(!x||!x.b)return;for(const m of ftF39bDec(x.b))ftF39bIn(m.a,m.v)}
/* ---- feedback: the changed values only ---- */
function ftF39bOut(addr,args){const c=ftF39bCfg(),B=ftF39bBr();if(!FT39B.on||!c.fb||!c.host||!B)return false;try{B.send(c.host,c.out,ftF39bEnc(addr,args));FT39B.n.out++;return true}catch(e){return false}}
function ftF39bSnap(){const m=new Map(),I=x=>({i:x?1:0}),N=id=>{const C=CT.get(id);return C?Math.round(C.spec.n(C.get())*1e4)/1e4:null};
  m.set('/play',[I(play.on)]);m.set('/record',[I(typeof REC!=='undefined'&&REC.on)]);m.set('/loop',[I(S.loop)]);m.set('/metronome',[I(S.click)]);m.set('/tempo',[+S.bpm||120]);m.set('/tracks',[{i:S.tracks.length}]);
  S.tracks.slice(0,128).forEach((t,i)=>{const b='/track/'+(i+1)+'/';m.set(b+'name',[String(t.name||'')]);const v=N('hd:'+t.id),pn=N('hp:'+t.id);if(v!=null)m.set(b+'volume',[v]);if(pn!=null)m.set(b+'pan',[pn]);
    m.set(b+'mute',[I(t.mute)]);m.set(b+'solo',[I(t.solo)]);m.set(b+'arm',[I(t.arm)])});const mv=N('ms');if(mv!=null)m.set('/master/volume',[mv]);return m}
function ftF39bFb(now){const c=ftF39bCfg();if(!FT39B.on||!c.fb||!c.host)return;if(!now){if(!FT39B.t)FT39B.t=setTimeout(()=>{FT39B.t=0;ftF39bFb(true)},60);return}
  const m=ftF39bSnap(),L=FT39B.last;for(const[k,v]of m){const s=JSON.stringify(v);if(L.get(k)!==s){L.set(k,s);ftF39bOut(k,v)}}}
function ftF39bPos(){if(!FT39B.on||!play.on)return;const t=performance.now();if(t-FT39B.bt<100)return;FT39B.bt=t;const b=Math.max(0,curDisp());
  const P=barPos(b),r=P.inBar,bt=Math.floor(r+1e-9),sx=Math.floor((r-bt)*4+1e-9);
  ftF39bOut('/beat',[Math.round(b*1000)/1000]);ftF39bOut('/time',[(P.bar+1)+'.'+(bt+1)+'.'+(sx+1)])}
{const _k=tick;tick=function(){const r=_k.apply(this,arguments);if(FT39B.on)try{ftF39bPos()}catch(e){}return r}}
{const _c=changed;changed=function(){const r=_c.apply(this,arguments);if(FT39B.on)try{ftF39bFb(false)}catch(e){}return r}}
{const _s=start;start=function(){const r=_s.apply(this,arguments);if(FT39B.on)try{ftF39bFb(false)}catch(e){}return r}}
{const _t=stop;stop=function(){const r=_t.apply(this,arguments);if(FT39B.on)try{ftF39bFb(false)}catch(e){}return r}}
/* ---- the socket (desktop app) ---- */
async function ftF39bStart(){const B=ftF39bBr(),c=ftF39bCfg();if(!B){FT39B.err='OSC works in the Fortuan 4:2:1 desktop app: a web page cannot open network ports.';ftF39bPaint();return false}
  if(!FT39B.off)FT39B.off=B.onIn(ftF39bPacket);let r=null;try{r=await B.open({port:c.port})}catch(e){r={ok:false,err:String(e&&e.message||e)}}
  if(r&&r.ok){FT39B.on=true;FT39B.err='';FT39B.addrs=r.addrs||[];FT39B.last.clear();ftF39bFb(true)}
  else{FT39B.on=false;FT39B.err=r&&/EADDRINUSE/.test(r.err||'')?'Port '+c.port+' is taken by another program: pick another port.':'OSC could not start'+(r&&r.err?': '+r.err:'.')}
  ftF39bPaint();return FT39B.on}
function ftF39bStop(){const B=ftF39bBr();FT39B.on=false;FT39B.err='';if(B)try{B.close()}catch(e){}ftF39bPaint()}
function ftF39bState(){const c=ftF39bCfg();return{on:FT39B.on,desktop:!!ftF39bBr(),port:c.port,addrs:FT39B.addrs.slice(),host:c.host,out:c.out,fb:c.fb,err:FT39B.err,last:FT39B.lastA,n:Object.assign({},FT39B.n)}}
/* ---- the window (the MIDI sync window's look) ---- */
function ftF39bHtml(){const c=ftF39bCfg(),e=esc,st=ftF39bState(),dt=st.desktop;
  const where=st.on?'Listening on port '+c.port+(st.addrs.length?' at '+st.addrs.join(', '):'')+'. In your OSC app, send to that address and port.':'';
  const cnt=st.on?' Received '+st.n.in+(st.n.bad?' ('+st.n.bad+' not understood)':'')+', sent '+st.n.out+(st.last?'. Last: '+st.last:'')+'.':'';
  return`<div class="r"><label title="Listen for OSC messages on this computer's network"><input type="checkbox" data-o="on"${c.on?' checked':''}${dt?'':' disabled'}>OSC on</label>
<label title="The port your OSC app sends to">Listen on port <input type="number" data-o="port" min="1024" max="65535" step="1" value="${c.port}" style="width:76px"></label></div>
<h4>Send the state back</h4><div class="r"><label title="Send play, tempo, track values and the position back, so faders and buttons on your OSC app follow"><input type="checkbox" data-o="fb"${c.fb?' checked':''}>Feedback</label>
<label title="The address of the phone, tablet or computer running your OSC app">To <input type="text" data-o="host" value="${e(c.host)}" placeholder="192.168.1.20" spellcheck="false" style="width:130px"></label>
<label title="The port your OSC app listens on">port <input type="number" data-o="out" min="1" max="65535" step="1" value="${c.out}" style="width:76px"></label></div>
<div class="st${st.on?' on':''}${st.err?' w':''}" data-a="ost">${e(st.err||(st.on?where+cnt:dt?'OSC is off.':'OSC works in the Fortuan 4:2:1 desktop app: a web page cannot open network ports.'))}</div>
<details><summary>Addresses</summary><div class="none" style="line-height:1.6">Track and scene numbers count from 1; faders take 0 to 1; buttons act on a value above 0; switches take 1 or 0.<br>${FT39B.R.map(e).join(' &nbsp; ')}</div></details>`}
function ftF39bBind(host){if(host._f39b)return;host._f39b=1;
  host.addEventListener('change',ev=>{const x=ev.target.closest('[data-o]');if(!x)return;const k=x.dataset.o;
    if(k==='on'||k==='fb')ftF39bSet(k,x.checked);else if(k==='host')ftF39bSet('host',x.value);else ftF39bSet(k,Math.round(+x.value)||(k==='port'?9000:9001))})}
function ftF39bBuild(){if(FT39B.el)return FT39B.el;ftF39Css();if(!document.getElementById('ft39bcss')){const st=document.createElement('style');st.id='ft39bcss';st.textContent='.ft39b input[type=text]{background:var(--tm-panel2,#18181d);color:var(--tm-ink,#ececf1);border:1px solid var(--tm-line,#25252c);border-radius:6px;font:inherit;font-size:11.5px;min-height:24px;box-sizing:border-box;padding:0 6px}.ft39b details summary{cursor:pointer;color:var(--tm-mut,#9f9fab)}';document.head.appendChild(st)}const el=document.createElement('div');el.className='ft39 ft39b';el.hidden=true;el.setAttribute('role','dialog');el.setAttribute('aria-label','OSC remote control');el.tabIndex=-1;
  el.innerHTML=`<div class="ft39h"><b>OSC remote control</b><small>Fortuan 4:2:1 from a phone, a tablet or another program</small><button data-a="x" title="Close (Esc)" aria-label="Close">✕</button></div><div class="ft39p" data-a="p"></div>`;
  document.body.appendChild(el);FT39B.el=el;const p=el.querySelector('[data-a="p"]');ftF39bBind(p);
  el.querySelector('[data-a="x"]').onclick=()=>ftF39bClose();el.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();ftF39bClose()}});
  const h=el.querySelector('.ft39h');let mv=null;h.addEventListener('pointerdown',e=>{if(e.target.closest('button'))return;const r=el.getBoundingClientRect(),z=ZOOM||1;el.style.transform='none';el.style.left=r.left/z+'px';el.style.top=r.top/z+'px';mv={x:e.clientX/z-r.left/z,y:e.clientY/z-r.top/z};h.setPointerCapture(e.pointerId)});
  h.addEventListener('pointermove',e=>{if(!mv)return;const z=ZOOM||1;el.style.left=Math.max(0,e.clientX/z-mv.x)+'px';el.style.top=Math.max(0,e.clientY/z-mv.y)+'px'});h.addEventListener('pointerup',()=>{mv=null});return el}
function ftF39bOpen(){const el=ftF39bBuild();el.hidden=false;FT39B.host=el.querySelector('[data-a="p"]');ftF39bPaint();try{el.focus({preventScroll:true})}catch(e){}return true}
function ftF39bClose(){if(FT39B.el)FT39B.el.hidden=true}
function ftF39bToggle(){if(FT39B.el&&!FT39B.el.hidden)ftF39bClose();else ftF39bOpen()}
function ftF39bPaint(){const p=FT39B.host;if(!p||!p.isConnected||p.closest('[hidden]'))return;const a=document.activeElement;if(a&&p.contains(a)&&a.tagName==='INPUT'&&a.type!=='checkbox')return;
  const d=p.querySelector('details'),op=d&&d.open;p.innerHTML=ftF39bHtml();if(op){const d2=p.querySelector('details');if(d2)d2.open=true}}
function ftF39bSoon(){const p=FT39B.host;if(!p||!p.isConnected||FT39B.pt)return;FT39B.pt=setTimeout(()=>{FT39B.pt=0;const s=p.querySelector('[data-a="ost"]');if(!s||p.closest('[hidden]'))return;const t=document.createElement('div');t.innerHTML=ftF39bHtml();const n=t.querySelector('[data-a="ost"]');if(n)s.textContent=n.textContent},250)}
/* an OSC… button in the MIDI sync window's title strip */
{const _b=ftF39Build;ftF39Build=function(){const had=!!FT39.el,el=_b.apply(this,arguments);if(!had&&el){const x=el.querySelector('.ft39h [data-a="x"]');if(x&&!el.querySelector('[data-a="osc"]')){const b=document.createElement('button');b.dataset.a='osc';b.textContent='OSC…';b.title='OSC remote control: Fortuan 4:2:1 from a phone, a tablet or another program';b.onclick=()=>ftF39bOpen();x.before(b)}}return el}}
FT_HOOKS.osc={open:ftF39bOpen,close:ftF39bClose,toggle:ftF39bToggle,cfg:ftF39bCfg,set:ftF39bSet,start:ftF39bStart,stop:ftF39bStop,enc:ftF39bEnc,dec:ftF39bDec,
  inject:(a,args)=>ftF39bIn(String(a),args||[]),packet:ftF39bPacket,state:ftF39bState,routes:()=>FT39B.R.slice(),snap:()=>Object.fromEntries(ftF39bSnap())};
setTimeout(()=>{try{if(ftF39bCfg().on&&ftF39bBr())ftF39bStart()}catch(e){}},2500);
