/* v0.572 (task FT-F10): note chance, ratchets and conditions per note. A note may carry ch (chance 0 to 1, missing = always), rt (ratchet,
   2 to 8 quick hits) and cd (condition: '1:2' = on the 1st of every 2 passes of the loop, 'first', '!first'). They are decided in ccSus, the one
   place playback, export, bounce and freeze take their notes from, so all of them play the same. The roll is not random each time: it comes
   from the song's seed (S.chSeed), the note and the loop pass, so the same song plays and exports the same until Re-roll changes the seed.
   Hits of one ratcheted note share one roll. Step clips (F9) use the same roll. Piano roll: Chance button, marks on the notes. */
const FTN={fix:null,el:null,open:false,
  CD:[['','Always'],['1:2','1st of every 2'],['2:2','2nd of every 2'],['1:3','1st of every 3'],['2:3','2nd of every 3'],['3:3','3rd of every 3'],['1:4','1st of every 4'],['2:4','2nd of every 4'],['3:4','3rd of every 4'],['4:4','4th of every 4'],['first','Only the first pass'],['!first','Every pass but the first']],
  RT:[1,2,3,4,6,8]};
function ftnStr(s){s=String(s);let h=7;for(let i=0;i<s.length;i++)h=Math.imul(h^s.charCodeAt(i),16777619);return h|0}
function ftnH(a,b,c,d){let h=(a^0x9e3779b9)>>>0;for(const x of[b,c,d]){h=Math.imul(h^(x|0),0x85ebca6b);h^=h>>>13;h=Math.imul(h,0xc2b2ae35);h^=h>>>16}return(h>>>0)/4294967296}
function ftnPass(){return FTN.fix!=null?FTN.fix:(typeof play==='object'&&play.on?play.pass|0:0)}
function ftnCondOk(cd,pass){if(!cd)return true;if(cd==='first')return pass===0;if(cd==='!first')return pass>0;const m=/^(\d):(\d)$/.exec(cd);if(!m)return true;const a=+m[1],b=+m[2];return b>0&&pass%b===a-1}
function ftnApply(c,notes){if(!c||!Array.isArray(notes))return notes;let any=false;for(const n of notes)if(n&&!n.m&&((n.ch!=null&&n.ch<1)||n.rt>1||n.cd)){any=true;break}if(!any)return notes;
  const pass=ftnPass(),seed=(S.chSeed|0)||1,cid=ftnStr(c.id),out=[];
  for(const n of notes){if(!n||n.m||!((n.ch!=null&&n.ch<1)||n.rt>1||n.cd)){out.push(n);continue}
    if(!ftnCondOk(n.cd,pass))continue;
    if(n.ch!=null&&n.ch<1){const r=n.cg?ftnH(seed,cid,1e6+n.cg,pass):ftnH(seed,cid,n.p*100003+Math.round(n.s*480),pass);if(!(r<n.ch))continue}
    const rt=Math.max(1,Math.min(8,n.rt|0||1)),{ch,cd,rt:_r,...b}=n;
    if(rt<2){out.push(b);continue}
    const d=n.l/rt;for(let k=0;k<rt;k++){const h={...b,s:+(n.s+k*d).toFixed(6),l:+(d*.8).toFixed(6)};if(k<rt-1)delete h.sl;out.push(h)}}
  return out}
/* the notes picked in the open piano roll */
function ftnSel(){const o=typeof prClip==='function'?prClip():null;return o?o.c.notes.filter(n=>n.sel):[]}
function ftnSet(o){const ns=ftnSel();if(!ns.length)return 0;pushUndo();
  for(const n of ns){if('ch' in o){const v=Math.max(0,Math.min(1,+o.ch));if(v>=1)delete n.ch;else n.ch=Math.round(v*100)/100}
    if('rt' in o){const v=Math.max(1,Math.min(8,Math.round(+o.rt)||1));if(v<2)delete n.rt;else n.rt=v}
    if('cd' in o){if(o.cd&&FTN.CD.some(q=>q[0]===o.cd))n.cd=o.cd;else delete n.cd}}
  changed(false);dirty=true;return ns.length}
function ftnReroll(){pushUndo();S.chSeed=1+Math.floor(Math.random()*2147483000);changed(false);toast('Chance rolled again: this song now plays a different set of the chancy notes.');return S.chSeed}
function ftnPaint(){const el=FTN.el;if(!el)return;const ns=ftnSel(),q=s=>el.querySelector(s),n0=ns[0]||{};
  q('[data-a="cnt"]').textContent=ns.length?ns.length+' note'+(ns.length===1?'':'s')+' selected':'Select notes in the piano roll first.';
  const ch=Math.round((n0.ch==null?1:n0.ch)*100);q('[data-a="ch"]').value=ch;q('[data-a="chv"]').textContent=ch+'%';
  el.querySelectorAll('[data-rt]').forEach(b=>b.classList.toggle('on',+b.dataset.rt===(n0.rt>1?n0.rt:1)));q('[data-a="cd"]').value=n0.cd||'';
  el.classList.toggle('off',!ns.length)}
function ftnBuild(){if(FTN.el)return FTN.el;const st=document.createElement('style');st.textContent=`
.ftn{position:fixed;z-index:45;width:290px;display:flex;flex-direction:column;gap:9px;padding:10px 12px;background:var(--tm-panel,#121216);border:1px solid rgba(255,255,255,.13);border-radius:12px;box-shadow:0 18px 50px rgba(0,0,0,.55);color:var(--tm-ink,#ececf1);font:400 12px Inter,system-ui,sans-serif}
.ftn[hidden]{display:none}.ftn.off .ftnb{opacity:.45;pointer-events:none}.ftn b{font-weight:600;font-size:13px}.ftn .ftnh{display:flex;align-items:center;gap:8px}.ftn .ftnh span{flex:1;color:var(--tm-mut,#9f9fab)}
.ftn .ftnb{display:flex;flex-direction:column;gap:9px}.ftn .ftnr{display:flex;align-items:center;gap:8px}.ftn .ftnr>span{width:62px;color:var(--tm-mut,#9f9fab)}.ftn input[type=range]{flex:1;min-width:90px}.ftn .ftnr small{width:36px;text-align:right}
.ftn .seg{display:flex;gap:2px}.ftn .seg button,.ftn .ftnf button{min-height:24px;padding:0 8px;font-size:12px;border-radius:6px;border:1px solid rgba(255,255,255,.12);background:transparent;color:inherit}
.ftn .seg button.on{background:var(--tm-accentFill,#2f6fe6);border-color:transparent;color:var(--tm-onAccent,#fff)}.ftn select{min-height:24px;font-size:12px;flex:1}.ftn .ftnf{display:flex;gap:6px}.ftn .ftnf .sp{flex:1}`;document.head.appendChild(st);
  const el=document.createElement('div');el.className='ftn';el.hidden=true;el.setAttribute('role','dialog');el.setAttribute('aria-label','Note chance, ratchet and condition');
  el.innerHTML=`<div class="ftnh"><b>Note play</b><span data-a="cnt"></span><button data-a="x" title="Close (Esc)" aria-label="Close" style="min-height:22px">✕</button></div><div class="ftnb">
<div class="ftnr"><span>Chance</span><input type="range" min="0" max="100" step="5" data-a="ch" title="How often the note plays: 100 % every time, 50 % about every other time. It is decided by the song's seed, so the song plays and exports the same each time."><small data-a="chv"></small></div>
<div class="ftnr"><span>Ratchet</span><div class="seg">${FTN.RT.map(n=>`<button data-rt="${n}" title="${n===1?'One hit, as drawn':'The note plays '+n+' quick hits'}">${n===1?'Off':n+'x'}</button>`).join('')}</div></div>
<div class="ftnr"><span>Plays on</span><select data-a="cd" title="Which passes of the loop play the note. 1:2 means the first of every two passes. Without a loop, only the first pass plays.">${FTN.CD.map(q=>`<option value="${q[0]}">${q[1]}</option>`).join('')}</select></div>
<div class="ftnf"><button data-a="reset" title="Remove chance, ratchet and condition from the selected notes">Reset notes</button><i class="sp"></i><button data-a="roll" title="Roll the dice again: the chancy notes play a different set. One undo step.">Re-roll</button></div></div>`;
  document.body.appendChild(el);FTN.el=el;
  el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.a==='x'){ftnClose();return}if(b.dataset.a==='roll'){ftnReroll();return}if(b.dataset.a==='reset'){ftnSet({ch:1,rt:1,cd:''});ftnPaint();return}if(b.dataset.rt){ftnSet({rt:+b.dataset.rt});ftnPaint()}});
  el.addEventListener('input',e=>{if(e.target.dataset.a==='ch')el.querySelector('[data-a="chv"]').textContent=e.target.value+'%'});
  el.addEventListener('change',e=>{const a=e.target.dataset.a;if(a==='ch')ftnSet({ch:+e.target.value/100});else if(a==='cd')ftnSet({cd:e.target.value});ftnPaint()});
  el.addEventListener('keydown',e=>{if(e.key==='Escape'){ftnClose();e.stopPropagation()}});return el}
function ftnOpen(){const el=ftnBuild(),b=document.getElementById('prNp'),r=b?b.getBoundingClientRect():{left:300,bottom:60},z=ZOOM||1;el.hidden=false;FTN.open=true;el.style.left=Math.max(4,Math.min(r.left/z,innerWidth/z-300))+'px';el.style.top=(r.bottom/z+4)+'px';ftnPaint();if(b)b.setAttribute('aria-expanded','true');return true}
function ftnClose(){if(FTN.el)FTN.el.hidden=true;FTN.open=false;const b=document.getElementById('prNp');if(b)b.setAttribute('aria-expanded','false')}
{const g=document.getElementById('prGhost');if(g&&!document.getElementById('prNp')){const b=document.createElement('button');b.id='prNp';b.className='prsel';b.setAttribute('aria-haspopup','dialog');b.setAttribute('aria-expanded','false');b.setAttribute('aria-label','Note chance, ratchet and condition');
  b.title='Note play: chance, ratchet and condition for the selected notes. Make a note play only sometimes, as a roll of quick hits, or on certain passes of the loop.';
  b.innerHTML='<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2.5" y="2.5" width="11" height="11" rx="2.4"/><circle cx="5.7" cy="5.7" r=".7" fill="currentColor"/><circle cx="10.3" cy="10.3" r=".7" fill="currentColor"/><circle cx="8" cy="8" r=".7" fill="currentColor"/></svg><span>Chance</span>';
  b.onclick=()=>{FTN.open?ftnClose():ftnOpen()};g.insertAdjacentElement('afterend',b)}}
/* marks on the notes: a ratchet is cut into its hits, a chance below 100 % is a dotted top edge with its percentage, a condition is a small tag */
{const _d=drawPR;drawPR=function(){const sk=typeof LTPH==='object'?LTPH.skip:0,r=_d.apply(this,arguments);try{if(PR.open&&(typeof LTPH!=='object'||LTPH.skip===sk)){const o=prClip();
  if(o&&o.c.notes.some(n=>n.ch!=null&&n.ch<1||n.rt>1||n.cd)){const{g,w,h}=fit(prc),gh=h-VELH;g.save();g.beginPath();g.rect(KEYW,PRUL,w-KEYW,gh-PRUL);g.clip();g.font='8px Inter,system-ui,sans-serif';
    for(const n of o.c.notes){if(!(n.ch!=null&&n.ch<1||n.rt>1||n.cd))continue;const x=KEYW+(n.s-PR.x)*PR.ppb,y=py(n.p),nw=Math.max(3,n.l*PR.ppb-1);if(x>w||x+nw<KEYW||y>gh||y+PR.rh<PRUL)continue;
      if(n.rt>1&&nw>n.rt*3){g.fillStyle='rgba(0,0,0,.55)';for(let k=1;k<n.rt;k++)g.fillRect(Math.round(x+nw*k/n.rt),y+2,1,PR.rh-4)}
      if(n.ch!=null&&n.ch<1){g.strokeStyle='rgba(0,0,0,.6)';g.lineWidth=1.5;g.setLineDash([2,2]);g.beginPath();g.moveTo(x+1,y+1.5);g.lineTo(x+nw-1,y+1.5);g.stroke();g.setLineDash([]);if(nw>30&&PR.rh>=12){g.fillStyle='rgba(0,0,0,.75)';g.fillText(Math.round(n.ch*100)+'%',x+nw-g.measureText(Math.round(n.ch*100)+'%').width-3,y+PR.rh-3)}}
      if(n.cd&&nw>20&&PR.rh>=12){const t=n.cd==='first'?'1st':n.cd==='!first'?'not 1st':n.cd;g.fillStyle='rgba(0,0,0,.75)';g.fillText(t,x+3,y+PR.rh-3)}}
    g.restore()}}}catch(e){}return r}}
FT_HOOKS.noteChance={open:ftnOpen,close:ftnClose,set:ftnSet,apply:ftnApply,pass:ftnPass,reroll:ftnReroll,roll:ftnH,cond:ftnCondOk};
