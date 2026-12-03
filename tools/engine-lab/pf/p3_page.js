/* task PF (H37) P3: autosave writes a recovery journal, never the song file (spec 7.3, open question 2 default), the recovery sheet on open,
   "Open a backup...", "Save a copy as...", the settings "also save the song file every 10 minutes" (off) and "keep backups in the app's folder".
   The journal lives in IndexedDB ('fortuan-journal': jobj = song pieces by hash, jaudio = encoded new recordings by id, jstate = per song).
   On the desktop this IndexedDB sits in the app's own data folder, so one journal code serves the page and the app (Opus review 17).
   Encoded audio in the journal is what the next Save copies (pfPack asks pfJAudioFor first): a Save after autosave encodes nothing again. */
const PF_J={dbp:null,max:20,fileIds:new Map(),ask:null,last:null,err:null};
const pfJDB=()=>PF_J.dbp||(PF_J.dbp=new Promise((res,rej)=>{const r=indexedDB.open('fortuan-journal',1);r.onupgradeneeded=()=>{const d=r.result;for(const n of ['jobj','jaudio','jstate'])if(!d.objectStoreNames.contains(n))d.createObjectStore(n)};
  r.onsuccess=()=>res(r.result);r.onerror=()=>rej(r.error);r.onblocked=()=>rej(new Error('blocked'))}));
const pfJKey=p=>p&&p.fileId?'f:'+p.fileId:'p:'+(p&&p.id);
async function pfJGet(store,k){const db=await pfJDB();return idbReq(db.transaction(store).objectStore(store).get(k))}
async function pfJKeys(store){try{const db=await pfJDB();return await idbReq(db.transaction(store).objectStore(store).getAllKeys())}catch(e){return[]}}
async function pfJAll(){try{const db=await pfJDB();return await idbReq(db.transaction('jstate').objectStore('jstate').getAll())}catch(e){return[]}}
const pfJSameArr=(a,b)=>Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>x===b[i]);
const pfWhen=t=>{const d=new Date(t),n=new Date();return d.toDateString()===n.toDateString()?hhmm(t):d.toLocaleDateString([],{day:'numeric',month:'short'})+' '+hhmm(t)};
const pfMB=n=>n>=1<<20?(n/1048576).toFixed(n>=100<<20?0:1)+' MB':Math.max(1,Math.round(n/1024))+' KB';
function pfJBufIds(PS){const ids=new Set();(function walk(o){if(!o||typeof o!=='object')return;if(Array.isArray(o)){for(const x of o)walk(x);return}for(const k in o){const v=o[k];if(k==='buf'&&typeof v==='string')ids.add(v);else if(v&&typeof v==='object')walk(v)}})(PS);return ids}
/* the song split as pfPack splits it: settings piece, one piece per track, the view; all hashed (SHA-256, the Time Machine's tmHash) */
async function pfJRoot(PS,view){const pc=tmPieces(PS),strs=[pc.meta,...pc.tr];if(view)strs.push(JSON.stringify(view));const hs=await Promise.all(strs.map(tmHash));
 return{strs,hs,root:{m:hs[0],t:hs.slice(1,1+pc.tr.length),k:Object.keys(PS),tn:(PS.tracks||[]).map(t=>String(t&&t.name||'').slice(0,80))},view:view?hs[hs.length-1]:null}}
/* recordings stored in the song's own .421 (they never go into the journal) */
async function pfFileAudio(p){if(!p.fileId)return new Set();const k=p.fileId+'|'+(p.saveSeq|0);if(PF_J.fileIds.has(k))return PF_J.fileIds.get(k);
 const o=await pfOldOf(p);const s=new Set(o?(o.M.audio||[]).map(r=>r.id):[]);if(o)PF_J.fileIds.set(k,s);return s}
/* one autosave: new pieces, new recordings (encoded once in the worker pool) and one node. Nothing changed since the last node: nothing written. */
async function pfJournalSave(p){PF_J.busy=(PF_J.busy|0)+1;try{return await pfJSaveRun(p)}finally{PF_J.busy--}}
async function pfJSaveRun(p){const t0=performance.now(),{S:PS,view}=projOf(p);if(!PS||!Array.isArray(PS.tracks))return null;
 const R=await pfJRoot(PS,view),key=pfJKey(p),db=await pfJDB(),now=Date.now();let st=await pfJGet('jstate',key);
 if(st&&p.fileId&&(st.baseSaveSeq|0)!==(p.saveSeq|0))st=null;/* the journal of an older save of this file: start a fresh one */
 const last=st&&st.nodes&&st.nodes[st.nodes.length-1];if(last&&last.root.m===R.root.m&&pfJSameArr(last.root.t,R.root.t)&&last.view===R.view)return{same:true,pieces:0,audio:0,nodes:st.nodes.length,ms:performance.now()-t0};
 const uniq=new Map();R.hs.forEach((h,i)=>{if(!uniq.has(h))uniq.set(h,R.strs[i])});const ks=[...uniq.keys()],os=db.transaction('jobj').objectStore('jobj'),have=await Promise.all(ks.map(h=>idbReq(os.count(h))));
 const zs=[];for(let i=0;i<ks.length;i++)if(!have[i])zs.push([ks[i],await tmZip(uniq.get(ks[i]))]);
 const fa=await pfFileAudio(p),jk=new Set(await pfJKeys('jaudio')),ids=[...pfAudioIds(PS)];let na=0;
 await Promise.all(ids.filter(id=>!fa.has(id)&&!jk.has(id)).map(async id=>{const b=BUFS.get(id).buf;let r;try{r=await pfEncBuf(b)}catch(e){return}
  const tx=db.transaction('jaudio','readwrite');tx.objectStore('jaudio').put({enc:r.enc,bytes:r.bytes,sr:b.sampleRate,ch:b.numberOfChannels,len:b.length,t:now},id);await tmDone(tx);na++}));
 const node={n:(st?st.seq|0:0)+1,t:now,root:R.root,view:R.view,chg:p.chg|0,tracks:PS.tracks.length,a:ids};
 st=st||{key,pid:p.id,fileId:p.fileId||null,baseSaveSeq:p.saveSeq|0,nodes:[],seq:0};st.name=p.name;st.file=p.file||'';st.path=p.path||'';st.seq=node.n;st.at=now;
 st.nodes.push(node);const cut=st.nodes.length>PF_J.max;if(cut)st.nodes=st.nodes.slice(-PF_J.max);
 const tx=db.transaction(['jobj','jstate'],'readwrite');for(const[h,z] of zs)tx.objectStore('jobj').put(z,h);tx.objectStore('jstate').put(st,key);await tmDone(tx);/* the node and its pieces land together or not at all */
 if(cut&&node.n%10===0)setTimeout(pfJGc,0);return{pieces:zs.length,audio:na,nodes:st.nodes.length,ms:performance.now()-t0}}
/* the encoded journal copy of a recording, if it matches the buffer (pfPack uses it instead of encoding again) */
async function pfJAudioFor(id,b){try{const r=await pfJGet('jaudio',id);if(r&&r.bytes&&r.sr===b.sampleRate&&r.ch===b.numberOfChannels&&r.len===b.length)return{enc:r.enc,bytes:r.bytes,journal:true}}catch(e){}return null}
/* pieces and recordings no journal node refers to any more */
async function pfJGc(){if(PF_J.busy)return;try{const A=await pfJAll(),used=new Set(),ua=new Set();for(const st of A)for(const n of st.nodes||[]){used.add(n.root.m);for(const h of n.root.t)used.add(h);if(n.view)used.add(n.view);for(const a of n.a||[])ua.add(a)}
 const db=await pfJDB(),ko=await pfJKeys('jobj'),ka=await pfJKeys('jaudio'),tx=db.transaction(['jobj','jaudio'],'readwrite');for(const k of ko)if(!used.has(k))tx.objectStore('jobj').delete(k);for(const k of ka)if(!ua.has(k))tx.objectStore('jaudio').delete(k);await tmDone(tx)}catch(e){}}
async function pfJDrop(keys){try{const db=await pfJDB(),tx=db.transaction('jstate','readwrite');for(const k of [].concat(keys))if(k)tx.objectStore('jstate').delete(k);await tmDone(tx)}catch(e){}await pfJGc()}
/* a Save makes the file equal to the song: its journal is no longer needed */
function pfJournalAfterSave(p,keys){if(p.fileId)PF_J.fileIds.clear();return pfJDrop(keys)}
/* read one node back into a song; its new recordings are decoded from the journal into BUFS */
async function pfJLoad(node){const db=await pfJDB(),os=db.transaction('jobj').objectStore('jobj'),R=node.root,hs=[...new Set([R.m,...R.t,...(node.view?[node.view]:[])])];
 const raws=await Promise.all(hs.map(h=>idbReq(os.get(h)))),txt={};for(let i=0;i<hs.length;i++){if(!raws[i])throw new Error('A piece of this version is missing');const s=await tmUnzip(raws[i]);if(await tmHash(s)!==hs[i])throw new Error('A piece of this version failed its check');txt[hs[i]]=s}
 const meta=JSON.parse(txt[R.m]),tracks=R.t.map(h=>JSON.parse(txt[h])),S0={},ks=Array.isArray(R.k)&&R.k.includes('tracks')?R.k:[...Object.keys(meta),'tracks'];
 for(const k of ks){if(k==='tracks')S0.tracks=tracks;else if(k in meta)S0[k]=meta[k]}for(const k in meta)if(!(k in S0))S0[k]=meta[k];
 ensureCtx();await Promise.all([...pfJBufIds(S0)].filter(id=>!(BUFS.has(id)&&BUFS.get(id).buf)).map(async id=>{const r=await pfJGet('jaudio',id).catch(()=>null);if(!r)return;
  try{const{F}=await pfPoolRun(()=>{const u=r.bytes.slice();return{msg:{op:'dec',enc:r.enc,bytes:u,row:{sr:r.sr,ch:r.ch,len:r.len}},tr:[u.buffer]}}),b=ctx.createBuffer(r.ch,r.len,r.sr);
   for(let c=0;c<r.ch;c++)b.copyToChannel(F[c],c);BUFS.set(id,{buf:b,peaks:peaks(b)});bufStore(id,b)}catch(e){}}));
 return{S:S0,view:node.view?JSON.parse(txt[node.view]):null}}
async function pfJApply(p,node){const{S:NS}=await pfJLoad(node);if(PJ.cur!==p.id)switchProject(p.id);pushUndo();restore(JSON.stringify(NS));p.dirty=true;try{renderTabs();saveProjects()}catch(e){}return true}
/* the versions offered by "Look at versions": newest, about 10 and 30 minutes before it, the oldest kept */
function pfJPicks(nodes){const L=(nodes||[]).slice().sort((a,b)=>b.t-a.t);if(!L.length)return[];const top=L[0].t,out=[],seen=new Set();
 const add=(n,lab)=>{if(n&&!seen.has(n.n)){seen.add(n.n);out.push({n,label:lab+' ('+pfWhen(n.t)+')'})}},near=ms=>L.find(n=>n.t<=top-ms+60000)||null;
 add(L[0],'Newest');add(near(6e5),'About 10 minutes earlier');add(near(18e5),'About 30 minutes earlier');add(L[L.length-1],'Oldest kept');return out}
/* after a .421 opens: its journal (same file id and save number, or newer than the file) differs from the file -> the recovery sheet */
function pfJournalOpened(id,J){try{const M=J&&J.manifest;if(M&&M.fileId)PF_J.fileIds.set(M.fileId+'|'+(M.saveSeq|0),new Set((M.audio||[]).map(r=>r.id)))}catch(e){}
 return new Promise(res=>setTimeout(()=>pfJournalCheck(id,J).then(res,()=>res(null)),PF_J.ask?0:900))}
async function pfJournalCheck(id,J){const p=PJ.list.find(q=>q.id===id);if(!p||!p.fileId)return null;const st=await pfJGet('jstate','f:'+p.fileId);if(!st||!st.nodes||!st.nodes.length)return null;
 const M=(J&&J.manifest)||{},last=st.nodes[st.nodes.length-1],saved=Date.parse(M.saved||'')||0;
 if((st.baseSaveSeq|0)!==(p.saveSeq|0)&&!(last.t>saved))return null;if(M.root&&last.root.m===M.root.m&&pfJSameArr(last.root.t,M.root.t))return null;
 const ask=PF_J.ask||askChoice,ic=typeof ICSAVE!=='undefined'?ICSAVE:'';
 const v=await ask('Unsaved changes found',`Fortuan found changes to “${p.name}” from ${pfWhen(last.t)} that were not saved into this file (the app may not have closed normally). Recover them?`,[{label:'Keep the saved song',v:'keep'},{label:'Look at versions',v:'vers'},{label:'Recover them',v:'rec',cls:'pri'}],ic);
 if(v==='rec'){await pfJApply(p,last);toast('Recovered the unsaved changes. Save to keep them in the file.');return'rec'}
 if(v==='keep'){await pfJDrop('f:'+p.fileId);return'keep'}
 if(v==='vers'){const P=pfJPicks(st.nodes),w=await ask('Pick a version','It replaces the song in this tab. The saved file is not changed, and ⌘Z goes back.',[{label:'Go back',v:null},...P.map((x,i)=>({label:x.label,v:'n'+i,cls:i?'':'pri'}))],ic);
  if(w){await pfJApply(p,P[+w.slice(1)].n);toast('Brought back that version. Save to keep it in the file.');return'v:'+P[+w.slice(1)].n.n}}return null}
/* the autosave door (autosaveOne): the journal, and the song file only when "also save the song file every 10 minutes" is on */
async function pfAutosave(p){const chg=p.chg||0,t=Date.now();let r=null;try{r=await pfJournalSave(p);PF_J.err=null}catch(e){PF_J.err=String(e&&e.message||e)}
 p.asChg=chg;p.asAt=t;AS_LAST=t;p.asFile=false;PF_J.last=r;
 if(UI.pfAsFile===true&&t-(p.pfFileAt||p.savedAt||0)>=(UI.pfAsFileMin||10)*60000){let ok=false;try{ok=await pfWriteProject(p,false,{quiet:true})}catch(e){}if(ok){p.pfFileAt=Date.now();p.asFile=true}}return r}
/* Save a copy as: a separate .421 with its own file id; the tab keeps working on the song it had */
function pfDownload(blob,fn){const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=fn;document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},5000)}
async function pfSaveCopy(p,o2){o2=o2||{};p=p||curP();if(!p)return false;const F=pfIsDesk(),base=fileSafe(String(p.name||'').replace(PF_EXT,''))+' copy',nm=s=>String(s).split(/[\\/]/).pop();
 const said=fn=>{toast(`Saved a copy as ${fn}. You are still working on ${p.name}.`);return true};
 try{const old=await pfOldOf(p);
  if(F){const path=await F.saveDialog(base+'.421',p.path||'');if(!path)return false;o2.target=path;if(p.path&&path===p.path){toast('That is this song’s own file: use Save for it, or pick another name.');return false}
   const{blob,M}=await pfPack(p,{old,newId:true,embedAll:!!o2.embedAll,target:o2.target});await pfDeskWrite(F,path,blob,M.fileId);try{F.addRecent&&F.addRecent(path)}catch(e){}return said(nm(path))}
  if(window.showSaveFilePicker){let h;try{h=await showSaveFilePicker({suggestedName:base+'.421',id:'fortuan-song',types:[{description:'Fortuan 4:2:1 song',accept:{[PF_MIME]:['.421']}}]})}catch(e){return false}
   const{blob}=await pfPack(p,{old,newId:true,embedAll:!!o2.embedAll,target:o2.target});const w=await h.createWritable();await w.write(blob);await w.close();return said(h.name)}
  const n=await askText('Save a copy as (goes to your Downloads folder)',base);if(n==null||!n.trim())return false;const fn=fileSafe(n.replace(PF_EXT,''))+'.421',{blob}=await pfPack(p,{old,newId:true,embedAll:!!o2.embedAll,target:o2.target});pfDownload(blob,fn);return said(fn+' in your Downloads folder')}
 catch(e){try{askChoice('Could not save the copy',`${e&&e.message?e.message+' ':''}Your song was not changed.`,[{label:'OK',v:1,cls:'pri'}])}catch(_){}return false}}
/* Open a backup: the last saves kept by Save (desktop: "<song> backups" next to the song or the app's folder; browser: its private storage) */
async function pfBackupList(p){const F=pfIsDesk(),out=[];
 if(F&&F.backups&&p.path&&/\.421$/i.test(p.path)){try{for(const b of await F.backups(p.path,p.fileId||''))out.push({name:b.name,t:b.t||b.mtime,size:b.size,path:b.path})}catch(e){}}
 if(navigator.storage&&navigator.storage.getDirectory&&p.fileId){try{const r=await navigator.storage.getDirectory(),bk=await r.getDirectoryHandle('backups'),d=await bk.getDirectoryHandle(p.fileId.replace(/[^\w-]/g,''));
  for await(const[k,h] of d.entries()){if(h.kind!=='file')continue;const f=await h.getFile();out.push({name:k,t:parseInt(k,10)||f.lastModified,size:f.size,file:f})}}catch(e){}}
 return out.sort((a,b)=>b.t-a.t)}
async function pfOpenCopy(src,name){if(pFull())return null;let J;try{J=await pfUnpack(src,{name})}catch(e){toast(e&&e.pfMsg||'That backup could not be read.');return null}
 const id='p'+rid();PJ.list.push({id,name,S:J.project,view:J.view,dirty:true,openedAt:Date.now()});saveProjects();withSplash(()=>{switchProject(id);toast('Opened it as a new tab. Save it to keep it; the song file was not changed.')});return id}
async function pfBackupsOpen(p){p=p||curP();if(!p)return null;const L=await pfBackupList(p),ask=PF_J.ask||askChoice;
 if(!L.length){await ask('No backups yet',`A backup of “${p.name}” is kept each time you save over it (the last 3 saves). There is none yet.`,[{label:'OK',v:1,cls:'pri'}]);return null}
 const v=await ask('Open a backup',`Each one is “${p.name}” as it was before a later Save replaced it. It opens as a new tab; the song file is not changed.`,[{label:'Go back',v:null},...L.slice(0,4).map((b,i)=>({label:pfWhen(b.t)+' · '+pfMB(b.size),v:'b'+i,cls:i?'':'pri'}))]);
 if(!v)return null;const b=L[+v.slice(1)];return pfOpenCopy(b.file?pfSrcBlob(b.file):pfSrcHost(b.path,b.size),`${p.name} (backup ${pfWhen(b.t)})`)}
/* the Project file page: unsaved versions in the journal, then any older autosave copies (the old store, kept 14 days, then removed) */
async function pfAsList(){let html='';const A=await pfJAll(),R=[];for(const st of A)for(const n of st.nodes||[])R.push({st,n});R.sort((a,b)=>b.n.t-a.n.t);
 if(R.length)html+='<small class="ash">Unsaved versions in the recovery journal (newest first)</small>'+R.slice(0,12).map(({st,n})=>`<div class="asi"><span><b>${esc(st.name||'Song')}</b><small>${new Date(n.t).toLocaleString()} · ${n.tracks|0} tracks</small></span><button data-pfjopen="${esc(st.key+'|'+n.n)}">Open copy</button></div>`).join('');
 try{const L=(await autoList()).slice(0,6);if(L.length)html+='<small class="ash">Older autosave copies</small>'+L.map(r=>`<div class="asi"><span><b>${esc(r.name)}</b><small>${new Date(r.t).toLocaleString()} · ${Math.max(1,Math.round(r.size/1024))} KB</small></span><button data-asopen="${esc(r.k)}">Open copy</button><button class="svx" data-asdel="${esc(r.k)}" aria-label="Delete this autosave">✕</button></div>`).join('')}catch(e){}
 return html}
async function pfJOpenCopy(spec){const i=spec.lastIndexOf('|'),key=spec.slice(0,i),n=+spec.slice(i+1),st=await pfJGet('jstate',key),node=st&&st.nodes.find(x=>x.n===n);if(!node){toast('That version is no longer kept.');return null}
 if(pFull())return null;let r;try{r=await pfJLoad(node)}catch(e){toast(String(e&&e.message||'That version could not be read.'));return null}
 const id='p'+rid();PJ.list.push({id,name:`${st.name||'Song'} (unsaved ${hhmm(node.t)})`,S:r.S,view:r.view,dirty:true,openedAt:Date.now()});saveProjects();try{closeSet&&closeSet()}catch(e){}switchProject(id);toast('Opened that version in a new tab. Save it to keep it.');return id}
document.addEventListener('click',e=>{const o=e.target.closest&&e.target.closest('[data-pfjopen]');if(o)pfJOpenCopy(o.dataset.pfjopen)});
/* settings of this part (Project file page) and the start-up tidy: old autosave copies after 14 days, journals untouched for 30 days */
function pfP3UI(){const d=pfIsDesk(),b=$('#pfBakApp');if(b){b.checked=UI.pfBakApp===true;const l=b.closest('label');if(l)l.hidden=!d;b.onchange=e=>{UI.pfBakApp=e.target.checked;saveUI()}}
 const c=$('#pfCopy');if(c)c.onclick=()=>pfSaveCopy(curP());const k=$('#pfBaks');if(k)k.onclick=()=>pfBackupsOpen(curP())}
setTimeout(()=>{try{pfP3UI()}catch(e){}},400);
setTimeout(async()=>{if(typeof CHILD!=='undefined'&&CHILD)return;try{const L=await autoList();for(const r of L)if(Date.now()-r.t>14*864e5)await autoDel(r.k)}catch(e){}
 try{const A=await pfJAll(),old=A.filter(st=>Date.now()-(st.at||0)>30*864e5).map(st=>st.key);if(old.length)await pfJDrop(old);else await pfJGc()}catch(e){}},20000);
