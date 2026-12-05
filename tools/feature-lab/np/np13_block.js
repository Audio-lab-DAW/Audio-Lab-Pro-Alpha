/* v0.000 (task NP 13, lane V): the Sing Synth's microphone in 421Brain (alengine 0.57). With 421Brain on and an engine that answers
   'caps' with instIn, a Sing Synth track that is Listening goes in the engine's input monitoring list (mode In, Settings' input
   channels); 421Brain hands the input to the native Sing Synth, whose own tracker (the al-vxs YIN) and correction play the voice at
   the engine's buffer. The page's tracker keeps running for the read-out and for recording takes (vxsRecFrame), but stops sending
   its frames as cc 102/103 while the engine hears the track. An older engine (no 'caps'), a failed monitor list or 421Brain off:
   everything as before (cc frames). The web engine is unchanged. */
const NPVI={caps:null,busy:false,at:0,eng:null};
function npViCaps(){if(!(typeof NBE!=='undefined'&&NBE.on&&NBE.ready)){NPVI.caps=null;NPVI.eng=null;return false}
  let A=null;try{A=nbApi()}catch(e){}if(!A)return false;if(NPVI.eng!==A){NPVI.eng=A;NPVI.caps=null}
  if(NPVI.caps===null&&!NPVI.busy&&performance.now()-NPVI.at>3000){NPVI.busy=true;NPVI.at=performance.now();
    Promise.resolve().then(()=>A.cmd('caps')).then(r=>{NPVI.caps=!!(r&&r.ok&&r.instIn)}).catch(()=>{NPVI.caps=false}).finally(()=>{NPVI.busy=false;try{if(NPVI.caps)nbMonSync(false)}catch(e){}})}
  return NPVI.caps===true}
function npViWant(t){try{return!!(t&&t.kind==='inst'&&t.inst&&t.inst.preset==='vxsyn'&&VXS.live&&VXS.live.t===t&&npViCaps()&&vxnOn(t))}catch(e){return false}}
function npViHeard(t){try{return!!(t&&typeof NBMO!=='undefined'&&NBMO.ids.has(String(t.id))&&npViWant(t))}catch(e){return false}}
{const _m=nbMonMode;nbMonMode=function(t){const r=_m.apply(this,arguments);try{if(r==='off'&&npViWant(t))return'in'}catch(e){}return r}}
{const _s=vxnSend;vxnSend=function(t,d){if(npViHeard(t))return;return _s.apply(this,arguments)}}
{const _l=vxsListen;vxsListen=async function(){const r=await _l.apply(this,arguments);try{setTimeout(()=>{try{nbMonSync(false)}catch(e){}},0)}catch(e){}return r}}
{const _p=vxsStop;vxsStop=function(){const r=_p.apply(this,arguments);try{setTimeout(()=>{try{nbMonSync(false)}catch(e){}},0)}catch(e){}return r}}
/* end of task NP 13 */
