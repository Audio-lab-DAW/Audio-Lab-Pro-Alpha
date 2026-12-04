/* v0.600 (task P1G): Ableton Push 1, second round after the user's test (4 Dec 2026, 01:02 to 01:12 Brussels, his yes 03:18).
   1. Brightness sliders, grouped (UI.p1.lv, every project): Pads; Track select row (upper, orange); Arm row (lower, red, also when it shows
      mute or solo); Buttons that are on; Buttons that are off but do something; Buttons Fortuan 4:2:1 does not use. Push 1 LEDs have few
      steps (pads: three shades of each palette colour; buttons: off, dim, bright), so each slider snaps to the real steps. The selected track
      and the armed (muted, soloed) tracks stay brighter than the rest of their row at every step. Every LED the Push gets from Fortuan goes
      through one translation in ctlSend (p1gLed), so the painters of C2a, C2b and C2c keep their own values.
   2. Defaults: buttons that are on bright (as if selected), buttons that are off but used dim (never dark, also Octave or < > at the end),
      unused buttons dark.
   3. Touch a knob, see it at once: a touch of one of the 8 encoders (touch notes 0 to 7) marks its name and value across its column on the
      display before any turn, live while turning, gone at once on release. Only changed display lines are sent; nothing waits for a timer.
   4. Tempo (touch 10) and master (touch 8): shown only while touched (task P1F's 1.5 s hold is gone); a turn without a touch shows it for
      that turn only (gone 0.3 s after the last step). The 8 encoders show their read-out only while touched (a hand on the Push always
      touches; a turn sent without a touch leaves the display as it was).
   5. Song position: the small knob right of the tempo knob (swing on Push 1, CC 15, touch 9) moves the playhead by beats, with Shift by
      bars; while playing the jump waits for the next beat so it stays in time. bar.beat on the display only while touched.
   6. MIDI controllers is a tab of its own in Settings (lane B's ST5 page list): the Controllers page (devices, Control surface ticks, Use
      this Push, works as, templates, mappings, MIDI learn, the Push 1 block with the sliders) is drawn there and nowhere else; ctlPage(),
      the Controllers command, the logo menu entry and the clickable notifications (task NT) open that tab. A learned mapping still wins.
   Event driven: timers only while a jump is queued, 0.3 s after an untouched turn, and 4 times a second while the song position knob is
   touched during playback. */
const P1G={SL:[
  ['pad','Pads',['Low','Medium','Full'],2,'How bright the 64 pads light. Push 1 has three shades of each pad colour; the slider snaps to them. Kept for every project.'],
  ['r1','Track select row (upper, orange)',['Low','Medium','Full'],2,'The upper row under the display. Full: the selected track bright, the others dim. Medium: the selected track bright, the others dark. Low: the selected track dim, the others dark. The selected track always stays brighter than the rest.'],
  ['r2','Arm row (lower, red; also mute and solo)',['Low','Medium','Full'],2,'The lower row under the display, also when Mute or Solo switch it. Push 1 has three shades of each colour here; the armed (muted, soloed) tracks always stay brighter than the others.'],
  ['on','Buttons that are on',['Off','Dim','Bright'],2,'Buttons whose function is on now (Play while playing, the chosen mode, Shift held). Push 1 buttons have two steps, dim and bright; the slider snaps to them.'],
  ['off','Buttons that are off but do something',['Off','Dim','Bright'],1,'Buttons Fortuan 4:2:1 uses that are not on now. Dim by default, so you can see where they are.'],
  ['un','Buttons Fortuan 4:2:1 does not use',['Off','Dim','Bright'],0,'Buttons that do nothing in Fortuan 4:2:1 (Master, Select, Add Effect, Add Track, Repeat, Accent, Automation, Fixed Length, Browse, Track, Clip, Double, empty scene buttons). Dark by default.']],
  U:[28,48,52,53,56,57,89,90,111,112,113,117],turnMs:300,spStep:3,n:{touch:0,rel:0,jump:0,led:0}};
window.P1G=P1G;
P1G.LED=new Set([3,9,29,44,45,46,47,48,49,50,51,52,53,54,55,56,57,58,60,61,62,63,85,86,87,88,89,90,110,111,112,113,114,115,116,117,118,119,28]);
const p1gLv=k=>{const s=P1G.SL.find(x=>x[0]===k),u=UI.p1&&UI.p1.lv,v=u&&u[k];return Number.isInteger(v)&&v>=0&&v<s[2].length?v:s[3]};
function p1gRelight(){for(const d of CTL.devs.values())if(d.prof&&d.prof.id==='push1'&&d.p1&&!ctlOff(d)){d.p1.led.clear();d.p1.btn.clear();p1Pads(d);p1Btns(d)}}
function p1gSetLv(k,v){const o=Object.assign({},(UI.p1&&UI.p1.lv)||{});if(v==null)delete o[k];else o[k]=v|0;p1Set('lv',o);p1gRelight()}
/* 1. one translation for every LED: pads (palette), the two rows, the scene buttons (two colours) and the one-colour buttons */
function p1gPadC(c,lv){if(!(c>0)||lv>=2)return c;if(c<=3)return lv===1?(c===3?2:1):1;if(c>63)return c;const g=c-((c-4)%4),off=(c-4)%4,to=lv===1?2:3;return off>=to?c:g+to}
function p1gLed(d,n,v){const one=L=>[0,1,4][L];
  if(n>=20&&n<=27){if(!(v>0)||v>24)return v;const L=p1gLv('r1'),g=Math.floor((v-1)/6)*6,lit=(v-1)%6>=3;return L===2?v:L===1?(lit?v:0):(lit?g+1:0)}
  if(n>=102&&n<=109){if(!(v>=4)||v>63)return v;const L=p1gLv('r2'),g=v-((v-4)%4),act=(v-4)%4<=1;return L===2?v:L===1?(act?g+2:g+3):(act?g+3:0)}
  if(n>=36&&n<=43){if(v>24)return v;const lit=v>0&&(v-1)%6>=3,g=v>0?Math.floor((v-1)/6)*6:6,L=p1gLv(v===0?'un':lit?'on':'off');return[0,g+1,g+4][L]}
  if(P1G.U.includes(n)&&!p1fMapped(d,'cc',0,n,true))return one(p1gLv('un'));
  if(P1G.LED.has(n))return one(p1gLv(v>=4?'on':'off'));
  return v}
{const _s=ctlSend;ctlSend=function(d,bytes){try{if(d&&d.prof&&d.prof.id==='push1'&&bytes&&bytes.length===3){const a=bytes[0],n=bytes[1],v=bytes[2];let w=v;
    if(a===0x90&&n>=36&&n<=99&&v>0)w=p1gPadC(v,p1gLv('pad'));else if(a===0xB0)w=p1gLed(d,n,v);if(w!==v){bytes=[a,n,w];P1G.n.led++}}}catch(e){}return _s.call(this,d,bytes)}}
/* the unused buttons get their (dark by default) light too; a button the user mapped on the Push counts as used */
{const _b=p1Btns;p1Btns=function(d){const r=_b.apply(this,arguments);try{if(d&&d.p1&&!ctlOff(d)){const st=d.p1;for(const cc of P1G.U){if(p1fMapped(d,'cc',0,cc,true))continue;if(st.btn.get(cc)!==1){st.btn.set(cc,1);p1Send(d,[0xB0,cc,1])}}}}catch(e){}return r}}
/* 3, 4, 5: what is touched (in order), an untouched turn, the song position knob */
const p1gS=d=>d.p1g||(d.p1g={t:[],turn:null,turnT:0,spa:0,q:null,qT:0,iv:0});
const p1gAct=d=>{const G=d.p1g;return!G?null:G.t.length?G.t[G.t.length-1]:G.turn};
const p1gTk=n=>n<8?'e'+n:n===8?'master':n===9?'pos':'tempo';
const p1gMap=(d,n)=>{const ms=ctlIndex().byM.get(ctlKey('cc',0,n));return ms?ms.find(m=>m.dev===d.name||m.dev==='*')||null:null};
const p1gBB=b=>{const P=barPos(Math.max(0,b)+1e-6);return(P.bar+1)+'.'+(Math.floor(P.inBar*P.sig.d/4+1e-6)+1)};
function p1gFollow(d){const G=p1gS(d);if(G.iv||!play.on||!G.t.includes('pos'))return;G.iv=setInterval(()=>{if(!play.on||!G.t.includes('pos')||CTL.devs.get(d.id)!==d||!d.p1){clearInterval(G.iv);G.iv=0;if(d.p1)p1Disp(d);return}p1Disp(d)},250)}
function p1gTouch(d,k,on){const G=p1gS(d),i=G.t.indexOf(k);if(i>=0)G.t.splice(i,1);if(on){G.t.push(k);P1G.n.touch++}else P1G.n.rel++;
  if(G.turn===k||on){clearTimeout(G.turnT);G.turnT=0;G.turn=null}if(on&&k==='pos')p1gFollow(d);p1Disp(d)}
function p1gTurn(d,k){const G=p1gS(d);if(G.t.includes(k)){p1Disp(d);return}clearTimeout(G.turnT);G.turn=k;p1Disp(d);
  G.turnT=setTimeout(()=>{G.turnT=0;if(G.turn!==k)return;G.turn=null;if(d.p1&&CTL.devs.get(d.id)===d)p1Disp(d)},P1G.turnMs)}
/* 5. song position: beats, Shift bars; while playing the jump happens on the next beat */
function p1gStep(b,dir,bar){let to;if(!bar)to=dir>0?Math.floor(b+1e-6)+1:Math.ceil(b-1e-6)-1;else{const P=barPos(Math.max(0,b)+1e-6);to=dir>0?P.start+P.len:(b-P.start>1e-3?P.start:(P.bar>0?barStart(P.bar-1):0))}return Math.max(0,to)}
function p1gPos(d,v){const G=p1gS(d),dl=v<64?v:v-128;G.spa=(Math.sign(G.spa)===Math.sign(dl)?G.spa:0)+dl;if(Math.abs(G.spa)<P1G.spStep){p1gTurn(d,'pos');return}
  const dir=Math.sign(G.spa),sh=p1b(d).shift;G.spa=0;
  if(!play.on){pos=p1gStep(pos,dir,sh);dirty=true;p1gTurn(d,'pos');return}
  if(!G.q){const b=curBeat();let at=Math.ceil(b-1e-6);if(at-b<.03)at+=1;G.q={at,to:at,b}}
  G.q.to=Math.max(0,G.q.to+dir*(sh?barPos(G.q.to+1e-6).len:1));p1gArm(d);p1gTurn(d,'pos')}
function p1gArm(d){const G=p1gS(d),q=G.q;clearTimeout(G.qT);G.qT=0;if(!q)return;if(!play.on){G.q=null;return}const ms=Math.max(0,(secOf(q.at)-secOf(curBeat()))*1000);
  G.qT=setTimeout(()=>{G.qT=0;if(G.q!==q)return;if(!play.on){G.q=null;return}if(q.at-curBeat()>.02){p1gArm(d);return}G.q=null;P1G.n.jump++;stop();pos=q.to;start();dirty=true;if(d.p1){p1Disp(d);p1gFollow(d)}},ms)}
{const _t=stop;stop=function(){try{for(const d of CTL.devs.values()){const G=d.p1g;if(G&&G.q){clearTimeout(G.qT);G.qT=0;G.q=null}}}catch(e){}return _t.apply(this,arguments)}}
/* the knob under touch: its name, value and place (0..1) in the mode the Push is in (a mapping learned on the Push wins) */
function p1gKnob(d,i){const st=d.p1,b=p1b(d),none={name:'Knob '+(i+1),short:'',val:'nothing here',n:null};
  const ofC=(id,nm,sh)=>{const C=CT.get(id);if(!C)return none;let n=null;try{n=C.spec.n?clamp(C.spec.n(C.get()),0,1):null}catch(e){}return{name:nm,short:sh,val:p1bA(C.spec.f(C.get())),n}};
  if(st.scales){const N=['Root','Scale','Layout','Rows','Velocity','Pressure','Strip','Octave'],K=[null,null,'lay','rows','vc','at','strip',null],o=p1S();
    const v=i===0?P1.NN[PR.root|0]:i===1?PR.scale:i===7?String(o.oct):(P1.OPT[K[i]].find(x=>x[0]===o[K[i]])||P1.OPT[K[i]][0])[1];return{name:N[i],short:N[i],val:p1bA(v),n:null}}
  const M=p1gMap(d,P1.ENC[i]);if(M){const l=p1bA(ctlLabel(M.target));return ofC(M.target,l,l)}
  if(p1cOn(d)||b.em!=='dev'){const t=p1bRow(d)[i],pan=b.em==='pan';if(!t)return none;return ofC((pan?'hp:':'hd:')+t.id,p1bA(t.name)+(pan?' pan':' volume'),p1bA(t.name))}
  const P=p1bParams(d),id=P.ids[i];if(!id)return none;const C=CT.get(id),dv=P.devs[P.i];return ofC(id,(dv&&!dv.tr?p1bA(dv.name)+': ':'')+p1bA(C.label),p1bA(C.label))}
P1G.O=[0,8,17,25,34,42,51,59];P1G.W=[8,9,8,9,8,9,8,9];
function p1gTxt(d,k,i,txt){txt=String(txt||'').padEnd(68).slice(0,68);const half=(s,right)=>(s=String(s).slice(0,33).padEnd(34),right?txt.slice(0,34)+s:s+txt.slice(34));
  if(k==='tempo')return half(i===0?'Tempo  '+(+S.bpm).toFixed(2)+' BPM':i===1?'Turn: 1 BPM a step':'',false);
  if(k==='master'){const C=CT.get('ms');return half(i===0?'Master  '+(C?p1bA(C.spec.f(C.get())):''):i===1?'Turn: master level, Shift: fine':'',true)}
  if(k==='pos'){const G=d.p1g,q=G&&G.q;return half(i===0?'Position  '+p1gBB(play.on?curBeat():pos):i===1?(q?'Jump to '+p1gBB(q.to)+' on the beat':'Turn: beats, Shift: bars'):'',false)}
  const e=+k.slice(1),K=p1gKnob(d,e),o=P1G.O[e],w=P1G.W[e],put=(s,a,t)=>s.slice(0,a)+t+s.slice(a+t.length);
  if(i===0)return put(txt,o,(K.short||K.name).toUpperCase().slice(0,w-1).padEnd(w));
  if(i===1)return put(txt,o,('>'+K.val).slice(0,w-1).padEnd(w));
  const bar=K.n==null?'':'['+'#'.repeat(Math.round(K.n*14)).padEnd(14,'-')+']',s=(i===2?K.name:K.val+(bar?'  '+bar:'')).slice(0,34);
  const a=o<=34?o:Math.max(0,o+w-s.length);return put(' '.repeat(68),a,s)}
{const _l=p1Line;p1Line=function(d,i,txt){try{const k=d&&d.p1g&&p1gAct(d);if(k)txt=p1gTxt(d,k,i,txt)}catch(e){}return _l.call(this,d,i,txt)}}
/* the Push's messages, outside every other Push wrapper: touches first, the song position knob, then turns get their read-out */
{const pf=CTL.profs.find(p=>p.id==='push1'),_m=pf.msg,_a=pf.attach,_d=pf.detach,_y=pf.bye;
  const clr=d=>{const G=d.p1g;if(!G)return;clearTimeout(G.turnT);clearTimeout(G.qT);clearInterval(G.iv);d.p1g=null};
  pf.attach=function(d){try{clr(d)}catch(e){}return _a.apply(this,arguments)};pf.detach=function(d){try{clr(d)}catch(e){}return _d.apply(this,arguments)};pf.bye=function(d){try{clr(d)}catch(e){}return _y.apply(this,arguments)};
  pf.msg=function(d,a){const st=d.p1,s=a[0],c=s&0xf0;if(!st||s>=0xF0||ML.on)return _m.apply(this,arguments);const ch=s&15;
    if((c===0x90||c===0x80)&&a[1]<=10){p1gTouch(d,p1gTk(a[1]),c===0x90&&a[2]>0);return _m.apply(this,arguments)}
    if(c===0xB0&&a[1]===15&&!p1fMapped(d,'cc',ch,15,true)){p1gPos(d,a[2]);return}
    if(c===0xB0){const n=a[1],e=P1.ENC.indexOf(n),k=e>=0?'e'+e:n===P1B.TEMPO?'tempo':n===P1B.MASTER?'master':null;if(k){const r=_m.apply(this,arguments);try{if(d.p1){if(e<0)p1gTurn(d,k);else if(p1gAct(d)===k)p1Disp(d)}}catch(er){}return r}}
    return _m.apply(this,arguments)}}
/* the Push 1 block on the page: the brightness sliders, grouped */
const P1GCSS=`.p1gbr{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,460px));gap:4px 16px;padding:2px 4px}.p1gbr h5{grid-column:1/-1;margin:4px 0 0;font:var(--fw6) var(--fs1) var(--ffu);opacity:.7}
.p1gsl{display:grid;grid-template-columns:minmax(0,1fr) 84px 46px;align-items:center;gap:6px}.p1gsl span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.p1gsl output{opacity:.75;font-variant-numeric:tabular-nums}.p1gbr .p1gdef{justify-self:start}
section[data-page="midi"] #ctlWin{padding:0}section[data-page="midi"] #ctlWin .fwb{overflow:visible}`;
function p1gBr(){const b=CTL.host,w=b&&b.querySelector('.p1set');if(!w||w.querySelector('.p1gbr'))return;
  if(!document.getElementById('p1gCss')){const s=document.createElement('style');s.id='p1gCss';s.textContent=P1GCSS;document.head.appendChild(s)}
  const x=document.createElement('div');x.className='p1gbr';x.title='How bright the lights on your Push 1 are. Push 1 has few steps: each slider snaps to them. Kept for every project.';
  x.innerHTML='<h5>Brightness on the Push</h5>'+P1G.SL.map(([k,l,st,df,tip])=>{const v=p1gLv(k);return`<label class="p1gsl" title="${esc(tip)}"><span>${esc(l)}</span><input type="range" id="p1gLv_${k}" min="0" max="${st.length-1}" step="1" value="${v}" data-p1g="${k}" data-sid="p1.lv.${k}" title="${esc(tip)}" aria-label="${esc(l)}" aria-valuetext="${st[v]}"><output>${st[v]}</output></label>`}).join('')+
    '<button type="button" class="p1gdef" data-p1g="def" title="Back to the default brightness: on bright, off but used dim, unused dark, pads and rows full">Default brightness</button>';
  const bar=w.querySelector('.cbar');if(bar)bar.after(x);else w.appendChild(x);
  x.addEventListener('input',e=>{const r=e.target.closest('input[data-p1g]');if(!r)return;e.stopPropagation();const k=r.dataset.p1g,s=P1G.SL.find(z=>z[0]===k),v=+r.value;const o=r.parentNode.querySelector('output');if(o)o.textContent=s[2][v];r.setAttribute('aria-valuetext',s[2][v]);p1gSetLv(k,v)});
  x.addEventListener('change',e=>e.stopPropagation());
  x.addEventListener('click',e=>{if(!e.target.closest('[data-p1g="def"]'))return;e.stopPropagation();p1Set('lv',{});p1gRelight();x.remove();p1gBr()});
  const h=w.querySelector('.p1help');if(h&&!h.dataset.p1g){h.dataset.p1g=1;h.textContent+=' Touch a knob: its name and value show on the display at once, until you let go. The small knob right of the tempo knob moves the song position by beats (Shift: bars).'}}
{const _p=ctlPagePaint;ctlPagePaint=function(){const r=_p.apply(this,arguments);try{p1gBr()}catch(e){console.error('Fortuan 4:2:1 Push 1 brightness',e)}return r}}
/* 6. MIDI controllers, a tab of its own in Settings: one page, drawn only there */
if(!ST5P.some(p=>p[0]==='midi')){const i=ST5P.findIndex(p=>p[0]==='recording');ST5P.splice(i<0?ST5P.length:i+1,0,['midi','MIDI controllers','Sound','#b583ff','<rect x="2.5" y="5.5" width="15" height="9" rx="1.6"/><path d="M6 8.5v3M10 8.5v3M14 8.5v3"/>','midi controllers control surface ableton push keyboard pads knobs learn mappings templates takeover brightness']);ST5W.midi=ST5P.find(p=>p[0]==='midi')[5]}
function p1gHost(){if(!ST5.done)return null;const body=document.getElementById('setBody');if(!body)return null;let s=ST5.sec('midi');
  if(!s){s=document.createElement('section');s.dataset.page='midi';s.hidden=ST5.cur!=='midi';const r=ST5.sec('recording');if(r)r.after(s);else body.appendChild(s)}
  const c=document.getElementById('st5Ctl');if(c&&!c.dataset.p1g){c.dataset.p1g=1;const p=c.querySelector('p.hint'),bt=c.querySelector('#st5CtlB');if(p)p.textContent='Your MIDI keyboards and control surfaces, MIDI learn and every learned mapping have a page of their own: MIDI controllers.';
    if(bt){bt.dataset.tab5='midi';bt.textContent='MIDI controllers';bt.title='Open the MIDI controllers page'}}
  if(!document.getElementById('ctlCss')){const st=document.createElement('style');st.id='ctlCss';st.textContent=CTLCSS;document.head.appendChild(st)}
  let w=document.getElementById('ctlWin');if(w&&!s.contains(w)){w.remove();w=null}
  if(!w){w=document.createElement('div');w.id='ctlWin';w.className='sbox st5w';w.innerHTML='<div class="fwb"></div>';s.appendChild(w)}w.hidden=false;return w.querySelector('.fwb')}
{const _b=ST5.build;ST5.build=function(){const r=_b.apply(this,arguments);try{p1gHost()}catch(e){console.error('Fortuan 4:2:1 MIDI controllers tab',e)}return r}}
{const _s=ST5.show;ST5.show=function(t){const r=_s.apply(this,arguments);try{const st=document.getElementById('set');if(ST5.cur==='midi'&&st&&!st.hidden){const h=p1gHost();if(h){CTL.host=h;ctlStart();ctlPagePaint()}}}catch(e){console.error('Fortuan 4:2:1 MIDI controllers tab',e)}return r}}
{const _c=ctlPage;ctlPage=function(host){if(host)return _c.call(this,host);try{openSettings('midi');const h=p1gHost();if(h){if(ST5.cur!=='midi'||CTL.host!==h)ST5.show('midi');return CTL.host}}catch(e){console.error('Fortuan 4:2:1 MIDI controllers tab',e)}return _c.apply(this,arguments)}}
