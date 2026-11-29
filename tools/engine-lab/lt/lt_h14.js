/* ===== lane J, task LT H14 (the user's heavy item, 29 Nov 22:01): the performance report. docs/latency-build.md =====
   The Performance panel (the pop-up of the CPU graph) gets "Copy report" (the last 10 seconds) and "Record 15 seconds" (a countdown, then the
   same report with a timeline of what you did). Plain text: names and numbers only, never audio, file contents or typed text.
   Always on, and cheap: one pair of performance.now() calls around each timed draw call and each animation-frame callback (about 40 a frame,
   measured cost in the report), one small message a frame for the style/layout/paint estimate, and on the audio thread two Date.now() calls
   per processor per block (the processor times are summed in whole milliseconds, which averages out over seconds). The action log runs only
   during a recording. The user gave this task leave to touch other lanes' areas where it needs to (only wrappers, nothing rewritten):
   window.requestAnimationFrame and AudioWorkletNode are wrapped, wlLoad puts LTP_WL first in the worklet bundle, cpuPopFill gets the buttons. */
const LTP_C=['arrangement','playhead and clock','meters and scopes','glass','devices panel','mixer','overview','piano roll','other'];
const LTP_N=8192;
const LTP={sp:0,st:new Int8Array(40),ts:0,acc:new Float64Array(9),inR:0,ft:0,js:0,cbEnd:0,rnd:0,rq:0,calls:0,outT:0,
  T:new Float64Array(LTP_N),I:new Float32Array(LTP_N),J:new Float32Array(LTP_N),R:new Float32Array(LTP_N),O:new Float32Array(LTP_N),P:new Float32Array(LTP_N*9),Q:new Uint16Array(LTP_N),n:0,i:0,
  stT:new WeakMap(),curI:null,loaf:[],snd:[],aud:[],ids:new WeakMap(),idn:0,prof:null,profCtx:null,rec:null,wrapped:[],cb:{}};
/* the exclusive-time stack: time spent in a nested part is not counted again in the part around it */
function ltpIn(c){const n=performance.now();if(LTP.sp>0)LTP.acc[LTP.st[LTP.sp-1]]+=n-LTP.ts;else if(!LTP.inR)LTP.o0=n;if(LTP.sp<39)LTP.st[LTP.sp]=c;LTP.sp++;LTP.ts=n;LTP.calls++}
function ltpOut(){const n=performance.now();if(LTP.sp>0){LTP.sp--;LTP.acc[LTP.st[Math.min(LTP.sp,39)]]+=n-LTP.ts;if(LTP.sp===0&&!LTP.inR)LTP.outT+=n-LTP.o0}LTP.ts=n;LTP.calls++}
/* a new frame: the one before it is written into the ring */
function ltpFrame(t){if(t===LTP.ft)return;if(LTP.ft>0){const k=LTP.i,a=LTP.acc;LTP.T[k]=LTP.ft;LTP.I[k]=t-LTP.ft;LTP.J[k]=LTP.js;LTP.R[k]=LTP.rnd;LTP.O[k]=LTP.outT;LTP.Q[k]=Math.min(65535,LTP.calls);
  for(let c=0;c<9;c++){LTP.P[k*9+c]=a[c];a[c]=0}LTP.i=(k+1)%LTP_N;if(LTP.n<LTP_N)LTP.n++}
 LTP.ft=t;LTP.js=0;LTP.rnd=0;LTP.outT=0;LTP.calls=0;if(LTP.mc){LTP.rq=1;LTP.mc.port2.postMessage(0)}}
try{LTP.mc=new MessageChannel();LTP.mc.port1.onmessage=()=>{if(LTP.rq){LTP.rq=0;LTP.rnd=Math.max(0,performance.now()-LTP.cbEnd)}}}catch(e){LTP.mc=null}
/* animation-frame callbacks by name: the main loop is 'frame' (its parts are timed inside it); the others go to their part */
Object.assign(LTP.cb,{vizFrame:2,mtrPv:2,dsB1Tick:0,prAll:7,prLayout:7,drawChain:4,setLoop:8,s1Loop:8,spoDraw:8,wsTick:8});
{const raf0=window.requestAnimationFrame.bind(window);
 window.requestAnimationFrame=function(cb){if(typeof cb!=='function')return raf0(cb);return raf0(function(t){ltpFrame(t);const c=LTP.cb[cb.name];LTP.inR++;ltpIn(c===undefined?8:c);const a=LTP.ts;
   try{return cb(t)}finally{ltpOut();LTP.inR--;LTP.js+=LTP.ts-a;LTP.cbEnd=LTP.ts}})}}
/* a timed copy of a function (the newest wrapper of it, so other lanes' wrappers are inside the timing). The app's names live in its own
   scope, not on window, so each one is assigned here by name. */
function ltpW(f,cat,name){if(typeof f!=='function'||f.__ltp)return f;const g=typeof cat==='function'?function(){ltpIn(cat.apply(this,arguments));try{return f.apply(this,arguments)}finally{ltpOut()}}:function(){ltpIn(cat);try{return f.apply(this,arguments)}finally{ltpOut()}};
 g.__ltp=f;LTP.wrapped.push(name);return g}
function ltpGlassR(g){if(g&&typeof g.render==='function'&&!g.render.__ltp){const r=g.render;const w=function(){ltpIn(3);try{return r.apply(this,arguments)}finally{ltpOut()}};w.__ltp=r;g.render=w}}
function ltpGlassAll(){try{ltpGlassR(GLE.g)}catch(e){}try{ltpGlassR(DVG.g)}catch(e){}try{for(const L of GLF.L)if(L)ltpGlassR(L.g)}catch(e){}}
function ltpInstall(){
 try{if(typeof drawArr==='function')drawArr=ltpW(drawArr,ph=>ph?1:0,'drawArr')}catch(e){}
 try{if(typeof drawPR==='function')drawPR=ltpW(drawPR,7,'drawPR')}catch(e){}
 try{if(typeof drawMap==='function')drawMap=ltpW(drawMap,6,'drawMap')}catch(e){}
 try{if(typeof drawMixer==='function')drawMixer=ltpW(drawMixer,5,'drawMixer')}catch(e){}
 try{if(typeof meters==='function')meters=ltpW(meters,2,'meters')}catch(e){}
 try{if(typeof trackMeters==='function')trackMeters=ltpW(trackMeters,2,'trackMeters')}catch(e){}
 try{if(typeof miniMeter==='function')miniMeter=ltpW(miniMeter,2,'miniMeter')}catch(e){}
 try{if(typeof cpuFrame==='function')cpuFrame=ltpW(cpuFrame,2,'cpuFrame')}catch(e){}
 try{if(typeof drawViz==='function')drawViz=ltpW(drawViz,4,'drawViz')}catch(e){}
 try{if(typeof drawKick==='function')drawKick=ltpW(drawKick,4,'drawKick')}catch(e){}
 try{if(typeof drawPads==='function')drawPads=ltpW(drawPads,4,'drawPads')}catch(e){}
 try{if(typeof drawIV==='function')drawIV=ltpW(drawIV,4,'drawIV')}catch(e){}
 try{if(typeof drawIBLive==='function')drawIBLive=ltpW(drawIBLive,4,'drawIBLive')}catch(e){}
 try{if(typeof drawGridBig==='function')drawGridBig=ltpW(drawGridBig,4,'drawGridBig')}catch(e){}
 try{if(typeof drawGridLink==='function')drawGridLink=ltpW(drawGridLink,4,'drawGridLink')}catch(e){}
 try{if(typeof vnWinDraw==='function')vnWinDraw=ltpW(vnWinDraw,4,'vnWinDraw')}catch(e){}
 try{if(typeof clockTick==='function')clockTick=ltpW(clockTick,1,'clockTick')}catch(e){}
 try{if(typeof patNow==='function')patNow=ltpW(patNow,1,'patNow')}catch(e){}
 try{if(typeof playGlow==='function')playGlow=ltpW(playGlow,1,'playGlow')}catch(e){}
 try{if(typeof gleFeed==='function')gleFeed=ltpW(gleFeed,3,'gleFeed')}catch(e){}
 try{if(typeof gleSync==='function')gleSync=ltpW(gleSync,3,'gleSync')}catch(e){}
 try{if(typeof glePh==='function')glePh=ltpW(glePh,3,'glePh')}catch(e){}
 try{if(typeof dvgTick==='function')dvgTick=ltpW(dvgTick,3,'dvgTick')}catch(e){}
 try{if(typeof glfRender==='function')glfRender=ltpW(glfRender,3,'glfRender')}catch(e){}
 try{if(typeof drawAtom==='function')drawAtom=ltpW(drawAtom,8,'drawAtom')}catch(e){}
 try{if(typeof hxTick==='function')hxTick=ltpW(hxTick,8,'hxTick')}catch(e){}
 /* which track a voice engine plays: synthB knows the instrument while pvState makes the engine (one assignment a note) */
 try{if(typeof synthB==='function'&&!synthB.__ltp){const f=synthB;synthB=function(c,I){const o=LTP.curI;LTP.curI=I;try{return f.apply(this,arguments)}finally{LTP.curI=o}};synthB.__ltp=f}}catch(e){}
 try{if(typeof pvState==='function'&&!pvState.__ltp){const f=pvState;pvState=function(){const st=f.apply(this,arguments);try{if(st&&LTP.curI&&!LTP.stT.has(st))LTP.stT.set(st,LTP.curI)}catch(e){}return st};pvState.__ltp=f}}catch(e){}
 ltpGlassAll();setInterval(ltpGlassAll,1000);
 try{const A=window.AudioLabGlass;if(A&&A.create&&!A.create.__ltp){const c0=A.create;A.create=function(){const g=c0.apply(this,arguments);ltpGlassR(g);return g};A.create.__ltp=c0}}catch(e){}
 try{if((PerformanceObserver.supportedEntryTypes||[]).includes('long-animation-frame'))new PerformanceObserver(l=>{for(const e of l.getEntries()){const sc=(e.scripts||[]).slice().sort((a,b)=>b.duration-a.duration).slice(0,3).map(s=>[(s.sourceFunctionName||s.invoker||s.invokerType||'script').slice(0,60),Math.round(s.duration)]);
   LTP.loaf.push({t:e.startTime,d:e.duration,b:e.blockingDuration||0,r:e.renderStart?e.startTime+e.duration-e.renderStart:0,sl:e.styleAndLayoutStart?e.startTime+e.duration-e.styleAndLayoutStart:0,sc});if(LTP.loaf.length>60)LTP.loaf.shift()}}).observe({type:'long-animation-frame'})}catch(e){}
 LTP.on=1}
setTimeout(ltpInstall,0);
/* ---- the audio thread: every worklet processor is timed (LTP_WL goes first in the worklet bundle, wlLoad) ---- */
window.LTP_WL="(()=>{const R=globalThis.registerProcessor;if(!R||globalThis.__LTP)return;const G=globalThis.__LTP={t:{},b:{},n:{}};\n"+
 "globalThis.registerProcessor=function(name,C){let K=C;try{if(C&&C.prototype&&typeof C.prototype.process==='function'){K=class extends C{constructor(o){super(o);const q=o&&o.processorOptions;this.__ltp=q&&q.__ltp||0}\n"+
 " process(I,O,P){if(!this.__ltp)return super.process(I,O,P);const a=Date.now(),r=super.process(I,O,P),d=Date.now()-a,i=this.__ltp,T=G.t;if(T[i]===undefined){T[i]=0;G.b[i]=0;G.n[i]=name}T[i]+=d;G.b[i]++;return r}}}}catch(e){K=C}return R.call(this,name,K)};\n"+
 "class LtProf extends AudioWorkletProcessor{constructor(){super();this.k=0}process(){if(++this.k>=187){this.k=0;this.port.postMessage({t:G.t,b:G.b,n:G.n});G.t={};G.b={};G.n={}}return true}}\n"+
 "R('al-lt-prof',LtProf)})();\n";
/* each live worklet node gets a number, so the audio thread's times can be tied to its track and device (offline renders get none: exports are untouched) */
try{const AW=window.AudioWorkletNode;if(AW&&!AW.__ltp){const L=class extends AW{constructor(c,n,o){let id=0;try{if(!(typeof OfflineAudioContext!=='undefined'&&c instanceof OfflineAudioContext)&&n!=='al-lt-prof'){id=++LTP.idn;o=Object.assign({},o||{});o.processorOptions=Object.assign({},o.processorOptions||{},{__ltp:id})}}catch(e){}
  super(c,n,o);if(id)LTP.ids.set(this,id)}};L.__ltp=AW;window.AudioWorkletNode=L}}catch(e){}
/* the reader on the audio thread, and the engine's numbers twice a second */
function ltpProf(){try{if(typeof ctx==='undefined'||!ctx||!ctx._wl||ctx.state==='closed')return;if(LTP.profCtx===ctx)return;LTP.profCtx=ctx;const n=new AudioWorkletNode(ctx,'al-lt-prof',{numberOfInputs:0,numberOfOutputs:1,outputChannelCount:[1]}),z=ctx.createGain();z.gain.value=0;n.connect(z);z.connect(ctx.destination);
  n.port.onmessage=e=>{LTP.snd.push({at:performance.now(),sr:ctx.sampleRate,...e.data});while(LTP.snd.length&&performance.now()-LTP.snd[0].at>21000)LTP.snd.shift()};LTP.prof=n}catch(e){}}
setInterval(()=>{ltpProf();try{const u=(()=>{try{return urNow()<0?-1:URS.total}catch(e){return -1}})();LTP.aud.push({at:performance.now(),a:CPU.aud,p:CPU.pk,dr:CPU.drop,la:CPU.late,u,v:VOICES.size,play:!!play.on});while(LTP.aud.length>50)LTP.aud.shift()}catch(e){}},500);
/* ---- the numbers ---- */
const ltpQ=(a,q)=>{if(!a.length)return 0;const s=Float64Array.from(a).sort();return s[Math.min(s.length-1,Math.max(0,Math.floor(q*(s.length-1))))]};
const ltpF=(v,d)=>v==null||!isFinite(v)?'–':(+v).toFixed(d==null?1:d);
const ltpAvg=a=>a.length?a.reduce((x,y)=>x+y,0)/a.length:0;
/* the frames between two times (performance.now() clock) */
function ltpFrames(t0,t1){const out=[];for(let j=0;j<LTP.n;j++){const k=(LTP.i-1-j+LTP_N)%LTP_N,t=LTP.T[k];if(t<t0)break;if(t<=t1)out.push(k)}return out.reverse()}
function ltpCost(){const N=20000;let a=performance.now();for(let i=0;i<N;i++)performance.now();const pn=(performance.now()-a)/N*1000;a=performance.now();for(let i=0;i<N;i++)Date.now();const dn=(performance.now()-a)/N*1000;return{pn,dn}}
function ltpName(el){try{if(!el||!el.closest)return'?';const c=el.closest('button,[role=button],a,select,input,label,[data-tab],canvas,[aria-label],[title],[id]')||el;
  let n=c.getAttribute&&(c.getAttribute('aria-label')||c.getAttribute('title'))||'';if(!n&&/^(BUTTON|A|LABEL)$/.test(c.tagName))n=(c.textContent||'').trim();if(!n&&c.dataset&&c.dataset.tab)n='tab '+c.dataset.tab;
  if(c.tagName==='INPUT'||c.tagName==='SELECT')n=(n||c.id||c.name||c.type)+' ('+(c.type||c.tagName.toLowerCase())+')';
  n=(n||'').replace(/\s+/g,' ').slice(0,48);const area=c.closest('[id]');const id=area&&area.id?'#'+area.id:'';return(n||c.tagName.toLowerCase())+(id&&('#'+c.id)!==id?' in '+id:id&&!n?' '+id:'')}catch(e){return'?'}}
function ltpSet(){const o=[],T=(k,v)=>o.push(k+' '+v);try{const pm=UI.pm||{};T('performance mode',pm.on?'on, level '+((typeof PMN!=='undefined'&&PMN[pm.st])||pm.st):'off (full effects)')}catch(e){}
 try{T('glass',(typeof gleLevel==='function'?gleLevel():GLE.lv)+(GLE.fail?' (engine failed: '+GLE.fail+')':GLE.g?' (engine on)':' (engine off)'))}catch(e){}
 try{T('frame limit',+UI.fpsCap?UI.fpsCap+' fps':'none')}catch(e){}
 try{T('savers','note cache '+(UI.noteCache!==false?'on':'off')+', sleeping tracks '+(UI.fxSleep!==false?'on':'off')+', background freeze '+(UI.bgFreeze!==false?'on':'off')+', freeze when hidden '+(UI.aoFreeze!==false?'on':'off')+', render ahead '+(UI.ltRa?'on':'off')+', fast MIDI '+(UI.ltFast===false?'off':'on'))}catch(e){}
 try{T('buffer setting',UI.buf===-1?'automatic (now '+(UI.abuf||'?')+')':UI.buf?UI.buf+' samples':'browser default')}catch(e){}
 try{T('sample rate setting',UI.sr?UI.sr/1000+' kHz':'device rate')}catch(e){}return o.join(' · ')}
function ltpSong(){const L=[];try{const P=(PJ.list||[]).find(p=>p.id===PJ.cur);let cl=0,nn=0,au=0,dv=0;const per=[];
  for(const t of S.tracks){let c=0;for(const k of t.clips||[]){c++;if(k.notes)nn+=k.notes.length;else au++}cl+=c;dv+=(t.fx||[]).length;per.push((t.fx||[]).length)}
  L.push('Song: '+(P?'"'+String(P.name).slice(0,60)+'"':'(unnamed)')+' · '+S.tracks.length+' tracks · '+cl+' clips ('+au+' audio) · '+nn+' notes · '+dv+' devices on tracks (per track: '+per.join(' ')+') · '+((S.mfx||[]).length)+' on the master · tempo '+S.bpm);
  const b=curDisp();L.push('Transport: '+(play.on?'PLAYING':'stopped')+' at bar '+(Math.floor(b/4)+1)+' (beat '+b.toFixed(2)+')'+' · loop '+(S.loop?'on, bars '+(Math.floor(loopA()/4)+1)+' to '+(Math.floor(loopB()/4)+1):'off')+' · follow '+(UI.follow?UI.followMode||'on':'off'))}catch(e){L.push('Song: (could not read: '+e.message+')')}return L}
/* "No output found": what the page knows about the output device */
function ltpOutDev(){try{const o=typeof adCur==='function'?adCur():null;if(o)return'Output device: '+o.label+(o.rate?' at '+o.rate/1000+' kHz':'')+(o.type?' ('+o.type+')':'');
  const why=!ADV.at?'the device list was not read yet (it is read when Settings > Audio opens)':!ADV.outs.length?'the browser listed no outputs':!ADV.named?'the browser hides the device names until the microphone is allowed once, so the output cannot be matched by name':'none of the '+ADV.outs.length+' listed outputs matches the one the engine uses (sinkId "'+String(ADV.cur||'default').slice(0,12)+'")';
  return'Output device: "No output found" means the page could not name the device, not that there is no sound: '+why+'. The sound goes to '+((ctx&&ctx.sinkId)?'the chosen device':'the system default output')+'.'}catch(e){return'Output device: (could not read)'}}
async function ltpSetup(){const L=[],D=window.audiolabDesktop;let dv='',pv='',si=null,mt=null;
 try{if(D&&D.version)dv=await D.version()}catch(e){}try{if(D&&D.programVersion)pv=await D.programVersion()}catch(e){}try{if(D&&D.sysInfo)si=await D.sysInfo()}catch(e){}try{if(D&&D.metrics)mt=await D.metrics()}catch(e){}
 const ua=navigator.userAgent,ch=(ua.match(/Chrome\/([\d.]+)/)||[])[1],el=(ua.match(/Electron\/([\d.]+)/)||[])[1];
 let eng='web (Web Audio in the page)';try{if(typeof NBE!=='undefined'&&NBE.on)eng='NATIVE engine (test) plays'+(NBE.info&&NBE.info.version?', alengine '+NBE.info.version:'')+(NBE.info&&NBE.info.skipped?', left out '+NBE.info.skipped.length:'');else if(typeof nbApi==='function'&&nbApi())eng+='; native engine available but off'}catch(e){}
 L.push('AudioLab '+VERSION+' ('+BUILD+') · sound engine: '+eng);
 L.push(D?'Desktop app '+(dv||'?')+(pv&&pv!==dv?' (page '+pv+')':'')+' · Electron '+(el||'?')+' · Chromium '+(ch||'?'):'Browser: '+(ch?'Chrome '+ch:ua.slice(0,80)));
 L.push('Computer: '+(si?(si.model||'')+' · '+(si.cpu||'')+' · '+(si.cores||navigator.hardwareConcurrency)+' cores · '+(si.mem?Math.round(si.mem/1073741824)+' GB':''):(/Mac/.test(navigator.platform||ua)?'Mac · ':'')+navigator.hardwareConcurrency+' cores (model not known: needs a newer desktop app)'+(navigator.deviceMemory?' · at least '+navigator.deviceMemory+' GB':'')));
 L.push('Screen: '+screen.width+'x'+screen.height+' at '+(FPS.real||FPS.hz||'?')+' Hz'+(FPS.real?' (from the system)':' (measured)')+' · window '+innerWidth+'x'+innerHeight+' css px · pixel ratio '+devicePixelRatio+' · zoom '+(typeof ZOOM!=='undefined'?ZOOM:1)+' · drawn pixels about '+Math.round(innerWidth*innerHeight*devicePixelRatio*devicePixelRatio/1e6*10)/10+' million');
 L.push('Settings: '+ltpSet());return{L,mt}}
function ltpScreen(t0,t1,hz){const L=[],K=ltpFrames(t0,t1);if(K.length<5){L.push('Screen: too few frames measured ('+K.length+').');return{L,K}}
 const iv=K.map(k=>LTP.I[k]).filter(x=>x<1000),js=K.map(k=>LTP.J[k]),rn=K.map(k=>LTP.R[k]),dur=(LTP.T[K[K.length-1]]+LTP.I[K[K.length-1]]-LTP.T[K[0]])/1000,fps=K.length/dur,bud=hz?1000/hz:0;
 const mI=ltpQ(iv,.5),mJ=ltpQ(js,.5),mR=ltpQ(rn,.5),aJ=ltpAvg(js),aR=ltpAvg(rn),aI=ltpAvg(iv);
 L.push('Frames: '+K.length+' in '+dur.toFixed(1)+' s = '+fps.toFixed(0)+' fps'+(hz?' (screen '+hz+' Hz, budget '+bud.toFixed(1)+' ms a frame)':''));
 L.push('Frame interval: median '+ltpF(mI,2)+' ms · worst 1 % '+ltpF(ltpQ(iv,.99),1)+' ms · worst '+ltpF(Math.max(...iv),1)+' ms · average '+ltpF(aI,2)+' ms');
 L.push('Page scripts in animation frames: median '+ltpF(mJ,2)+' ms · average '+ltpF(aJ,2)+' ms · worst 1 % '+ltpF(ltpQ(js,.99),1)+' ms');
 L.push('Style, layout and paint after the scripts (main thread, estimated): median '+ltpF(mR,2)+' ms · average '+ltpF(aR,2)+' ms · worst 1 % '+ltpF(ltpQ(rn,.99),1)+' ms');
 const ev=ltpAvg(K.map(k=>LTP.O[k]));if(ev>.01)L.push('Drawing called from input events (outside the frames): average '+ltpF(ev,2)+' ms a frame');
 L.push('WHERE THE FRAME GOES (page scripts, average ms a frame, share of the scripts):');const sums=new Float64Array(9);for(const k of K)for(let c=0;c<9;c++)sums[c]+=LTP.P[k*9+c];const tot=sums.reduce((a,b)=>a+b,0)||1;
 [...LTP_C.keys()].sort((a,b)=>sums[b]-sums[a]).forEach(c=>L.push('  '+LTP_C[c].padEnd(20)+ltpF(sums[c]/K.length,2).padStart(6)+' ms  '+String(Math.round(sums[c]/tot*100)).padStart(3)+' %'));
 const un=Math.max(0,aI-aJ-aR-ev);L.push('Time the page cannot see: '+ltpF(un,2)+' ms a frame (average interval '+ltpF(aI,2)+' minus scripts '+ltpF(aJ,2)+' minus style and paint '+ltpF(aR,2)+(ev>.01?' minus event drawing '+ltpF(ev,2):'')+'). This is the compositor, the GPU (glass, blur, layers) and idle waiting for the next screen refresh.');
 if(hz&&fps<hz*.85){const own=mJ+mR;L.push(own<bud*.75?'=> Below the screen rate although the page\'s own work ('+ltpF(own,1)+' ms) fits the budget ('+ltpF(bud,1)+' ms): the frames are lost after the page, in the compositor or GPU. Compare with glass at Light or Solid, a smaller window, or a frame limit; the GPU process line below shows its load.':'=> Below the screen rate and the page\'s own work ('+ltpF(own,1)+' ms) uses most of the budget ('+ltpF(bud,1)+' ms): the biggest parts above are where to start.')}
 /* long frames: over twice the screen's frame and at least 12 ms, or 25 ms */
 const lim=Math.max(12,Math.min(25,bud*2||25)),lf=K.filter(k=>LTP.I[k]>lim);L.push('Long frames (over '+lim.toFixed(0)+' ms; times from the start of the window): '+lf.length+(lf.length?', the worst 10:':''));
 lf.sort((a,b)=>LTP.I[b]-LTP.I[a]).slice(0,10).sort((a,b)=>LTP.T[a]-LTP.T[b]).forEach(k=>{let m=0;for(let c=1;c<9;c++)if(LTP.P[k*9+c]>LTP.P[k*9+m])m=c;L.push('  at '+((LTP.T[k]-t0)/1000).toFixed(2)+' s: '+ltpF(LTP.I[k],1)+' ms (scripts '+ltpF(LTP.J[k],1)+', style/paint '+ltpF(LTP.R[k],1)+', most in '+LTP_C[m]+' '+ltpF(LTP.P[k*9+m],1)+')')});
 const lo=LTP.loaf.filter(e=>e.t>=t0&&e.t<=t1);if(lo.length){L.push('Long animation frames seen by the browser (over 50 ms): '+lo.length);lo.slice(-6).forEach(e=>L.push('  at '+((e.t-t0)/1000).toFixed(2)+' s: '+Math.round(e.d)+' ms, blocking '+Math.round(e.b)+', render '+Math.round(e.r)+', style/layout '+Math.round(e.sl)+(e.sc.length?' · scripts: '+e.sc.map(s=>s[0]+' '+s[1]+' ms').join(', '):'')))}
 return{L,K}}
/* the audio thread's times per processor, tied to tracks and devices */
function ltpMapIds(){const M=new Map();const find=(x,d,seen)=>{const out=[];if(!x||typeof x!=='object'||d>2||seen.has(x))return out;seen.add(x);if(x instanceof AudioNode){const id=LTP.ids.get(x);if(id)out.push(id);return out}
  for(const k in x){let v;try{v=x[k]}catch(e){continue}if(v&&typeof v==='object'&&!(v instanceof AudioParam)&&!(ArrayBuffer.isView(v)))out.push(...find(v,d+1,seen))}return out};
 const byIn=new Map();try{for(const t of S.tracks){const N=NODES.get(t.id);if(!N)continue;byIn.set(N.in,t);for(const f of t.fx||[]){const x=N.fxm&&N.fxm.get(f.id);if(!x)continue;for(const id of find(x,0,new Set()))M.set(id,t.name+' > '+((FXDEF[f.type]&&FXDEF[f.type].name)||f.type))}
   for(const k of['ut','in','vol','pan'])for(const id of find(N[k],0,new Set()))if(!M.has(id))M.set(id,t.name+' > track utility')}}catch(e){}
 /* the instruments' voice engines are kept per destination (the track's input) */
 const WS=[typeof PVS!=='undefined'?PVS:null,typeof GVS!=='undefined'?GVS:null,typeof BBIM!=='undefined'?BBIM:null,typeof CRKM!=='undefined'?CRKM:null,typeof EMS!=='undefined'?EMS:null,typeof ORBS!=='undefined'?ORBS:null,typeof PSBM!=='undefined'?PSBM:null,typeof SBSM!=='undefined'?SBSM:null,typeof VFMS!=='undefined'?VFMS:null].filter(W=>W&&W.get);
 try{for(const W of WS){const m=W.get(ctx);if(!m)continue;for(const[key,st]of m){if(!st||!st.node)continue;const I=LTP.stT.get(st),t=(I&&ITRK.get(I))||byIn.get(key),id=LTP.ids.get(st.node);if(id&&!M.has(id))M.set(id,(t?t.name:'a track')+' > instrument'+(I&&I.preset?' ('+I.preset+')':''))}}}catch(e){}
 try{const id=LM.w&&LM.w.node&&LTP.ids.get(LM.w.node);if(id)M.set(id,'Master > loudness and load meter')}catch(e){}
 try{for(const f of S.mfx||[]){const x=typeof MFXM!=='undefined'?MFXM.get(f.id):null;if(x)for(const id of find(x,0,new Set()))M.set(id,'Master > '+((FXDEF[f.type]&&FXDEF[f.type].name)||f.type))}}catch(e){}return M}
function ltpSound(t0,t1){const L=[];const sr=ctx?ctx.sampleRate:0,rq=ctx?(ctx.renderQuantumSize||128):128,blk=sr?rq/sr*1000:0;
 const A=LTP.aud.filter(a=>a.at>=t0-250&&a.at<=t1+250),aa=A.map(a=>a.a).filter(v=>v!=null),pp=A.map(a=>a.p).filter(v=>v!=null);
 L.push('Engine: '+(!ctx?'not started':ctx.state)+(sr?' at '+sr/1000+' kHz':'')+' · voices now '+VOICES.size+' · tracks asleep '+(typeof SLP!=='undefined'?SLP.n:'?')+' of '+S.tracks.length+' · frozen '+S.tracks.filter(t=>t.frz).length);
 L.push('Engine load: average '+(aa.length?Math.round(ltpAvg(aa)*100)+' %':'not measured')+' · peak '+(pp.length?Math.round(Math.max(...pp)*100)+' %':'–')+' · highest since reset '+Math.round((CPU.pkMax||0)*100)+' %'+(blk&&aa.length?' · render time per '+rq+'-sample block about '+ltpF(ltpAvg(aa)*blk,2)+' ms of '+ltpF(blk,2)+' ms (peak '+ltpF(Math.max(...pp)*blk,2)+' ms)':''));
 const A0=A[0],A1=A[A.length-1];L.push('Problems in this time: dropouts '+(A0&&A1?A1.dr-A0.dr:'?')+' (total '+CPU.drop+') · late notes '+(A0&&A1?A1.la-A0.la:'?')+' (total '+CPU.late+') · output underruns '+(A1&&A1.u>=0?(A0.u>=0?A1.u-A0.u:'?')+' (total '+A1.u+')':'not reported by this browser'));
 const bl=ctx&&ctx.baseLatency?ctx.baseLatency*1000:0,ol=ctx&&ctx.outputLatency?ctx.outputLatency*1000:0;
 L.push('Buffer: '+(bl&&sr?Math.round(bl*sr/1000)+' samples ('+ltpF(bl,1)+' ms)':'–')+' · render blocks '+rq+' samples · look-ahead '+Math.round(laSec()*1000)+' ms · delay compensation '+(UI.pdc===false?'off':ltpF((CPU.pdc||0)*1000,1)+' ms'));
 L.push('Output latency: '+(ol?ltpF(ol,0)+' ms as the browser reports it = the engine buffer '+ltpF(bl,1)+' ms + '+ltpF(Math.max(0,ol-bl),0)+' ms from the system and the device (Core Audio buffers, the device itself; Bluetooth outputs add 150 to 250 ms; some browsers report a rough value here)':'not reported')+' · what you hear when you play a key: about '+ltpF(bl+(ol?Math.max(0,ol-bl):0)+laSec()*0,0)+' ms');
 L.push(ltpOutDev());
 /* per processor: the sum of whole milliseconds on the audio thread over the window */
 const P=LTP.snd.filter(s=>s.at>=t0&&s.at<=t1+600);if(P.length){const span=(P[P.length-1].at-(P[0].at-500))/1000,ms={},bk={},nm={};for(const s of P)for(const id in s.t){ms[id]=(ms[id]||0)+s.t[id];bk[id]=(bk[id]||0)+s.b[id];nm[id]=s.n[id]}
  const M=ltpMapIds(),ids=Object.keys(ms),tot=ids.reduce((a,i)=>a+ms[i],0);L.push('Audio thread per processor ('+ids.length+' live worklet processors, '+span.toFixed(1)+' s, all together '+ltpF(tot/span/10,1)+' % of real time; timed in whole ms, so small ones read 0):');
  const byT={};for(const i of ids){const nmT=M.get(+i);const key=nmT?nmT.split(' > ')[0]:'(not tied to a track)';byT[key]=(byT[key]||0)+ms[i]}
  ids.sort((a,b)=>ms[b]-ms[a]).slice(0,10).forEach(i=>L.push('  '+ltpF(ms[i]/span/10,2).padStart(6)+' %  '+(M.get(+i)||nm[i])+(M.get(+i)?'  ['+nm[i]+']':'')+' · '+bk[i]+' blocks'));
  if(aa.length)L.push('  The engine load ('+Math.round(ltpAvg(aa)*100)+' %) minus these processors ('+ltpF(tot/span/10,1)+' %) is the browser\'s own audio nodes (oscillators, filters, convolution, gains, the voices of the basic synths): they cannot be timed one by one.');
  L.push('Per track (its instrument, devices and utility):');Object.keys(byT).sort((a,b)=>byT[b]-byT[a]).slice(0,10).forEach(k=>L.push('  '+ltpF(byT[k]/span/10,2).padStart(6)+' %  '+k))}
 else L.push('Audio thread per processor: no numbers yet (the engine has not started, or the reader is still loading).');
 return L}
function ltpMore(mt){const L=[];try{const m=performance.memory;if(m)L.push('Memory: page heap '+Math.round(m.usedJSHeapSize/1048576)+' MB used of '+Math.round(m.totalJSHeapSize/1048576)+' MB (limit '+Math.round(m.jsHeapSizeLimit/1048576)+' MB)')}catch(e){}
 try{L.push('Page: '+document.getElementsByTagName('*').length+' elements · '+document.getElementsByTagName('canvas').length+' canvases · '+LTP.idn+' worklet nodes made since start')}catch(e){}
 if(mt&&mt.procs&&mt.procs.length)L.push('Processes (desktop app, CPU % of one core): '+mt.procs.map(p=>(p.type==='GPU'?'GPU':p.type==='Tab'||p.type==='Renderer'?'page':p.type)+(p.name&&p.type!=='GPU'?' ('+String(p.name).slice(0,24)+')':'')+' '+Math.round(p.cpu)+'%').join(' · ')+(mt.power?' · kept awake while playing':''));
 try{L.push('Watchdog: '+(WD.log.length?WD.log.slice(-8).map(l=>new Date(l.t).toLocaleTimeString()+' '+l.msg).join(' | '):'nothing repaired'))}catch(e){}
 try{const NH=typeof NB_HOOKS!=='undefined'?NB_HOOKS:window.NB_HOOKS,H=NH&&NH.report;if(typeof H==='function'){const r=H();if(r)L.push('Native engine: '+(Array.isArray(r)?r.join(' · '):typeof r==='string'?r:JSON.stringify(r).slice(0,600)))}else L.push('Native engine numbers: none yet (NB_HOOKS.report, task NB)')}catch(e){L.push('Native engine numbers: error '+e.message)}
 L.push('Scrolling and zooming measure (task GV, gvMeasure): '+(typeof gvMeasure==='function'&&window.GV_LAST?'last result: '+JSON.stringify(window.GV_LAST).slice(0,400):'not on main yet; join it here when it lands'));
 const c=ltpCost(),pf=LTP.n?ltpAvg(ltpFrames(performance.now()-10000,performance.now()).map(k=>LTP.Q[k])):0;
 L.push('Cost of this report\'s timers: about '+Math.round(pf)+' timer calls a frame x '+ltpF(c.pn*1000,0)+' ns = '+ltpF(pf*c.pn,1)+' µs a frame (the 240 Hz budget is 4167 µs); audio thread: 2 clock reads per processor per block x '+ltpF(c.dn*1000,0)+' ns. Timed functions: '+LTP.wrapped.length+'.');
 return L}
async function ltpReport(rec){const now=performance.now(),t1=rec?rec.t1:now,t0=rec?rec.t0:now-10000;const hz=FPS.real||FPS.hz||0;
 const S0=await ltpSetup(),out=[];const d=new Date();
 out.push('AUDIOLAB PERFORMANCE REPORT · '+(rec?'recording of '+((t1-t0)/1000).toFixed(0)+' s':'snapshot of the last 10 s')+' · '+d.toLocaleString()+(navigator.webdriver?' · automated run':''));
 out.push('','== SETUP',...S0.L,'','== SONG',...ltpSong());const SC=ltpScreen(t0,t1,hz);out.push('','== SCREEN',...SC.L,'','== SOUND',...ltpSound(t0,t1),'','== MEMORY, PROCESSES, REPAIRS',...ltpMore(S0.mt));
 if(rec){out.push('','== WHAT YOU DID (time from the start of the recording)');if(!rec.log.length)out.push('  (nothing)');for(const a of rec.log)out.push('  '+((a.t-t0)/1000).toFixed(2).padStart(6)+' s  '+a.s);
  out.push('','== TIMELINE (every 0.5 s: fps, frame interval median/worst, scripts, style/paint, unseen, audio load, playing, what you did)');
  for(let a=t0;a<t1-1;a+=500){const K=SC.K.filter(k=>LTP.T[k]>=a&&LTP.T[k]<a+500);const iv=K.map(k=>LTP.I[k]);const js=ltpAvg(K.map(k=>LTP.J[k])),rn=ltpAvg(K.map(k=>LTP.R[k])),ai=ltpAvg(iv);
   const au=LTP.aud.filter(x=>x.at>=a&&x.at<a+500)[0],acts=rec.log.filter(x=>x.t>=a&&x.t<a+500).map(x=>x.s.replace(/^(click|key) /,'$1:')).join('; ');
   out.push('  '+((a-t0)/1000).toFixed(1).padStart(5)+' s  '+String(K.length*2).padStart(3)+' fps  '+ltpF(ltpQ(iv,.5),1).padStart(5)+'/'+ltpF(iv.length?Math.max(...iv):0,0).padStart(3)+' ms  js '+ltpF(js,1)+'  paint '+ltpF(rn,1)+'  unseen '+ltpF(Math.max(0,ai-js-rn),1)+'  audio '+(au&&au.a!=null?Math.round(au.a*100)+'/'+Math.round((au.p||0)*100)+'%':'–')+(au?au.play?'  PLAY':'  stop':'')+(acts?'  | '+acts.slice(0,140):''))}}
 out.push('','(Numbers come from this computer. Paste the whole report into the scheduling chat.)');return out.join('\n')}
/* ---- recording: the action log runs only now ---- */
function ltpRecStart(btn){if(LTP.rec)return;let n=3;const tick=()=>{if(n>0){btn.textContent='Recording in '+n+'…';n--;setTimeout(tick,1000);return}
  const R=LTP.rec={t0:performance.now(),log:[],wl:null,on:[]},add=s=>{const l=R.log[R.log.length-1],n=performance.now();if(l&&l.s===s&&n-l.t<300)return;if(R.log.length<600)R.log.push({t:n,s})};
  const on=(ev,f,o)=>{addEventListener(ev,f,o);R.on.push([ev,f,o])};
  on('pointerdown',e=>add('click '+ltpName(e.target)+(e.button?' (button '+e.button+')':'')),{capture:true,passive:true});
  on('wheel',e=>{const z=e.ctrlKey||e.metaKey,k=(z?'zoom':Math.abs(e.deltaX)>Math.abs(e.deltaY)?'scroll sideways':'scroll')+' over '+ltpName(e.target);const w=R.wl;if(w&&w.k===k&&performance.now()-w.last<300){w.n++;w.last=performance.now();w.e.s=k+' ×'+w.n;return}add(k);R.wl={k,n:1,last:performance.now(),e:R.log[R.log.length-1]}},{capture:true,passive:true});
  on('keydown',e=>{const tg=e.target,txt=tg&&(tg.isContentEditable||/INPUT|TEXTAREA/.test(tg.tagName)&&!/checkbox|radio|range|button/.test(tg.type||''));if(txt&&!e.metaKey&&!e.ctrlKey){const l=R.log[R.log.length-1];if(l&&l.s==='typing in a text field')return;add('typing in a text field');return}
   const k=(e.metaKey?'Cmd+':'')+(e.ctrlKey?'Ctrl+':'')+(e.altKey?'Alt+':'')+(e.shiftKey&&e.key.length>1?'Shift+':'')+(e.key===' '?'Space':e.key.length===1?e.key.toUpperCase():e.key);if(e.repeat)return;add('key '+k)},{capture:true,passive:true});
  try{R.mo=new MutationObserver(ms=>{for(const m of ms){const el=m.target;if(m.type==='attributes'&&el.id&&el.id!=='cpuPop'){add((el.hidden?'closed ':'opened ')+'#'+el.id)}else if(m.type==='childList'&&m.target===document.body){for(const x of m.addedNodes)if(x.id&&x.nodeType===1&&x.id!=='ltpDlg')add('added #'+x.id);for(const x of m.removedNodes)if(x.id&&x.nodeType===1&&x.id!=='ltpDlg')add('removed #'+x.id)}}});R.mo.observe(document.body,{subtree:true,attributes:true,attributeFilter:['hidden'],childList:true})}catch(e){}
  R.pl=!!play.on;R.iv=setInterval(()=>{if(!!play.on!==R.pl){R.pl=!!play.on;add(R.pl?'PLAY started':'STOP')}const left=Math.ceil((R.t0+15000-performance.now())/1000);btn.textContent='Recording… '+Math.max(0,left)+' s';
   if(performance.now()-R.t0>=15000){clearInterval(R.iv);for(const[ev,f,o]of R.on)removeEventListener(ev,f,o);try{R.mo.disconnect()}catch(e){}R.t1=performance.now();LTP.rec=null;btn.textContent='Record 15 seconds';ltpReport(R).then(ltpShow)}},100);add(play.on?'(recording starts while playing)':'(recording starts, stopped)')};tick()}
/* ---- the report window: plain text with a Copy button ---- */
function ltpCopy(txt,b){const done=()=>{if(b){b.textContent='Copied';setTimeout(()=>{b.textContent='Copy'},1500)}};try{navigator.clipboard.writeText(txt).then(done,()=>{fb()})}catch(e){fb()}
 function fb(){const ta=document.querySelector('#ltpDlg textarea');if(ta){ta.focus();ta.select();try{document.execCommand('copy');done()}catch(e){}}}}
function ltpShow(txt){let d=document.getElementById('ltpDlg');if(!d){d=document.createElement('div');d.id='ltpDlg';d.className='lg';d.setAttribute('role','dialog');d.setAttribute('aria-label','Performance report');
  d.style.cssText='position:fixed;z-index:9600;left:50%;top:50%;transform:translate(-50%,-50%);width:min(860px,94vw);height:min(640px,86vh);display:flex;flex-direction:column;gap:8px;padding:12px;border-radius:12px;background:var(--panel,#14161c);color:var(--ink,#e8e8ea);box-shadow:0 18px 60px rgba(0,0,0,.55);border:1px solid rgba(255,255,255,.12)';
  d.innerHTML='<div style="display:flex;align-items:center;gap:8px"><b style="flex:1">Performance report</b><button type="button" id="ltpCp">Copy</button><button type="button" id="ltpX">Close</button></div><textarea readonly spellcheck="false" style="flex:1;width:100%;resize:none;font:11px/1.45 ui-monospace,Menlo,monospace;background:rgba(0,0,0,.35);color:inherit;border:1px solid rgba(255,255,255,.1);border-radius:8px;padding:8px;white-space:pre;overflow:auto"></textarea><small style="opacity:.7">Names and numbers only: no audio, no file contents, nothing you typed. Copy it and paste it into the scheduling chat.</small>';
  document.body.appendChild(d);d.querySelector('#ltpX').onclick=()=>{d.hidden=true;d.style.display='none'};d.querySelector('#ltpCp').onclick=e=>ltpCopy(d.querySelector('textarea').value,e.currentTarget);d.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();d.hidden=true;d.style.display='none'}})}
 d.hidden=false;d.style.display='flex';d.querySelector('textarea').value=txt;d.querySelector('textarea').scrollTop=0}
/* the two buttons, kept across the panel's rebuilds (its HTML is replaced whenever a value changes) */
function ltpPop(){const P=document.getElementById('cpuPop');if(!P)return;let b=LTP.bar;if(!b){b=LTP.bar=document.createElement('div');b.id='ltpBar';b.style.cssText='display:flex;gap:6px;margin:8px 0 2px;flex-wrap:wrap';
  b.innerHTML='<button type="button" id="ltpRep" title="A report of the last 10 seconds: setup, song, where each frame\'s time goes, the audio engine per track and device. Names and numbers only.">Copy report</button><button type="button" id="ltpRec" title="Counts down 3 seconds, then records 15 seconds: play the song, scroll, zoom, open the mixer. Then the report with a timeline of what you did.">Record 15 seconds</button>';
  b.querySelector('#ltpRep').onclick=e=>{e.stopPropagation();ltpReport(null).then(t=>{ltpShow(t);ltpCopy(t,document.getElementById('ltpCp'))})};b.querySelector('#ltpRec').onclick=e=>{e.stopPropagation();ltpRecStart(e.currentTarget)}}
 const rb=P.querySelector('.engb');if(b.parentNode!==P||(rb&&b.nextSibling!==rb)){if(rb)P.insertBefore(b,rb);else P.appendChild(b)}}
{const _f=cpuPopFill;cpuPopFill=function(){const r=_f.apply(this,arguments);try{ltpPop()}catch(e){}return r}}
window.LTP=LTP;window.ltpReport=ltpReport;
/* task NB fills this with the native engine's own numbers: NB_HOOKS.report = () => ['line', ...] (or a string or an object) */
if(!window.NB_HOOKS)window.NB_HOOKS={};
/* ===== end of lane J H14 ===== */
