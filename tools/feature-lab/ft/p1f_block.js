/* v0.578 (task P1F): Push 1 fixes from the user's first test on his real Push 1 (3 Dec 2026, Mac mini, desktop app, Live closed).
   1. Turning a device on as a control surface (the tick, untick and tick again, Stop all controllers then start again) re-opens its MIDI
      input in software, as a replug does: the input is closed, opened again and listened to afresh; the Push also gets an identity request.
   2. A Push 1 found: the hint and the Controllers page name its Live Port ("Tick Control surface on Ableton Push Live Port") and offer
      Use this Push (one click: the Live Port on, the User Port left as Generic MIDI). Nothing is ticked without the user's click (task HF1).
   3. The touch strip's pitch bend (and modulation) also reaches the tracks the Push plays (the armed ones, or the selected instrument track)
      through the native engine's live path, as a keyboard's bend does (task NB's ccLive hook only reached the keyboard's tracks).
   4. Each physical pad (notes 36 to 99) remembers the notes it started and stops exactly those on release; a change of key, scale, layout,
      rows, octave, Session or Note, the device switched off and the page hidden stop the held notes (no stuck notes, no pile-up).
   5. Shift (CC 49) is read before anything else (only a mapping learned on the Push itself can take it) and lit while held.
   6. Tempo (touch note 10, CC 14) and master (touch note 8, CC 79) show their value on the display (swing, touch 9 and CC 15, when mapped),
      back to the normal view 1.5 s after the last touch or turn.
   7. Pad brightness (UI.p1.pb: full, med, low): the 64 pads in the darker shades of the same palette colours; buttons and display unchanged.
   Event driven: nothing runs while the Push is still (one 1.5 s timer after a touch or turn of those knobs). */
const P1F={ovMs:1500,PB:[['full','Full'],['med','Medium'],['low','Low']],n:{reopen:0,bend:0,stuck:0}};
window.P1F=P1F;
const p1fS=d=>d.p1f||(d.p1f={pad:new Map(),sig:'',ov:null,ovT:0,tch:new Set()});
const p1fUser=n=>{n=String(n||'');return/ableton\s*push/i.test(n)&&!/push\s*[23]\b/i.test(n)&&(/user/i.test(n)||/^MIDIIN\d/i.test(n))};
const p1fCands=()=>[...CTL.devs.values()].filter(d=>d.cand&&d.cand.id==='push1'&&!ctlSurfOn(d));
const p1fMapped=(d,type,ch,num,any)=>{const ms=ctlIndex().byM.get(ctlKey(type,ch,num));return!!(ms&&ms.some(m=>m.dev===d.name||(any&&m.dev==='*')))};
/* 1. a software replug of the input */
async function p1fReopen(d){const i=d&&d.inp;if(!i)return;d.rate=null;P1F.n.reopen++;
  try{i.onmidimessage=null}catch(e){}
  try{if(typeof i.close==='function')await i.close()}catch(e){}
  if(CTL.devs.get(d.id)!==d)return;
  try{if(typeof i.open==='function')await i.open()}catch(e){}
  i.onmidimessage=ev=>ctlMsg(d,ev.data);
  if(d.prof&&d.prof.id==='push1'&&CTL.sysex)ctlSend(d,[0xF0,0x7E,0x7F,0x06,0x01,0xF7])}
{const _a=ctlAttach;ctlAttach=function(d,re){const seen=!!(d&&d.p1fA);const r=_a.apply(this,arguments);
  try{if(d){d.p1fA=1;if(seen&&!re&&d.prof&&d.prof.surface&&!ctlOff(d))p1fReopen(d)}}catch(e){console.error('Fortuan 4:2:1 controller',e)}return r}}
/* 2. the Live Port, by name, and Use this Push */
function p1fUse(d){if(!d||CTL.devs.get(d.id)!==d)return;const on=Object.assign({},UI.ctlOn||{});let ch=false;
  for(const z of CTL.devs.values())if(z!==d&&p1fUser(z.name)&&on[z.name]){delete on[z.name];ch=true}if(ch){UI.ctlOn=on;saveUI();for(const z of CTL.devs.values())if(p1fUser(z.name))ctlAttach(z)}
  ctlSurfSet(d.name,true);toast('Ableton Push 1 is on: '+d.name+' controls Fortuan 4:2:1; the User Port stays Generic MIDI.')}
{const _h=ctlSurfHint;ctlSurfHint=function(d){if(!d||!d.cand||d.cand.id!=='push1')return _h.apply(this,arguments);HF1.hinted=HF1.hinted||new Set();if(HF1.hinted.has(d.name))return;HF1.hinted.add(d.name);
  setTimeout(()=>{if(!d.cand||ctlSurfOn(d)||CTL.devs.get(d.id)!==d)return;const txt='Ableton Push 1 found. Tick Control surface on '+d.name+' in Controllers (not the User Port), or press Use this Push.';
    try{if(typeof notify==='function'&&notify({text:txt,keep:true,action:{label:'Use this Push',run:()=>p1fUse(d)}}))return}catch(e){}toast(txt)},1500)}}
function p1fPage(){const b=CTL.host;if(!b||!b.isConnected||b.closest('[hidden]'))return;const devs=[...CTL.devs.values()],push=devs.some(z=>(z.cand&&z.cand.id==='push1')||(z.prof&&z.prof.id==='push1'));
  let ban=b.querySelector('.p1fuse');const c=UI.ctlStop?null:p1fCands()[0];
  if(!c){if(ban)ban.remove()}else{if(!ban){ban=document.createElement('div');ban.className='p1fuse cmnone';ban.style.cssText='display:flex;gap:8px;align-items:center;flex-wrap:wrap;opacity:1';
      const h=[...b.querySelectorAll('h4')].find(h=>/^devices/i.test(h.textContent.trim()));if(h)h.after(ban);else b.prepend(ban)}
    ban.title='Your Push 1 has two ports: the Live Port is the one Fortuan 4:2:1 drives; the User Port stays a plain MIDI device';
    ban.innerHTML=`<span>Ableton Push 1 found. Tick Control surface on <b>${esc(c.name)}</b> (the Live Port); leave the User Port as Generic MIDI.</span><button data-p1f="use" data-d="${esc(c.name)}" title="Turn on ${esc(c.name)} as the Push's control surface; the User Port stays Generic MIDI">Use this Push</button>`}
  for(const x of b.querySelectorAll('input[data-hf="surf"]')){const name=x.dataset.d,w=x.closest('.hfsurf'),em=w&&w.querySelector('em'),d=devs.find(z=>z.name===name);if(!em||!d||d.halt)continue;
    if(d.cand&&d.cand.id==='push1'&&!ctlSurfOn(d))em.textContent='(Ableton Push 1: tick this one, the Live Port)';
    else if(push&&p1fUser(name))em.textContent=x.checked?'(the Push\'s User Port: untick it, the Live Port is the one)':'(the Push\'s User Port: leave it off)'}
  const w=b.querySelector('.p1set .cbar');if(w&&!w.querySelector('[data-p1f="pb"]')){const tip='How bright the 64 pads light: darker shades of the same colours. The buttons and the display stay as they are. Kept for every project.',cur=p1fPb();
    const l=document.createElement('label');l.title=tip;l.innerHTML=`Pad brightness <select data-p1f="pb" data-sid="p1.pb" title="${tip}">${P1F.PB.map(([v,t])=>`<option value="${v}"${cur===v?' selected':''}>${t}</option>`).join('')}</select>`;w.appendChild(l);
    l.querySelector('select').addEventListener('change',e=>{e.stopPropagation();p1fBright(e.target.value)})}
  if(!b._p1f){b._p1f=1;b.addEventListener('click',e=>{const x=e.target.closest('[data-p1f="use"]');if(!x)return;e.stopPropagation();const d=[...CTL.devs.values()].find(z=>z.name===x.dataset.d);if(d)p1fUse(d)},true)}}
{const _p=ctlPagePaint;ctlPagePaint=function(){const r=_p.apply(this,arguments);try{p1fPage()}catch(e){console.error('Fortuan 4:2:1 Push 1',e)}return r}}
/* 3. bend and modulation to the tracks the Push plays, through the native engine's live path */
function p1fBend(k,v){try{if(typeof nbApi!=='function'||typeof nbLiveOk!=='function')return;const A=nbApi();if(!(NBE.on&&NBE.ready&&A&&A.live))return;const lt=new Set(liveTracks());
  for(const t of p1Track()){if(lt.has(t)||!nbLiveOk(t))continue;const n=String(t.id);P1F.n.bend++;if(k==='pb')A.live({n,t:'bend',v:clamp(v*2-1,-1,1)});else A.live({n,t:'cc',p:+k,v:clamp(v,0,1)})}}catch(e){}}
/* 4. held pads: the notes each pad started */
const p1fSig=d=>{const o=p1S();return[PR.root|0,PR.scale,o.lay,o.rows,o.oct,d.p1.ses?1:0,p1bDT()?1:0].join('|')};
function p1fStopHeld(d,all){const P=d&&d.p1f;if(!P)return;const st=d.p1,b=st&&st.b;
  for(const e of P.pad.values()){if(e.keys.length)P1F.n.stuck++;for(const k of e.keys)noteOff(k);if(st)for(const m of e.held)st.held.delete(m);if(b&&b.dh)for(const i of e.dh)b.dh.delete(i);e.keys=[];e.held=[];e.dh=[]}
  if(all){P.pad.clear();for(const k of[...LIVE.keys()])if(typeof k==='string'&&k.startsWith('p1d:'))noteOff(k);clearTimeout(P.ovT);P.ovT=0;P.ov=null;P.tch.clear();P.sig=''}}
function p1fSigChk(d){if(!d||!d.p1)return;const P=p1fS(d),s=p1fSig(d);if(P.sig&&s!==P.sig)p1fStopHeld(d);P.sig=s}
function p1fRel(d,e){for(const k of e.keys)noteOff(k);const st=d.p1;if(!st)return;for(const m of e.held)st.held.delete(m);const b=st.b;if(b&&b.dh)for(const i of e.dh)b.dh.delete(i);p1Pads(d);if(e.dh.length)p1Disp(d)}
{const _p=p1Paint;p1Paint=function(d){try{p1fSigChk(d)}catch(e){}return _p.apply(this,arguments)}}
{const pf=CTL.profs.find(p=>p.id==='push1'),_d=pf.detach,_b=pf.bye;pf.detach=function(d){try{p1fStopHeld(d,true)}catch(e){}return _d.apply(this,arguments)};pf.bye=function(d){try{p1fStopHeld(d,true)}catch(e){}return _b.apply(this,arguments)}}
document.addEventListener('visibilitychange',()=>{if(!document.hidden)return;try{for(const d of CTL.devs.values())if(d.prof&&d.prof.id==='push1'&&d.p1f&&d.p1f.pad.size){p1fStopHeld(d);if(d.p1)p1Pads(d)}}catch(e){}});
/* 6. tempo, master (and swing when mapped) on the display */
const p1fSwing=d=>{const ms=ctlIndex().byM.get(ctlKey('cc',0,15));return ms?ms.find(m=>m.dev===d.name||m.dev==='*')||null:null};
function p1fOv(d,k,hold){const P=p1fS(d);P.ov={k};clearTimeout(P.ovT);P.ovT=0;
  if(!hold&&!P.tch.has(k))P.ovT=setTimeout(()=>{P.ovT=0;if(P.tch.size)return;P.ov=null;if(d.p1&&CTL.devs.get(d.id)===d)p1Disp(d)},P1F.ovMs);if(d.p1)p1Disp(d)}
function p1fOvTxt(d,i,txt){const o=d.p1f.ov;txt=String(txt||'').padEnd(68).slice(0,68);let s='';
  if(o.k==='tempo')s=i===0?'Tempo  '+(+S.bpm).toFixed(2)+' BPM':'Turn: 1 BPM a step';
  else if(o.k==='master'){const C=CT.get('ms');s=i===0?'Master  '+(C?p1bA(C.spec.f(C.get())):''):'Turn: master level'}
  else{const m=p1fSwing(d),C=m&&CT.get(m.target);s=i===0?'Swing  '+(C?p1bA(C.spec.f(C.get())):''):(m?p1bA(ctlLabel(m.target)):'')}
  s=s.slice(0,33).padEnd(34);return o.k==='master'?txt.slice(0,34)+s:s+txt.slice(34)}
{const _l=p1Line;p1Line=function(d,i,txt){try{if(d&&d.p1f&&d.p1f.ov&&i<2)txt=p1fOvTxt(d,i,txt)}catch(e){}return _l.call(this,d,i,txt)}}
/* 7. pad brightness */
const p1fPb=()=>{const v=UI.p1&&UI.p1.pb;return P1F.PB.some(x=>x[0]===v)?v:'full'};
function p1fDim(c){const lv=p1fPb();if(lv==='full'||!(c>0))return c;if(c<=3)return lv==='med'?(c===3?2:1):1;if(c>63)return c;const g=c-((c-4)%4),off=(c-4)%4,to=lv==='med'?2:3;return off>=to?c:g+to}
function p1fBright(v){p1Set('pb',P1F.PB.some(x=>x[0]===v)?v:'full');for(const d of CTL.devs.values())if(d.prof&&d.prof.id==='push1'&&d.p1&&!ctlOff(d)){d.p1.led.clear();p1Pads(d)}}
{const _s=ctlSend;ctlSend=function(d,bytes){try{if(d&&d.prof&&d.prof.id==='push1'&&bytes&&bytes.length===3&&bytes[0]===0x90&&bytes[1]>=36&&bytes[1]<=99&&bytes[2]>0){const v=p1fDim(bytes[2]);if(v!==bytes[2])bytes=[0x90,bytes[1],v]}}catch(e){}return _s.call(this,d,bytes)}}
/* the Push's message handler, outside FT-C2a, C2b and C2c's (Shift first; pads, touches, the tempo and master knobs, the strip) */
{const pf=CTL.profs.find(p=>p.id==='push1'),_m=pf.msg;pf.msg=function(d,a){const st=d.p1,s=a[0],c=s&0xf0;if(!st||s>=0xF0)return _m.apply(this,arguments);const P=p1fS(d),ch=s&15;
  if(c===0xB0&&a[1]===P1B.CC.shift&&!ML.on){const b=p1b(d);b.shift=a[2]>0;if(p1fMapped(d,'cc',ch,a[1],false))return _m.apply(this,arguments);p1Btns(d);return}
  if((c===0x90||c===0x80)&&a[1]>=36&&a[1]<=99){p1fSigChk(d);
    if(c===0x90&&a[2]>0){const old=P.pad.get(a[1]);if(old){P.pad.delete(a[1]);p1fRel(d,old)}
      const L0=new Set(LIVE.keys()),H0=new Set(st.held),D0=new Set((st.b&&st.b.dh)||[]),r=_m.apply(this,arguments),s2=d.p1,b=s2&&s2.b;
      P.pad.set(a[1],{keys:[...LIVE.keys()].filter(k=>typeof k==='string'&&/^p1d?:/.test(k)&&!L0.has(k)),held:s2?[...s2.held].filter(m=>!H0.has(m)):[],dh:b&&b.dh?[...b.dh].filter(i=>!D0.has(i)):[]});return r}
    const e=P.pad.get(a[1]);if(e){P.pad.delete(a[1]);p1fRel(d,e);return}return _m.apply(this,arguments)}
  if((c===0x90||c===0x80)&&a[1]>=8&&a[1]<=10&&!ML.on){const k=a[1]===10?'tempo':a[1]===8?'master':'swing',on=c===0x90&&a[2]>0;
    if(k!=='swing'||p1fSwing(d)){if(on)P.tch.add(k);else P.tch.delete(k);p1fOv(d,k,on)}return _m.apply(this,arguments)}
  if(c===0xB0&&(a[1]===P1B.TEMPO||a[1]===P1B.MASTER||a[1]===15)&&!ML.on){const k=a[1]===P1B.TEMPO?'tempo':a[1]===P1B.MASTER?'master':'swing';
    if(k==='swing'?!p1fSwing(d):p1fMapped(d,'cc',ch,a[1],true))return _m.apply(this,arguments);P.ov={k};const r=_m.apply(this,arguments);p1fOv(d,k,P.tch.has(k));return r}
  if(c===0xE0){const r=_m.apply(this,arguments);if(!ML.on&&!p1fMapped(d,'pb',ch,0,true))p1fBend(p1S().strip==='mod'?'1':'pb',((a[2]<<7)|a[1])/16383);return r}
  return _m.apply(this,arguments)}}
FT_HOOKS.push1Use=name=>{const d=[...CTL.devs.values()].find(z=>z.name===name);if(d)p1fUse(d)};
