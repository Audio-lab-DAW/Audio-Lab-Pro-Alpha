/* v0.000 (task VX-2, lane V): Sing Synth records. When the Sing Synth's track is armed and Record runs, the corrected notes the synth plays are
   written as MIDI into the take (the same take as keyboard notes: one clip per take, one undo step). Each note starts when the tracker locked it,
   back-dated by the analysis delay of the latency mode; velocity comes from the voice's loudness at the start of the note. Arming the track turns
   Listen on. The notes in the clip play the same synth, so the take sounds like what was heard. */
function vxsRecOn(L){return!!(REC.on&&L.t.arm&&play.on&&!play.counting&&!(typeof ltPreNow==='function'&&ltPreNow()))}
function vxsRecFold(I,p){const lo=Math.round(I.lo??VXSP.lo[2]),hi=Math.round(I.hi??VXSP.hi[2]);if(hi-lo>=12){while(p<lo)p+=12;while(p>hi)p-=12}return p}
function vxsRecBeat(L,tf){const lat=vxsLatMs(L.t.inst)/1000;return curDisp()-Math.max(0,ctx.currentTime-(tf-lat))*S.bpm/60}
function vxsRecClose(L,tf){const r=L.rn;L.rn=null;if(!r||!REC.notes)return;let s=r.b,e=vxsRecBeat(L,tf);if(e<s&&S.loop)e=loopB();const l=e-s;if(!(l>=1/32))return;
  const comp=(typeof ltRecSec==='function'?ltRecSec(L.t):0)*S.bpm/60,v=Math.max(.3,Math.min(1,(r.db+50)/40));
  if(!REC.notes.has(L.t.id))REC.notes.set(L.t.id,[]);REC.notes.get(L.t.id).push({p:r.p,s:Math.max(0,s)+comp,l,v:+v.toFixed(3)})}
function vxsRecFrame(L,d){if(!vxsRecOn(L)){if(L.rn)vxsRecClose(L,d[0]);return}
  const p=d[3]>0?vxsRecFold(L.t.inst,Math.round(d[3])):0;if(L.rn&&L.rn.p!==p)vxsRecClose(L,d[0]);
  if(p>0&&!L.rn)L.rn={p,b:vxsRecBeat(L,d[0]),db:d[4],k:0};else if(L.rn&&L.rn.k<4){L.rn.k++;L.rn.db=Math.max(L.rn.db,d[4])}}
{const _f=vxsFrame;vxsFrame=function(L,d){_f.apply(this,arguments);try{if(VXS.live===L)vxsRecFrame(L,d)}catch(e){}}}
{const _r=recStop;recStop=function(){try{const L=VXS.live;if(L&&L.rn)vxsRecClose(L,ctx.currentTime)}catch(e){}return _r.apply(this,arguments)}}
{const _s=vxsStop;vxsStop=function(){try{const L=VXS.live;if(L&&L.rn)vxsRecClose(L,ctx.currentTime)}catch(e){}return _s.apply(this,arguments)}}
{const _a=armTrack;armTrack=async function(t){const r=await _a.apply(this,arguments);try{if(t&&t.arm&&vxsOK(t.inst)&&!(VXS.live&&VXS.live.t===t))await vxsListen(t)}catch(e){}return r}}
/* when the audio engine restarts (a new buffer size, a dropout, the watchdog), Listen moves to the new engine: the held note is closed first */
{const _r=restartAudio;restartAudio=function(){const L=VXS.live,t=L&&L.t;if(L){try{if(L.rn)vxsRecClose(L,L.node.context.currentTime)}catch(e){L.rn=null}vxsStop()}
  const r=_r.apply(this,arguments);if(t&&S.tracks.includes(t)&&vxsOK(t.inst))setTimeout(()=>{if(!VXS.live)vxsListen(t)},30);return r}}
