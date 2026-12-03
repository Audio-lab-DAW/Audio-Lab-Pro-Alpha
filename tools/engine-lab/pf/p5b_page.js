/* ===================== task PF P5b (H37, lane O): samples in the song file: embed, link or smart; Collect All; finding missing files =====================
   Spec section 12 with the Opus review 20. A sample imported from a file (importFiles, the Sample browser) keeps where it came from in S.pfSrc[bufId] =
   {n name, size, mt, fp, sr, ch, len, abs (desktop), lib {k, dir, p} (Sample browser)}; fp = SHA-256 of the first 1 MB and the size.
   UI.pfSamples 'smart' (default) | 'embed' | 'link': smart links a file under 8 MB that came from the Sample browser or sits in the song's folder
   (desktop), and embeds everything else (recordings, bounces, anything the song made). A linked row in manifest.json: {id, sr, ch, len, src:'link',
   link:{n,size,mt,fp,rel,abs,lib}, peaks}; no audio part; required:['links'] so an older reader refuses the file with the clear sentence.
   Opening: rel from the song's folder, abs, the Sample browser entry, then by name and size in the Sample browser; each candidate must match size and
   fingerprint. The desktop reads a linked file only inside the song's folder, or a file the user picked, found in a folder he picked, or allowed in
   the main process's own question (desktop/pf-files.js): a song file can never read private files silently, and links never use the network.
   Missing: the clip keeps its stored waveform and plays silence (a silent buffer marked pfMissing, never saved as audio); the sheet #pfLinks lists
   them with Locate..., Search a folder..., Allow. Collect All embeds every linked sample (per-sample flag emb) and saves; Save a copy with all samples.
   Test hooks: PF_LK.pick(id) -> File or path (Locate), PF_LK.dir() -> File list (browser search), PF_LK.delay. */
const PF_LK={min:8*1048576,max:1024*1048576,pick:null,dir:null,delay:null,last:null,miss:new Map()};
const pfSmpMode=()=>{const m=typeof UI!=='undefined'&&UI.pfSamples;return m==='embed'||m==='link'?m:'smart'};
function pfSrcMap(PS){PS=PS||S;return PS&&PS.pfSrc&&typeof PS.pfSrc==='object'&&!Array.isArray(PS.pfSrc)?PS.pfSrc:null}
async function pfFpU(u,size){return(await pfSha(u.subarray(0,Math.min(u.length,1048576)))).slice(0,24)+'-'+(+size||0)}
async function pfFpFile(f){return pfFpU(new Uint8Array(await f.slice(0,Math.min(f.size,1048576)).arrayBuffer()),f.size)}
function pfDirOf(p){const s=String(p||''),i=Math.max(s.lastIndexOf('/'),s.lastIndexOf('\\'));return i>0?s.slice(0,i):''}
const pfSegs=x=>String(x||'').replace(/\\/g,'/').split('/').filter(s=>s&&s!=='.');
/* a path relative to the song's folder (null on another drive); '..' only when the file is beside the folder */
function pfRel(dir,abs){if(!dir||!abs)return null;const a=pfSegs(dir),b=pfSegs(abs),win=/^[a-zA-Z]:/.test(String(dir)),eq=(x,y)=>win?x.toLowerCase()===y.toLowerCase():x===y;let i=0;
 while(i<a.length&&i<b.length-1&&eq(a[i],b[i]))i++;if(!i)return null;const up=a.length-i;if(up>3)return null;return[...Array(up).fill('..'),...b.slice(i)].join('/')}
function pfJoin(dir,rel){const sep=String(dir).includes('\\')&&!String(dir).includes('/')?'\\':'/';return String(dir).replace(/[\\/]+$/,'')+sep+pfSegs(rel).join(sep)}
const pfInDir=(dir,abs)=>{const r=pfRel(dir,abs);return r!=null&&!r.startsWith('..')};
/* importFiles calls this after addBuf (a hook in its loop) */
function pfSrcNote(id,f,buf){try{if(!id||!f||!buf)return null;const F=pfIsDesk();let abs='';try{abs=F&&F.pathOf?String(F.pathOf(f)||''):''}catch(e){}
  const e={n:String(f.name||'').slice(0,200),size:+f.size||0,mt:+f.lastModified||0,sr:buf.sampleRate,ch:buf.numberOfChannels,len:buf.length};if(abs)e.abs=abs.slice(0,2000);
  if(f.pfLib&&typeof f.pfLib.k==='string')e.lib={k:f.pfLib.k.slice(0,2000),dir:String(f.pfLib.dir||'').slice(0,120),p:String(f.pfLib.p||'').slice(0,2000)};
  if(!pfSrcMap(S))S.pfSrc={};S.pfSrc[id]=e;const E=BUFS.get(id);if(E&&!E.name)E.name=e.n;pfFpFile(f).then(fp=>{e.fp=fp}).catch(()=>{});return e}catch(x){return null}}
/* the Sample browser marks the File it hands out (wrapping lane C's ftsbFile; the browser itself is not changed) */
function pfWrapFtsb(){if(typeof ftsbFile!=='function'||ftsbFile.pfW)return;const o=ftsbFile;ftsbFile=async function(e){const f=await o.apply(this,arguments);
  try{if(f&&e&&typeof e.k==='string'){const d=FTSB.dirs.find(x=>x.id===e.d);f.pfLib={k:e.k,dir:d?d.name:'',p:e.p||''}}}catch(x){}return f};ftsbFile.pfW=true}
setTimeout(()=>{try{pfWrapFtsb()}catch(e){}},0);
/* Save: link this sample? (pfPack asks for each recording) */
function pfWantLink(PS,id,o,p){o=o||{};if(o.embedAll)return null;const M=pfSrcMap(PS),e=M&&M[id];if(!e||!e.fp||e.emb)return null;const m=pfSmpMode();if(m==='embed')return null;
 const E=BUFS.get(id);if(E&&E.pfNoRaw)return null;/* a repaired or replaced recording belongs to the song now */
 const F=pfIsDesk(),byPath=!!(F&&F.linkRead&&e.abs),dir=pfDirOf(o.target||p&&p.path||'');
 if(m==='link')return byPath||e.lib?e:null;
 return e.size>0&&e.size<=PF_LK.min&&(e.lib||(byPath&&dir&&pfInDir(dir,e.abs)))?e:null}
/* the linked rows (and the missing ones, which keep their link so a later Save does not lose them) */
async function pfLinkRows(p,PS,o,C){const M=pfSrcMap(PS);if(!M)return;const have=new Set(C.rows.map(r=>r.id)),dir=pfDirOf(o.target||p.path||''),oldRows=new Map(((C.old&&C.old.M&&C.old.M.audio)||[]).map(r=>[r.id,r]));
 const ids=[...C.links];for(const id of pfJBufIds(PS)){if(have.has(id)||ids.includes(id)||!M[id])continue;const E=BUFS.get(id);if(!E||E.pfMissing)ids.push(id)}
 for(const id of ids){const e=M[id],E=BUFS.get(id),b=E&&E.buf;if(!e)continue;const L={n:e.n,size:e.size,mt:e.mt,fp:e.fp};if(e.abs){L.abs=e.abs;const r=pfRel(dir,e.abs);if(r!=null)L.rel=r}if(e.lib)L.lib=e.lib;
  const row={id,sr:b&&!E.pfMissing?b.sampleRate:e.sr,ch:b&&!E.pfMissing?b.numberOfChannels:e.ch,len:b&&!E.pfMissing?b.length:e.len,src:'link',link:L,bytes:0};if(E&&E.name)row.name=String(E.name).slice(0,120);
  const pk='peaks/'+id+'.pk',r0=oldRows.get(id);let pd=false;
  if(E&&E.peaks&&E.peaks.length&&b){try{await C.W.add(pk,pfPeaksEnc(E.peaks,row.len),{deflate:true});pd=true}catch(x){}}
  if(!pd&&r0&&r0.peaks===pk&&C.old.Z.E.has(pk)){try{const Lc=await pfZipLoc(C.old.Z,pk);C.W.raw(pk,await pfRange(C.old.Z.src,Lc.start,Lc.csize),{method:Lc.method,crc:Lc.crc,usize:Lc.usize});pd=true}catch(x){}}
  if(pd)row.peaks=pk;C.rows.push(row);C.st.linked=(C.st.linked||0)+1;if(E&&E.pfMissing)C.st.missing=(C.st.missing||0)+1}}
/* ---- reading linked samples ---- */
function pfLinkSane(L){const s=(v,n)=>typeof v==='string'?v.slice(0,n):'';const o={n:s(L.n,200),size:Math.max(0,+L.size||0),mt:+L.mt||0,fp:s(L.fp,80),rel:s(L.rel,2000),abs:s(L.abs,2000)};
 if(L.lib&&typeof L.lib==='object')o.lib={k:s(L.lib.k,2000),dir:s(L.lib.dir,120),p:s(L.lib.p,2000)};if(o.rel&&pfSegs(o.rel).filter(x=>x==='..').length>3)o.rel='';return o}
async function pfHostBytes(F,song,path,size){const out=new Uint8Array(size);let k=0;while(k<size){const u=await F.linkRead(song,path,k,Math.min(16<<20,size-k));if(!u||!u.length)break;out.set(u,k);k+=u.length}if(k<size)throw new Error('cut off');return out}
/* one link: {u bytes, where, abs|lib} or {why:'denied'|'allow'|'none', ...} */
async function pfLinkFind(song,L,o){o=o||{};const F=pfIsDesk(),denied=[];let allow=null;
 const fits=async u=>u&&u.length===L.size&&(!L.fp||await pfFpU(u,u.length)===L.fp);
 if(F&&F.linkRead){const C=[];if(L.rel&&song)C.push(pfJoin(pfDirOf(song),L.rel));if(L.abs)C.push(L.abs);for(const c of o.paths||[])C.push(c);
  for(const c of [...new Set(C)]){let st=null;try{st=await F.linkStat(song||'',c)}catch(e){st=null}if(!st)continue;if(st.denied){denied.push(c);continue}if(st.size!==L.size||st.size>PF_LK.max)continue;
   try{const u=await pfHostBytes(F,song||'',c,st.size);if(await fits(u))return{u,abs:st.path||c}}catch(e){}}}
 const fs=o.files||[];for(const f of fs){if(!f||f.size!==L.size)continue;try{if(L.fp&&await pfFpFile(f)!==L.fp)continue;return{u:new Uint8Array(await f.arrayBuffer()),file:f}}catch(e){}}
 if(typeof FTSB!=='undefined'&&(L.lib||L.n)){try{if(typeof ftsbLoad==='function')await ftsbLoad()}catch(e){}
  const C=[];if(L.lib){const e=FTSB.files.find(x=>x.k===L.lib.k);if(e)C.push(e)}if(L.n){const nl=L.n.toLowerCase();for(const e of FTSB.files){if(C.length>=12)break;if(e.n&&e.n.toLowerCase()===nl&&!C.includes(e))C.push(e)}}
  for(const e of C){const dir=FTSB.dirs.find(d=>d.id===e.d);if(!dir)continue;let f=null;
   try{if(dir.handle){let pm='granted';try{pm=await dir.handle.queryPermission({mode:'read'})}catch(x){}if(pm!=='granted'){if(o.ask){try{pm=await dir.handle.requestPermission({mode:'read'})}catch(x){}}if(pm!=='granted'){allow=allow||dir;continue}}
     const parts=e.p.split('/');let h=dir.handle;for(let i=0;i<parts.length-1;i++)h=await h.getDirectoryHandle(parts[i]);f=await(await h.getFileHandle(parts[parts.length-1])).getFile()}
    else{const Lm=FTSB.mem.get(dir.id)||[];f=Lm.find(x=>((x.webkitRelativePath||x.name).split('/').slice(1).join('/')||x.name)===e.p)||null}}catch(x){f=null}
   if(!f||f.size!==L.size)continue;try{if(L.fp&&await pfFpFile(f)!==L.fp)continue;return{u:new Uint8Array(await f.arrayBuffer()),file:f,lib:{k:e.k,dir:dir.name,p:e.p}}}catch(x){}}}
 return{why:denied.length?'denied':allow?'allow':'none',denied,allow}}
async function pfLinkDecode(u){ensureCtx();return ctx.decodeAudioData(u.buffer.slice(u.byteOffset,u.byteOffset+u.byteLength))}
function pfLinkHole(id,r,P){ensureCtx();const b=ctx.createBuffer(Math.min(64,Math.max(1,r.ch|0)),Math.max(1,r.len|0),Math.min(768000,Math.max(3000,r.sr|0)));BUFS.set(id,{buf:b,peaks:P||peaks(b),pfMissing:true,...(r.name?{name:r.name}:{})})}
/* pfUnpack calls this with the linked rows: each is read and decoded, or becomes a silent stand-in with its stored waveform */
async function pfLinksOpen(src,rows,Z,S0){const song=src&&src.path||'',miss=[],t0=performance.now();let ok=0;if(!pfSrcMap(S0))S0.pfSrc={};
 await Promise.all(rows.map(async r=>{const id=r.id,L=pfLinkSane(r.link);if(!S0.pfSrc[id])S0.pfSrc[id]={n:L.n,size:L.size,mt:L.mt,fp:L.fp,sr:r.sr,ch:r.ch,len:r.len,...(L.abs?{abs:L.abs}:{}),...(L.lib?{lib:L.lib}:{})};
  const E0=BUFS.get(id);if(E0&&E0.buf&&!E0.pfMissing)return;let got=null;try{got=await pfLinkFind(song,L)}catch(e){got=null}
  if(got&&got.u){try{const b=await pfLinkDecode(got.u);BUFS.set(id,{buf:b,peaks:peaks(b),...(r.name?{name:r.name}:{})});try{bufStore(id,b)}catch(e){}if(got.abs)S0.pfSrc[id].abs=got.abs;ok++;return}catch(e){got={why:'none'}}}
  let P=null;if(typeof r.peaks==='string'&&pfNameOk(r.peaks)&&Z){try{P=pfPeaksDec(await pfZipGet(Z,r.peaks,8<<20),r)}catch(e){P=null}}
  const ok2=r.ch>=1&&r.ch<=64&&r.sr>=3000&&r.sr<=768000&&r.len>=1&&r.len*r.ch*4<=2**31;if(ok2)pfLinkHole(id,r,P);
  miss.push({id,L,why:got&&got.why||'none',denied:got&&got.denied||[],allow:got&&got.allow||null,r})}));
 PF_LK.last={ok,miss:miss.length,ms:Math.round(performance.now()-t0)};return miss}
/* after the tab opened: the sheet for the missing ones */
async function pfLinksOpened(id,J){const L=J&&J.pfLinkMiss;if(!L||!L.length||typeof L[0]!=='object')return null;await new Promise(r=>setTimeout(r,PF_LK.delay==null?(J.pfRep?300:1500):PF_LK.delay));
 const p=PJ.list.find(q=>q.id===id);if(!p)return null;PF_LK.miss.set(p.id,L);if(document.getElementById('pfRep'))await new Promise(r=>{const t=setInterval(()=>{if(!document.getElementById('pfRep')){clearInterval(t);r()}},300)});return pfLinksSheet(p)}
function pfLinksMissing(p){const L=PF_LK.miss.get(p.id)||[];return L.filter(m=>{const E=BUFS.get(m.id);return E&&E.pfMissing})}
/* a found file goes in for the stand-in (same id), and the song remembers where it is now */
async function pfLinkApply(p,id,got,L){const b=await pfLinkDecode(got.u),E0=BUFS.get(id);BUFS.set(id,{buf:b,peaks:peaks(b),...(E0&&E0.name?{name:E0.name}:{})});try{bufStore(id,b)}catch(e){}
 const PS=projOf(p).S;if(!pfSrcMap(PS))PS.pfSrc={};const e=PS.pfSrc[id]||(PS.pfSrc[id]={n:L.n,size:L.size,fp:L.fp});const f=got.file;
 if(got.abs){e.abs=got.abs;delete e.lib}if(got.lib){e.lib=got.lib}if(f){e.n=f.name;e.mt=f.lastModified||e.mt;if(!got.lib&&!got.abs){const F=pfIsDesk();let a='';try{a=F&&F.pathOf?String(F.pathOf(f)||''):''}catch(x){}if(a)e.abs=a;else e.emb=1/* no way to find it again: keep it inside */}}
 e.size=got.u.length;e.fp=await pfFpU(got.u,got.u.length);e.sr=b.sampleRate;e.ch=b.numberOfChannels;e.len=b.length;
 p.dirty=true;try{renderTabs();saveProjects();CLC&&CLC.clear&&CLC.clear();draw&&draw()}catch(x){}return true}
/* Locate...: the user points at the file himself (a different file is accepted: he chose it) */
async function pfLinkLocate(p,m){const F=pfIsDesk();let got=null;
 const one=async x=>{if(!x)return null;if(typeof x==='string'){const st=await F.linkStat(p.path||'',x);if(!st||st.denied)return null;return{u:await pfHostBytes(F,p.path||'',x,st.size),abs:st.path||x}}return{u:new Uint8Array(await x.arrayBuffer()),file:x}};
 if(PF_LK.pick)got=await one(await PF_LK.pick(m.id));
 else if(F&&F.linkLocate){const r=await F.linkLocate(m.L.n);if(!r)return false;got=await one(r.path)}
 else{const f=await new Promise(res=>{const i=document.createElement('input');i.type='file';i.accept='audio/*,.wav,.aif,.aiff,.flac,.mp3,.ogg,.m4a';i.onchange=()=>res(i.files&&i.files[0]);i.click()});got=await one(f)}
 if(!got)return false;try{return await pfLinkApply(p,m.id,got,m.L)}catch(e){toast('That file could not be read as audio.');return false}}
/* Search a folder...: every missing file is looked for by name and size, and checked by its fingerprint (a moved folder is found) */
async function pfLinkSearch(p,L){const F=pfIsDesk(),want=L.map(m=>({name:m.L.n,size:m.L.size}));let files=null,paths=null;
 if(PF_LK.dir)files=await PF_LK.dir();
 else if(F&&F.linkSearch){const r=await F.linkSearch(want);if(!r)return 0;paths=r.map(x=>x.path)}
 else if(window.showDirectoryPicker){let h;try{h=await showDirectoryPicker({id:'fortuan-samples',mode:'read'})}catch(e){return 0}files=[];const names=new Set(want.map(w=>w.name.toLowerCase()));let n=0;
  const walk=async(d,depth)=>{for await(const[k,x] of d.entries()){if(++n>200000||depth>12)return;if(k[0]==='.')continue;if(x.kind==='directory')await walk(x,depth+1);else if(names.has(k.toLowerCase())){try{files.push(await x.getFile())}catch(e){}}}};try{await walk(h,0)}catch(e){}}
 else files=await new Promise(res=>{const i=document.createElement('input');i.type='file';i.multiple=true;i.setAttribute('webkitdirectory','');i.onchange=()=>res([...i.files||[]]);i.click()});
 let n=0;for(const m of L){const fl=(files||[]).filter(f=>f.name.toLowerCase()===m.L.n.toLowerCase()),pl=(paths||[]).filter(x=>x.split(/[\\/]/).pop().toLowerCase()===m.L.n.toLowerCase());
  if(!fl.length&&!pl.length)continue;const got=await pfLinkFind(p.path||'',{...m.L,rel:'',abs:'',lib:null},{files:fl,paths:pl});if(got&&got.u){try{await pfLinkApply(p,m.id,got,m.L);n++}catch(e){}}}
 return n}
/* Allow: the desktop asks in its own window before reading files outside the song's folder; the browser asks for the Sample browser's folders */
async function pfLinkAllow(p,L){const F=pfIsDesk();const ps=[...new Set(L.flatMap(m=>m.denied||[]))];if(F&&F.linkAsk&&ps.length){try{await F.linkAsk(p.path||'',ps)}catch(e){}}
 let n=0;for(const m of L){const got=await pfLinkFind(p.path||'',m.L,{ask:true});if(got&&got.u){try{await pfLinkApply(p,m.id,got,m.L);n++}catch(e){}}}return n}
function pfLinksSheet(p){p=p||curP();if(!p)return null;const L=pfLinksMissing(p),q=s=>esc(String(s));
 if(!L.length){toast('Every sample of this song is found.');return null}
 const where=m=>m.L.abs?m.L.abs:m.L.lib?(m.L.lib.dir?m.L.lib.dir+' / ':'')+m.L.lib.p:'',why=m=>m.why==='denied'?'Outside the song’s folder: allow reading it':m.why==='allow'?'The sample folder needs your OK':'Not found';
 const need=L.some(m=>m.why==='denied'||m.why==='allow');
 const m=pfSheet('pfLinks',`<div class="sh"><b>${L.length} sample${L.length>1?'s':''} of “${q(p.name)}” ${L.length>1?'are':'is'} not found</b></div><div class="impb" style="padding:0 16px;max-height:52vh;overflow:auto">
   <p>The song links ${L.length>1?'these files':'this file'} instead of keeping ${L.length>1?'them':'it'} inside. Until found, ${L.length>1?'they show':'it shows'} its waveform and ${L.length>1?'play':'plays'} silent.</p>
   ${L.map(x=>`<div class="asi" data-pflk="${q(x.id)}"><span><b>${q(x.L.n||x.id)}</b><small>${q(why(x))}${where(x)?' · '+q(where(x)):''}</small></span><button data-pfloc="${q(x.id)}" title="Pick this file yourself">Locate…</button></div>`).join('')}
   <p style="opacity:.75">Collect all samples puts every sample inside the song file, so it can be sent anywhere.</p></div>
  <div class="sf"><span></span><button id="pfLkClose">Open without them</button>${need?'<button id="pfLkAllow">Allow reading them</button>':''}<button id="pfLkFind" class="pri">Search a folder…</button></div>`,580);
 const re=()=>{const left=pfLinksMissing(p);if(!left.length){pfSheetClose(m);toast('Every sample is found. Save to keep where they are.');return}for(const r of m.querySelectorAll('[data-pflk]'))if(!left.some(x=>x.id===r.dataset.pflk)){r.querySelector('small').textContent='Found';const b=r.querySelector('button');if(b)b.remove()}};
 m.querySelector('#pfLkClose').onclick=()=>pfSheetClose(m);
 m.querySelector('#pfLkFind').onclick=async()=>{const n=await pfLinkSearch(p,pfLinksMissing(p));if(!n)toast('None of the missing samples are in that folder.');re()};
 const al=m.querySelector('#pfLkAllow');if(al)al.onclick=async()=>{await pfLinkAllow(p,pfLinksMissing(p));re()};
 m.querySelectorAll('[data-pfloc]').forEach(b=>b.onclick=async()=>{const x=pfLinksMissing(p).find(y=>y.id===b.dataset.pfloc);if(x&&await pfLinkLocate(p,x))re()});
 PF_LK.sheet={n:L.length,ids:L.map(x=>x.id)};return m}
/* Collect All: every linked sample goes inside the file, then Save. The missing ones stay linked (said in the sentence) */
async function pfCollectAll(p,o){p=p||curP();o=o||{};if(!p)return null;const PS=projOf(p).S,M=pfSrcMap(PS);let n=0,miss=0;
 if(M)for(const id of pfJBufIds(PS)){const e=M[id];if(!e)continue;const E=BUFS.get(id);if(!E||E.pfMissing){miss++;continue}if(!e.emb){e.emb=1;n++}}
 if(o.copy){const ok=await pfSaveCopy(p,{embedAll:true});return{n,miss,ok}}
 if(n)p.dirty=true;const ok=await pfWriteProject(p,false,{quiet:!!o.quiet});const sz=ok?await pfFileSize(p):null;
 if(ok&&!o.quiet)toast(miss?`${miss} sample${miss>1?'s are':' is'} still missing and stay${miss>1?'':'s'} linked: find ${miss>1?'them':'it'} first (File, Find missing samples).`:`Everything is inside the file, so you can send it${sz?' ('+pfMB(sz)+')':''}.`);
 return{n,miss,ok,size:sz}}
function pfP5bUI(){const s=$('#pfSmp');if(s){s.value=pfSmpMode();s.onchange=e=>{UI.pfSamples=e.target.value;saveUI();e.target.blur()}}
 const a=$('#pfColB');if(a)a.onclick=()=>pfCollectAll(curP());const f=$('#pfMisB');if(f)f.onclick=()=>pfLinksSheet(curP())}
setTimeout(()=>{try{pfP5bUI()}catch(e){}},480);
PF_HOOKS.sampleMissing=id=>!!(BUFS.get(id)||{}).pfMissing;/* lane A may draw a 'missing' mark on clips whose buffer is a stand-in */
PF_HOOKS.sampleSource=id=>{const M=pfSrcMap(S);return M&&M[id]?Object.assign({},M[id]):null};
