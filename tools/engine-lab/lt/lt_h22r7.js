/* ===== lane J, task LT H22 R7: dropouts and errors shown, never stopping the take (the user's pick, 30 Nov 2026 21:35) =====
   While recording, a small red count on the Record button adds up what went wrong: dropouts (the browser's underrun counter or the
   clock check), the input lost (the device unplugged or muted by the system), no input arriving for a second, an engine restart
   (the take goes on in a new piece) or one that waited for Stop, an armed audio track without input. Nothing of it stops the take;
   the message at Stop names each. Task NB: the native engine counts the same things (xruns, device lost, disk too slow) and sends
   them to the page as {rec:{drop,input,stall,rs,wait,disk}}; LT_HOOKS.recErr(kind,text) adds one from anywhere. */
const LTRE={on:false,drop:0,input:0,stall:0,rs:0,wait:0,err:0,disk:0,iv:0,d0:0,u0:-1,ls:[],names:new Set()};
function ltErrEl(){const b=document.getElementById('bRec');if(!b)return null;let e=document.getElementById('ltRecN');
 if(!e){if(!document.getElementById('ltRecNcss')){const st=document.createElement('style');st.id='ltRecNcss';
   st.textContent='#bRec{position:relative}#ltRecN{position:absolute;top:-5px;right:-6px;min-width:15px;height:15px;padding:0 3px;box-sizing:border-box;border-radius:8px;background:#ff3b30;color:#fff;font:600 10px/15px system-ui,sans-serif;text-align:center;box-shadow:0 0 0 1.5px rgba(10,11,14,.9);pointer-events:none;animation:none}';
   document.head.appendChild(st)}e=document.createElement('span');e.id='ltRecN';e.hidden=true;b.appendChild(e)}return e}
function ltErrN(){return LTRE.drop+LTRE.input+LTRE.stall+LTRE.rs+LTRE.wait+LTRE.err+LTRE.disk}
function ltErrShow(){const e=ltErrEl();if(!e)return;const n=ltErrN(),t=n>99?'99+':String(n);if(e.hidden!==!n)e.hidden=!n;if(n&&e.textContent!==t)e.textContent=t;
 const b=document.getElementById('bRec');if(b){const l=n?'Recording: '+n+' problem'+(n>1?'s':'')+' so far, the take goes on':'';if(b.dataset.ltRecN!==l){b.dataset.ltRecN=l;if(l)b.setAttribute('aria-description',l);else b.removeAttribute('aria-description')}}}
function ltErrAdd(k,txt){if(!LTRE.on)return;LTRE[k]=(LTRE[k]||0)+1;if(txt&&!LTRE.ls.includes(txt))LTRE.ls.push(txt);ltErrShow()}
/* once every 250 ms while recording: dropouts from the counters, takes that could not start, input that stopped arriving */
function ltErrPoll(){if(!LTRE.on)return;const u=urNow();let d=Math.max(0,(CPU.drop||0)-LTRE.d0);if(u>=0&&LTRE.u0>=0)d=Math.max(d,u-LTRE.u0);LTRE.drop=Math.max(LTRE.drop,d);
 const now=performance.now();for(const k of LTR.takes)for(const s of k.segs){if(s.err&&!s._ltre){s._ltre=1;ltErrAdd('err',k.t.name+': the input could not be recorded ('+s.err+')')}
  if(s.live&&s.nd&&ctx===s.c&&ctx.state==='running'&&play.on&&!play.counting){const l=s._lt||s._lt0||(s._lt0=now);if(now-l>1000&&!s._lts){s._lts=1;ltErrAdd('stall',k.t.name)}}}
 ltErrShow()}
function ltErrWatch(t){try{const tr=t._mic&&t._mic.getAudioTracks()[0];if(!tr||tr._ltre)return;tr._ltre=1;
  tr.addEventListener('ended',()=>{if(LTRE.on&&t.arm)ltErrAdd('input',t.name+' disconnected')});tr.addEventListener('mute',()=>{if(LTRE.on&&t.arm)ltErrAdd('input',t.name+' muted by the system')})}catch(e){}}
function ltErrStart(){Object.assign(LTRE,{on:true,drop:0,input:0,stall:0,rs:0,wait:0,err:0,disk:0,d0:CPU.drop||0,u0:urNow(),ls:[]});LTRE.names.clear();
 for(const t of S.tracks)if(t.arm&&t.kind==='audio'){if(t._mic)ltErrWatch(t);else ltErrAdd('err',t.name+' has no input (the browser blocked it or none is chosen), so it recorded nothing')}
 clearInterval(LTRE.iv);LTRE.iv=setInterval(ltErrPoll,250);ltErrShow()}
function ltErrHide(){const e=document.getElementById('ltRecN');if(e)e.hidden=true;
 const b=document.getElementById('bRec');if(b){b.dataset.ltRecN='';b.removeAttribute('aria-description')}}
/* the message at Stop: what happened during the take, in plain words (empty when nothing did) */
function ltErrSum(){const P=[],pl=(n,a,b)=>n+' '+(n===1?a:b);
 if(LTRE.drop)P.push(pl(LTRE.drop,'dropout','dropouts')+' (the computer could not keep up: listen for a click there; a larger buffer in Settings → Audio helps)');
 const ls=k=>LTRE.ls.filter(x=>k(x));
 if(LTRE.input)P.push('the input was lost '+(LTRE.input===1?'once':LTRE.input+' times')+' ('+ls(x=>/ (disconnected|muted by the system)$/.test(x)).join(', ')+'): that part of the take is silent');
 if(LTRE.stall)P.push('no input arrived for a second or more '+(LTRE.stall===1?'once':LTRE.stall+' times')+' ('+ls(x=>S.tracks.some(t=>t.name===x)).join(', ')+')');
 if(LTRE.rs)P.push('the audio engine restarted '+(LTRE.rs===1?'once':LTRE.rs+' times')+' and the take went on (a short gap is possible there)');
 if(LTRE.wait)P.push(LTRE.wait===1?'an automatic engine restart waited for Stop':LTRE.wait+' automatic engine restarts waited for Stop');
 if(LTRE.disk)P.push('the disk was too slow '+(LTRE.disk===1?'once':LTRE.disk+' times'));
 for(const x of ls(x=>/could not|has no input/.test(x)))P.push(x);
 return P.length?' During the take: '+P.join('; ')+'.':''}
/* engine restarts while recording (counted before lane J H22's wrapper decides: automatic ones wait, the others restart and go on) */
{const _r=restartAudio;restartAudio=function(quiet){if(REC.on&&LTR.on&&play.on&&LTRE.on){if(quiet&&!LTR.wd)ltErrAdd('wait');else ltErrAdd('rs')}return _r.apply(this,arguments)}}
/* input pieces arriving: the time of the last one per piece (for 'no input arrived') */
{const _i=ltRecIn;ltRecIn=function(k,seg,m){if(seg&&m&&!m.end)seg._lt=performance.now();return _i.apply(this,arguments)}}
{const _s=recStart;recStart=function(){const r=_s.apply(this,arguments);if(REC.on)ltErrStart();return r}}
{const _p=recStop;recStop=function(){if(REC.on&&LTRE.on)ltErrPoll();LTRE.on=false;clearInterval(LTRE.iv);LTRE.iv=0;const r=_p.apply(this,arguments);Promise.resolve(r).finally(ltErrHide);return r}}
window.LT_HOOKS=window.LT_HOOKS||{};LT_HOOKS.recErr=(k,txt)=>ltErrAdd(['drop','input','stall','rs','wait','err','disk'].includes(k)?k:'err',txt);
/* ===== end of lane J H22 R7 ===== */
