/* v0.577 (task FT-F12): Chord track and progression tool. The song keeps one chord list (S.chords, optional: {b start beat, l beats, r root 0 to 11, q quality}).
   A window shows the chords as a strip, edits the selected chord, fills a ready-made progression in the project key (pop, sad, 50s, minor epic, Andalusian,
   ii V I, psy) and writes the chords as notes into the open clip, a new chord track or a new bass track (roots). Each press is one undo step.
   FT_HOOKS.chords.at(beat) tells other tools which chord sounds at a beat. */
const FTC={el:null,open:false,sel:0,pre:'pop',bars:4,sev:false,start:1,voice:'block',oct:4,
  Q:{maj:['',[0,4,7]],min:['m',[0,3,7]],dim:['dim',[0,3,6]],aug:['aug',[0,4,8]],sus2:['sus2',[0,2,7]],sus4:['sus4',[0,5,7]],maj7:['maj7',[0,4,7,11]],min7:['m7',[0,3,7,10]],dom7:['7',[0,4,7,10]]},
  PRE:[['pop','Pop: I V vi IV',[1,5,6,4]],['sad','Sad: vi IV I V',[6,4,1,5]],['fif','50s: I vi IV V',[1,6,4,5]],['epic','Epic: i VI III VII',[1,6,3,7]],['and','Andalusian: i VII VI V',[1,7,6,5]],['ii','Jazz turn: ii V I I',[2,5,1,1]],['psy','Psy: i i VI VII',[1,1,6,7]]],
  NN:['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']};
function ftcList(){return Array.isArray(S.chords)?S.chords:[]}
function ftcName(c){return FTC.NN[((c.r%12)+12)%12]+(FTC.Q[c.q]||FTC.Q.maj)[0]}
function ftcPcs(c){return(FTC.Q[c.q]||FTC.Q.maj)[1].map(i=>(c.r+i)%12)}
function ftcAt(beat){for(const c of ftcList())if(beat>=c.b-1e-9&&beat<c.b+c.l-1e-9)return{r:c.r,q:c.q,name:ftcName(c),pcs:ftcPcs(c),b:c.b,l:c.l};return null}
function ftcDeg(key,deg,sev){let sc=SCALES[key.scale];if(!sc||sc.length!==7)sc=/minor/.test(key.scale)?SCALES.minor:SCALES.major;
  const d=(deg-1)%7,at=i=>sc[(d+i)%7]+((d+i)>=7?12:0),root=at(0),iv=i=>((at(i)-root)%12+12)%12,t=iv(2),f=iv(4);
  let q=t===4&&f===7?'maj':t===3&&f===7?'min':t===3&&f===6?'dim':t===4&&f===8?'aug':t===4?'maj':'min';
  if(sev){const s=iv(6);if(q==='maj'&&s===11)q='maj7';else if(q==='maj'&&s===10)q='dom7';else if(q==='min'&&s===10)q='min7'}
  return{r:((key.root+root)%12+12)%12,q}}
function ftcKey(){try{return FT_HOOKS.projectKey()}catch(e){return{root:0,scale:'major'}}}
function ftcFill(preId,bars,sev,startBar){const p=FTC.PRE.find(x=>x[0]===preId)||FTC.PRE[0],key=ftcKey(),out=[];
  const b0=barStart(Math.max(0,(startBar|0)-1)),n=Math.max(1,bars|0);
  for(let i=0;i<n;i++){const k=ftcDeg(key,p[2][i%p[2].length],sev),a=barStart(Math.max(0,(startBar|0)-1)+i),e=barStart(Math.max(0,(startBar|0)-1)+i+1);out.push({b:+a.toFixed(5),l:+(e-a).toFixed(5),r:k.r,q:k.q})}
  pushUndo();S.chords=out;FTC.sel=0;changed(false);dirty=true;ftcPaint();return out}
function ftcNotes(c,voice,oct){const base=12*(oct+1)+c.r-(c.r>=6?12:0),iv=(FTC.Q[c.q]||FTC.Q.maj)[1],out=[];
  if(voice==='bass'){return[{p:Math.max(24,36+c.r-(c.r>=7?12:0)),s:0,l:c.l*.95,v:.9}]}
  if(voice==='arp'){const st=.5;for(let t=0,i=0;t<c.l-1e-9;t+=st,i++)out.push({p:base+iv[i%iv.length]+(i%(iv.length*2)>=iv.length?12:0),s:+t.toFixed(5),l:+Math.min(st*.9,c.l-t).toFixed(5),v:i%2?.6:.8});return out}
  iv.forEach((x,i)=>out.push({p:base+x,s:voice==='strum'?+(i*.06).toFixed(5):0,l:+(c.l*.98-(voice==='strum'?i*.06:0)).toFixed(5),v:.75}));return out}
function ftcWrite(o,voice,mode){const c=o.c,a=c.off||0,notes=[];
  for(const h of ftcList()){const s0=Math.max(h.b,c.start),e0=Math.min(h.b+h.l,c.start+c.len);if(e0-s0<1e-6)continue;
    for(const n of ftcNotes({...h,l:e0-s0},voice,FTC.oct))notes.push({...n,s:+(n.s+s0-c.start+a).toFixed(5),l:+Math.min(n.l,e0-s0-n.s).toFixed(5)})}
  return notes.length?ftgPlace(o,notes.filter(n=>n.l>0),mode||'rep'):0}
function ftcToClip(voice){const o=typeof ftgClip==='function'?ftgClip():null;if(!ftcList().length){toast('Add some chords first.');return 0}
  if(!o){toast('Open a MIDI clip in the piano roll first, or use New chord track.');return 0}const n=ftcWrite(o,voice||FTC.voice);toast(n?'Wrote '+n+' notes of the chords into the clip.':'No chord falls inside this clip.');return n}
function ftcToTrack(voice){const L=ftcList();if(!L.length){toast('Add some chords first.');return null}voice=voice||FTC.voice;
  const a=Math.min(...L.map(x=>x.b)),e=Math.max(...L.map(x=>x.b+x.l));let k=0;while(barStart(k)<e-1e-6&&k<9999)k++;const len=Math.max(1,barStart(k)-a);
  pushUndo();const bass=voice==='bass',t=mkTrack('inst',bass?'sub':'keys',bass?'Chord roots':'Chords'),notes=[];
  for(const h of L)for(const n of ftcNotes(h,voice,FTC.oct))notes.push({...n,s:+(n.s+h.b-a).toFixed(5)});
  t.clips.push(mkClip({start:a,len,name:bass?'Chord roots':'Chords',notes}));S.tracks.push(t);selT=t.id;changed(true);dirty=true;try{renderTracks()}catch(e){}toast('Made the track '+t.name+' with '+notes.length+' notes.');return t}
function ftcEdit(f){const L=ftcList(),c=L[FTC.sel];if(!c)return;pushUndo();f(c);changed(false);dirty=true;ftcPaint()}
function ftcAdd(){const L=ftcList().slice(),l=L[L.length-1],b=l?l.b+l.l:barStart(Math.max(0,FTC.start-1)),e=barStart(barPos(b).bar+1);pushUndo();L.push({b:+b.toFixed(5),l:+Math.max(1,e-b).toFixed(5),r:l?l.r:ftcKey().root,q:l?l.q:'maj'});S.chords=L;FTC.sel=L.length-1;changed(false);dirty=true;ftcPaint()}
function ftcDel(){const L=ftcList().slice();if(!L.length)return;pushUndo();L.splice(Math.min(FTC.sel,L.length-1),1);S.chords=L.length?L:undefined;if(!L.length)delete S.chords;FTC.sel=Math.max(0,Math.min(FTC.sel,L.length-1));changed(false);dirty=true;ftcPaint()}
function ftcClear(){if(!ftcList().length)return;pushUndo();delete S.chords;FTC.sel=0;changed(false);dirty=true;ftcPaint()}
function ftcPaint(){const el=FTC.el;if(!el)return;const q=s=>el.querySelector(s),L=ftcList(),tot=L.reduce((a,c)=>a+c.l,0)||1;if(FTC.sel>=L.length)FTC.sel=Math.max(0,L.length-1);
  q('[data-a="strip"]').innerHTML=L.length?L.map((c,i)=>`<button class="cell${i===FTC.sel?' on':''}" data-i="${i}" style="flex:${c.l/tot} 1 0" title="Bar ${barPos(c.b).bar}, ${c.l} beats. Click to edit.">${ftcName(c)}<small>${barPos(c.b).bar}</small></button>`).join(''):'<span class="none">No chords yet. Pick a progression below or press Add chord.</span>';
  const c=L[FTC.sel],v=(a,x)=>{const e=q('[data-a="'+a+'"]');if(e&&e.value!==String(x))e.value=x};
  q('.ftcsel').classList.toggle('off',!c);if(c){v('r',c.r);v('q',c.q);v('l',c.l>=1?c.l:1)}
  v('pre',FTC.pre);v('bars',FTC.bars);v('start',FTC.start);v('voice',FTC.voice);v('oct',FTC.oct);q('[data-a="sev"]').checked=FTC.sev;
  const k=ftcKey();q('[data-a="key"]').textContent='Key: '+FTC.NN[k.root]+(k.scale==='none'?'':' '+k.scale)}
function ftcBuild(){if(FTC.el)return FTC.el;const st=document.createElement('style');st.textContent=`
.ftc{position:fixed;z-index:45;width:440px;display:flex;flex-direction:column;gap:9px;padding:10px 12px;background:var(--tm-panel,#121216);border:1px solid rgba(255,255,255,.13);border-radius:12px;box-shadow:0 18px 50px rgba(0,0,0,.55);color:var(--tm-ink,#ececf1);font:400 12px Inter,system-ui,sans-serif}
.ftc[hidden]{display:none!important}.ftc b{font-weight:600;font-size:13px}.ftc .h{display:flex;align-items:center;gap:8px}.ftc .h span{flex:1;color:var(--tm-mut,#9f9fab)}
.ftc .strip{display:flex;gap:3px;min-height:46px}.ftc .strip .none{color:var(--tm-mut,#9f9fab);align-self:center}
.ftc .cell{min-width:34px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;font-weight:600;font-size:13px;border-radius:7px;border:1px solid rgba(255,255,255,.14);background:rgba(255,255,255,.04);color:inherit}
.ftc .cell small{font-weight:400;font-size:10px;color:var(--tm-mut,#9f9fab)}.ftc .cell.on{border-color:var(--tm-accentFill,#2f6fe6);background:color-mix(in srgb,var(--tm-accentFill,#2f6fe6) 28%,transparent)}
.ftc .row{display:flex;align-items:center;gap:8px;flex-wrap:wrap}.ftc .row>span{width:64px;color:var(--tm-mut,#9f9fab)}.ftc .row.off{opacity:.45;pointer-events:none}.ftc select,.ftc input[type=number]{min-height:24px;font-size:12px}.ftc input[type=number]{width:60px}
.ftc button.bt{min-height:24px;padding:0 8px;font-size:12px;border-radius:6px;border:1px solid rgba(255,255,255,.12);background:transparent;color:inherit}.ftc button.pri{background:var(--tm-accentFill,#2f6fe6);border-color:transparent;color:var(--tm-onAccent,#fff)}.ftc .sp{flex:1}.ftc hr{width:100%;border:0;border-top:1px solid rgba(255,255,255,.1);margin:0}`;document.head.appendChild(st);
  const el=document.createElement('div');el.className='ftc';el.hidden=true;el.setAttribute('role','dialog');el.setAttribute('aria-label','Chord track');
  const NO=FTC.NN.map((n,i)=>`<option value="${i}">${n}</option>`).join('');
  const QL={maj:'Major',min:'Minor',dim:'Diminished',aug:'Augmented',sus2:'Sus2',sus4:'Sus4',maj7:'Major 7',min7:'Minor 7',dom7:'Dominant 7'};
  el.innerHTML=`<div class="h"><b>Chord track</b><span data-a="key"></span><button class="bt" data-a="x" title="Close (Esc)" aria-label="Close" style="min-height:22px">✕</button></div>
<div class="strip" data-a="strip"></div>
<div class="row ftcsel"><span>Chord</span><select data-a="r" title="Root note of the selected chord">${NO}</select><select data-a="q" title="Quality of the selected chord">${Object.keys(FTC.Q).map(k=>`<option value="${k}">${QL[k]}</option>`).join('')}</select>
 <select data-a="l" title="Length of the selected chord">${[1,2,4,8,16].map(b=>`<option value="${b}">${b} beat${b>1?'s':''}</option>`).join('')}</select></div>
<div class="row"><button class="bt" data-a="add" title="Add a chord after the last one">Add chord</button><button class="bt" data-a="del" title="Remove the selected chord">Remove</button><button class="bt" data-a="clr" title="Remove every chord">Clear</button></div><hr>
<div class="row"><span>Progression</span><select data-a="pre" title="A ready-made chord progression in the song's key">${FTC.PRE.map(p=>`<option value="${p[0]}">${p[1]}</option>`).join('')}</select>
 <select data-a="bars" title="How many bars to fill">${[4,8,16,32].map(n=>`<option value="${n}">${n} bars</option>`).join('')}</select></div>
<div class="row"><span>From bar</span><input type="number" data-a="start" min="1" max="999" title="The bar where the chords start"><label title="Use seventh chords where the key allows"><input type="checkbox" data-a="sev"> 7ths</label><i class="sp"></i><button class="bt pri" data-a="fill" title="Replace the chords with this progression. One undo step.">Fill</button></div><hr>
<div class="row"><span>Voicing</span><select data-a="voice" title="How the chords are played"><option value="block">Block chords</option><option value="strum">Strum</option><option value="arp">Arpeggio</option><option value="bass">Roots only (bass)</option></select>
 <select data-a="oct" title="Octave of the chords">${[2,3,4,5].map(o=>`<option value="${o}">Octave ${o}</option>`).join('')}</select></div>
<div class="row"><button class="bt pri" data-a="toclip" title="Write the chords as notes into the clip open in the piano roll. One undo step.">Into open clip</button><button class="bt" data-a="totrack" title="Make a new instrument track with the chords">New chord track</button><button class="bt" data-a="tobass" title="Make a new bass track that plays the chord roots">New bass track</button></div>`;
  document.body.appendChild(el);FTC.el=el;
  el.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;const d=b.dataset;if(d.i!==undefined){FTC.sel=+d.i;ftcPaint();return}
    ({x:ftcClose,add:ftcAdd,del:ftcDel,clr:ftcClear,fill:()=>ftcFill(FTC.pre,FTC.bars,FTC.sev,FTC.start),toclip:()=>ftcToClip(),totrack:()=>ftcToTrack(FTC.voice==='bass'?'block':FTC.voice),tobass:()=>ftcToTrack('bass')})[d.a]?.()});
  el.addEventListener('change',e=>{const a=e.target.dataset.a,v=e.target.value;if(a==='r')ftcEdit(c=>c.r=+v);else if(a==='q')ftcEdit(c=>c.q=v);else if(a==='l')ftcEdit(c=>c.l=+v);
    else if(a==='pre')FTC.pre=v;else if(a==='bars')FTC.bars=+v;else if(a==='start')FTC.start=Math.max(1,+v|0||1);else if(a==='voice')FTC.voice=v;else if(a==='oct')FTC.oct=+v;else if(a==='sev')FTC.sev=e.target.checked;ftcPaint()});
  el.addEventListener('keydown',e=>{if(e.key==='Escape'){ftcClose();e.stopPropagation()}});return el}
function ftcOpen(){const el=ftcBuild(),z=ZOOM||1;el.hidden=false;FTC.open=true;el.style.left=Math.max(4,(innerWidth/z-450)/2)+'px';el.style.top='84px';ftcPaint();return true}
function ftcClose(){if(FTC.el)FTC.el.hidden=true;FTC.open=false}
FT_HOOKS.chords={open:ftcOpen,close:ftcClose,at:ftcAt,list:ftcList,fill:ftcFill,degree:ftcDeg,notes:ftcNotes,toClip:ftcToClip,toTrack:ftcToTrack,name:ftcName,state:FTC};
