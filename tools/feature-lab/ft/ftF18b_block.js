/* v0.339 (task FT-F18b): Kick and bass lab, part 2 (starred card F18, with AE3's X15 kick and bass lock).
   - A new effect, Phase Rotate (Stereo & utility): one native all-pass filter (BiquadFilterNode 'allpass', Q 0.5) placed so the sound is
     delayed in phase by Shift degrees at the Reference frequency (the kick's note), level unchanged at every frequency. Field p = {deg, hz}.
   - In the lab, under part 1's row: one-click fixes, each one undo step, then the lab measures again:
     "Rotate the bass N°" (the best shift for the low band while the kick sounds, searched on the bar's low-passed renders with the same filter),
     "Shorten the kick to N ms" (the Kick designer's Length, or the drum pad's Decay, so the tail ends before the next bass note),
     "Lock the bass to the kick" (X15: a Volume Shaper on the bass, started by the kick's notes, only the lows under 120 Hz duck for the kick's life).
   Nothing per frame; the search runs once per measurement on the cached renders. Exports change only where the new device is used. */
const FTROT_Q=.5;
/* the all-pass centre that gives a phase lag of deg at hz (analog prototype; the digital filter is within a fraction of a degree in the bass) */
function ftRotF0(deg,hz,sr){const d=clamp(+deg||0,0,355),f=clamp(+hz||50,10,1000),nyq=(sr||48000)*.45;if(d<.5)return nyq;const psi=d/2*Math.PI/180,ph=r=>Math.atan2(r/FTROT_Q,1-r*r);
  let lo=-9,hi=9;for(let i=0;i<60;i++){const m=(lo+hi)/2;if(ph(Math.exp(m))<psi)lo=m;else hi=m}return clamp(f/Math.exp((lo+hi)/2),1,nyq)}
/* the same filter in code (the Web Audio all-pass biquad), for the search */
function ftRotRun(x,f0,sr){const w0=2*Math.PI*f0/sr,al=Math.sin(w0)/(2*FTROT_Q),c=Math.cos(w0),a0=1+al,b0=(1-al)/a0,b1=-2*c/a0,b2=1,a1=b1,a2=b0,y=new Float32Array(x.length);
  let x1=0,x2=0,y1=0,y2=0;for(let i=0;i<x.length;i++){const v=x[i],o=b0*v+b1*x1+b2*x2-a1*y1-a2*y2;x2=x1;x1=v;y2=y1;y1=o;y[i]=o}return y}
ND('ftrot',{name:'Phase Rotate',vw:300,grp:['Stereo & utility','#8fb7ff'],desc:'Shifts the phase of the sound at one frequency without changing its level: line the bass up with the kick so the low end adds up instead of cancelling',
  hint:'Turn Shift to move the bass against the kick at the Reference frequency. The Kick and bass lab finds the best Shift for you.',
  logo:['#8fb7ff','#3ecf8e','<path d="M4 24c5-14 11-14 16 0s11 14 16 0" stroke-width="2.4"/><path d="M12 24c5-14 11-14 16 0s11 14 16 0" stroke-width="2" opacity=".5"/>','PHASE'],
  p:{deg:[0,355,0,'°'],hz:[20,250,50,'Hz']},dial:['deg','hz'],lab:{deg:'Shift',hz:'Reference'},
  node:c=>{const i=c.createGain(),o=c.createGain(),b=c.createBiquadFilter();b.type='allpass';b.Q.value=FTROT_Q;b.frequency.value=c.sampleRate*.45;i.connect(b);b.connect(o);
    return{in:i,out:o,set(p){const f0=ftRotF0(p.deg,p.hz,c.sampleRate);if(c instanceof OfflineAudioContext||!(c.currentTime>0))b.frequency.value=f0;else b.frequency.setTargetAtTime(f0,c.currentTime,.03)}}},
  draw:(g,w,h,f)=>{const p=f.p,L=lkT(),x0=8,x1=w-8,T=18,B=h-14,lf=Math.log(20),hf=Math.log(1000),X=q=>x0+(Math.log(q)-lf)/(hf-lf)*(x1-x0),Y=d=>T+d/360*(B-T),sr=(ctx&&ctx.sampleRate)||48000,f0=ftRotF0(p.deg,p.hz,sr);vbg(g,w,h);
    for(const q of[20,50,100,200,500,1000]){const x=Math.round(X(q))+.5;g.fillStyle=L.gMin;g.fillRect(x,T,1,B-T);txt(g,q>=1000?'1k':String(q),x+2,B+10,L.mut,8)}
    for(const d of[0,90,180,270,360]){g.fillStyle=d%180?L.gMin:L.gMid;g.fillRect(x0,Math.round(Y(d))+.5,x1-x0,1)}
    g.beginPath();for(let k=0;k<=160;k++){const q=Math.exp(lf+(hf-lf)*k/160),r=q/f0,d=2*Math.atan2(r/FTROT_Q,1-r*r)*180/Math.PI,x=X(q),y=Y(d);k?g.lineTo(x,y):g.moveTo(x,y)}g.strokeStyle='#8fb7ff';g.lineWidth=1.6;g.stroke();
    const xr=X(clamp(+p.hz||50,20,1000)),yr=Y(clamp(+p.deg||0,0,355));g.fillStyle='#fff';g.beginPath();g.arc(xr,yr,3.5,0,7);g.fill();
    txt(g,'PHASE',x0,T-6,'#8fb7ff',9);txt(g,`${Math.round(+p.deg||0)}° later at ${Math.round(+p.hz||50)} Hz, level unchanged`,x0+40,T-6,L.mut,9)}});
FTKB.best=new Map();
/* the best extra shift (0 to 355, 5 degree steps) for the low band while the kick sounds; on the cached low-passed renders */
async function ftKbBest(r,c){if(!c||!c.life||c.life.r==null)return null;const ck=c.key;if(FTKB.best.has(ck))return FTKB.best.get(ck);let B=FTKB.buf&&FTKB.buf.key===ck?FTKB.buf:null;
  if(!B){const k=await ftKbCorr(r,{keep:true});if(!k||!k.k)return null;B={k:k.k,b:k.b,lives:k.lives,sr:k.sr}}
  const hz=r.kick.endHz,sr=B.sr;let best={deg:0,r:c.life.r,db:c.life.db};
  for(let d=5;d<360;d+=5){const y=ftRotRun(B.b,ftRotF0(d,hz,sr),sr),q=ftKbCorrOf(B.k,y,B.lives);if(q.r!=null&&q.r>best.r+1e-9)best={deg:d,r:q.r,db:q.db}}
  const res={deg:best.deg,r:best.r,db:best.db,r0:c.life.r,hz};FTKB.best.set(ck,res);if(FTKB.best.size>16)FTKB.best.delete(FTKB.best.keys().next().value);return res}
const ftKbRotDev=t=>t&&(t.fx||[]).find(f=>f.type==='ftrot');
const ftKbLockDev=(t,kid)=>t&&(t.fx||[]).find(f=>f.type==='ftvs'&&f.p&&f.p.trig==='note'&&f.p.src===kid);
/* the shortest the kick may get, and the new length that ends 10 ms before the first bass note after a hit */
function ftKbTailTarget(r,ov){if(!r||!r.kick||!r.kick.exact||!ov||!(ov.cut>0)||ov.held)return null;const t=trkById(r.kick.id),I=t&&t.inst;if(!I)return null;
  const life=r.kick.lifeMs,ms=Math.max(60,Math.round(life-ov.cut-10));if(ms>=life-5)return null;
  if(I.preset==='kick')return{ms,what:'the Kick designer\'s Length',apply:()=>{I.len=ms/1000}};
  if(I.preset==='drums'&&r.kick.pad!=null&&I.pads[r.kick.pad]){const pd=I.pads[r.kick.pad],d0=pd.dec||1;return{ms,what:`the Decay of the drum pad "${pd.name||'Kick'}"`,apply:()=>{pd.dec=+(d0*ms/life).toFixed(4)}}}
  return null}
function ftKbFix(fn,msg){pushUndo();fn();try{if(typeof KCACHE!=='undefined')KCACHE.clear()}catch(_){}changed(true);toast(msg+' Undo puts it back. Measuring again…');NI_HOOKS.kickBassView.refresh()}
function ftKbRotate(r,b){const t=trkById(r.bass.id);if(!t)return;const cur=ftKbRotDev(t),deg=((cur?+cur.p.deg||0:0)+b.deg)%360,hz=+r.kick.endHz.toFixed(1);
  ftKbFix(()=>{let f=cur;if(!f){f=mkFx('ftrot');t.fx.push(f)}f.on=true;f.p.deg=Math.min(355,Math.round(deg/5)*5);f.p.hz=clamp(hz,20,250)},`Phase Rotate on ${t.name}: ${Math.min(355,Math.round(deg/5)*5)}° at ${hz} Hz.`)}
function ftKbLock(r){const t=trkById(r.bass.id),k=trkById(r.kick.id);if(!t||!k)return;const beatMs=60000/S.bpm,xe=clamp(+(r.kick.lifeMs/beatMs).toFixed(4),.1,.95);
  ftKbFix(()=>{const f=mkFx('ftvs');Object.assign(f.p,{cyc:'1/4',depth:100,soft:1,phase:0,smooth:false,snap:'0',pts:[{x:0,y:0,c:-.35},{x:xe,y:1,c:0},{x:1,y:1,c:0}],
      trig:'note',src:k.id,bnd:2,x1:120,bs:'10'});if(r.kick.pad!=null)f.p.nf=36+r.kick.pad;delete f.p.pre;t.fx.push(f);try{ftVsNorm(f)}catch(_){}},
    `${t.name} now ducks under 120 Hz on every ${k.name} note, for the kick's ${Math.round(r.kick.lifeMs)} ms (a Volume Shaper at the end of its devices).`)}
const FTKB_TIP2={rot:'Adds a Phase Rotate at the end of the bass\'s devices (or changes the one there), set to the shift that makes the kick and the bass add up best under 120 Hz while the kick sounds. One undo step.',
  tail:'Makes the kick shorter so its tail ends before the next bass note: less mud where the two ring together. One undo step.',
  lock:'Adds a Volume Shaper to the bass, started by every kick note: only the lows under 120 Hz duck for as long as the kick rings, the rest of the bass stays. One undo step.'};
function ftKbFixRow(r,el){FTKB.fixEl=el;if(!r||!r.kick||!r.bass||r.bass.id==null||r.empty||r.busy||r.stale||r.error){el.hidden=true;return}
  el.className='nifix ftkbfx';const ov=FTKB.last&&FTKB.last.r===r?FTKB.last.ov:ftKbOverlap(r),tt=ftKbTailTarget(r,ov),bt=trkById(r.bass.id),lk=ftKbLockDev(bt,r.kick.id);let h='';
  h+=`<button data-fk="rot" hidden title="${esc(FTKB_TIP2.rot)}"></button>`;
  if(tt)h+=`<button data-fk="tail" title="${esc(FTKB_TIP2.tail)} Sets ${esc(tt.what)}.">Shorten the kick to ${tt.ms} ms</button>`;
  if(!lk)h+=`<button data-fk="lock" title="${esc(FTKB_TIP2.lock)}">Lock the bass to the kick</button>`;
  el.innerHTML=h;el.hidden=!h.includes('data-fk="tail"')&&!h.includes('data-fk="lock"');
  const q=k=>el.querySelector(`[data-fk="${k}"]`);if(q('tail'))q('tail').onclick=()=>ftKbFix(tt.apply,`The kick is ${tt.ms} ms long now.`);if(q('lock'))q('lock').onclick=()=>ftKbLock(r)}
/* called by part 1's row once the low band is measured */
FTKB.onC=async(r,c)=>{const el=FTKB.fixEl;if(!el||!el.isConnected||!c||c.busy||c.stale||c.error)return;const tok=FTKB.tok;const b=await ftKbBest(r,c);if(tok!==FTKB.tok||!el.isConnected)return;FTKB.last.best=b;
  const btn=el.querySelector('[data-fk="rot"]');if(!btn||!b)return;if(b.deg>0&&b.r-b.r0>=.15&&b.r0<.3){btn.hidden=false;el.hidden=false;
    btn.textContent=`Rotate the bass ${b.deg}°`;btn.title=FTKB_TIP2.rot+` Low band ${ftKbSg(b.r0)} now, ${ftKbSg(b.r)} after (${ftKbDb(b.db)} when they add up).`;btn.onclick=()=>ftKbRotate(r,b)}};
if(window.NI_HOOKS&&NI_HOOKS.kickBassView)NI_HOOKS.kickBassView.addRow(ftKbFixRow);
Object.assign(FT_HOOKS.kickBassLab,{best:ftKbBest,rotF0:ftRotF0,rotRun:ftRotRun,tailTarget:ftKbTailTarget});
