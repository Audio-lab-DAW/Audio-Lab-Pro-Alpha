/* v0.631 (task FT-F30): Phrase markers and the DJ check. Phrases are 8, 16 or 32 bars counted from bar 1 (or from S.phrase.off bars in). The Phrases window (command arr.phrases) draws the song as a strip of phrases
   (darker = more tracks playing), lists each phrase with its track count and whether the kick plays, and runs the DJ check on the intro and the outro: starts on bar 1, ends on a phrase, a steady beat
   (a kick or drum track) in both, few tracks playing (4 or fewer), at least 16 bars of each, no tempo or time signature change inside them, and section markers on phrase lines. Every line says why in
   plain words. "Mark intro and outro" adds two sections (one undo step). Stored in S.phrase={len,off} (optional, ignored when missing). Names ftph*, FTPH, hook FT_HOOKS.phrases (lane A can draw the
   phrase lines in the ruler from list/at). Nothing runs while idle: the strip is drawn when the window opens or something in it changes. */
const FTPH={w:null};
function ftphCfg(){const p=S.phrase||{};const len=[8,16,32].includes(p.len)?p.len:16;return{len,off:Math.max(0,Math.min(len-1,Math.round(p.off||0)))}}
function ftphSet(o){const c=Object.assign(ftphCfg(),o||{});if(![8,16,32].includes(c.len))return false;const a=ftphCfg();if(a.len===c.len&&a.off===c.off)return false;pushUndo();S.phrase={len:c.len,off:Math.max(0,Math.min(c.len-1,Math.round(c.off||0)))};dirty=true;changed(false);ftphPaint();return true}
function ftphBars(){const e=mapSongEnd();if(e<=0)return 0;const p=barPos(Math.max(0,e-1e-6));return p.start+p.len<e-1e-6?p.bar+2:p.bar+1}
function ftphList(){const c=ftphCfg(),nb=ftphBars(),L=[];if(nb<=0)return L;let b=0,i=0;if(c.off>0){L.push({i:0,bar0:0,bars:c.off,b0:barStart(0),b1:barStart(c.off),part:1});b=c.off;i=1}
  for(;b<nb;b+=c.len,i++){const e=Math.min(nb,b+c.len);L.push({i,bar0:b,bars:e-b,b0:barStart(b),b1:barStart(e),part:e-b<c.len?1:0})}return L}
function ftphAt(beat){const c=ftphCfg(),p=barPos(Math.max(0,beat)),bar=p.bar-c.off;if(bar<0)return{phrase:0,barIn:p.bar,bars:c.off,start:p.bar===0};const k=Math.floor(bar/c.len);return{phrase:k+(c.off>0?1:0),barIn:bar-k*c.len,bars:c.len,start:bar-k*c.len===0&&p.inBar<1e-6}}
function ftphBeatTrack(t){return!!t&&t.kind!=='return'&&(fhRole(t)==='kick'||/\b(kick|drum|drums|beat|perc|hat|hats|clap|snare|bd)\b/i.test(String(t.name||''))||/drum|kit/i.test(String(t.inst&&(t.inst.type||t.inst.preset)||'')))}
function ftphActive(b0,b1){const r={n:0,beat:false,kick:false,tracks:[]};for(const t of S.tracks){if(t.kind==='return'||t.mute)continue;if(t.clips.some(c=>!c.mute&&c.start<b1-1e-6&&c.start+c.len>b0+1e-6)){r.n++;r.tracks.push(t.id);if(ftphBeatTrack(t))r.beat=true;if(fhRole(t)==='kick')r.kick=true}}return r}
/* how many bars from one end have at most 4 tracks playing, counted bar by bar */
function ftphEdge(end){const nb=ftphBars();let k=0;if(nb<=0)return 0;for(;k<nb;k++){const bar=end==='in'?k:nb-1-k,b0=barStart(bar),b1=barStart(bar+1);if(ftphActive(b0,b1).n>4)break}return k}
function ftphCheck(){const c=ftphCfg(),nb=ftphBars(),out=[];const add=(id,ok,t,why)=>out.push({id,ok,t,why});if(nb<=0){add('empty',false,'The song is empty','Put some clips in the arrangement; the check reads them.');return out}
  const inL=ftphEdge('in'),outL=ftphEdge('out'),endB=barStart(nb),inEnd=barStart(inL),outStart=barStart(nb-outL);
  const first=S.tracks.some(t=>t.kind!=='return'&&t.clips.some(x=>!x.mute&&x.start<=.25));
  add('start',first,first?'Starts on bar 1':'Nothing starts on bar 1','A DJ counts from the first beat. Move the first clip to the start or add a beat there.');
  const rem=(nb-c.off)%c.len;add('len',rem===0,rem===0?'Ends on a phrase ('+nb+' bars)':'Ends '+rem+' bars into a phrase ('+nb+' bars)','Phrases of '+c.len+' bars line up when the song ends on one. Add or cut '+(rem>c.len/2?c.len-rem:rem)+' bars so the mix-out lands on a phrase line.');
  const a=ftphActive(0,Math.max(inEnd,barStart(Math.min(nb,8))));add('inbeat',a.beat,a.beat?'Intro has a steady beat':'Intro has no kick or drum track','A mix-in needs a beat the next DJ can match. Start with the kick or a drum loop for the first phrase.');
  add('inlen',inL>=16,inL>=16?'Intro is '+inL+' bars with 4 tracks or fewer':'Intro is '+inL+' bars with 4 tracks or fewer','Aim for 16 bars or more of beat with little else, so the next record can be blended under it.');
  const zb=ftphActive(barStart(Math.max(0,nb-8)),endB);add('outbeat',zb.beat,zb.beat?'Outro has a steady beat':'Outro has no kick or drum track','Keep the kick or a drum loop to the end so the next record can be mixed in over it.');
  add('outlen',outL>=16,'Outro is '+outL+' bars with 4 tracks or fewer','Aim for 16 bars or more, ending on a phrase line, so there is room to mix out.');
  const tmp=(S.tempo||[]).some(p=>p.b<inEnd-1e-6||p.b>=outStart-1e-6),sg=sigList().some((g,i)=>i>0&&(g.b<inEnd-1e-6||g.b>=outStart-1e-6));add('steady',!tmp&&!sg,!tmp&&!sg?'Tempo and time signature are steady in both':'Tempo or time signature changes inside the intro or outro','A DJ can only beat-match a fixed tempo. Keep the first and last phrases at one tempo and one time signature.');
  const bad=(S.sections||[]).filter(s=>{const a=ftphAt(s.start);return Math.abs(a.barIn)>0||!a.start});if((S.sections||[]).length)add('secs',!bad.length,!bad.length?'Section markers sit on phrase lines':bad.length+' section marker'+(bad.length>1?'s':'')+' off the phrase lines','A marker that starts mid-phrase makes the arrangement feel off to dance to. Move it to the nearest phrase line: '+bad.slice(0,3).map(s=>esc(s.name)).join(', ')+'.');
  return out}
function ftphMark(){const nb=ftphBars();if(nb<=0)return 0;const c=ftphCfg(),cap=Math.max(c.len,Math.floor(nb/2/c.len)*c.len),inL=Math.min(cap,Math.max(c.len,Math.ceil(Math.max(ftphEdge('in'),1)/c.len)*c.len)),outL=Math.min(cap,Math.max(c.len,Math.ceil(Math.max(ftphEdge('out'),1)/c.len)*c.len));S.sections=S.sections||[];
  const has=n=>S.sections.some(s=>String(s.name).toLowerCase()===n),want=[];if(!has('intro'))want.push(['Intro',barStart(0),barStart(Math.min(nb,inL))-barStart(0)]);if(!has('outro')&&nb-outL>0)want.push(['Outro',barStart(nb-outL),barStart(nb)-barStart(nb-outL)]);
  if(!want.length)return 0;pushUndo();for(const[name,start,len]of want)S.sections.push({id:rid(),name,start,len,color:SECC[S.sections.length%SECC.length]});dirty=true;changed(false);ftphPaint();return want.length}
function ftphCss(){if(document.getElementById('ftphCss'))return;const st=document.createElement('style');st.id='ftphCss';st.textContent=`
.ftpx{display:flex;flex-direction:column;width:100%;height:100%;min-height:0;box-sizing:border-box;padding:6px 10px 8px;gap:6px;font:var(--fw5,500) var(--fs2,11px)/1.3 var(--ffu,Inter,system-ui,sans-serif);color:var(--tm-ink,#ececf1)}
.ftpx .ftp1{display:flex;gap:6px;align-items:center;flex-wrap:wrap}.ftpx .ftp1 span{color:var(--tm-mut,#8d93a0)}
.ftpx button{height:24px;padding:0 10px;border-radius:6px;border:1px solid var(--tm-line,rgba(255,255,255,.18));background:transparent;color:inherit;font:inherit;cursor:pointer}.ftpx button:hover{background:rgba(255,255,255,.08)}
.ftpx button.on{background:color-mix(in srgb,var(--tm-accent,#7aa2ff) 28%,transparent);border-color:var(--tm-accent,#7aa2ff)}
.ftpx canvas{width:100%;height:58px;display:block;border-radius:8px;background:rgba(255,255,255,.04);cursor:pointer}
.ftpx .ftpl{flex:1 1 auto;min-height:0;overflow:auto;display:flex;flex-direction:column;gap:3px}
.ftpx .ftpc{display:grid;grid-template-columns:18px 1fr;gap:2px 8px;padding:3px 6px;border-radius:7px}.ftpx .ftpc:hover{background:rgba(255,255,255,.05)}
.ftpx .ftpc i{font-style:normal;text-align:center;font-weight:700}.ftpx .ftpc.ok i{color:var(--tm-ok,#5fd38d)}.ftpx .ftpc.no i{color:var(--tm-warn,#ffb454)}
.ftpx .ftpc small{grid-column:2;color:var(--tm-mut,#8d93a0)}.ftpx .ftpc.ok small{display:none}
.ftpx .ftph{color:var(--tm-mut,#8d93a0);padding:2px 2px}
:root[data-theme="light"] .ftpx button:hover,:root[data-theme="light"] .ftpx .ftpc:hover{background:rgba(0,0,0,.06)}:root[data-theme="light"] .ftpx canvas{background:rgba(0,0,0,.04)}`;document.head.appendChild(st)}
function ftphDraw(){const w=FTPH.w;if(!w||w.hidden)return;const cv=w.querySelector('canvas');if(!cv)return;const dpr=(devicePixelRatio||1)*(ZOOM||1),cw=cv.clientWidth||400,ch=cv.clientHeight||58;
  if(cv.width!==Math.round(cw*dpr)||cv.height!==Math.round(ch*dpr)){cv.width=Math.round(cw*dpr);cv.height=Math.round(ch*dpr)}
  const g=cv.getContext('2d'),cs=getComputedStyle(w),hr=(window.LOOK&&typeof LOOK.hair==='function')?LOOK.hair(dpr):1/dpr,acc=cs.getPropertyValue('--tm-accent').trim()||'#7aa2ff',mut=cs.getPropertyValue('--tm-mut').trim()||'#8b8b97',ink=cs.getPropertyValue('--tm-ink').trim()||'#ececf1';
  g.setTransform(dpr,0,0,dpr,0,0);g.clearRect(0,0,cw,ch);const L=ftphList();if(!L.length)return;const tot=L[L.length-1].b1,X=b=>3+(cw-6)*b/tot,mx=Math.max(1,...L.map(p=>ftphActive(p.b0,p.b1).n));
  g.font='10px Inter,system-ui,sans-serif';g.textBaseline='top';
  for(const p of L){const a=ftphActive(p.b0,p.b1),x0=X(p.b0),x1=X(p.b1);g.globalAlpha=.12+.6*a.n/mx;g.fillStyle=acc;g.fillRect(x0+1,16,Math.max(1,x1-x0-2),ch-20);g.globalAlpha=1;
    if(a.kick){g.fillStyle=ink;g.globalAlpha=.8;g.fillRect(x0+3,ch-7,Math.max(1,x1-x0-6),2);g.globalAlpha=1}
    g.fillStyle=mut;g.fillText(String(p.i+1),x0+4,3)}
  g.strokeStyle=mut;g.globalAlpha=.55;g.lineWidth=hr;g.beginPath();for(const p of L){const x=Math.round(X(p.b0)/hr)*hr;g.moveTo(x,0);g.lineTo(x,ch)}g.stroke();g.globalAlpha=1}
function ftphPaint(){const w=FTPH.w;if(!w||w.hidden)return;const c=ftphCfg();w.querySelectorAll('[data-len]').forEach(b=>b.classList.toggle('on',+b.dataset.len===c.len));const o=w.querySelector('[data-off]');if(o&&document.activeElement!==o)o.value=c.off;
  const L=ftphList(),ck=ftphCheck();w.querySelector('.ftpl').innerHTML=(L.length?'<div class="ftph">'+L.length+' phrases of '+c.len+' bars over '+ftphBars()+' bars. Click the strip to move the playhead.</div>':'')+ck.map(x=>`<div class="ftpc ${x.ok?'ok':'no'}"><i>${x.ok?'✓':'!'}</i><span>${esc(x.t)}</span><small>${x.why}</small></div>`).join('');ftphDraw()}
function ftphOpen(){ftphCss();const z=ZOOM,vw=innerWidth/z,vh=innerHeight/z;
  const w=fwin('ftphWin','Phrases and DJ check',{x:Math.round(vw*.3),y:Math.round(vh*.14),w:Math.round(Math.min(500,vw*.42)),h:Math.round(Math.min(520,vh*.7))},()=>{});
  if(!FTPH.w||FTPH.w!==w){FTPH.w=w;w.querySelector('.fwt').title='Mark the song in phrases of 8, 16 or 32 bars and check that the intro and outro are mixable';
    w.querySelector('.fwb').innerHTML=`<div class="ftpx"><div class="ftp1"><span>Phrase</span>${[8,16,32].map(n=>`<button data-len="${n}" title="Phrases of ${n} bars">${n} bars</button>`).join('')}<span>Starts at bar offset</span><input data-off type="number" min="0" max="31" style="width:48px;height:22px" title="Bars before the first phrase begins (a pickup)"><button data-mk title="Add an Intro and an Outro section from the check (one undo step)">Mark intro and outro</button></div><canvas aria-label="Song in phrases"></canvas><div class="ftpl"></div></div>`;
    w.querySelector('.ftpx').addEventListener('click',e=>{const b=e.target.closest('[data-len]');if(b){ftphSet({len:+b.dataset.len});return}if(e.target.closest('[data-mk]')){const n=ftphMark();toast(n?'Added '+n+' section'+(n>1?'s':'')+'. Undo removes them.':'Intro and Outro sections exist already.');return}
      const cv=e.target.closest('canvas');if(cv){const L=ftphList();if(!L.length)return;const r=cv.getBoundingClientRect(),f=Math.max(0,Math.min(1,(e.clientX-r.left-3)/(r.width-6))),bt=f*L[L.length-1].b1,p=L.find(q=>bt<q.b1)||L[L.length-1];if(!play.on){pos=p.b0;dirty=true;try{syncTransportUI()}catch(x){}}}});
    w.querySelector('[data-off]').addEventListener('change',e=>{ftphSet({off:+e.target.value||0})});w.querySelector('[data-off]').addEventListener('keydown',e=>e.stopPropagation());
  }
  w.hidden=false;ftphPaint();return w}
try{SCA.push({id:'arr.phrases',g:'view',l:'Phrases and DJ check (phrase lines of 8, 16 or 32 bars, is the intro and outro mixable)',d:'',ic:'M3 5v10M8 5v10M13 5v10M17 5v10',run:()=>{ftphOpen();return true}});SCM.set('arr.phrases',SCA[SCA.length-1])}catch(e){}
FT_HOOKS.phrases={cfg:ftphCfg,set:ftphSet,list:ftphList,at:ftphAt,check:ftphCheck,mark:ftphMark,open:ftphOpen};
