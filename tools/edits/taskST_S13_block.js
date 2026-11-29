/* task ST-S13 (lane B, settings rebuild, step S13), v0.363: safe volume and what happens when the listening device is unplugged.
   Browser part only: AudioLab can fade and limit its OWN output, it cannot see or set the device's volume (that needs the desktop helper;
   ST_HOOKS.deviceVolume() -> 0..1 makes the Signal path's Device volume box visible). One card "Safe volume" on Audio after the Signal path:
   fade in over 1.5 s for a new or returning device (V4), a new device starts at 20 % of AudioLab's level until "Normal level" (V3, own level
   only), and U: stop and ask (default, U1), keep playing on the default output (U2, the old behaviour) or stop and wait (U3). Unplug: the
   devicechange handler of the engine asks ST_HOOKS.unplug() first (one line); true = handled here. Keys: UI.st13fade, UI.st13low, UI.st13un. */
const STS13={v:'0.363'};
const ST13={done:false,gone:null,low:false,
 $:id=>document.getElementById(id),
 fade(){return UI.st13fade!==false},lowOn(){return UI.st13low!==false},
 un(){const u=UI.st13un;return u==='fall'||u==='wait'?u:'ask'},
 vol(){try{const h=typeof ST_HOOKS==='object'&&ST_HOOKS.deviceVolume,v=h?h():null;return typeof v==='number'&&v>=0&&v<=1?v:null}catch(e){return null}},
 nm(id){try{return ST11.name(id,'out')}catch(e){return 'The output'}},
 /* AudioLab's own output level, from silence up over sec seconds to peak times its normal level (dim respected) */
 ramp(sec,peak){const c=typeof ctx!=='undefined'&&ctx?ctx:null,g=typeof MON==='object'&&MON&&MON.out&&MON.out.gain;if(!c||!g||c.state!=='running')return false;
  try{const t=c.currentTime,to=(MONDIM&&!UI.bitPerfect?.178:1)*peak;g.cancelScheduledValues(t);g.setValueAtTime(0,t);g.linearRampToValueAtTime(to,t+sec)}catch(e){return false}return true},
 normal(){const c=typeof ctx!=='undefined'&&ctx?ctx:null,g=typeof MON==='object'&&MON&&MON.out&&MON.out.gain;ST13.low=false;if(!c||!g)return;
  try{const t=c.currentTime;g.cancelScheduledValues(t);g.setValueAtTime(g.value,t);g.linearRampToValueAtTime(MONDIM&&!UI.bitPerfect?.178:1,t+.4)}catch(e){}},
 /* a device that is new, or back after an unplug, is brought in softly */
 bringIn(isNew){const low=isNew&&ST13.lowOn(),sec=ST13.fade()?1.5:.05;if(!low&&!ST13.fade())return;
  if(!ST13.ramp(sec,low?.2:1))return;ST13.low=low;
  if(low)try{notify({id:'st13low',kind:'info',keep:true,text:'A new output starts at 20 % of AudioLab\'s level. The device\'s own volume is not touched.',action:{label:'Normal level',run:()=>ST13.normal()}})}catch(e){}},
 /* the engine's devicechange handler asks first: true = the unplug is handled here (nothing falls back to another output) */
 lost(){if(ST13.un()==='fall')return false;const id=UI.sink,name=ST13.nm(id);ST13.gone={id,name};
  try{if(play.on)stop()}catch(e){}
  let nx=null;try{nx=ST11.outs().find(o=>ST11.real(o.id)&&o.id!==id)||null}catch(e){}
  const o={id:'st13un',kind:'warn',keep:true,text:name+' was unplugged. Playback stopped'+(ST13.un()==='ask'?'.':' and waits for it.')};
  if(ST13.un()==='ask')o.action={label:'Play through '+(nx?nx.label:'the system default')+' at 20 %',run:()=>ST13.take(nx?nx.id:'')};
  try{notify(o)}catch(e){}return true},
 async take(id){ST13.gone=null;try{const r=await ST11.sink(id);if(!r.ok){toast(r.msg);return}}catch(e){return}ST13.bringIn(true);try{ST11.take();ST11.paint()}catch(e){}},
 async back(){const g=ST13.gone;if(!g)return;try{const ds=await navigator.mediaDevices.enumerateDevices();if(!ds.some(d=>d.kind==='audiooutput'&&d.deviceId===g.id))return}catch(e){return}
  ST13.gone=null;ST13.bringIn(false);try{notify({id:'st13un',kind:'info',text:g.name+' is back. Playback stays stopped; press Play when you are ready.'})}catch(e){}},
 ROWS:[{"id":"safeFade","l":"Fade in over 1.5 s","pg":"audio","b":"Safe volume","sc":"app","k":"UI.st13fade","c":"#st13Fade","t":"check","d":true,"h":"A new device, or one that comes back after being unplugged, is brought in over 1.5 seconds instead of at once.","w":"safe volume fade in new device unplug reconnect loud ears headphones"},
  {"id":"safeLow","l":"A new device starts at 20 %","pg":"audio","b":"Safe volume","sc":"app","k":"UI.st13low","c":"#st13Low","t":"check","d":true,"h":"A device AudioLab has not played through before starts at 20 % of AudioLab's own level until you press Normal level. The device's own volume is never touched.","w":"safe volume new device quiet start headphones loud ears 20 percent"},
  {"id":"unplugAct","l":"When the listening device is unplugged","pg":"audio","b":"Safe volume","sc":"app","k":"UI.st13un","c":"#st13Un","t":"select","d":"ask","h":"Stop and ask (recommended) stops playback and offers the next output at 20 %. Keep playing moves to the default output at once. Stop and wait stops and reconnects when the device is back; you press Play.","w":"unplug disconnect headphones fall back default output stop ask wait safe volume"}],
 build(){if(ST13.done)return;const n=ST13.$('st12Path');if(!n||typeof ST10!=='object'||!ST10.done)return;ST13.done=true;
  const d=ST10.card('st13Safe','Safe volume','<label class="chk" title="'+ST13.ROWS[0].h+'"><input type="checkbox" id="st13Fade"> Fade in over 1.5 s for a new or returning device</label>'
   +'<label class="chk" title="'+ST13.ROWS[1].h+'"><input type="checkbox" id="st13Low"> A new device starts at 20 % of AudioLab\'s level</label>'
   +'<div class="cprow"><span>When the listening device is unplugged</span><select id="st13Un" title="'+ST13.ROWS[2].h+'"><option value="ask">Stop and ask (recommended)</option><option value="fall">Keep playing on the default output</option><option value="wait">Stop and wait for it</option></select></div>'
   +'<p class="hint">AudioLab never raises your device\'s volume by itself. Its own knob is not visible to the browser; the desktop helper will show it in the Signal path and can add a volume ceiling.</p>');
  n.after(d);const f=ST13.$('st13Fade'),l=ST13.$('st13Low'),u=ST13.$('st13Un');f.checked=ST13.fade();l.checked=ST13.lowOn();u.value=ST13.un();
  f.onchange=()=>{UI.st13fade=f.checked;try{saveUI()}catch(e){}};l.onchange=()=>{UI.st13low=l.checked;try{saveUI()}catch(e){}};u.onchange=()=>{UI.st13un=u.value;try{saveUI()}catch(e){}};
  try{for(const r of ST13.ROWS)if(!STX.has(r.id)){const x=Object.assign({},r);STT.push(x);STX.set(x.id,x)}}catch(e){}
  try{ST12.paint(true)}catch(e){}}};
{const _o13=openSettings;openSettings=function(){const x=_o13.apply(this,arguments);try{ST13.build()}catch(e){console.warn('settings safe volume (ST-S13)',e)}return x}}
/* a new device is brought in softly; a switch inside a setup (ST11.sink, quiet) already ramps, a known device is not touched */
try{if(typeof ST_HOOKS==='object'){const f=ST_HOOKS.outChanged;ST_HOOKS.unplug=()=>{try{return ST13.lost()}catch(e){return false}};
  ST_HOOKS.outChanged=function(prev,now){let nw=false;try{nw=!ST10.quiet&&prev!==now&&!ST10.seen(now)}catch(e){}const r=f?f.apply(this,arguments):undefined;if(nw)try{ST13.bringIn(true)}catch(e){}return r}}}catch(e){}
try{navigator.mediaDevices.addEventListener('devicechange',()=>{setTimeout(()=>{try{ST13.back()}catch(e){}},700)})}catch(e){}
