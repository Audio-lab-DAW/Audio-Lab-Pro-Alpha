/* v0.585 (task FT-F14b): MPE input and MIDI export of per-note slides and pressure.
   MPE on (command "MPE input", or a controller that sends the MPE zone message): notes on channels 2 to 16 carry their own pitch bend (range 48 semitones unless the controller sets it) and channel pressure.
   The held voice follows both while you play (oscillator voices; worklet voices play pressure only), and a recorded note keeps the gesture as note.nex (ps pitch path, pp pressure path).
   Export: a track with such notes writes each note on its own member channel with pitch bend and channel pressure, plus the MPE zone and range set-up. Plain tracks export as before. */
const FTMP={rpn:{},ch:{},rng:{},last:null,n:0};
const ftmpOn=()=>!!(UI&&UI.ftMpe);
function ftmpSet(on,auto){const was=ftmpOn();UI.ftMpe=on?1:0;if(was!==!!on){try{saveUI()}catch(e){}toast(on?(auto?'Your controller asked for MPE: ':'')+'MPE input is on. Every finger bends and presses its own note (channels 2 to 16).':'MPE input is off.')}return ftmpOn()}
function ftmpRange(ch){return FTMP.rng[ch]!=null?FTMP.rng[ch]:(ch===0?2:48)}
function ftmpVoices(L){const o=[];for(const h of LIVEK)if(h.p===L.p&&L.hs.some(x=>x.t===h.t))o.push(h);return o}
function ftmpPitch(L,st){const now=ctx.currentTime;for(const h of ftmpVoices(L))for(const s of h.L||[]){if(!s||!s.detune||typeof s.detune.setTargetAtTime!=='function')continue;if(s._ftb==null)s._ftb=s.detune.value;s.detune.setTargetAtTime(s._ftb+st*100,now,.012)}}
function ftmpPress(L,q){const now=ctx.currentTime;for(const h of ftmpVoices(L))if(h.g&&h.g.gain)h.g.gain.setTargetAtTime(q*q,now,.012)}
function ftmpThin(P,eps){const o=[];let lt=-1,lv=null;for(let i=0;i<P.length;i++){const[t,v]=P[i];if(i===P.length-1||lv===null||(Math.abs(v-lv)>=eps&&t-lt>=.01)){o.push([ftxR(t),ftxR(v)]);lt=t;lv=v}}
  if(o.length>40){const r=[];for(let i=0;i<40;i++)r.push(o[Math.round(i*(o.length-1)/39)]);return r}return o}
function ftmpNex(m){const tot=Math.max(30,performance.now()-m.t0),nx={},nt=P=>P.map(([t,v])=>[Math.max(0,Math.min(1,t/tot)),v]);
  if(m.pb.length){const P=nt(m.pb).map(([t,v])=>[t,Math.max(-48,Math.min(48,v))]);if(P[0][0]>.02)P.unshift([0,0]);if(P.some(q=>Math.abs(q[1])>=.05))nx.ps=ftmpThin(P,.05)}
  if(m.pr.length){const P=nt(m.pr).map(([t,v])=>[t,Math.max(0,Math.min(1,v))]);if(P[0][0]>.02)P.unshift([0,P[0][1]]);nx.pp=ftmpThin(P,.02)}
  return nx.ps||nx.pp?nx:null}
function ftmpMsg(d,a){const c=a[0]&0xf0,ch=a[0]&15;
  if(c===0xB0){const R=FTMP.rpn[ch]||(FTMP.rpn[ch]={});if(a[1]===101)R.m=a[2];else if(a[1]===100)R.l=a[2];else if(a[1]===6&&R.m===0){if(R.l===0)FTMP.rng[ch]=a[2];else if(R.l===6&&(ch===0||ch===15))ftmpSet(a[2]>0,true)}return false}
  if(!ftmpOn()||ch===0)return false;
  if(c===0x90&&a[2]>0){FTMP.ch[ch]={p:a[1],k:'m'+a[1],t0:performance.now(),pb:[],pr:[]};return false}
  if(c===0xE0||c===0xD0||c===0xA0){const m=FTMP.ch[ch];if(!m)return true;const t=performance.now()-m.t0,L=LIVE.get(m.k);
    if(c===0xE0){const st=(((a[2]<<7)|a[1])-8192)/8192*ftmpRange(ch);m.pb.push([t,st]);if(L)try{ftmpPitch(L,st)}catch(e){}}
    else{const q=(c===0xD0?a[1]:a[2])/127;m.pr.push([t,q]);if(L)try{ftmpPress(L,q)}catch(e){}}return true}
  return false}
{const G=CTL.profs.find(x=>x.id==='generic');if(G){const _m=G.msg;G.msg=function(d,a){if(a[0]<0xF0){let h=false;try{h=ftmpMsg(d,a)}catch(e){}if(h)return}
  const r=_m.apply(this,arguments);if(a[0]<0xF0&&(a[0]&0xf0)===0x90&&a[2]>0&&ftmpOn()&&(a[0]&15)>0){const m=FTMP.ch[a[0]&15],L=m&&LIVE.get(m.k);if(L)L.mpe=m}return r}}}
{const _no=noteOff;noteOff=function(key){const L=LIVE.get(key),m=L&&L.mpe;_no.apply(this,arguments);if(!m||LIVE.has(key))return;
  try{const nx=ftmpNex(m);FTMP.last=nx;FTMP.n++;if(nx&&REC.on&&L.b!=null&&play.on)for(const x of L.hs){const arr=REC.notes.get(x.t.id),n=arr&&arr[arr.length-1];if(n&&n.p===L.p&&n.s===L.b)n.nex=JSON.parse(JSON.stringify(nx))}}catch(e){}}}
/* export: MPE zone and range set-up, then one member channel per note */
function ftmpHead(ev){const rp=(c,l,v)=>[[0,-1,[0xB0|c,101,0]],[0,-1,[0xB0|c,100,l]],[0,-1,[0xB0|c,6,v]],[0,-1,[0xB0|c,38,0]]];ev.push(...rp(0,6,15));for(let c=1;c<=15;c++)ev.push(...rp(c,0,48))}
function ftmpNote(ev,n,a,z,mc,PPQ){const ch=1+(mc[0]++%15),len=z-a,pb=st=>{const v=Math.max(0,Math.min(16383,Math.round(8192+st/48*8192)));return[0xE0|ch,v&127,v>>7&127]},ps=n.nex&&n.nex.ps,pp=n.nex&&n.nex.pp;
  ev.push([a,.5,[0xE0|ch,0,64]]);if(pp&&pp.length)ev.push([a,.55,[0xD0|ch,Math.max(0,Math.min(127,Math.round(ftxAt(pp,0,1)*127)))]]);
  ev.push([a,1,[0x90|ch,n.p&127,Math.max(1,Math.min(127,Math.round(n.v*127)))]],[z,0,[0x80|ch,n.p&127,0]]);
  if(ps)for(const[t,st]of ps){const k=a+Math.round(Math.max(0,Math.min(1,t))*len);ev.push([k,k===a?.6:2,pb(st)])}
  if(pp)for(const[t,q]of pp){const k=a+Math.round(Math.max(0,Math.min(1,t))*len);if(k>a)ev.push([k,2,[0xD0|ch,Math.max(0,Math.min(127,Math.round(q*127)))]])}
  if(ps||pp)ev.push([z,.1,[0xE0|ch,0,64]])}
FT_HOOKS.mpe={on:ftmpOn,set:ftmpSet,nex:ftmpNex,state:FTMP,range:ftmpRange};
