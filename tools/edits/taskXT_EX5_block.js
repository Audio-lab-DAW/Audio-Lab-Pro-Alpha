/* ===================== SAFETY STAGE FOR USER DEVICES (task XT-EX5) =====================
   Every user device sound goes through this stage (a worklet) before it reaches the track. The device file cannot switch it off or change a value in it.
   - broken numbers (NaN, infinity) become silence
   - a limiter with its ceiling at -1 dB (instant attack, 60 ms release, plus a hard clamp at the ceiling)
   - an auto-mute: the level stays above +12 dB for 50 ms -> mute for 1.5 s; 3 auto-mutes within 10 s -> held muted until reset (the watchdog)
   - a 10 ms fade in at the start
   Quiet sound passes bit for bit. Without audio worklets the builder refuses (silence is safer than unchecked sound). */
const XT_SG=Object.freeze({CEIL_DB:-1,MUTE_DB:12,MUTE_MS:50,HOLD_S:1.5,TRIPS:3,WIN_S:10,FADE_MS:10});
const XTSGWL=`(()=>{
class XtSg extends AudioWorkletProcessor{
 constructor(){super();const sr=sampleRate;this.ceil=Math.pow(10,-1/20);this.hotL=Math.pow(10,12/20);this.hotN=Math.ceil(.05*sr);this.holdN=Math.ceil(1.5*sr);this.winN=10*sr;
  this.fadeInc=1/Math.max(1,Math.ceil(.01*sr));this.relC=1-Math.exp(-1/(.06*sr));this.envD=Math.exp(-1/(.02*sr));this.mDn=1/Math.max(1,Math.ceil(.005*sr));this.mUp=1/Math.max(1,Math.ceil(.02*sr));
  this.f=0;this.g=1;this.env=0;this.hot=0;this.mute=0;this.mg=1;this.held=false;this.trips=[];this.nan=0;this.nTrips=0;this.gr=1;this.dirty=false;this.last=0;this.pos=0;
  this.port.onmessage=e=>{const d=e.data||{};if(d.reset){this.held=false;this.mute=0;this.hot=0;this.env=0;this.trips=[];this.nan=0;this.nTrips=0;this.gr=1;this.dirty=true}if(d.ask)this.send()}}
 send(){this.port.postMessage({gr:this.gr,nan:this.nan,trips:this.nTrips,muted:this.mute>0||this.held,held:this.held});this.gr=1;this.dirty=false}
 process(ins,outs){const I=ins[0]||[],O=outs[0],n=O[0].length,nc=O.length,i0=I[0],i1=I[1]||I[0],ceil=this.ceil;
  for(let i=0;i<n;i++){let a=i0?i0[i]:0,b=nc>1?(i1?i1[i]:0):0;
   if(!(a>-1e9&&a<1e9)){a=0;this.nan++;this.dirty=true}if(!(b>-1e9&&b<1e9)){b=0;this.nan++;this.dirty=true}
   const pk=Math.max(a<0?-a:a,b<0?-b:b);
   this.env=pk>this.env?pk:this.env*this.envD;
   if(this.env>this.hotL){if(++this.hot>=this.hotN&&this.mute<=0&&!this.held){this.mute=this.holdN;this.nTrips++;this.dirty=true;const p=this.pos;this.trips.push(p);while(this.trips.length&&p-this.trips[0]>this.winN)this.trips.shift();if(this.trips.length>=3)this.held=true;this.hot=0;this.env=0}}else this.hot=0;
   if(this.mute>0||this.held){this.mg-=this.mDn;if(this.mg<0)this.mg=0;if(this.mute>0)this.mute--}else if(this.mg<1){this.mg+=this.mUp;if(this.mg>1)this.mg=1}
   if(this.f<1){this.f+=this.fadeInc;if(this.f>1)this.f=1}
   const need=pk*this.f*this.mg>ceil?ceil/(pk*this.f*this.mg):1;
   if(need<this.g){this.g=need}else if(this.g<1){this.g+=(1-this.g)*this.relC;if(1-this.g<1e-7)this.g=1}
   if(this.g<this.gr)this.gr=this.g;
   const m=this.f*this.mg*this.g;let x=a*m,y=b*m;if(x>ceil)x=ceil;else if(x<-ceil)x=-ceil;if(y>ceil)y=ceil;else if(y<-ceil)y=-ceil;
   O[0][i]=x;if(nc>1)O[1][i]=y;this.pos++}
  if(this.dirty&&this.pos-this.last>sampleRate/10){this.last=this.pos;this.send()}
  return true}}
registerProcessor('al-xtsg',XtSg)})();`;
/* a user device with the safety stage after it. Async because the worklet must be loaded first. onStat({gr,nan,trips,muted,held}) is called when something happens (never while all is quiet). */
async function xtSgBuild(c,d,vals,onStat){
  try{await wlLoad(c)}catch(e){}
  if(!c.audioWorklet||typeof AudioWorkletNode==='undefined')return{ok:false,why:'This browser cannot run the safety stage, so user devices stay silent.'};
  const b=xtDvBuild(c,d,vals);let s;
  try{s=new AudioWorkletNode(c,'al-xtsg',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[2],channelCount:2,channelCountMode:'explicit'})}catch(e){b.dispose();return{ok:false,why:'The safety stage could not start, so the device stays silent.'}}
  const st={gr:1,nan:0,trips:0,muted:false,held:false};
  s.port.onmessage=e=>{Object.assign(st,e.data||{});if(onStat)try{onStat(st)}catch(x){}};
  b.out.connect(s);
  return{ok:true,in:b.in,out:s,set:b.set,bypass:b.bypass,analyser:b.analyser,stat:st,reset(){s.port.postMessage({reset:1})},ask(){s.port.postMessage({ask:1})},
    dispose(){b.dispose();try{s.port.onmessage=null;s.disconnect()}catch(e){}}}}
/* the test run: the device renders 1.5 s of test sound off the audio thread (offline) and says in plain words what it did. Raw = the device before the safety stage. */
async function xtSgTest(d,vals){
  const sr=44100,c=new OfflineAudioContext(4,sr*1.5,sr);
  const src=c.createBufferSource(),buf=c.createBuffer(2,sr*1.5,sr);let z=0x2545F491;
  for(let ch=0;ch<2;ch++){const x=buf.getChannelData(ch);for(let i=0;i<x.length;i++){let v;if(i<sr*.5){z^=z<<13;z^=z>>>17;z^=z<<5;v=((z>>>0)/2147483648-1)*.25}else if(i<sr){v=Math.sin(i*2*Math.PI*220/sr)*.5}else{v=(i%4410<60)?.5:0}x[i]=v}}
  src.buffer=buf;
  let dv;try{dv=await xtSgBuild(c,d,vals||xtDvVals(d))}catch(e){return{ok:false,level:'broken',sentence:'The device could not be built: '+e.message}}
  if(!dv.ok)return{ok:false,level:'broken',sentence:dv.why};
  const mg=c.createChannelMerger(4);
  /* raw path: a second copy of the device, no safety stage, to see what it would do alone */
  const b2=xtDvBuild(c,d,vals||xtDvVals(d));src.connect(dv.in);src.connect(b2.in);
  const sp=c.createChannelSplitter(2),sp2=c.createChannelSplitter(2);dv.out.connect(sp);b2.out.connect(sp2);
  sp.connect(mg,0,0);sp.connect(mg,1,1);sp2.connect(mg,0,2);sp2.connect(mg,1,3);mg.connect(c.destination);src.start();
  const o=await c.startRendering();dv.dispose();
  const R=o.getChannelData(2),S=o.getChannelData(0);let nan=0,pk=0,sp1=0,hot=0,env=0,hotMax=0;const hotL=Math.pow(10,XT_SG.MUTE_DB/20),hotN=Math.ceil(XT_SG.MUTE_MS/1000*sr),ed=Math.exp(-1/(.02*sr));
  for(let i=0;i<R.length;i++){const a=R[i];if(!(a>-1e9&&a<1e9)){nan++;continue}const m=a<0?-a:a;if(m>pk)pk=m;env=m>env?m:env*ed;if(env>hotL){hot++;if(hot>hotMax)hotMax=hot}else hot=0;if(S[i]>sp1)sp1=S[i]}
  const pdb=pk>1e-9?20*Math.log10(pk):-Infinity,round=x=>Math.round(x*10)/10;
  let level,sentence;
  if(nan){level='broken';sentence='The device makes broken numbers ('+nan+' in the test). The safety stage turns them into silence.'}
  else if(hotMax>=hotN){level='muted';sentence='The device is very loud ('+round(pdb)+' dB in the test). The safety stage would mute it for a moment.'}
  else if(pk>Math.pow(10,XT_SG.CEIL_DB/20)){level='loud';sentence='The device is loud ('+round(pdb)+' dB in the test). The safety limiter holds it at '+XT_SG.CEIL_DB+' dB.'}
  else if(pk<1e-6){level='silent';sentence='The device made no sound in the test.'}
  else{level='ok';sentence='The device passed the test (loudest '+round(pdb)+' dB).'}
  return{ok:level==='ok'||level==='loud'||level==='silent',level,sentence,peakDb:pdb,nan,hotMs:Math.round(hotMax/sr*1000)}}
XT_HOOKS.safety={build:xtSgBuild,test:xtSgTest,limits:XT_SG};XT_HOOKS.devices.buildSafe=xtSgBuild;XT_HOOKS.devices.test=xtSgTest;
