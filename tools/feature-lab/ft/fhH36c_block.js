/* v0.532 (task FH H36 part 3): Fit to headroom, apply and listen. Each suggestion gets an Apply button: nothing changes before the click. One click is one undo step. Duck adds a Volume Shaper to the bass (as the
   Kick and bass lab's Lock does), Clip adds a Clipper to the track, Compress adds a Compressor to the group, Lower changes one fader, Master changes the master fader. After an apply, a bar above the list offers
   Hear before / Hear after (it switches the whole song between the two states and plays from one bar before the moment) and Undo. Hook FH_HOOKS.apply. Names: fhAp*. */
const FHAP={ab:null};
const fhApNorm=x=>undoBody(x).replace(/,"lfArt":\{[^{}]*\}/g,'').replace(/"work":\{[^{}]*\}/,''),fhApSame=(a,b)=>fhApNorm(a)===fhApNorm(b);/* the track pictures and the work counter change on their own and are not part of the comparison */
function fhApDo(s,m){if(!s||!s.kind)return null;const t=s.id?trkById(s.id):null,db=x=>20*Math.log10(Math.max(1e-6,x));let msg='';
  if(s.kind==='trim'){if(!t)return null;t.vol=t.vol*Math.pow(10,s.db/20);msg=`${t.name} is ${Math.abs(s.db)} dB lower.`}
  else if(s.kind==='master'){const n=clamp(S.master+s.db,-60,6);msg=`The master is ${Math.abs(Math.round((S.master-n)*10)/10)} dB lower.`;S.master=n}
  else if(s.kind==='clip'){if(!t)return null;const f=mkFx('clip');const c=clamp(Math.round((((m&&m.causes||[]).find(q=>q.id===t.id)||{}).peak-(s.cutDb||3)-db(t.vol))*2)/2,-24,0);Object.assign(f.p,{gain:0,ceil:isFinite(c)?c:-3,knee:20});t.fx.push(f);msg=`A Clipper is now at the end of ${t.name}'s devices (ceiling ${f.p.ceil} dB).`}
  else if(s.kind==='comp'){if(!t)return null;const f=mkFx('comp');Object.assign(f.p,{threshold:clamp(s.thr,-60,0),ratio:s.ratio||3,attack:30,release:150,makeup:0,knee:6});t.fx.push(f);msg=`A Compressor is now on the group ${t.name} (threshold ${f.p.threshold} dB, ${f.p.ratio}:1).`}
  else if(s.kind==='duck'){const k=trkById(s.src);if(!t||!k)return null;if((t.fx||[]).some(f=>f.type==='ftvs'&&f.p&&f.p.src===k.id)){toast(`${t.name} already ducks under ${k.name}.`);return null}
    const f=mkFx('ftvs');Object.assign(f.p,{cyc:'1/4',depth:100,soft:1,phase:0,smooth:false,snap:'0',pts:[{x:0,y:0,c:-.35},{x:.3,y:1,c:0},{x:1,y:1,c:0}],trig:k.kind==='audio'?'audio':'note',src:k.id,bnd:2,x1:120,bs:'10'});delete f.p.pre;t.fx.push(f);try{ftVsNorm(f)}catch(_){}
    msg=`${t.name} now ducks under 120 Hz on every ${k.name} hit (a Volume Shaper at the end of its devices).`}
  else return null;return msg}
function fhApply(s,m){const W=FHW,before=undoSnap();if(!s)return false;if(W.res&&W.res.key!==fhKey()){toast('The song changed: scanning again before anything is applied.');return false}
  pushUndo();const msg=fhApDo(s,m);if(!msg){UNDO.pop();return false}
  try{if(typeof KCACHE!=='undefined')KCACHE.clear()}catch(_){}changed(true);const after=undoSnap();
  FHAP.ab={before,after,beat:m?m.beat:0,msg,kind:s.kind,at:'after'};toast(msg+' Undo puts it back.');W.key='';W.pend=null;fhApPaint();return true}
function fhApCur(){const a=FHAP.ab;if(!a)return null;const c=undoSnap();return fhApSame(c,a.after)?'after':fhApSame(c,a.before)?'before':null}
function fhApListen(which){const a=FHAP.ab;if(!a)return;const cur=fhApCur();if(!cur){toast('The song was changed since: Hear before and Hear after are off.');FHAP.ab=null;fhApPaint();return}
  if(cur!==which)restore(a[which]);a.at=which;const b=Math.max(0,barPos(a.beat).start-4),was=play.on;if(!was){pos=b;start()}fhApPaint()}
function fhApUndo(){const a=FHAP.ab;if(!a)return;const cur=fhApCur();if(cur==='after')undo();else if(cur==='before')toast('Already back to how it was.');else toast('The song was changed since: use Undo in the menu for the steps in order.');FHAP.ab=null;fhApPaint()}
function fhApPaint(){const w=FHW.w;if(!w)return;const el=w.querySelector('.fhab');if(!el)return;const a=FHAP.ab,cur=a?fhApCur():null;if(a&&!cur)FHAP.ab=null;if(!FHAP.ab){el.hidden=true;el.innerHTML='';return}
  el.hidden=false;el.innerHTML=`<span class="fha1" title="${esc(a.msg)}">Applied: ${esc(a.msg)}</span><span class="fha2"><button type="button" data-fha="before" class="${cur==='before'?'on':''}" title="Switch the song back to how it was and play from a bar before the moment">Hear before</button><button type="button" data-fha="after" class="${cur==='after'?'on':''}" title="Switch to the fix and play from a bar before the moment">Hear after</button><button type="button" data-fha="undo" title="Put the song back (one undo step)">Undo</button></span>`}
function fhActClick(e){const g=e.target.closest('[data-fha]');if(g){e.stopPropagation();const k=g.dataset.fha;if(k==='undo')fhApUndo();else fhApListen(k);return}
  const b=e.target.closest('[data-apply]');if(!b)return;e.stopPropagation();const W=FHW,m=W.res&&W.res.moments[W.sel];if(!m)return;const S2=fhSuggest(m),s=S2[+b.dataset.apply];if(s)fhApply(s,m)}
Object.assign(FH_HOOKS,{apply:fhApply,ab:()=>FHAP.ab,listen:fhApListen,undoLast:fhApUndo});
