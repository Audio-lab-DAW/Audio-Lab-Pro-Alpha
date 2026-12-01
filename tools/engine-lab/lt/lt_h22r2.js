/* ===== lane J, task LT H22 R2 (the user's pick, 30 Nov 21:35): loop recording into take lanes, comp by dragging =====
   A loop recording with two or more passes keeps every pass as a take lane under the track (newest on top). The track plays
   the comp: at first the last full pass over the whole loop; drag across a take lane to use that part of it, click a lane (or
   its header) to use all of it. The comp is made of ordinary clips on the take's audio (same buffer, other offsets, 6 ms fades
   at the joins), so playback, export, freeze and the native engine play it with no change.
   Data (saved with the song): t.tk = {id, buf, dur, a, L, o, name, P:[{k,x0,x1}], comp:[{x0,x1,k}]}, beats; pass k plays the
   take's audio from o+(k-1)*L (pass 0 is the part before the first loop end); x0..x1 are relative to the loop start a.
   The lanes are automation-lane rows with the keys 'tk:<k>' in t.lanes (lane A's rows, headers and hit tests carry them).
   Both engines go through LT_HOOKS.takeLanes(t, clip) with clip.ltLoop = {a, L, o, n} (task NB's native takes call it too). */
const LTK={pk:new Map(),drag:null,menu:null,FADE:.015};
function ltTkBump(){try{if(typeof UV_HOOKS!=='undefined'&&UV_HOOKS.bump)UV_HOOKS.bump()}catch(e){}dirty=true}
function ltTkKeys(t){return(t.lanes||[]).filter(k=>/^tk:/.test(k))}
function ltTkShown(t){return!!(t&&t.tk&&ltTkKeys(t).length)}
function ltTkShow(t,on){if(!t)return;const rest=(t.lanes||[]).filter(k=>!/^tk:/.test(k));t.lanes=on&&t.tk?[...t.tk.P.slice().reverse().map(p=>'tk:'+p.k),...rest]:rest;renderHeaders();changed(false);ltTkBump()}
function ltTkLane(t,k){return t&&t.tk?t.tk.P.find(p=>'tk:'+p.k===k||p.k===k):null}
function ltTkNum(t,k){const i=t.tk.P.findIndex(p=>p.k===k);return i+1}
/* LT_HOOKS.takeLanes: a loop take (clip.ltLoop) becomes take lanes; the clip is the first comp */
function ltTkFrom(t,C){const P=C&&C.ltLoop;if(!t||!P||!C.buf||!(P.L>0))return false;const tot=(C.dur||0)*S.bpm/60,lanes=[],min=Math.min(1,P.L*.25);
 for(let k=0;k<4096;k++){const s=P.o+(k-1)*P.L;if(s>=tot-1e-9)break;const x0=Math.max(0,-s),x1=Math.min(P.L,tot-s);if(x1-x0>=min)lanes.push({k,x0,x1})}
 if(lanes.length<2)return false;
 if(t.tk){const old=t.tk.id;for(const c of t.clips)if(c.ltTk===old)delete c.ltTk}
 let use=lanes.find(p=>p.k===P.n&&p.x0<=1e-9&&p.x1>=P.L-1e-9)||lanes[lanes.length-1];
 t.tk={id:rid(),buf:C.buf,dur:C.dur,a:P.a,L:P.L,o:P.o,name:C.name||t.name+' take',P:lanes,comp:[{x0:use.x0,x1:use.x1,k:use.k}]};C.ltTk=t.tk.id;C.ltPass=use.k;
 t.lanes=[...lanes.slice().reverse().map(p=>'tk:'+p.k),...(t.lanes||[]).filter(k=>!/^tk:/.test(k))];return true}
LT_HOOKS.takeLanes=function(t,C){try{if(ltTkFrom(t,C)){renderHeaders();ltTkBump()}}catch(e){}};
/* the comp: the range x0..x1 (beats from the loop start) now plays lane k where that lane has audio */
function ltTkSet(t,k,x0,x1){const T=t&&t.tk,ln=T&&T.P.find(p=>p.k===k);if(!ln)return false;x0=Math.max(x0,ln.x0);x1=Math.min(x1,ln.x1);if(x1-x0<1/64)return false;
 const out=[];for(const s of T.comp){if(s.x1<=x0||s.x0>=x1){out.push(s);continue}if(s.x0<x0)out.push({x0:s.x0,x1:x0,k:s.k});if(s.x1>x1)out.push({x0:x1,x1:s.x1,k:s.k})}
 out.push({x0,x1,k});out.sort((a,b)=>a.x0-b.x0);const m=[];for(const s of out){const p=m[m.length-1];if(p&&p.k===s.k&&Math.abs(p.x1-s.x0)<1e-9)p.x1=s.x1;else m.push({...s})}
 T.comp=m.filter(s=>s.x1-s.x0>1e-9);return true}
/* the comp's clips: one per piece, the earlier clips' gain kept */
function ltTkApply(t){const T=t.tk;if(!T)return;const old=t.clips.filter(c=>c.ltTk===T.id),tp=old[0]||{};t.clips=t.clips.filter(c=>c.ltTk!==T.id);
 const F=LTK.FADE,sel=old.some(c=>c.id===selC);let first=null;
 T.comp.forEach((s,i)=>{const L=s.x1-s.x0,lf=i>0&&Math.abs(T.comp[i-1].x1-s.x0)<1e-9,rt=i<T.comp.length-1&&Math.abs(T.comp[i+1].x0-s.x1)<1e-9;
  const C=mkClip({start:T.a+s.x0,len:L,off:T.o+(s.k-1)*T.L+s.x0,name:T.name.replace(/ take$/,'')+' · take '+ltTkNum(t,s.k),buf:T.buf,dur:T.dur,gain:tp.gain!=null?tp.gain:0,fi:lf?Math.min(F,L/4):0,fo:rt?Math.min(F,L/4):0,ltTk:T.id,ltPass:s.k});
  if(tp.mute)C.mute=true;if(tp.color)C.color=tp.color;t.clips.push(C);if(!first)first=C});
 if(sel&&first)selC=first.id;changed(true);ltTkBump()}
function ltTkUse(t,k,x0,x1){if(!t||!t.tk)return;pushUndo();if(x0==null){const ln=ltTkLane(t,k);if(!ln)return;x0=ln.x0;x1=ln.x1}if(ltTkSet(t,k,x0,x1))ltTkApply(t)}
/* keep the comp's clips and drop the lanes */
function ltTkFlat(t){if(!t||!t.tk)return;pushUndo();const id=t.tk.id;for(const c of t.clips)if(c.ltTk===id)delete c.ltTk;t.lanes=(t.lanes||[]).filter(k=>!/^tk:/.test(k));delete t.tk;renderHeaders();changed(true);ltTkBump()}
/* the take's waveform, once per buffer: the peak of every 512 samples */
function ltTkPeaks(id){let P=LTK.pk.get(id);if(P)return P;const B=BUFS.get(id),buf=B&&B.buf;if(!buf)return null;const n=buf.length,N=Math.ceil(n/512),pk=new Float32Array(N);
 for(let c=0;c<buf.numberOfChannels;c++){const d=buf.getChannelData(c);for(let i=0;i<N;i++){let m=pk[i];const e=Math.min(n,(i+1)*512);for(let j=i*512;j<e;j++){const a=d[j]<0?-d[j]:d[j];if(a>m)m=a}pk[i]=m}}
 P={pk,sr:buf.sampleRate};LTK.pk.set(id,P);if(LTK.pk.size>24)LTK.pk.delete(LTK.pk.keys().next().value);return P}
function ltTkDraw(g,w,h){for(let i=0;i<S.tracks.length;i++){const t=S.tracks[i];if(!t.tk||!t.lanes||HIDT.has(t))continue;const T=t.tk,Pk=ltTkPeaks(T.buf);
 t.lanes.forEach((key,j)=>{if(!/^tk:/.test(key))return;const top=AY+TRY[i]+V.th+j*LH-V.y;if(top>h||top+LH<AY)return;const ln=ltTkLane(t,key);
  g.fillStyle='rgba(0,0,0,.34)';g.fillRect(X0,top,w-X0,LH);g.fillStyle='rgba(255,255,255,.05)';g.fillRect(X0,top+LH-1,w-X0,1);g.fillStyle='#ff6b6b66';g.fillRect(X0,top,2,LH);if(!ln)return;
  const xa=X0+(T.a+ln.x0-V.x)*V.ppb,xb=X0+(T.a+ln.x1-V.x)*V.ppb;if(xb<X0||xa>w)return;const cy=top+LH/2,hh=LH/2-3;
  g.fillStyle='rgba(255,255,255,.045)';g.fillRect(xa,top+1,xb-xa,LH-2);
  const used=T.comp.filter(s=>s.k===ln.k);g.fillStyle=t.color+'4d';for(const s of used){const u0=X0+(T.a+s.x0-V.x)*V.ppb,u1=X0+(T.a+s.x1-V.x)*V.ppb;g.fillRect(u0,top+1,u1-u0,LH-2)}
  if(Pk){const spb=60/S.bpm*Pk.sr/512,o=T.o+(ln.k-1)*T.L-T.a,c0=Math.max(X0,Math.floor(xa)),c1=Math.min(w,Math.ceil(xb)),inU=x=>{const b=V.x+(x-X0)/V.ppb-T.a;return used.some(s=>b>=s.x0&&b<s.x1)};
   for(const pass of[0,1]){g.beginPath();for(let x=c0;x<c1;x++){if(inU(x+.5)!==!!pass)continue;const b0=V.x+(x-X0)/V.ppb+o,b1=b0+1/V.ppb;let i0=Math.floor(b0*spb),i1=Math.max(i0+1,Math.floor(b1*spb)),m=0;i0=Math.max(0,i0);i1=Math.min(Pk.pk.length,i1);for(let q=i0;q<i1;q++)if(Pk.pk[q]>m)m=Pk.pk[q];if(!m)continue;const y=Math.max(.5,Math.min(1,m)*hh);g.rect(x,cy-y,1,2*y)}
    g.fillStyle=pass?'rgba(255,240,240,.9)':'rgba(200,200,210,.35)';g.fill()}}
  g.strokeStyle=used.length?'rgba(255,120,120,.9)':'rgba(255,255,255,.16)';g.lineWidth=1;g.strokeRect(Math.round(xa)+.5,top+1.5,Math.max(0,Math.round(xb-xa)-1),LH-3);
  g.font='600 10px Inter,system-ui,sans-serif';g.fillStyle='rgba(255,236,236,.85)';g.fillText('Take '+ltTkNum(t,ln.k),Math.max(X0,xa)+6,top+12);
  const D=LTK.drag;if(D&&D.t===t&&D.k===ln.k&&D.moved){const d0=X0+(Math.min(D.b0,D.b1)-V.x)*V.ppb,d1=X0+(Math.max(D.b0,D.b1)-V.x)*V.ppb;g.fillStyle='rgba(255,90,90,.28)';g.fillRect(d0,top+1,d1-d0,LH-2);g.fillStyle='#ff5a5a';g.fillRect(d0,top+1,1,LH-2);g.fillRect(d1-1,top+1,1,LH-2)}})}}
{const _dl=drawLanes;drawLanes=function(g,w,h){const r=_dl.apply(this,arguments);try{ltTkDraw(g,w,h)}catch(e){}return r}}
/* the lane header: its name and a take icon; the automation buttons stay off it (lane A's header row) */
{const _li=laneInfo;laneInfo=function(k){if(typeof k==='string'&&k.startsWith('tk:')){let nm='Take';try{for(const t of S.tracks){if(t.tk&&(t.lanes||[]).includes(k)){const n=ltTkNum(t,+k.slice(3));if(n){nm='Take '+n;break}}}}catch(e){}
  return{name:nm,col:'#ff6b6b',ic:'<svg viewBox="0 0 16 16" width="12" height="12" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><circle cx="8" cy="8" r="5"/><circle cx="8" cy="8" r="1.6" fill="currentColor"/></svg>',def:NaN,pts:[]}}return _li.apply(this,arguments)}}
function ltTkAt(x,y){if(x<X0||y<AY)return null;const LA=laneAt(x,y);if(!LA||!/^tk:/.test(LA.k)||!LA.t.tk)return null;const ln=ltTkLane(LA.t,LA.k);return ln?{t:LA.t,k:ln.k,ln}:null}
function ltTkB(x,alt){return snapA(V.x+(x-X0)/V.ppb,alt)}
arr.addEventListener('pointerdown',e=>{if(e.button!==0)return;const{x,y}=arrPt(e),H=ltTkAt(x,y);if(!H)return;e.stopImmediatePropagation();e.preventDefault();focusArea='arr';
 const b=ltTkB(x,e.altKey);LTK.drag={t:H.t,k:H.k,b0:b,b1:b,x0:x,moved:false,id:e.pointerId};try{arr.setPointerCapture(e.pointerId)}catch(er){}},true);
arr.addEventListener('pointermove',e=>{const D=LTK.drag;if(!D)return;e.stopImmediatePropagation();const{x}=arrPt(e);if(Math.abs(x-D.x0)>3)D.moved=true;const b1=ltTkB(x,e.altKey);if(b1!==D.b1||D.moved!==D.mv){D.b1=b1;D.mv=D.moved;ltTkBump()}},true);
arr.addEventListener('pointerup',e=>{const D=LTK.drag;if(!D)return;LTK.drag=null;e.stopImmediatePropagation();try{arr.releasePointerCapture(D.id)}catch(er){}
 const a=D.t.tk.a;if(D.moved&&Math.abs(D.b1-D.b0)>1e-6)ltTkUse(D.t,D.k,Math.min(D.b0,D.b1)-a,Math.max(D.b0,D.b1)-a);else ltTkUse(D.t,D.k);ltTkBump()},true);
arr.addEventListener('pointercancel',()=>{if(LTK.drag){LTK.drag=null;ltTkBump()}},true);
arr.addEventListener('dblclick',e=>{const{x,y}=arrPt(e);if(ltTkAt(x,y)){e.stopImmediatePropagation();e.preventDefault()}},true);
arr.addEventListener('contextmenu',e=>{const{x,y}=arrPt(e),H=ltTkAt(x,y);if(!H)return;e.stopImmediatePropagation();e.preventDefault();const t=H.t;
 openMenu(e.clientX,e.clientY,[{head:'Take '+ltTkNum(t,H.k)},{label:'Use this whole take',act:()=>ltTkUse(t,H.k)},{label:'Hide take lanes',act:()=>ltTkShow(t,false)},{label:'Flatten: keep the comp, remove the lanes',act:()=>ltTkFlat(t)}])},true);
/* a click on a take lane's header uses that whole take */
hdrin.addEventListener('click',e=>{const lh=e.target.closest&&e.target.closest('.lhd');if(!lh||!/^tk:/.test(lh.dataset.ek||'')||e.target.closest('[data-la]'))return;
 const t=S.tracks.find(q=>q.id===lh.dataset.id);if(!t||!t.tk)return;e.stopImmediatePropagation();ltTkUse(t,+lh.dataset.ek.slice(3))},true);
/* the comp clip's menu: show or hide the take lanes, flatten */
{const _cm=clipMenu;clipMenu=function(x,y,t,c){LTK.menu=c&&t&&t.tk&&c.ltTk===t.tk.id?{t,c}:null;try{return _cm.apply(this,arguments)}finally{LTK.menu=null}}}
{const _om=openMenu;openMenu=function(cx,cy,items){const M=LTK.menu;if(M&&Array.isArray(items)){LTK.menu=null;const t=M.t,sh=ltTkShown(t);
  try{items.push('-',{head:'Take lanes ('+t.tk.P.length+' passes)'},{label:sh?'Hide take lanes':'Show take lanes',act:()=>ltTkShow(t,!sh)},{label:'Flatten: keep the comp, remove the lanes',act:()=>ltTkFlat(t)})}catch(e){}}
  return _om.apply(this,arguments)}}
/* ===== end of lane J H22 R2 ===== */
