/* v0.6xx (task FT-X11b, lane I2): sends in the Routing map. Alt (Option on a Mac) and drag a track onto a return adds a send there
   (after the fader, at the level the mixer's menu uses). Drag a send's dashed line onto another return moves it: level, before or after
   the fader and its automation lane (t:<track>:sd-<return>, the FX throws' lane) go with it. Right-click a send: before or after the fader,
   or Remove send. A loop, a target that is no return, or a return the track already sends to is refused with the reason. One undo step
   each. Sends are the same t.sends and t.sendPre the mixer writes, so saving, renders and 421Brain need nothing new. Names ftX11b*, FTX11B;
   it wraps the map's pointer, draw, message and right-click functions (FT-X11) and adds FT_HOOKS.routing.addSend/moveSend/removeSend. */
const FTX11B={lv:.5};
function ftX11bNode(t){return FTX11.nodes.find(N=>N.t===t)||null}
function ftX11bCan(a,r,from){if(!a||!r||r==='master'||r.kind!=='return')return{ok:false,why:'Sends go to return tracks only. Drop on a return.'};
  if(r===from)return{ok:true,why:'',same:true};let c={ok:false,why:''};try{c=MX_HOOKS.canLink(a,r,'send')||c}catch(e){}if(!c.ok)return c;
  if(((a.sends||{})[r.id]||0)>0)return{ok:false,why:ftX11Name(a)+' already sends to '+ftX11Name(r)+'. Drag that send instead, or remove one first.'};return{ok:true,why:''}}
function ftX11bAdd(a,r,lv){const c=ftX11bCan(a,r,null);if(!c.ok)return c;pushUndo();a.sends=a.sends||{};a.sends[r.id]=lv>0?lv:FTX11B.lv;changed(true);return{ok:true,why:''}}
function ftX11bMove(a,from,r){if(!a||!from)return{ok:false,why:'There is no send to move.'};const c=ftX11bCan(a,r,from);if(!c.ok||c.same)return c;
  pushUndo();const o=String(from.id),n=String(r.id),lv=(a.sends||{})[o]||FTX11B.lv;a.sends=a.sends||{};delete a.sends[o];a.sends[n]=lv;
  if(a.sendPre&&a.sendPre[o]){delete a.sendPre[o];a.sendPre[n]=true}
  const A=S.pauto||{},ko='t:'+a.id+':sd-'+o,kn='t:'+a.id+':sd-'+n;if(A[ko]){A[kn]=A[ko];delete A[ko]}
  if(Array.isArray(a.lanes))a.lanes=a.lanes.map(x=>x==='p:'+ko?'p:'+kn:x);changed(true);return{ok:true,why:''}}
function ftX11bRemove(a,r){if(!a||!r||!((a.sends||{})[r.id]>0))return false;pushUndo();delete a.sends[r.id];if(a.sendPre)delete a.sendPre[r.id];changed(true);return true}
/* pointer: a drag that starts on a send line moves it, an Alt drag from a track adds one */
{const _d=ftX11Down;ftX11Down=function(e){if(e.button)return _d.apply(this,arguments);const p=ftX11At(e),H=ftX11Hit(p);
  if(H&&H.k==='link'&&H.v.l.k==='send'){const N=ftX11bNode(H.v.l.a);if(N){FTX11.cv.setPointerCapture(e.pointerId);FTX11.drag={N,mode:'move',l:H.v.l,x0:p.x,y0:p.y,x:p.x,y:p.y,go:false,tg:null,ok:false};return}}
  const r=_d.apply(this,arguments);const D=FTX11.drag;if(D&&e.altKey&&D.N.t!=='master'&&D.N.t.kind!=='return')D.mode='add';return r}}
{const _m=ftX11Move;ftX11Move=function(e){const D=FTX11.drag;if(!D||!D.mode){const r=_m.apply(this,arguments);try{if(!D&&FTX11.hov&&FTX11.hov.k==='link'&&FTX11.hov.v.l.k==='send')FTX11.cv.style.cursor='grab'}catch(er){}return r}
  const p=ftX11At(e);D.x=p.x;D.y=p.y;if(!D.go&&Math.hypot(p.x-D.x0,p.y-D.y0)<4)return;D.go=true;FTX11.cv.style.cursor='grabbing';
  const H=ftX11Hit(p),T=H&&H.k!=='link'&&H.v!==D.N?H.v:null;D.tg=T;const a=D.N.t;
  if(T){const c=ftX11bCan(a,T.t,D.mode==='move'?D.l.b:null);D.ok=!!c.ok;ftX11Msg(c.ok?(c.same?'Drop: the send stays on '+ftX11Name(T.t)+'.':D.mode==='move'?'Drop: '+ftX11Name(a)+' sends to '+ftX11Name(T.t)+' instead of '+ftX11Name(D.l.b)+'.':'Drop: '+ftX11Name(a)+' sends to '+ftX11Name(T.t)+' after its fader.'):c.why,!c.ok)}
  else ftX11Msg(D.mode==='move'?'Drop the send on another return.':'Drop on a return to add a send.');ftX11Draw()}}
{const _u=ftX11Up;ftX11Up=function(e){const D=FTX11.drag;if(!D||!D.mode)return _u.apply(this,arguments);FTX11.drag=null;FTX11.cv.style.cursor='';
  if(!D.go){if(D.mode==='move'){if(FTX11.sel){FTX11.sel=null}ftX11Draw();return}D.mode=null;FTX11.drag=D;return _u.apply(this,arguments)}
  const T=D.tg;if(T&&D.ok){const r=D.mode==='move'?ftX11bMove(D.N.t,D.l.b,T.t):ftX11bAdd(D.N.t,T.t);if(r&&r.ok)FTX11.msg=''}else if(T)toast(FTX11.msg||'Sends go to return tracks only.');else FTX11.msg='';ftX11Paint()}}
/* drawing: the moved send hides while it is carried; the carried line is dashed in the send colour */
{const _w=ftX11Draw;ftX11Draw=function(){const D=FTX11.drag;if(!D||!D.mode||!D.go)return _w.apply(this,arguments);const keep=FTX11.links;FTX11.drag=null;
  if(D.mode==='move')FTX11.links=keep.filter(k=>k.l!==D.l);try{_w.apply(this,arguments)}finally{FTX11.links=keep;FTX11.drag=D}
  const cv=FTX11.cv;if(!cv||FTX11.el.hidden)return;const g=cv.getContext('2d'),s=cv.width/FTX11.W;g.setTransform(s,0,0,s,0,0);
  const ink=ftX11Col('--tm-ink','#ececf1'),okc=ftX11Col('--tm-good','#5bd68a'),bad=ftX11Col('--tm-bad','#ff7b72'),pre=D.mode==='move'&&D.l.pre,
    col=D.tg?(D.ok?okc:bad):pre?`color-mix(in srgb,#4cc9f0 70%,${ink})`:`color-mix(in srgb,#f5c84c 64%,${ink})`,N=D.N;
  g.strokeStyle=col;g.lineWidth=2;g.setLineDash([6,4]);const E={x0:N.x+N.w,y0:N.y+N.h/2,x1:D.x,y1:D.y};g.beginPath();for(let j=0;j<=24;j++){const[x,y]=ftX11Pt(E,j/24);j?g.lineTo(x,y):g.moveTo(x,y)}g.stroke();g.setLineDash([]);
  if(D.tg){const T=D.tg;g.lineWidth=2;g.strokeStyle=col;g.beginPath();g.roundRect(T.x,T.y,T.w,T.h,6);g.stroke()}}}
/* the help line names the new moves */
{const _g=ftX11Msg;ftX11Msg=function(t){const r=_g.apply(this,arguments);try{if(t===undefined&&!FTX11.msg){const m=FTX11.el.querySelector('[data-a="msg"]');if(m)m.textContent+=' Alt (Option) drag a track onto a return to add a send; drag a send to another return to move it.'}}catch(e){}return r}}
/* right-click a send: before or after the fader, or remove it */
{const _c=ftX11Ctx;ftX11Ctx=function(e){const p=ftX11At(e),H=ftX11Hit(p);if(!H||H.k!=='link'||H.v.l.k!=='send')return _c.apply(this,arguments);e.preventDefault();e.stopPropagation();
  const z=ZOOM||1,l=H.v.l,pc=Math.round(((l.a.sends||{})[l.b.id]||0)*100);
  openMenu(e.clientX/z,e.clientY/z,[{head:'Send from '+ftX11Name(l.a)+' to '+ftX11Name(l.b)+' ('+pc+' %)'},
    {label:'After the fader',sub:'fading the track fades the send (yellow)',check:!l.pre,act:()=>{try{MX_HOOKS.setPre(l.a,l.b.id,false)}catch(er){}ftX11Paint()}},
    {label:'Before the fader',sub:'the send keeps its level when the track fades (blue)',check:!!l.pre,act:()=>{try{MX_HOOKS.setPre(l.a,l.b.id,true)}catch(er){}ftX11Paint()}},'-',
    {label:'Remove send',sub:'Undo brings it back',act:()=>{ftX11bRemove(l.a,l.b);FTX11.msg='';ftX11Paint()}}])}}
Object.assign(FT_HOOKS.routing,{addSend:ftX11bAdd,moveSend:ftX11bMove,removeSend:ftX11bRemove,canSend:(a,r)=>ftX11bCan(a,r,null)});
