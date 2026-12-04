/* v0.637 (task FT-F35a): Send bundle and notes per bar. A collaborator gets one .421 file with every audio file inside (the "Save a copy" path with embedAll) and the song's notes: short
   remarks pinned to a bar ("the bass is too loud here"). Notes are stored in S.bnotes=[{id,bar,text,who,at,done}] (optional, ignored when missing; bar is 0-based). The window (command file.bundle)
   adds a note at the playhead's bar, lists them by bar (click the bar to move the playhead), ticks them done, deletes them, copies them as plain text and makes the bundle. Your name for new notes
   is kept in this browser only (localStorage, optional). Every edit is one undo step. Names ftco*, FTCO, hook FT_HOOKS.bundle {list,add,edit,done,del,text,open,make} (lane A can draw the note flags
   in the ruler from list). Nothing runs while idle: the window repaints only when something in it changes. F35b (live sharing) is logged as left: no service fits the private-source rule. */
const FTCO={w:null};
function ftcoWho(){try{return localStorage.getItem('ft-co-who')||''}catch(e){return ''}}
function ftcoSetWho(n){try{localStorage.setItem('ft-co-who',String(n||'').slice(0,40))}catch(e){}}
function ftcoList(){return(Array.isArray(S.bnotes)?S.bnotes:[]).filter(n=>n&&typeof n.text==='string').slice().sort((a,b)=>(a.bar|0)-(b.bar|0)||(a.at||0)-(b.at||0))}
function ftcoTouch(){dirty=true;try{changed(false)}catch(e){}ftcoPaint()}
function ftcoAdd(bar,text,who){text=String(text==null?'':text).trim().slice(0,500);if(!text)return null;bar=Math.max(0,Math.round(+bar||0));pushUndo();
  const n={id:rid(),bar,text,who:String(who||ftcoWho()||'Me').slice(0,40),at:Date.now(),done:false};(S.bnotes=Array.isArray(S.bnotes)?S.bnotes:[]).push(n);ftcoTouch();return n}
function ftcoFind(id){return(S.bnotes||[]).find(n=>n.id===id)}
function ftcoEdit(id,text){const n=ftcoFind(id);text=String(text==null?'':text).trim().slice(0,500);if(!n||!text||n.text===text)return false;pushUndo();n.text=text;ftcoTouch();return true}
function ftcoDone(id,v){const n=ftcoFind(id);if(!n||!!n.done===!!v)return false;pushUndo();n.done=!!v;ftcoTouch();return true}
function ftcoDel(id){const n=ftcoFind(id);if(!n)return false;pushUndo();S.bnotes=S.bnotes.filter(x=>x.id!==id);if(!S.bnotes.length)delete S.bnotes;ftcoTouch();return true}
function ftcoBarNow(){try{return Math.max(0,barPos(Math.max(0,pos||0)).bar)}catch(e){return 0}}
function ftcoText(){const L=ftcoList();if(!L.length)return'';return'Notes on '+String((curP()&&curP().name)||'this song').replace(/\.421$/,'')+'\n'+L.map(n=>'Bar '+(n.bar+1)+(n.who?' ('+n.who+')':'')+(n.done?' [done]':'')+': '+n.text).join('\n')}
async function ftcoMake(){const p=curP();if(!p)return false;return pfSaveCopy(p,{embedAll:true})}
function ftcoCss(){if(document.getElementById('ftcoCss'))return;const st=document.createElement('style');st.id='ftcoCss';st.textContent=`
.ftcx{display:flex;flex-direction:column;width:100%;height:100%;min-height:0;box-sizing:border-box;padding:6px 10px 8px;gap:6px;font:var(--fw5,500) var(--fs2,11px)/1.3 var(--ffu,Inter,system-ui,sans-serif);color:var(--tm-ink,#ececf1)}
.ftcx .ftc1{display:flex;gap:6px;align-items:center;flex-wrap:wrap}.ftcx .ftc1 span{color:var(--tm-mut,#8d93a0)}
.ftcx input[type=text],.ftcx input[type=number]{height:24px;box-sizing:border-box;padding:0 8px;border-radius:6px;border:1px solid var(--tm-line,rgba(255,255,255,.18));background:rgba(255,255,255,.04);color:inherit;font:inherit}
.ftcx input[data-bar]{width:54px}.ftcx input[data-txt]{flex:1 1 140px;min-width:100px}.ftcx input[data-who]{width:96px}
.ftcx button{height:24px;padding:0 10px;border-radius:6px;border:1px solid var(--tm-line,rgba(255,255,255,.18));background:transparent;color:inherit;font:inherit;cursor:pointer}.ftcx button:hover{background:rgba(255,255,255,.08)}
.ftcx button.pri{background:color-mix(in srgb,var(--tm-accent,#7aa2ff) 28%,transparent);border-color:var(--tm-accent,#7aa2ff)}
.ftcx .ftcl{flex:1 1 auto;min-height:0;overflow:auto;display:flex;flex-direction:column;gap:3px}
.ftcx .ftcn{display:grid;grid-template-columns:20px 52px 1fr 22px;gap:2px 8px;align-items:start;padding:4px 6px;border-radius:7px}.ftcx .ftcn:hover{background:rgba(255,255,255,.05)}
.ftcx .ftcn b{font-weight:700;cursor:pointer;color:var(--tm-accent,#7aa2ff)}.ftcx .ftcn small{grid-column:3;color:var(--tm-mut,#8d93a0)}
.ftcx .ftcn.dn .ftct{text-decoration:line-through;color:var(--tm-mut,#8d93a0)}.ftcx .ftcn .ftct{outline:0;word-break:break-word}
.ftcx .ftcn .ftcx2{border:0;background:transparent;padding:0;height:20px;width:20px;color:var(--tm-mut,#8d93a0)}
.ftcx .ftch{color:var(--tm-mut,#8d93a0);padding:2px}
.ftcx .ftc3{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
:root[data-theme="light"] .ftcx button:hover,:root[data-theme="light"] .ftcx .ftcn:hover{background:rgba(0,0,0,.06)}:root[data-theme="light"] .ftcx input[type=text],:root[data-theme="light"] .ftcx input[type=number]{background:rgba(0,0,0,.04)}`;document.head.appendChild(st)}
function ftcoEsc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
function ftcoPaint(){const w=FTCO.w;if(!w||w.hidden)return;const L=ftcoList(),box=w.querySelector('.ftcl'),open=L.filter(n=>!n.done).length;
  box.innerHTML=L.length?`<div class="ftch">${L.length} note${L.length>1?'s':''}, ${open} open. Click a bar number to move the playhead there. Click a note to change its words.</div>`+L.map(n=>`<div class="ftcn${n.done?' dn':''}" data-id="${n.id}"><input type="checkbox" data-dn ${n.done?'checked':''} title="Tick when it is dealt with" aria-label="Done"><b data-go title="Go to bar ${n.bar+1}">Bar ${n.bar+1}</b><span class="ftct" contenteditable="plaintext-only" spellcheck="false">${ftcoEsc(n.text)}</span><button class="ftcx2" data-rm title="Delete this note" aria-label="Delete note">&times;</button>${n.who?`<small>${ftcoEsc(n.who)}</small>`:''}</div>`).join(''):'<div class="ftch">No notes yet. Type one above to pin it to a bar.</div>';
  const b=w.querySelector('[data-bar]');if(b&&document.activeElement!==b&&!b.dataset.t)b.value=ftcoBarNow()+1}
function ftcoOpen(){ftcoCss();const z=ZOOM,vw=innerWidth/z,vh=innerHeight/z;
  const w=fwin('ftcoWin','Send and notes',{x:Math.round(vw*.3),y:Math.round(vh*.14),w:Math.round(Math.min(520,vw*.44)),h:Math.round(Math.min(480,vh*.66))},()=>{});
  if(!FTCO.w||FTCO.w!==w){FTCO.w=w;w.querySelector('.fwt').title='Pin notes to bars and send the song with all its audio in one file';
    w.querySelector('.fwb').innerHTML=`<div class="ftcx"><div class="ftc1"><span>Bar</span><input type="number" min="1" data-bar aria-label="Bar number"><input type="text" data-txt maxlength="500" placeholder="A note for this bar" aria-label="Note"><button class="pri" data-add title="Pin the note to this bar">Add note</button></div>
      <div class="ftc1"><span>Your name</span><input type="text" data-who maxlength="40" placeholder="Me" aria-label="Your name" title="Shown on the notes you add. Kept on this computer only."></div>
      <div class="ftcl"></div>
      <div class="ftc3"><button class="pri" data-mk title="Save one file that holds the song, every audio file and the notes">Send bundle</button><button data-cp title="Copy the notes as plain text">Copy notes as text</button><span class="ftch">The bundle is a normal Fortuan 4:2:1 file with all audio inside. They open it, add notes, and send it back.</span></div></div>`;
    const x=w.querySelector('.ftcx'),bar=x.querySelector('[data-bar]'),txt=x.querySelector('[data-txt]'),who=x.querySelector('[data-who]');who.value=ftcoWho();
    const add=()=>{const n=ftcoAdd((+bar.value||1)-1,txt.value,who.value.trim());if(n){txt.value='';delete bar.dataset.t;ftcoPaint()}};
    bar.addEventListener('input',()=>{bar.dataset.t='1'});
    x.addEventListener('keydown',e=>{e.stopPropagation();if(e.key==='Enter'&&e.target===txt){e.preventDefault();add()}if(e.key==='Enter'&&e.target.classList&&e.target.classList.contains('ftct')){e.preventDefault();e.target.blur()}});
    who.addEventListener('change',()=>ftcoSetWho(who.value.trim()));
    x.addEventListener('click',async e=>{if(e.target.closest('[data-add]')){add();return}
      if(e.target.closest('[data-mk]')){try{await ftcoMake()}catch(er){toast('Could not make the bundle.')}return}
      if(e.target.closest('[data-cp]')){const t=ftcoText();if(!t){toast('There are no notes to copy yet.');return}try{await navigator.clipboard.writeText(t);toast('Notes copied.')}catch(er){toast('Could not copy. Select the notes and copy them by hand.')}return}
      const row=e.target.closest('.ftcn');if(!row)return;const id=row.dataset.id;
      if(e.target.closest('[data-rm]')){ftcoDel(id);return}
      if(e.target.closest('[data-go]')){const n=ftcoFind(id);if(n&&!play.on){pos=barStart(n.bar);dirty=true;try{syncTransportUI()}catch(er){}}}});
    x.addEventListener('change',e=>{const c=e.target.closest('[data-dn]');if(c){const row=c.closest('.ftcn');ftcoDone(row.dataset.id,c.checked)}});
    x.addEventListener('focusout',e=>{const t=e.target.closest&&e.target.closest('.ftct');if(t){const row=t.closest('.ftcn');if(!ftcoEdit(row.dataset.id,t.textContent))ftcoPaint()}});
  }
  w.hidden=false;ftcoPaint();return w}
try{SCA.push({id:'file.bundle',g:'files',l:'Send bundle and notes per bar (the song with all its audio in one file, plus notes pinned to bars)',d:'',ic:'M4 4h12v12H4zM4 8h12M8 4v4',run:()=>{ftcoOpen();return true}});SCM.set('file.bundle',SCA[SCA.length-1])}catch(e){}
FT_HOOKS.bundle={list:ftcoList,add:ftcoAdd,edit:ftcoEdit,done:ftcoDone,del:ftcoDel,text:ftcoText,open:ftcoOpen,make:ftcoMake};
