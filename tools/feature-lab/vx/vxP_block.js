/* v0.000 (task VX-4, lane V): Mouth Kit records and can play another drum track. When the Mouth Kit's track is armed and Record runs, every
   beatboxed hit is written as a pad note into the take (General MIDI notes, a sixteenth long, velocity from the hit, placed at the moment of the
   hit itself: the analysis delay is taken back out). One clip per take and one undo step, like keyboard notes. A hat that turns into an open hat
   80 ms later changes its note too. "Plays" sends the hits to another instrument track instead of the built-in kit: that track sounds live and
   the take is written on that track. Arming the Mouth Kit's track turns Listen on. */
function vxkTgtT(I){const id=I&&I.tgt;if(id==null||id==='')return null;const T=S.tracks.find(x=>String(x.id)===String(id));return T&&T.kind==='inst'&&T.inst&&T.inst!==I?T:null}
function vxkTgtSel(t,I){const ts=S.tracks.filter(x=>x!==t&&x.kind==='inst'&&x.inst),cur=vxkTgtT(I);
  return `<select data-vxkt title="Which sounds the hits play: this kit's own pads, or another instrument track (a Drum kit, say). The take is written on that track">`+
   `<option value=""${cur?'':' selected'}>Plays this kit</option>`+ts.map(x=>`<option value="${esc(String(x.id))}"${cur===x?' selected':''}>Plays ${esc(x.name)}</option>`).join('')+`</select>`}
function vxkRecOn(L){return!!(REC.on&&REC.notes&&L.t.arm&&play.on&&!play.counting&&!(typeof ltPreNow==='function'&&ltPreNow()))}
/* the beat at the moment of the hit, from the transport's own clock (not the smoothed display clock); null for a hit before the take started */
function vxkRecBeat(tf){let b=beatOf(secOf(play.b0)+(tf-play.t0));if(S.loop&&!play.past&&play.wrapped&&b<loopA()-1e-9)b+=loopB()-loopA();else if(b<play.b0-.02)return null;return Math.max(play.b0,b)}
function vxkRecHit(L,h){const T=vxkTgtT(L.t.inst)||L.t,i=VXK_C.indexOf(h.cls);if(i<0)return;const comp=(typeof ltRecSec==='function'?ltRecSec(T):0)*S.bpm/60,
  b=vxkRecBeat(h.t??ctx.currentTime);if(b==null)return;const n={p:VXK_N[i],s:Math.max(0,b)+comp,l:.25,v:+Math.max(.3,Math.min(1,h.v)).toFixed(3)};
  if(!REC.notes.has(T.id))REC.notes.set(T.id,[]);REC.notes.get(T.id).push(n);h.rn=n}
{const _h=vxkHit;vxkHit=function(L,d){const r=_h.apply(this,arguments);try{if(!d.fs&&d.f&&vxkRecOn(L)){const h=L.hits.find(x=>x.id===d.h&&!x.tch);if(h&&!h.rn)vxkRecHit(L,h)}}catch(e){console.warn(e)}return r}}
{const _t=vxkTail;vxkTail=function(L,d){const r=_t.apply(this,arguments);try{const h=L.hits.find(x=>x.id===d.tl);if(h&&h.rn&&h.up)h.rn.p=VXK_N[VXK_C.indexOf(h.cls)]}catch(e){}return r}}
{const _p=vxkPad;vxkPad=function(t,cls,v,w){const T=vxkTgtT(t.inst);if(!T)return _p.apply(this,arguments);const i=VXK_C.indexOf(cls);if(i<0)return;
  const h=voiceOn(T,VXK_N[i],Math.max(.05,Math.min(1,v)));if(h)setTimeout(()=>{try{h.off()}catch(e){}},cls==='ohat'?900:450)}}
{const _a=armTrack;armTrack=async function(t){const r=await _a.apply(this,arguments);try{if(t&&t.arm&&vxkOK(t.inst)&&!(VXKT.live&&VXKT.live.t===t))await vxkListen(t)}catch(e){}return r}}
fxin.addEventListener('change',e=>{const s=e.target.closest&&e.target.closest('select[data-vxkt]');if(!s)return;const t=curT();if(!t||!vxkOK(t.inst))return;
  pushUndo();t.inst.tgt=s.value||null;changed(false);renderFx()});
