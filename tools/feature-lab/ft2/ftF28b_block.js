/* v0.6xx (task FT-F28b, lane I2): Mastering page export. The album is mixed sample by sample from ftF28Layout and the same fades as ftF28Env
   (no Web Audio graph, so two exports are byte-identical), then the export safety limiter (sqExLimit, -1 dBTP, only when needed) and TPDF dither.
   Kinds: cd = one WAV and a cue sheet (44.1 kHz, 16 bit, track marks on CD frames, pauses as INDEX 00); songs, hr = one WAV per song, gapless
   (a song's file runs from its mark to the next mark, so a pause stays at the end of the song before and a crossfade at the start of the song after).
   DDP is left for the native app (needs a verified writer). */
const FT28B={K:{cd:{sr:44100,bits:16,cue:1,l:'CD: one WAV and a cue sheet',sub:'44.1 kHz, 16 bit, track marks on CD frames; for burning or a pressing plant'},
  songs:{sr:44100,bits:16,l:'One WAV per song, CD quality',sub:'44.1 kHz, 16 bit, gapless: pauses stay at the end of the song before'},
  hr:{sr:48000,bits:24,l:'One WAV per song, 24 bit',sub:'48 kHz, 24 bit, gapless; for streaming distributors'}},last:null};
function ftF28bTitle(){const A=ftF28Alb(false);return String((A&&A.n)||'Album').trim()||'Album'}
async function ftF28bRate(b,sr){let r=null;try{if(typeof sqRsGet==='function')r=await sqRsGet(b,sr)}catch(e){r=null}if(r&&r.sampleRate===sr)return r;
  const n=Math.max(1,Math.ceil(b.duration*sr)),oc=new OfflineAudioContext(Math.min(2,b.numberOfChannels),n,sr),x=oc.createBufferSource();x.buffer=b;x.connect(oc.destination);x.start(0);return await oc.startRendering()}
/* the album as two Float32Arrays at sr: each song at its start sample, times its gain and fades */
async function ftF28bMix(sr,prog){const{L,total}=ftF28Layout();if(!L.length)return null;const N=Math.max(1,Math.ceil(total*sr)),ch=[new Float32Array(N),new Float32Array(N)];
  for(let i=0;i<L.length;i++){const l=L[i],it=l.it;let b=ftF28Buf(it);if(!b)throw new Error('the audio of "'+it.n+'" is missing');if(b.sampleRate!==sr)b=await ftF28bRate(b,sr);
    const n=b.length,o=Math.round(l.t0*sr),g0=Math.pow(10,(+it.g||0)/20),fi=(+it.fi||0)*sr,fo=(+it.fo||0)*sr,fc=it.fc;
    for(let c=0;c<2;c++){const x=b.getChannelData(Math.min(c,b.numberOfChannels-1)),y=ch[c],m=Math.min(n,N-o);
      for(let j=0;j<m;j++){let g=g0;if(j<fi)g*=ftF28Shape(j/fi,fc);if(fo>0&&j>n-fo)g*=ftF28Shape((n-j)/fo,fc);y[o+j]+=x[j]*g}}
    if(prog)prog((i+1)/L.length);await new Promise(r=>setTimeout(r,0))}
  return{ch,sr,N,L,total}}
/* track marks: samples, on CD frames (588 samples) at 44.1 kHz; pregap = where the pause before a song starts */
function ftF28bMarks(L,sr){const q=sr===44100?588:1,sn=t=>Math.round(t*sr/q)*q;return L.map((l,i)=>{const m=sn(l.t0),p=i?sn(L[i-1].t1):0;return{m,pg:p<m?p:null,len:l.len,n:l.it.n}})}
function ftF28bFrames(s){const f=Math.round(s/588);return String(Math.floor(f/4500)).padStart(2,'0')+':'+String(Math.floor(f/75)%60).padStart(2,'0')+':'+String(f%75).padStart(2,'0')}
function ftF28bCue(M,title,wavName){const qt=s=>'"'+String(s).replace(/"/g,"'").replace(/[\r\n]+/g,' ').slice(0,80)+'"';
  const o=['REM COMMENT "Fortuan 4:2:1"','TITLE '+qt(title),'FILE '+qt(wavName)+' WAVE'];
  M.forEach((k,i)=>{o.push('  TRACK '+String(i+1).padStart(2,'0')+' AUDIO','    TITLE '+qt(k.n));if(k.pg!=null)o.push('    INDEX 00 '+ftF28bFrames(k.pg));o.push('    INDEX 01 '+ftF28bFrames(k.m))});return o.join('\r\n')+'\r\n'}
/* limiter (only above -1 dBTP) and TPDF dither, in place; the seed is fixed, so the same album gives the same bytes */
function ftF28bFinish(ch,sr,bits){const lim=typeof sqExLimit==='function'?sqExLimit(ch,sr):{on:false};let pk=0;
  if(bits<32){const m=Math.pow(2,bits-1)-1,q=1/m,R=seedRng('album|'+bits);for(const a of ch)for(let i=0;i<a.length;i++){let y=Math.round((a[i]+(R()-R())*q)*m)/m;y=y>1?1:y<-1?-1:y;a[i]=y}}
  for(const a of ch)for(let i=0;i<a.length;i++){const v=a[i]<0?-a[i]:a[i];if(v>pk)pk=v}return{lim,pk}}
function ftF28bSafe(s){return String(s||'').replace(/[\\/:*?"<>|]/g,'-').replace(/\s+/g,' ').trim().slice(0,80)||'Untitled'}
/* builds the files; o.save===false returns them without saving (tests, hooks) */
async function ftF28bExport(kind,o){o=o||{};const K=FT28B.K[kind];if(!K)return null;if(FT28.busy){toast('The album is busy, try again in a moment.');return null}
  const its=ftF28Items();if(!its.length){toast('Add songs to the album first.');return null}const miss=its.filter(it=>!ftF28Buf(it));if(miss.length){toast('The audio of "'+miss[0].n+'" is missing: render it again or remove it.');return null}
  ftF28Stop();FT28.busy=true;const set=t=>{FT28.msg=t;ftF28PaintMsg()};ftF28Paint();let res=null;
  try{set('Mixing the album… 0 %');const X=await ftF28bMix(K.sr,q=>set('Mixing the album… '+Math.round(q*90)+' %'));set('Limiter and dither…');await new Promise(r=>setTimeout(r,0));
    const fin=ftF28bFinish(X.ch,K.sr,K.bits),M=ftF28bMarks(X.L,K.sr),title=ftF28bTitle(),base=ftF28bSafe(title),files=[],warn=[];
    if(K.cue){const wn=base+'.wav';files.push({name:wn,data:ENC.wav(X.ch,K.sr,K.bits)},{name:base+'.cue',data:new TextEncoder().encode(ftF28bCue(M,title,wn))});
      if(X.total>79*60+57)warn.push('the album is longer than a CD holds (79:57)');const sh=M.filter(k=>k.len<4);if(sh.length)warn.push(sh.length+' song'+(sh.length>1?'s are':' is')+' shorter than the 4 s a CD track needs')}
    else{M.forEach((k,i)=>{const a=i?k.m:Math.min(k.m,X.N),b=i<M.length-1?M[i+1].m:X.N,s=Math.max(0,Math.min(a,X.N)),e=Math.max(s+1,Math.min(b,X.N));
        files.push({name:String(i+1).padStart(2,'0')+' '+ftF28bSafe(k.n)+'.wav',data:ENC.wav(X.ch.map(c=>c.subarray(s,e)),K.sr,K.bits)})})}
    res={kind,files,marks:M,sr:K.sr,bits:K.bits,N:X.N,lim:fin.lim,pk:fin.pk,warn,title};FT28B.last=res;
    if(o.save!==false){set('Saving…');const z=new Uint8Array(await ENC.zip(files).arrayBuffer()),fn=base+(kind==='cd'?' (CD)':'')+'.zip',r=await saveOut(fn,z);res.saved=r;
      if(r&&r.ok)toast('Saved '+fn+': '+(kind==='cd'?'the album WAV and its cue sheet':files.length+' songs')+'. '+(fin.lim.on?'The safety limiter caught peaks above -1 dBTP (up to '+(+fin.lim.gr||0).toFixed(1)+' dB).':'The limiter did not touch it.')+(warn.length?' Note: '+warn.join('; ')+'.':''));
      else if(r&&r.declined)toast('Export cancelled.');else toast('The album is rendered but could not be saved: '+((r&&r.why)||[]).join('; '))}}
  catch(e){toast('The album export failed: '+(e&&e.message||e))}
  finally{FT28.busy=false;FT28.msg='';ftF28Paint()}return res}
function ftF28bMenu(x,y){openMenu(x,y,Object.keys(FT28B.K).map(k=>({label:FT28B.K[k].l,sub:FT28B.K[k].sub,act:()=>ftF28bExport(k)})))}
{const _b=ftF28Build;ftF28Build=function(){const had=!!FT28.el,el=_b.apply(this,arguments);if(had||!el)return el;try{
  const st=document.createElement('style');st.textContent='.ft28 .ft28ti{width:180px;padding:0 6px}';document.head.appendChild(st);
  const m=el.querySelector('[data-a="match"]'),sp=el.querySelector('.ft28t .sp');
  const ti=document.createElement('input');ti.className='ft28ti';ti.dataset.a='title';ti.placeholder='Album title';ti.title='The album title: the cue sheet\'s TITLE and the export\'s file name';ti.setAttribute('aria-label','Album title');ti.maxLength=80;
  const ex=document.createElement('button');ex.dataset.a='export';ex.textContent='Export…';ex.title='Export the album: one WAV with a cue sheet for a CD, or one WAV per song, gapless';
  if(sp){sp.after(ti);m.after(ex)}else{el.querySelector('.ft28t').append(ti,ex)}
  ex.addEventListener('click',()=>{const r=ex.getBoundingClientRect(),z=ZOOM||1;ftF28bMenu(r.left/z,r.bottom/z+2)});
  ti.addEventListener('change',()=>{const v=ti.value.trim().slice(0,80),A=ftF28Alb(true);if((A.n||'')===v)return;pushUndo();if(v)A.n=v;else delete A.n;changed(false);ti.blur()});
  ti.addEventListener('keydown',e=>{if(e.key==='Enter')ti.blur();if(e.key!=='Escape')e.stopPropagation()})}catch(e){}return el}}
{const _p=ftF28Paint;ftF28Paint=function(){const r=_p.apply(this,arguments);try{const el=FT28.el;if(el&&!el.hidden){const ex=el.querySelector('[data-a="export"]'),ti=el.querySelector('[data-a="title"]'),A=ftF28Alb(false);
  if(ex)ex.disabled=FT28.busy||!ftF28Items().length;if(ti&&document.activeElement!==ti)ti.value=(A&&A.n)||''}}catch(e){}return r}}
Object.assign(FT_HOOKS.album,{exportAlbum:ftF28bExport,mix:ftF28bMix,marks:ftF28bMarks,cue:ftF28bCue,kinds:()=>FT28B.K,title:ftF28bTitle});
