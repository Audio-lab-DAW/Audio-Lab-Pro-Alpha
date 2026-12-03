/* v0.575 (task FT-F13): MIDI file import. Drop a .mid file on the arrangement (or use Import MIDI file…): a small sheet lists the tracks
   (channel 10 becomes a Drum kit, low parts a Sub bass, the rest a Saw lead), the file's tempo changes and time signatures can be taken over,
   one undo step. Format 0 and 1 (and 2 as one), running status, note-on with velocity 0, pitch bend and a few controllers; SMPTE timing is refused.
   Beats are ticks / PPQ, so nothing depends on the tempo. A part with several channels becomes one track per channel. */
const FTM={CC:[1,11,64,71,74,91,93]};
function ftmParse(u8){
  const b=u8 instanceof Uint8Array?u8:new Uint8Array(u8),dv=new DataView(b.buffer,b.byteOffset,b.byteLength),str=(o,n)=>String.fromCharCode(...b.subarray(o,o+n));
  if(b.length<14||str(0,4)!=='MThd')throw new Error('Not a MIDI file');
  const hl=dv.getUint32(4),fmt=dv.getUint16(8),ntr=dv.getUint16(10),div=dv.getUint16(12);
  if(div&0x8000)throw new Error('SMPTE timing is not supported');const PPQ=div||480;
  let o=8+hl;const out={fmt,ppq:PPQ,tempos:[],sigs:[],tracks:[],end:0};const rawT=[];
  for(let ti=0;ti<ntr&&o+8<=b.length;ti++){
    const id=str(o,4),len=dv.getUint32(o+4);o+=8;const e=Math.min(b.length,o+len);if(id!=='MTrk'){o=e;ti--;continue}
    let p=o,t=0,rs=0,name='';const open=new Map(),chans=new Map();
    const vlq=()=>{let n=0,c;do{c=b[p++];n=n*128+(c&127)}while(c&128&&p<e);return n};
    const ch=c=>{let C=chans.get(c);if(!C){C={ch:c,notes:[],cc:{}};chans.set(c,C)}return C};
    while(p<e){
      t+=vlq();let st=b[p];
      if(st===0xFF){const ty=b[p+1];p+=2;const n=vlq(),d=b.subarray(p,p+n);p+=n;
        if(ty===0x03&&!name)name=String.fromCharCode(...d).replace(/[^\x20-\x7e]/g,'').trim();
        else if(ty===0x51&&n===3){const u=d[0]<<16|d[1]<<8|d[2];if(u>0)out.tempos.push({b:t/PPQ,bpm:60e6/u})}
        else if(ty===0x58&&n>=2)out.sigs.push({b:t/PPQ,n:d[0]||4,d:Math.pow(2,d[1])||4});
        else if(ty===0x2F)break;continue}
      if(st===0xF0||st===0xF7){p++;const n=vlq();p+=n;continue}
      if(st&128){rs=st;p++}else st=rs;
      if(!st){p=e;break}
      const k=st>>4,c=st&15;
      if(k===0xC||k===0xD){p+=1;continue}
      const d1=b[p++],d2=b[p++];
      if(k===0x9&&d2>0){const q=c+':'+d1;if(!open.has(q))open.set(q,[]);open.get(q).push({p:d1,s:t/PPQ,v:d2/127})}
      else if(k===0x8||k===0x9){const L=open.get(c+':'+d1);if(L&&L.length){const n=L.shift();n.l=Math.max(1/64,t/PPQ-n.s);ch(c).notes.push(n)}}
      else if(k===0xE){const v=(d2<<7|d1)/16383;(ch(c).cc.pb=ch(c).cc.pb||[]).push({b:t/PPQ,v:+v.toFixed(4)})}
      else if(k===0xB&&FTM.CC.includes(d1))(ch(c).cc[d1]=ch(c).cc[d1]||[]).push({b:t/PPQ,v:+(d2/127).toFixed(4)});
    }
    for(const[q,L]of open)for(const n of L){n.l=Math.max(1/64,t/PPQ-n.s);ch(+q.split(':')[0]).notes.push(n)}
    rawT.push({name,chans:[...chans.values()].filter(C=>C.notes.length),end:t/PPQ});o=e;
  }
  for(const T of rawT){out.end=Math.max(out.end,T.end);const many=T.chans.length>1;
    for(const C of T.chans){C.notes.sort((a,z)=>a.s-z.s||a.p-z.p);
      for(const k in C.cc){const P=[];for(const q of C.cc[k]){const l=P[P.length-1];if(l&&l.b===q.b)l.v=q.v;else if(!l||l.v!==q.v)P.push(q)}C.cc[k]=P}
      const drum=C.ch===9,ps=C.notes.map(n=>n.p).sort((a,z)=>a-z),med=ps[ps.length>>1];
      out.tracks.push({name:(T.name||(drum?'Drums':'Part '+(out.tracks.length+1)))+(many?' ch '+(C.ch+1):''),ch:C.ch,drum,notes:C.notes,cc:C.cc,
        preset:drum?'drums':med<52?'sub':'saw'})}}
  out.tempos.sort((a,z)=>a.b-z.b);out.sigs.sort((a,z)=>a.b-z.b);return out}
function ftmAsk(name,info,canTempo){return new Promise(res=>{let m=document.getElementById('ftmq');if(m)m.remove();m=document.createElement('div');m.id='ftmq';m.className='modal';
  const bpm=info.tempos.length?Math.round(info.tempos[0].bpm*100)/100:0,sg=info.sigs.length?info.sigs[0].n+'/'+info.sigs[0].d:'',nn=info.tracks.reduce((a,t)=>a+t.notes.length,0);
  m.innerHTML=`<div class="sheet lg" role="dialog" aria-label="Import MIDI file"><div class="sh"><b>Import “${esc(name)}”</b></div><div class="impb"><div class="impi"><span>${info.tracks.length} track${info.tracks.length===1?'':'s'}</span><span>${nn} notes</span>${bpm?`<span>${bpm} BPM${info.tempos.length>1?' (changes)':''}</span>`:''}${sg?`<span>${sg}</span>`:''}</div>
   <div class="impo">${info.tracks.map((t,i)=>`<label class="impc"><input type="checkbox" data-i="${i}" checked><b>${esc(t.name)}</b><span>${t.notes.length} notes · ${t.drum?'Drum kit':PRESETS[t.preset].name}</span></label>`).join('')}</div>
   ${canTempo&&(bpm||sg)?`<label class="chk"><input type="checkbox" id="ftmT" checked> Use the file's tempo${info.tempos.length>1?' changes':''} and time signature${S.tracks.some(t=>t.clips.length)?'. Existing clips keep their bar positions':''}</label>`:''}</div>
   <div class="sf"><span></span><button type="button" id="ftmX">Cancel</button><button class="pri" id="ftmOK">Import</button></div></div>`;document.body.appendChild(m);
  const done=v=>{m.remove();res(v)};m.querySelector('#ftmX').onclick=()=>done(null);
  m.querySelector('#ftmOK').onclick=()=>done({sel:[...m.querySelectorAll('input[data-i]')].filter(x=>x.checked).map(x=>+x.dataset.i),tempo:!!(m.querySelector('#ftmT')&&m.querySelector('#ftmT').checked)});
  m.addEventListener('keydown',e=>{if(e.key==='Escape')done(null);if(e.key==='Enter'&&!e.target.closest('button'))m.querySelector('#ftmOK').click()});setTimeout(()=>m.querySelector('#ftmOK').focus(),30)})}
function ftmApply(info,sel,useTempo,at,fname){
  if(!sel.length&&!useTempo)return 0;pushUndo();at=Math.max(0,at||0);
  if(useTempo&&at===0){
    if(info.tempos.length){S.bpm=Math.round(info.tempos[0].bpm*100)/100;const T=[];for(const q of info.tempos.slice(1)){const l=T[T.length-1]||{bpm:S.bpm};if(Math.abs(l.bpm-q.bpm)>.005)T.push({b:q.b,bpm:Math.round(q.bpm*100)/100,ramp:false})}S.tempo=T.length?T:undefined;if(!T.length)delete S.tempo;const bi=document.getElementById('bpm');if(bi)bi.value=S.bpm}
    if(info.sigs.length){const f=info.sigs[0];S.sigs=[];if(f.b===0){S.sigN=f.n;S.sigD=f.d}for(const g of info.sigs)if(g.b>0)S.sigs.push({b:g.b,n:g.n,d:g.d});else if(g===f){}else{}}
    tmpEdit();if(typeof syncSigUI==='function')syncSigUI()}
  let n=0;const made=[];
  for(const i of sel){const T=info.tracks[i];if(!T||!T.notes.length)continue;
    const t=mkTrack('inst',T.preset,T.name);let end=0;
    const notes=T.notes.map(q=>{let p=q.p;if(T.drum&&p===35)p=36;end=Math.max(end,q.s+q.l);return{p,s:+q.s.toFixed(5),l:+q.l.toFixed(5),v:Math.max(.01,Math.min(1,q.v))}});
    let k=0;while(barStart(k)<at+end-1e-6&&k<9999)k++;const len=Math.max(1,barStart(k)-at);
    const c=mkClip({start:at,len,name:T.name,notes});
    const cc=Object.keys(T.cc||{});if(cc.length){c.cc={};for(const q of cc)c.cc[q]=T.cc[q].map(x=>({b:+x.b.toFixed(5),v:x.v}))}
    t.clips.push(c);S.tracks.push(t);made.push(t);n+=notes.length}
  if(made.length)selT=made[0].id;changed(true);dirty=true;if(typeof renderTracks==='function'){try{renderTracks()}catch(e){}}return{tracks:made.length,notes:n}}
async function ftmImport(file,at){
  let info;try{info=ftmParse(await file.arrayBuffer())}catch(e){toast('Could not read '+file.name+': '+e.message+'.');return null}
  if(!info.tracks.length){toast(file.name+' has no notes.');return null}
  const nm=file.name.replace(/\.[^.]+$/,''),ch=await ftmAsk(nm,info,!at);if(!ch)return null;
  const r=ftmApply(info,ch.sel,ch.tempo,at,nm);if(r)toast('Imported '+r.tracks+' track'+(r.tracks===1?'':'s')+' with '+r.notes+' notes from '+nm+'.');return r}
function ftmPick(){const i=document.createElement('input');i.type='file';i.accept='.mid,.midi,audio/midi';i.onchange=()=>{const f=i.files[0];if(f)ftmImport(f,0)};i.click()}
{const _imp=importFiles;importFiles=async function(files,tid,at,idx){files=[...files];const m=files.filter(f=>/\.midi?$/i.test(f.name));if(m.length){files=files.filter(f=>!m.includes(f));for(const f of m)await ftmImport(f,Math.max(0,+at||0))}return files.length?_imp.call(this,files,tid,at,idx):undefined}}
{const f=document.getElementById('file');if(f&&!/\.mid/.test(f.accept))f.accept+=',.mid,.midi'}
FT_HOOKS.midiImport={parse:ftmParse,apply:ftmApply,import:ftmImport,pick:ftmPick};
