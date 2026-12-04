/* v0.620 (task FT-X8): bounce with a tap point, and X9 freeze up to a device (AE3 picks X8, X9, S18's part). The Bounce window has three choices (it renders again when one changes):
   Record from (before effects, after effects = as before, after the fader and pan, after any one device), Tail (1, 3, 6, 10 s) and "Keep the original clip playing" (otherwise the MIDI clip is muted
   when the bounce goes to a new track, as before). Right-click on a track's freeze button: "Freeze up to <device>" records the chain up to that device and leaves the later ones live (frzCut
   still stops it at a sidechain). Nothing changes without a click: the defaults give the old bounce bit for bit. "After the group" needs the mixing engine (lane K): left, see the log. Hook FT_HOOKS.bounceTap. */
const FTX8={tails:[1,3,6,10]};
const ftx8Label=(t,tp)=>{if(!tp||tp==='fx')return'';if(tp==='in')return'before effects';if(tp==='fader')return'after the fader';const f=t.fx.find(x=>x.id===String(tp).slice(2));return f?'after '+((FXDEF[f.type]||{}).name||f.type):''};
function ftx8Chain(oc,t,tin,tp){/* the track's effect chain up to the tap point: returns the last node */
  tp=tp||'fx';let prev=tin;if(tp==='in')return prev;const stopId=String(tp).slice(0,2)==='d:'?String(tp).slice(2):null;
  for(const f of t.fx){if(f.on){const x=mkFxNode(oc,f.type);x.set(f.p);prev.connect(x.in);prev=x.out}if(stopId&&f.id===stopId)break}
  if(tp==='fader'){const vol=oc.createGain(),pn=oc.createStereoPanner();vol.gain.value=t.vol;pn.pan.value=t.pan;prev.connect(vol);vol.connect(pn);prev=pn}
  return prev}
const frzCutTo=(t,m)=>{const c=frzCut(t);if(m&&m.upTo){const k=t.fx.findIndex(f=>f.id===m.upTo);if(k>=0)return Math.min(c,k+1)}return c};
function ftx8FreezeMenu(t,x,y){const A=t.fx.filter(f=>f.on&&!MIDIFX.has(f.type));
  if(!A.length){toast('This track has no sound effects to freeze up to. Click the button to freeze it.');return}
  openMenu(x,y,[{head:'Freeze '+t.name},...A.map(f=>({label:'Freeze up to '+((FXDEF[f.type]||{}).name||f.type),sub:'the later effects stay live',act:()=>{if(!t.clips.some(c=>!c.mute)){toast('Nothing to freeze on this track.');return}freezeTrack(t,{upTo:f.id})}})),'-',{label:'Freeze all, as the button does',act:()=>freezeAsk(t)}])}
hdrin.addEventListener('contextmenu',e=>{const b=e.target.closest&&e.target.closest('.zb[data-z="freeze"]');if(!b)return;const h=b.closest('.hdr'),t=h&&trkById(h.dataset.id);if(!t||t.frz)return;e.preventDefault();e.stopPropagation();const r=b.getBoundingClientRect();ftx8FreezeMenu(t,r.left,r.bottom+2)},true);
FT_HOOKS.bounceTap={chain:ftx8Chain,label:ftx8Label,freezeMenu:ftx8FreezeMenu,state:FTX8};
