/* v0.6xx (task FT-F39a, lane I2): MIDI clock and MIDI time code, on the controller layer (CTL). The command midi.sync (or
   FT_HOOKS.midiSync.open(), or the MIDI sync button in Controllers) opens a small window.
   Send: MIDI clock (24 a beat, Start or Song position + Continue on Play, Stop on Stop, Song position when the loop jumps back) and
   MIDI time code (quarter frames while playing, a full frame on Play, on Stop and on loop jumps; 24, 25, 29.97 drop or 30 fps; the
   song starts at 00:00:00:00 or 01:00:00:00) to the outputs picked. Messages are sent ahead with Web MIDI time stamps from the audio
   clock's output time, so they leave in step with the sound; a timing offset in ms moves them. Tempo changes and the tempo map are
   followed (clock ticks are placed on beats, time code on seconds).
   Follow: another device leads with its MIDI clock (tempo, Start, Continue, Stop, Song position) or its MIDI time code (chases the
   position, starts and stops with it). Play starts ahead by the head start and the output latency, so the sound lines up.
   Machine settings in UI.ftSync = {co:[output names], mo:[output names], so, fr, mh, ofs, ik:'off'|'clock'|'mtc', id:input name, ft, fp};
   no song data. Nothing runs while stopped; while playing the scheduler's tick sends ahead (only when an output is picked). Clock or time code from the
   device we send to is not followed (a loop). Hook FT_HOOKS.midiSync = {open, close, toggle, page(host), cfg, set, state, outs, ins}.
   NB needs: clock and time code out placed by the engine's render clock (sample exact, through the shell's MIDI in desktop/, lane J),
   and the input time stamps from the shell's MIDI. */
const FT39={el:null,host:null,o:null,pt:0,off:null,i:{ts:[],bpm:0,bt:0,arm:null,pos:0,run:false,bad:0,q:[],qn:-1,mt:null,mtT:0,mtTo:0,mtPlay:false,mtBad:0,rate:1,last:0,lastK:''},
  FR:{24:[0,24],25:[1,25],'29.97':[2,30000/1001],30:[3,30]},n:{clk:0,qf:0,ff:0,spp:0}};
function ftF39Cfg(){const d={co:[],mo:[],so:true,fr:'25',mh:0,ofs:0,ik:'off',id:'',ft:true,fp:true};const c=UI.ftSync&&typeof UI.ftSync==='object'?UI.ftSync:(UI.ftSync={});
  for(const k in d)if(c[k]==null)c[k]=Array.isArray(d[k])?[]:d[k];if(!FT39.FR[c.fr])c.fr='25';c.ofs=clamp(+c.ofs||0,-200,200);return c}
function ftF39Set(k,v){const c=ftF39Cfg();c[k]=v;try{saveUI()}catch(e){}if(play.on&&(k==='co'||k==='mo'||k==='fr'||k==='mh')){ftF39OutStop(false);ftF39OutStart()}ftF39Paint();return c}
function ftF39Outs(){const A=CTL.acc;return A?[...A.outputs.values()].filter(o=>o.state!=='disconnected'):[]}
function ftF39Ins(){return[...CTL.devs.values()]}
const ftF39Pick=(names)=>ftF39Outs().filter(o=>names.includes(o.name));
/* the follow source is one of the devices we send to: its clock may come straight back */
function ftF39Loop(){const c=ftF39Cfg();if(c.ik==='off'||!c.id)return false;const d=ftF39Ins().find(x=>x.name===c.id),b=d?d.base:ctlBase(c.id);return c.co.concat(c.mo).some(n=>ctlBase(n)===b)}
/* ---- time ---- */
/* audio time -> the moment it is heard, on the page clock; the output time stamp jitters a little, so its offset is smoothed */
function ftF39Perf(t){const ofs=ftF39Cfg().ofs||0;try{if(ctx.getOutputTimestamp){const s=ctx.getOutputTimestamp();if(s&&s.contextTime>0&&s.performanceTime>0){const raw=s.performanceTime-s.contextTime*1000;
    FT39.off=FT39.off==null||Math.abs(raw-FT39.off)>15?raw:FT39.off+(raw-FT39.off)*.05;return t*1000+FT39.off+ofs}}}catch(e){}
  return performance.now()+(t-ctx.currentTime)*1000+((ctx.outputLatency||ctx.baseLatency||0)*1000)+ofs}
function ftF39Send(outs,bytes,p){const now=performance.now();for(const o of outs){try{if(p!=null&&p>now+.5)o.send(bytes,p);else o.send(bytes)}catch(e){}}}
/* time code label <-> real seconds (29.97 is drop frame) */
function ftF39Lab(sec,fr){const R=FT39.FR[fr]||FT39.FR[25];sec=Math.max(0,sec);if(fr==='29.97'){let n=Math.floor(sec*30000/1001+1e-6);const D=Math.floor(n/17982),M=n%17982;n+=18*D+(M>=2?2*Math.floor((M-2)/1798):0);
    return{h:Math.floor(n/108000)%24,m:Math.floor(n/1800)%60,s:Math.floor(n/30)%60,f:n%30,r:R[0]}}
  const fps=R[1],n=Math.floor(sec*fps+1e-6);return{h:Math.floor(n/(fps*3600))%24,m:Math.floor(n/(fps*60))%60,s:Math.floor(n/fps)%60,f:n%fps,r:R[0]}}
function ftF39Sec(L,r){if(r===2){const tm=60*L.h+L.m,n=108000*L.h+1800*L.m+30*L.s+L.f-2*(tm-Math.floor(tm/10));return n*1001/30000}const fps=[24,25,30,30][r]||25;return L.h*3600+L.m*60+L.s+L.f/fps}
const ftF39LabS=L=>[L.h,L.m,L.s,L.f].map(x=>String(x).padStart(2,'0')).join(':');
/* ---- sending ---- */
function ftF39OutOn(){const c=ftF39Cfg();return!!(CTL.acc&&(ftF39Pick(c.co).length||ftF39Pick(c.mo).length))}
function ftF39Anchor(){return{t:play.t0,s:secOf(play.b0)}}
function ftF39Spp(b){const n=clamp(Math.floor(b*4+1e-6),0,16383);return[0xF2,n&127,n>>7]}
function ftF39Full(sec){const c=ftF39Cfg(),L=ftF39Lab(sec+(+c.mh||0)*3600,c.fr);return[0xF0,0x7F,0x7F,0x01,0x01,(L.r<<5)|L.h,L.m,L.s,L.f,0xF7]}
function ftF39OutStart(){if(!ctx||!play.on||!ftF39OutOn())return;const c=ftF39Cfg(),A=ftF39Anchor(),b0=play.b0;
  const o=FT39.o={key:[play.t0,play.b0,play.pass],co:ftF39Pick(c.co),mo:ftF39Pick(c.mo),c:null,m:null};
  if(o.co.length){const P=Math.ceil(b0*4-1e-6),b=P/4,cA={t:A.t,s:A.s},t=cA.t+secOf(b)-cA.s,p=ftF39Perf(Math.max(t-.001,ctx.currentTime));
    if(P>0){ftF39Send(o.co,ftF39Spp(b),p);FT39.n.spp++}ftF39Send(o.co,[P>0?0xFB:0xFA],p);o.c={b,A:cA,wp:null}}
  if(o.mo.length)ftF39MtcAt(o,secOf(b0),{t:A.t,s:A.s},Math.max(play.t0,ctx.currentTime));
  ftF39Run()}
/* a new run of quarter frames from song second s (a full frame first) */
function ftF39MtcAt(o,s,A,t){const c=ftF39Cfg(),R=FT39.FR[c.fr],off=(+c.mh||0)*3600,fps=R[1];ftF39Send(o.mo,ftF39Full(s),ftF39Perf(Math.max(ctx.currentTime,t)));FT39.n.ff++;
  const f0=Math.ceil((s+off)*fps-1e-6);o.m={f0,k:0,A,wp:o.m?o.m.wp:null,off,fps}}
function ftF39Run(){const o=FT39.o;if(!o||!play.on||!ctx){ftF39OutStop(false);return}
  const key=[play.t0,play.b0,play.pass],now=ctx.currentTime,hz=now+.1,LP=S.loop&&!play.past,la=loopA(),lb=loopB(),sA=secOf(la),sB=secOf(lb);
  if(key[2]!==o.key[2]){for(const x of[o.c,o.m])if(x)x.wp=null}
  else if(key[0]!==o.key[0]||key[1]!==o.key[1]){/* a tempo change (the page moved its anchor): follow it */const A=ftF39Anchor();if(o.c&&o.c.wp==null)o.c.A={t:A.t,s:A.s};
    if(o.m&&o.m.wp==null)ftF39MtcAt(o,secOf(curBeat()),{t:A.t,s:A.s},now)}
  o.key=key;
  if(o.c){const C=o.c;for(let k=0;k<400;k++){const t=C.A.t+secOf(C.b)-C.A.s;if(t>hz)break;ftF39Send(o.co,[0xF8],ftF39Perf(t));FT39.n.clk++;C.b+=1/24;
      if(LP&&C.b>=lb-1e-9&&lb>la){/* the loop jumps back: the next tick is the loop start */const tB=C.A.t+sB-C.A.s;C.A={t:tB,s:sA};C.b=la;C.wp=play.pass;
        if(ftF39Cfg().so){ftF39Send(o.co,ftF39Spp(la),ftF39Perf(Math.max(now,tB-.0005)));FT39.n.spp++}}}}
  if(o.m){let M=o.m;const R=ftF39Cfg().fr;for(let k=0;k<400;k++){const fsec=(M.f0+M.k/4)/M.fps,s=fsec-M.off,t=M.A.t+s-M.A.s;if(t>hz)break;
      if(LP&&s>=sB-1e-9&&sB>sA){const tB=M.A.t+sB-M.A.s;M.wp=play.pass;ftF39MtcAt(o,sA,{t:tB,s:sA},tB);M=o.m;M.wp=play.pass;continue}
      const pc=M.k&7,L=ftF39Lab((M.f0+2*Math.floor(M.k/8))/M.fps,R),v=[L.f&15,L.f>>4&1,L.s&15,L.s>>4&3,L.m&15,L.m>>4&3,L.h&15,(L.h>>4&1)|(L.r<<1)][pc];
      ftF39Send(o.mo,[0xF1,(pc<<4)|v],ftF39Perf(t));FT39.n.qf++;M.k++}}}
function ftF39OutStop(sendStop){const o=FT39.o;FT39.o=null;if(!sendStop)return;const c=ftF39Cfg(),co=o?o.co:ftF39Pick(c.co),mo=o?o.mo:ftF39Pick(c.mo);
  if(co.length)ftF39Send(co,[0xFC]);setTimeout(()=>{if(play.on)return;if(co.length){ftF39Send(co,ftF39Spp(pos));FT39.n.spp++}if(mo.length){ftF39Send(mo,ftF39Full(secOf(pos)));FT39.n.ff++}},0)}
/* ---- following ---- */
function ftF39Src(d){const c=ftF39Cfg();return c.ik!=='off'&&d&&d.name===c.id&&!ftF39Loop()}
function ftF39Lead(){return(PLEAD.s||.1)+(ctx?(ctx.outputLatency||ctx.baseLatency||0):0)+(ftF39Cfg().ofs||0)/1000}
/* start playing so the sound is at beat b of the leader when it comes out */
function ftF39Go(b){ensureCtx();if(play.on)stop();const lead=ftF39Lead();pos=Math.max(0,beatOf(secOf(Math.max(0,b))+lead));const ci=UI.countIn;UI.countIn=false;FT39.i.self=true;try{start()}finally{UI.countIn=ci;FT39.i.self=false}dirty=true}
function ftF39Halt(){if(play.on){pos=Math.max(0,curDisp());stop()}dirty=true}
function ftF39In(d,a,ts){const I=FT39.i,c=ftF39Cfg(),s=a[0];if(!ftF39Src(d))return;I.last=ts;
  if(c.ik==='clock'){
    if(s===0xF8){I.ts.push(ts);if(I.ts.length>49)I.ts.shift();
      if(I.arm){const b=I.arm==='start'?0:I.pos;I.arm=null;I.run=true;I.bad=0;if(c.fp)ftF39Go(b)}
      else if(I.run){I.pos+=1/24;/* once a beat: still in step with the leader? (not while our own loop runs) */
        if(c.fp&&play.on&&!S.loop&&!play.counting&&Math.abs(I.pos*24-Math.round(I.pos*24/24)*24)<1e-6){const lat=(ctx.outputLatency||ctx.baseLatency||0)+(c.ofs||0)/1000,our=beatOf(secOf(curBeat())-lat),ext=beatOf(secOf(I.pos)+(performance.now()-ts)/1000);
          if(Math.abs(our-ext)>.25){if(++I.bad>=2){I.bad=0;ftF39Go(I.pos)}}else I.bad=0}}
      if(I.ts.length>=25){const n=I.ts.length,dt=(I.ts[n-1]-I.ts[0])/(n-1);if(dt>0){const bpm=60000/(dt*24);I.bpm=bpm;
        if(c.ft&&ts-I.bt>400&&Math.abs(bpm-S.bpm)>=.6&&bpm>=40&&bpm<=240){I.bt=ts;I.ts.splice(0,n-1);setBpm(Math.round(bpm))}}}
      ftF39Soon();return}
    if(s===0xFA){I.pos=0;I.arm='start';I.ts.length=0;if(c.fp&&play.on)ftF39Halt();ftF39Soon();return}
    if(s===0xFB){I.arm='cont';ftF39Soon();return}
    if(s===0xFC){I.arm=null;I.run=false;if(c.fp)ftF39Halt();ftF39Soon();return}
    if(s===0xF2&&a.length>=3){I.pos=((a[2]<<7)|a[1])/4;if(c.fp){if(I.run&&play.on)ftF39Go(I.pos);else if(!play.on){pos=I.pos;dirty=true}}ftF39Soon();return}
    return}
  if(c.ik==='mtc'){
    if(s===0xF1&&a.length>=2){const pc=a[1]>>4&7,v=a[1]&15;if(pc===0||pc===I.qn+1){I.q[pc]=v;I.qn=pc}else{I.qn=-1;return}
      clearTimeout(I.mtTo);I.mtTo=setTimeout(ftF39MtcLost,300);
      if(pc===7){I.qn=-1;const q=I.q,r=(q[7]>>1)&3,L={f:q[0]|(q[1]&1)<<4,s:q[2]|(q[3]&3)<<4,m:q[4]|(q[5]&3)<<4,h:q[6]|(q[7]&1)<<4};I.rate=r;
        const fps=[24,25,30000/1001,30][r],sec=ftF39Sec(L,r)+1.75/fps-(+c.mh||0)*3600;ftF39Chase(sec,ts,L)}return}
    if(s===0xF0&&a.length>=10&&a[1]===0x7F&&a[3]===0x01&&a[4]===0x01){const r=(a[5]>>5)&3,L={h:a[5]&31,m:a[6],s:a[7],f:a[8]};I.rate=r;const sec=ftF39Sec(L,r)-(+c.mh||0)*3600;
      I.mt=sec;I.mtT=ts;I.lab=ftF39LabS(L);if(c.fp&&!play.on){pos=beatOf(Math.max(0,sec));dirty=true}ftF39Soon()}}}
function ftF39Chase(sec,ts,L){const I=FT39.i,c=ftF39Cfg();I.mt=sec;I.mtT=ts;I.lab=ftF39LabS(L);ftF39Soon();if(!c.fp||sec<0)return;
  if(!play.on){I.mtPlay=true;I.mtBad=0;ftF39Go(beatOf(sec));return}
  if(!I.mtPlay||play.counting)return;const our=secOf(curBeat())-(ctx.outputLatency||ctx.baseLatency||0)-(ftF39Cfg().ofs||0)/1000,ext=sec+(performance.now()-ts)/1000;
  if(Math.abs(our-ext)>.12){if(++I.mtBad>=2){I.mtBad=0;ftF39Go(beatOf(ext))}}else I.mtBad=0}
function ftF39MtcLost(){const I=FT39.i;I.qn=-1;if(I.mtPlay&&ftF39Cfg().fp){I.mtPlay=false;ftF39Halt()}I.mtPlay=false;ftF39Soon()}
/* the controller layer hands system messages here first (they never reach a profile, the loop guard or the last-message line) */
{const _m=ctlMsg;ctlMsg=function(d,data){const a=data,s=a&&a[0];
  if(s>=0xF1&&s!==0xF7&&s!==0xF0){CTL.n.in++;if(!ctlOff(d))try{ftF39In(d,a,FT39.evT||performance.now())}catch(e){console.error('Fortuan 4:2:1 MIDI sync',e)}return}
  if(s===0xF0&&a.length>=10&&a[1]===0x7F&&a[3]===0x01&&a[4]===0x01){CTL.n.in++;if(!ctlOff(d))try{ftF39In(d,a,FT39.evT||performance.now())}catch(e){}return}
  return _m.apply(this,arguments)}}
/* Web MIDI's own time stamp of each message (more exact than the moment the page sees it) */
function ftF39Hook(){for(const d of CTL.devs.values()){const i=d.inp;if(!i||d._f39)continue;d._f39=1;i.onmidimessage=ev=>{FT39.evT=ev.timeStamp||performance.now();try{ctlMsg(d,ev.data)}finally{FT39.evT=0}}}}
/* the scheduler's tick (a worker timer, so a tab in the background keeps its clock) also sends the next ticks; late ones are still sent, so no tick is lost */
{const _k=tick;tick=function(){const r=_k.apply(this,arguments);if(FT39.o)try{ftF39Run()}catch(e){console.error('Fortuan 4:2:1 MIDI sync',e)}return r}}
{const _s=ctlScan;ctlScan=function(){const r=_s.apply(this,arguments);try{ftF39Hook()}catch(e){}return r}}
{const _s=start;start=function(){const r=_s.apply(this,arguments);try{ftF39OutStart();if(!FT39.i.self)FT39.i.mtPlay=false}catch(e){console.error('Fortuan 4:2:1 MIDI sync',e)}return r}}
{const _t=stop;stop=function(){const was=play.on,r=_t.apply(this,arguments);try{if(was&&(FT39.o||ftF39OutOn()))ftF39OutStop(true)}catch(e){}return r}}
/* ---- the window ---- */
function ftF39Css(){if(document.getElementById('ft39css'))return;const st=document.createElement('style');st.id='ft39css';st.textContent=`
.ft39{position:fixed;z-index:45;left:50%;top:12vh;transform:translateX(-50%);width:560px;max-width:96vw;max-height:80vh;display:flex;flex-direction:column;background:var(--tm-panel,#121216);border:1px solid var(--tm-line,rgba(255,255,255,.13));border-radius:12px;box-shadow:0 24px 70px rgba(0,0,0,.6);color:var(--tm-ink,#ececf1);font:400 12px Inter,system-ui,sans-serif}
.ft39[hidden]{display:none}.ft39:focus{outline:none}.ft39h{display:flex;align-items:center;gap:8px;padding:8px 12px;border-bottom:1px solid var(--tm-line,rgba(255,255,255,.08));cursor:move;touch-action:none}.ft39h b{font-size:13px;font-weight:600}.ft39h small{color:var(--tm-mut,#9f9fab);flex:1}
.ft39 button{min-height:24px;padding:0 10px;border-radius:6px;border:1px solid var(--tm-line,rgba(255,255,255,.14));background:transparent;color:inherit;font:inherit;cursor:pointer}
.ft39 select,.ft39 input[type=number]{background:var(--tm-panel2,#18181d);color:var(--tm-ink,#ececf1);border:1px solid var(--tm-line,#25252c);border-radius:6px;font:inherit;font-size:11.5px;min-height:24px;box-sizing:border-box}
.ft39p{overflow:auto;padding:8px 12px 10px;display:flex;flex-direction:column;gap:7px;min-width:0}.ft39p h4{margin:6px 0 0;font:600 11px Inter,system-ui,sans-serif;text-transform:uppercase;letter-spacing:.06em;color:var(--tm-mut,#9f9fab)}
.ft39p .r{display:flex;gap:10px;flex-wrap:wrap;align-items:center}.ft39p label{display:flex;gap:5px;align-items:center}.ft39p .none{color:var(--tm-mut,#9f9fab)}.ft39p input[type=number]{width:64px;padding:0 4px}
.ft39p .st{padding:5px 8px;border-radius:6px;border:1px solid var(--tm-line,rgba(255,255,255,.08));font-variant-numeric:tabular-nums;color:var(--tm-mut,#9f9fab);min-height:16px}.ft39p .st.on{color:var(--tm-ink,#ececf1)}.ft39p .w{color:var(--tm-bad,#ff7b72)}`;document.head.appendChild(st)}
function ftF39State(){const c=ftF39Cfg(),I=FT39.i,now=performance.now(),live=I.last&&now-I.last<1500;let t='';
  if(c.ik==='off')t='Not following: Fortuan 4:2:1 leads.';else if(ftF39Loop())t='Paused: you send to the same device you follow, so its messages may come straight back.';
  else if(!ftF39Ins().some(d=>d.name===c.id))t=c.id+' is not connected.';
  else if(c.ik==='clock')t=live?'Receiving clock'+(I.bpm?': '+I.bpm.toFixed(2)+' BPM':'')+(I.run?', playing':', stopped'):'Waiting for clock from '+c.id+'.';
  else t=live&&I.lab?'Receiving time code '+I.lab+' at '+['24','25','29.97 drop','30'][I.rate]+' fps'+(I.mtPlay?', playing':''):'Waiting for time code from '+c.id+'.';
  return{text:t,live:!!live,bpm:I.bpm,run:I.run,lab:I.lab||'',sending:!!FT39.o,n:Object.assign({},FT39.n)}}
function ftF39Html(){const c=ftF39Cfg(),outs=ftF39Outs(),ins=ftF39Ins(),e=esc,st=ftF39State();
  const ck=(k,o)=>`<label title="${k==='co'?'Send MIDI clock (24 a beat), Start, Continue, Stop and song position':'Send MIDI time code (quarter frames while playing)'} to ${e(o.name)}"><input type="checkbox" data-k="${k}" data-n="${e(o.name)}"${c[k].includes(o.name)?' checked':''}>${e(o.name)}</label>`;
  const none=`<span class="none">${CTL.acc?'No MIDI output is connected.':'MIDI is not on yet.'}</span>${CTL.acc?'':' <button data-k="find" title="Ask for your MIDI devices">Find MIDI devices</button>'}`;
  let sel=`<option value="off"${c.ik==='off'?' selected':''}>Off (Fortuan 4:2:1 leads)</option>`;
  const names=new Set(ins.map(d=>d.name));if(c.id&&c.ik!=='off')names.add(c.id);
  for(const n of names)for(const k of['clock','mtc'])sel+=`<option value="${k}|${e(n)}"${c.ik===k&&c.id===n?' selected':''}>${k==='clock'?'MIDI clock':'MIDI time code'} from ${e(n)}</option>`;
  return`<h4>Send MIDI clock</h4><div class="r">${outs.length?outs.map(o=>ck('co',o)).join(''):none}</div>
<div class="r"><label title="When the loop jumps back, also send the song position, so drum machines and sequencers jump with it"><input type="checkbox" data-k="so"${c.so?' checked':''}>Send the song position when the loop jumps back</label></div>
<h4>Send MIDI time code</h4><div class="r">${outs.length?outs.map(o=>ck('mo',o)).join(''):none}</div>
<div class="r"><label title="Frames per second of the time code">Frame rate <select data-k="fr">${['24','25','29.97','30'].map(f=>`<option value="${f}"${c.fr===f?' selected':''}>${f==='29.97'?'29.97 drop frame':f+' fps'}</option>`).join('')}</select></label>
<label title="The time code at bar 1 of the song">Song starts at <select data-k="mh"><option value="0"${+c.mh?'':' selected'}>00:00:00:00</option><option value="1"${+c.mh===1?' selected':''}>01:00:00:00</option></select></label>
<label title="Moves the clock and the time code you send, and the start when you follow, in milliseconds: above 0 later, below 0 earlier">Timing offset <input type="number" data-k="ofs" min="-200" max="200" step="1" value="${c.ofs}"> ms</label></div>
<h4>Follow another device</h4><div class="r"><select data-k="src" title="Another device leads: Fortuan 4:2:1 follows its MIDI clock or its MIDI time code">${sel}</select></div>
<div class="r"><label title="Take the tempo from the clock (whole BPM)"><input type="checkbox" data-k="ft"${c.ft?' checked':''}${c.ik==='clock'?'':' disabled'}>Tempo</label><label title="Start, stop and move the play head with the device"><input type="checkbox" data-k="fp"${c.fp?' checked':''}>Start, stop and position</label></div>
<div class="st${st.live?' on':''}${/Paused|not connected/.test(st.text)?' w':''}" data-a="st">${e(st.text)}</div>`}
function ftF39Bind(host){if(host._f39)return;host._f39=1;
  host.addEventListener('change',ev=>{const x=ev.target.closest('[data-k]');if(!x)return;const k=x.dataset.k,c=ftF39Cfg();
    if(k==='co'||k==='mo'){const L=c[k].filter(n=>n!==x.dataset.n);if(x.checked)L.push(x.dataset.n);ftF39Set(k,L)}
    else if(k==='so'||k==='ft'||k==='fp')ftF39Set(k,x.checked);else if(k==='fr')ftF39Set('fr',x.value);else if(k==='mh')ftF39Set('mh',+x.value);
    else if(k==='ofs'){const v=parseFloat(x.value);ftF39Set('ofs',Number.isFinite(v)?clamp(Math.round(v),-200,200):0)}
    else if(k==='src'){const[ik,...n]=String(x.value).split('|');Object.assign(FT39.i,{ts:[],bpm:0,arm:null,run:false,qn:-1,mt:null,lab:'',last:0,mtPlay:false});c.id=ik==='off'?c.id:n.join('|');ftF39Set('ik',ik)}});
  host.addEventListener('click',ev=>{const x=ev.target.closest('[data-k="find"]');if(x){ctlStart();setTimeout(ftF39Paint,400)}})}
function ftF39Page(host){ftF39Css();ctlStart();const p=document.createElement('div');p.className='ft39p';host.appendChild(p);FT39.host=p;ftF39Bind(p);ftF39Paint();return p}
function ftF39Build(){if(FT39.el)return FT39.el;ftF39Css();const el=document.createElement('div');el.className='ft39';el.hidden=true;el.setAttribute('role','dialog');el.setAttribute('aria-label','MIDI clock and time code');el.tabIndex=-1;
  el.innerHTML=`<div class="ft39h"><b>MIDI clock and time code</b><small>Fortuan 4:2:1 leads, or follows another device</small><button data-a="x" title="Close (Esc)" aria-label="Close">✕</button></div><div class="ft39p" data-a="p"></div>`;
  document.body.appendChild(el);FT39.el=el;const p=el.querySelector('[data-a="p"]');ftF39Bind(p);
  el.querySelector('[data-a="x"]').onclick=()=>ftF39Close();el.addEventListener('keydown',e=>{if(e.key==='Escape'){e.stopPropagation();ftF39Close()}});
  const h=el.querySelector('.ft39h');let mv=null;h.addEventListener('pointerdown',e=>{if(e.target.closest('button'))return;const r=el.getBoundingClientRect(),z=ZOOM||1;el.style.transform='none';el.style.left=r.left/z+'px';el.style.top=r.top/z+'px';mv={x:e.clientX/z-r.left/z,y:e.clientY/z-r.top/z};h.setPointerCapture(e.pointerId)});
  h.addEventListener('pointermove',e=>{if(!mv)return;const z=ZOOM||1;el.style.left=Math.max(0,e.clientX/z-mv.x)+'px';el.style.top=Math.max(0,e.clientY/z-mv.y)+'px'});h.addEventListener('pointerup',()=>{mv=null});return el}
function ftF39Open(){ctlStart();const el=ftF39Build();el.hidden=false;FT39.host=el.querySelector('[data-a="p"]');ftF39Paint();try{el.focus({preventScroll:true})}catch(e){}return true}
function ftF39Close(){if(FT39.el)FT39.el.hidden=true}
function ftF39Toggle(){if(FT39.el&&!FT39.el.hidden)ftF39Close();else ftF39Open()}
function ftF39Paint(){const p=FT39.host;if(!p||!p.isConnected||p.closest('[hidden]'))return;const a=document.activeElement;if(a&&p.contains(a)&&/INPUT|SELECT/.test(a.tagName)&&a.dataset.k==='ofs')return;p.innerHTML=ftF39Html()}
/* the status line follows incoming messages, at most 4 times a second and only while the window is open */
function ftF39Soon(){const p=FT39.host;if(!p||!p.isConnected||FT39.pt)return;FT39.pt=setTimeout(()=>{FT39.pt=0;const s=p.querySelector('[data-a="st"]');if(!s||p.closest('[hidden]'))return;const st=ftF39State();s.textContent=st.text;s.classList.toggle('on',st.live)},250)}
{const _p=ctlPagePaint;ctlPagePaint=function(){const r=_p.apply(this,arguments);try{const b=CTL.host;if(b&&b.isConnected&&!b.querySelector('[data-f39]')){const bar=b.querySelector('.cmbar,.cbar');if(bar){const x=document.createElement('button');x.dataset.f39=1;x.textContent='MIDI sync…';x.title='MIDI clock and time code: send them to other devices, or follow another device';x.onclick=()=>ftF39Open();bar.appendChild(x)}}}catch(e){}
  try{ftF39Paint()}catch(e){}return r}}
FT_HOOKS.midiSync={open:ftF39Open,close:ftF39Close,toggle:ftF39Toggle,page:ftF39Page,cfg:ftF39Cfg,set:ftF39Set,state:ftF39State,outs:()=>ftF39Outs().map(o=>o.name),ins:()=>ftF39Ins().map(d=>d.name),label:ftF39Lab,seconds:ftF39Sec};
