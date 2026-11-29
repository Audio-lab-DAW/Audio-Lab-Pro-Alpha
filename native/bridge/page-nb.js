/* ===== task NB: the native engine bridge (N2c). One block, owned by task NB; nothing else in the page calls into it.
   Off by default: the web engine plays as always. The switch (UI.nbNative; the desktop app's View menu, or nbToggle())
   turns it on: the desktop shell starts the native engine (alengine), the page sends it the project as a mixer scene
   (tracks, instruments and MIDI clips, audio clips, devices, groups, sends, the master) and follows its own transport:
   Play, Stop, a jump (a new Play) and the loop go to the engine, which plays the song on the Mac's output itself. While
   the transport runs the web engine's output is muted (MON.out); live playing from the keys outside playback stays on
   the web engine (pick L14). An edit sends the scene again (about once a second while it differs).
   Not yet: tempo changes (the engine plays at S.bpm), automation, clip fades and envelopes, pre-fader sends, devices
   and instruments without a native version (left out; the toast names them). Mac desktop app only. ===== */
const NBE={failed:false,on:false,busy:false,ready:false,sent:'',keys:new WeakMap(),k:0,sentKeys:new Set(),last:{on:false,pass:-1},loop:'',timer:null,q:Promise.resolve(),off:null,info:null};
function nbApi(){return window.audiolabDesktop&&window.audiolabDesktop.nativeEngine||null}
function nbKey(buf){let k=NBE.keys.get(buf);if(!k){k='nb'+Date.now().toString(36)+'_'+(++NBE.k);NBE.keys.set(buf,k)}return k}
function nbFx(list){return(list||[]).filter(f=>f&&f.on!==false&&f.type).map(f=>({type:f.type,p:f.p||{}}))}
function nbScene(){
  const solo=S.tracks.some(t=>t.solo),ids=new Set(S.tracks.map(t=>String(t.id))),nodes=[],inputs={'@master':[]},bufs=[],add=(to,c)=>{(inputs[to]=inputs[to]||[]).push(c)};
  for(const t of S.tracks){const id=String(t.id),aud=trkAudible(t,solo),bus=t.kind==='group'||t.kind==='return';
    const n={id,kind:bus?t.kind:(t.inst?'midi':'audio'),vol:aud?(+t.vol||0):0,pan:+t.pan||0,fx:nbFx(t.fx)};
    if(!bus&&t.inst)n.inst=t.inst,n.clips=(t.clips||[]).filter(c=>c.notes&&!c.mute).map(c=>({s:c.start,l:c.len,off:c.off||0,notes:c.notes}));
    else if(!bus){n.aclips=[];for(const c of t.clips||[]){if(c.notes||c.mute)continue;const B=srcView(c);if(!B||!B.buf)continue;const key=nbKey(B.buf),[o1,d1]=clipAudioSpan(c,0);
      n.aclips.push({key,at:c.start,off:o1,dur:d1,gain:Math.pow(10,(c.gain||0)/20)});
      if(!NBE.sentKeys.has(key)&&!bufs.some(b=>b.key===key)){const ch=[];for(let i=0;i<Math.min(2,B.buf.numberOfChannels);i++)ch.push(B.buf.getChannelData(i));bufs.push({key,sr:B.buf.sampleRate,ch})}}}
    nodes.push(n);
    const d=mxDestT(t),to=d&&ids.has(String(d.id))&&String(d.id)!==id?String(d.id):'@master';add(to,{from:id});
    if(t.kind!=='return')for(const rid in t.sends||{}){const lv=t.sends[rid];if(!(lv>0)||!ids.has(String(rid))||String(rid)===id)continue;add(String(rid),{from:id,send:+lv})}}
  return{scene:{sr:ctx?ctx.sampleRate:48000,quantum:128,bpm:S.bpm,master:masterGain(),masterFx:nbFx(S.mfx),nodes,inputs},bufs};
}
function nbRun(f){NBE.q=NBE.q.then(f).catch(e=>console.warn('AudioLab native engine',e));return NBE.q}
function nbSend(force){const A=nbApi();if(!A||!NBE.ready)return Promise.resolve();let sc;try{sc=nbScene()}catch(e){console.warn('AudioLab native scene',e);return Promise.resolve()}
  const js=JSON.stringify(sc.scene);if(!force&&js===NBE.sent&&!sc.bufs.length)return Promise.resolve();NBE.sent=js;
  return A.project(sc.scene,sc.bufs).then(r=>{if(r&&r.ok){for(const b of sc.bufs)NBE.sentKeys.add(b.key);const first=!NBE.info;NBE.info=r;
    if(first){const sk=(r.skipped||[]).map(s=>s.replace(/^device /,'').replace(/^instrument /,'').replace(/ \(track [^)]*\)$/,'')),u=[...new Set(sk)];toast('The native engine plays this song'+(u.length?' (not yet native, left out: '+u.slice(0,6).join(', ')+(u.length>6?' and '+(u.length-6)+' more':'')+')':'')+'.')}}
    else{NBE.sent='';toast('The native engine could not take this song: '+((r&&r.error)||'no answer'))}})}
function nbMute(m){try{if(MON&&MON.out&&ctx)MON.out.gain.setTargetAtTime(m?0:1,ctx.currentTime,.005)}catch(e){}}
function nbTick(){if(!NBE.on||!NBE.ready||!ctx)return;const A=nbApi();if(!A)return;
  const on=!!play.on,lo=S.loop?loopA().toFixed(6)+':'+loopB().toFixed(6):'';
  if(lo!==NBE.loop){NBE.loop=lo;nbRun(()=>A.cmd('loop',lo?{on:true,a:Math.max(0,loopA()),b:Math.max(loopA()+1/64,loopB())}:{on:false}))}
  if(on&&(!NBE.last.on||NBE.last.pass!==play.pass)){const ahead=ctx.currentTime<play.t0,beat=ahead?play.b0:Math.max(0,curDisp()),inMs=ahead?Math.min(2000,(play.t0-ctx.currentTime)*1000):0;/* a new Play: its head start; joined late: from where the playhead is */
    nbMute(true);nbRun(()=>nbSend(false)).then(()=>nbRun(()=>A.cmd('play',{beat:Math.max(0,beat),inMs})))}
  else if(!on&&NBE.last.on){nbRun(()=>A.cmd('stop'));setTimeout(()=>{if(!play.on)nbMute(false)},30)}
  NBE.last={on,pass:play.pass}}
async function nbSet(want){const A=nbApi();if(NBE.busy)return;
  if(want&&!A){toast('The native engine is in the Mac desktop app only.');return}
  NBE.busy=true;try{
  if(want&&!NBE.on){NBE.failed=false;ensureCtx();const r=await A.start();if(!r||!r.ok){NBE.failed=true;toast('The native engine did not start: '+((r&&r.error)||'no answer'));return}
    const o=await A.cmd('open',{rate:ctx.sampleRate});if(!o||!o.ok){toast('The native engine could not open the output: '+((o&&o.error)||'no answer'));NBE.failed=true;await A.stop();return}
    if(!NBE.off)NBE.off=A.on(e=>{if(!e)return;if(e.ev==='gave-up'){toast('The native engine stopped; the web engine plays again.');nbSet(false)}else if(e.ev==='restarted'||e.ev==='rate'){NBE.sent='';NBE.last={on:false,pass:-1}}});
    NBE.on=NBE.ready=true;NBE.sent='';NBE.info=null;NBE.loop='\u0000';NBE.last={on:false,pass:play.pass};await nbSend(true);
    NBE.timer=setInterval(nbTick,30);NBE.idle=setInterval(()=>{if(NBE.on&&NBE.ready)nbRun(()=>nbSend(false))},1000);UI.nbNative=true;try{saveUI()}catch(e){}}
  else if(!want&&NBE.on){NBE.on=NBE.ready=false;clearInterval(NBE.timer);clearInterval(NBE.idle);try{await A.cmd('stop')}catch(e){}try{await A.stop()}catch(e){}nbMute(false);NBE.sentKeys.clear();UI.nbNative=false;try{saveUI()}catch(e){}toast('The web engine plays again.')}
  }finally{NBE.busy=false}}
function nbToggle(){return nbSet(!NBE.on)}
window.nbToggle=nbToggle;
/* the command palette: "Play through the native engine" (desktop app on the Mac) */
try{if(nbApi()&&typeof SCA!=='undefined'&&typeof SCM!=='undefined'&&!SCM.has('nb.native')){SCA.push({id:'nb.native',g:'help',l:'Play through the native engine (on/off)',d:'test: the native engine plays the song, the web engine stays as the way back',ic:'M5 4l10 6-10 6z',run:()=>nbToggle()});SCM.set('nb.native',SCA[SCA.length-1])}}catch(e){}
/* the switch stays where the user left it: on again after the first Play of the next start (the page's sound starts then) */
setInterval(()=>{if(UI.nbNative&&!NBE.on&&!NBE.busy&&!NBE.failed&&ctx&&nbApi())nbSet(true)},1500);
/* ===== end of task NB's block ===== */
