/* task PF (H37) P1: the song file v2 (.421) with f32z audio. Spec docs/project-file-v2-spec.md sections 3, 4, 5.1 (f32z), 7.1, 9 and 13.
   pfPack writes: mimetype, info.json, obj/<hash> pieces (the song split as the Time Machine splits it, plus the view), audio/<id>.f32z,
   manifest.json last. pfUnpack reads it back into the same shape unpackProject gives for an old .audiolab file ({project, view, audio}).
   Audio already in the file on disk under the same id and checksum is copied raw (never encoded twice: audio is immutable by id). */
const PF_FMT=2,PF_SONG_SCHEMA=1,PF_KNOWN=['flac','links'],PF_MIME='application/x-fortuan-song',PF_EXT=/\.(421|audiolab)$/i;
const pfIsDesk=()=>{const F=window.audiolabDesktop&&window.audiolabDesktop.files;return F&&F.saveBegin?F:null};
const pfTe=new TextEncoder();
function pfUuid(){try{return crypto.randomUUID()}catch(e){return 'f'+Date.now().toString(16)+Math.random().toString(16).slice(2,14)}}
/* f32z: 16-byte header FZ01, sr, ch, len; then deflate-raw of the channels one after another, each as the first-order delta of the
   samples' 32-bit patterns (wrap-around) split into 4 byte planes. Lossless for every bit pattern (NaN, -0, denormals, over 1.0). */
async function pfF32zEnc(b){const ch=b.numberOfChannels,len=b.length,pl=new Uint8Array(ch*len*4);
 for(let c=0;c<ch;c++){const d=b.getChannelData(c),w=new Uint32Array(d.buffer,d.byteOffset,len),o=c*len*4,o1=o+len,o2=o1+len,o3=o2+len;let pv=0;
  for(let i=0;i<len;i++){const x=w[i],v=(x-pv)>>>0;pv=x;pl[o+i]=v&255;pl[o1+i]=v>>>8&255;pl[o2+i]=v>>>16&255;pl[o3+i]=v>>>24}}
 const body=await pfDeflate(pl),u=new Uint8Array(16+body.length);u.set(pfTe.encode('FZ01'));pfPut(u,4,b.sampleRate,4);pfPut(u,8,ch,4);pfPut(u,12,len,4);u.set(body,16);return u}
async function pfF32zDec(u,row,part){if(u.length<16||new TextDecoder().decode(u.subarray(0,4))!=='FZ01')throw pfErr('damaged','audio header damaged',part);
 const sr=pfU32(u,4),ch=pfU32(u,8),len=pfU32(u,12);if(sr!==row.sr||ch!==row.ch||len!==row.len)throw pfErr('damaged','audio header does not match the table',part);
 const pl=await pfInflate(u.subarray(16),ch*len*4,part);if(pl.length!==ch*len*4)throw pfErr('damaged','audio is cut off',part);ensureCtx();const b=ctx.createBuffer(ch,len,sr);
 for(let c=0;c<ch;c++){const f=new Float32Array(len),w=new Uint32Array(f.buffer),o=c*len*4,o1=o+len,o2=o1+len,o3=o2+len;let pv=0;
  for(let i=0;i<len;i++){pv=(pv+(pl[o+i]|pl[o1+i]<<8|pl[o2+i]<<16|pl[o3+i]<<24))>>>0;w[i]=pv}b.copyToChannel(f,c)}return b}
function pfAudioIds(PS){const ids=new Set();(function walk(o){if(!o||typeof o!=='object')return;if(Array.isArray(o)){for(const x of o)walk(x);return}for(const k in o){const v=o[k];if(k==='buf'&&typeof v==='string'&&BUFS.has(v)&&BUFS.get(v).buf&&!BUFS.get(v).pfMissing)ids.add(v);else if(v&&typeof v==='object')walk(v)}})(PS);return ids}
/* the refusal sentences of spec section 1 */
function pfCheckVer(M){if(!M||M.format!=='fortuan-song')throw pfErr('notsong','is not a Fortuan song');const need=M.minReader!=null?+M.minReader:+M.formatVersion;
 const nw=t=>{const e=pfErr('newer',t);e.pfMsg=t;return e};
 if(!(need<=PF_FMT))throw nw(`This song was saved by a newer Fortuan (it needs file format ${need}; this app reads up to ${PF_FMT}). Update the app to open it.`);
 if(+M.songSchema>PF_SONG_SCHEMA)throw nw(`This song was saved by a newer Fortuan (it needs song version ${+M.songSchema}; this app reads up to ${PF_SONG_SCHEMA}). Update the app to open it.`);
 const unk=(Array.isArray(M.required)?M.required:[]).filter(x=>!PF_KNOWN.includes(x));if(unk.length)throw nw(`This song was saved by a newer Fortuan (it needs ${unk.map(String).join(', ')}, which this app does not have). Update the app to open it.`)}
async function pfRange(src,a,n){if(src.blob)return src.blob.slice(a,a+n);const u=await src.read(a,n);if(u.length<n)throw pfErr('damaged','is cut off');return u}
/* the file this song was last saved to, if it is a .421 of the same song (its audio parts can be copied raw) */
async function pfOldOf(p){try{let src=null;const F=pfIsDesk();
  if(F&&p.path&&/\.421$/i.test(p.path)){const st=await F.stat(p.path);src=pfSrcHost(p.path,st.size)}
  else{const h=typeof FH!=='undefined'&&FH.get(p.id);if(h&&/\.421$/i.test(h.name||'')&&h.getFile)src=pfSrcBlob(await h.getFile())}
  if(!src)return null;const Z=await pfZipOpen(src),M=pfJSON(await pfZipGet(Z,'manifest.json',PF_LIM.manifest),PF_LIM.manifest,'manifest.json');return M.fileId&&M.fileId===p.fileId?{Z,M}:null}catch(e){return null}}
/* pack one project into a .421 Blob. o.old = {Z, M} of the file on disk. Returns {blob, M, st:{copied, encoded}} */
async function pfPack(p,o){o=o||{};const{S:PS,view}=projOf(p),now=new Date(),old=o.old||null,st={copied:0,encoded:0,pieces:0};
 const pc=tmPieces(PS),keys=Object.keys(PS),W=pfZipW({date:now}),seen=new Set(),pcs=new Map();
 await W.add('mimetype',pfTe.encode(PF_MIME));
 /* P5: the pictures for Finder and Explorer right after mimetype, then info.json, then the cover (spec 2, front group, all stored) */
 if(typeof pfPreviewPack==='function'&&!o.noPreview)st.preview=await pfPreviewPack(W,p,PS);
 const nTr=(PS.tracks||[]).length,info=typeof pfInfoJson==='function'?pfInfoJson(p,PS,now):{name:p.name,bpm:PS.bpm,sig:PS.sig||PS.ts||null,tracks:nTr,saved:now.toISOString(),app:'Fortuan 4:2:1 '+VERSION};
 await W.add('info.json',pfTe.encode(JSON.stringify(info)));
 if(typeof pfCoverPack==='function')st.cover=await pfCoverPack(W,PS,old);
 const put=async str=>{const h=await tmHash(str),n='obj/'+h;pcs.set(h,str);if(!seen.has(h)){seen.add(h);let done=false;
  if(old&&old.Z.E.has(n)){try{const L=await pfZipLoc(old.Z,n);W.raw(n,await pfRange(old.Z.src,L.start,L.csize),{method:L.method,crc:L.crc,usize:L.usize});done=true;st.reused=(st.reused||0)+1}catch(e){}}
  if(!done){await W.add(n,pfTe.encode(str),{deflate:true});st.pieces++}}return h};/* a piece already in the file (same hash) is copied as it is */
 const root={m:await put(pc.meta),t:[],k:keys,tn:(PS.tracks||[]).map(t=>String(t&&t.name||'').slice(0,80))};for(const s of pc.tr)root.t.push(await put(s));
 const vw=view?await put(JSON.stringify(view)):null;
 const rows=[],oldRows=new Map(((old&&old.M&&old.M.audio)||[]).map(r=>[r.id,r]));
 /* audio (P2): a recording already in the file on disk (same id, size and checksum) is copied raw, the rest goes through the ladder in the workers */
 const jobs=[],links=[];for(const id of pfAudioIds(PS)){if(typeof pfWantLink==='function'&&pfWantLink(PS,id,o,p)){links.push(id);continue}/* P5b: a linked sample is not stored, only where to find it */const E=BUFS.get(id),b=E.buf,row={id,sr:b.sampleRate,ch:b.numberOfChannels,len:b.length,src:'embed'};const r0=E.pfNoRaw?null:oldRows.get(id);let raw=null;/* P5: a repaired recording is never copied raw from the damaged file */
  if(r0&&['f32z','flac16','flac24'].includes(r0.enc)&&r0.sr===row.sr&&r0.ch===row.ch&&r0.len===row.len&&typeof r0.part==='string'&&pfNameOk(r0.part)){const e=old.Z.E.get(r0.part);
   if(e&&e.method===0&&(e.crc>>>0)===(parseInt(r0.crc32,16)>>>0))raw=r0}
  jobs.push({id,b,E,row,raw,p:null})}
 const JA=new Set(typeof pfJKeys==='function'&&!o.noJournal?await pfJKeys('jaudio'):[]);/* P3: recordings autosave already encoded are taken from the journal */
 const AH=pfPoolSize()*2,go=j=>{if(j&&!j.raw&&!j.p)j.p=(JA.has(j.id)?pfJAudioFor(j.id,j.b):Promise.resolve(null)).then(r=>r||pfEncBuf(j.b)).catch(e=>({err:e}))};for(let i=0;i<AH;i++)go(jobs[i]);/* encode a few ahead, never the whole song at once */
 for(let ji=0;ji<jobs.length;ji++){const j=jobs[ji],{id,b,E,row}=j;go(jobs[ji+AH]);let done=false;
  if(j.raw){try{const L=await pfZipLoc(old.Z,j.raw.part),d=await pfRange(old.Z.src,L.start,L.csize);row.enc=j.raw.enc;row.part=j.raw.part;
    W.raw(row.part,d,{method:0,crc:L.crc,usize:L.csize});row.bytes=L.csize;row.crc32=(L.crc>>>0).toString(16).padStart(8,'0');done=true;st.copied++}catch(e){done=false}}
  if(!done){go(j);const r=await j.p;if(r.err)throw r.err;row.enc=r.enc;row.part=pfAudioPart(id,r.enc);if(!pfNameOk(row.part))continue;const e=await W.add(row.part,r.bytes);row.bytes=r.bytes.length;row.crc32=(e.crc>>>0).toString(16).padStart(8,'0');if(r.journal)st.journal=(st.journal||0)+1;else st.encoded++;st[r.enc]=(st[r.enc]||0)+1}
  const pk='peaks/'+id+'.pk';let pd=false;if(j.raw&&j.raw.peaks===pk&&old.Z.E.has(pk)){try{const L=await pfZipLoc(old.Z,pk);W.raw(pk,await pfRange(old.Z.src,L.start,L.csize),{method:L.method,crc:L.crc,usize:L.usize});pd=true}catch(e){}}
  if(!pd){try{await W.add(pk,pfPeaksEnc(E.peaks&&E.peaks.length?E.peaks:peaks(b),b.length),{deflate:true});pd=true}catch(e){}}if(pd)row.peaks=pk;
  if(E.name)row.name=String(E.name).slice(0,120);rows.push(row)}
 if(typeof pfLinkRows==='function')await pfLinkRows(p,PS,o,{W,old,rows,links,st});/* P5b: linked and missing samples: a row with where to find the file and the stored waveform */
 /* P4: the undo history and the Time Machine's versions (history/index.json, their pieces and history-only recordings) */
 const H=typeof pfHistPack==='function'&&!o.noHist?await pfHistPack(p,PS,root,{W,seen,old,rows,pcs}):null;if(H)st.hist=H;
 const M={format:'fortuan-song',formatVersion:PF_FMT,minReader:PF_FMT,songSchema:PF_SONG_SCHEMA,required:[...(rows.some(r=>/^flac/.test(r.enc))?['flac']:[]),...(rows.some(r=>r.src==='link')?['links']:[])],
  writer:{app:'Fortuan 4:2:1',version:String(VERSION),platform:pfIsDesk()?(/Mac/.test(navigator.platform)?'mac':/Win/.test(navigator.platform)?'win':'linux'):'web'},
  fileId:o.newId||!p.fileId?pfUuid():p.fileId,saveSeq:(o.newId?0:(p.saveSeq||0))+1,created:(!o.newId&&p.created)||now.toISOString(),saved:now.toISOString(),name:p.name,
  root,view:vw,head:H?H.head:null,audio:rows,counts:{tracks:nTr,audio:rows.length},stats:{audioBytes:rows.reduce((a,r)=>a+r.bytes,0)},rest:(old&&old.M&&old.M.rest)||{}};
 await W.add('manifest.json',pfTe.encode(JSON.stringify(M)),{deflate:true});return{blob:W.finish(),M,st}}
/* read a .421: refuses a newer file with the sentence of spec section 1; a damaged audio part or track piece leaves only that part out */
async function pfUnpack(src,f){const Z=await pfZipRead(src);let mt='';try{mt=new TextDecoder().decode(await pfZipGet(Z,'mimetype',256))}catch(e){}
 if(mt!==PF_MIME)throw pfErr('notsong','is not a Fortuan song');
 const M=pfJSON(await pfZipGet(Z,'manifest.json',PF_LIM.manifest),PF_LIM.manifest,'manifest.json');pfCheckVer(M);const R=M.root||{};
 if(typeof R.m!=='string'||!Array.isArray(R.t)||R.t.length>2000)throw pfErr('damaged','song table damaged','manifest.json');
 let tot=0;const piece=async h=>{const n='obj/'+h;if(!pfNameOk(n))throw pfErr('name','bad piece name',n);const u=await pfZipGet(Z,n,PF_LIM.json);tot+=u.length;if(tot>2**30)throw pfErr('size','song text too big',n);
  const t=new TextDecoder().decode(u);if(await tmHash(t)!==h)throw pfErr('damaged','checksum does not match',n);return pfJSON(u,PF_LIM.json,n)};
 const meta=await piece(R.m);if(!meta||typeof meta!=='object'||Array.isArray(meta))throw pfErr('damaged','song settings damaged','obj/'+R.m);
 const tracks=[],lost=[];for(let i=0;i<R.t.length;i++){try{tracks.push(await piece(R.t[i]))}catch(e){if(e.pf==='size')throw e;lost.push((R.tn&&R.tn[i])||('Track '+(i+1)))}}
 const S0={},ks=Array.isArray(R.k)&&R.k.includes('tracks')?R.k:[...Object.keys(meta),'tracks'];for(const k of ks){if(k==='tracks')S0.tracks=tracks;else if(k in meta)S0[k]=meta[k]}for(const k in meta)if(!(k in S0))S0[k]=meta[k];
 let view=null;if(typeof M.view==='string'){try{view=await piece(M.view)}catch(e){}}
 const rows=Array.isArray(M.audio)?M.audio:[];if(rows.length>20000)throw pfErr('size','has too many recordings','manifest.json');const missing=[];let dec=0;ensureCtx();
 const todo=[],lks=[];for(const r of rows){if(r&&r.src==='link'&&typeof r.id==='string'&&r.link&&typeof r.link==='object'){lks.push(r);continue}const ok=r&&typeof r.id==='string'&&r.ch>=1&&r.ch<=64&&r.sr>=3000&&r.sr<=768000&&r.len>=1&&r.len*r.ch*4<=2**31&&typeof r.part==='string'&&pfNameOk(r.part);
  if(!ok){missing.push(String(r&&r.id));continue}if(r.h)continue;/* P4: a recording only the history uses is decoded when a version needs it */if(BUFS.has(r.id)&&BUFS.get(r.id).buf)continue;dec+=r.len*r.ch*4;if(dec>16*2**30){missing.push(r.id);continue}todo.push(r)}
 /* P2: every recording decodes in the worker pool, in parallel; the stored waveform is used as it is (no second pass over the samples) */
 let nd=0;const one=async r=>{try{const{F}=await pfDecPart(Z,r),b=ctx.createBuffer(r.ch,r.len,r.sr);for(let c=0;c<r.ch;c++)b.copyToChannel(F[c],c);
   let P=null;if(typeof r.peaks==='string'&&pfNameOk(r.peaks)){try{P=pfPeaksDec(await pfZipGet(Z,r.peaks,8<<20),r)}catch(e){P=null}}
   BUFS.set(r.id,{buf:b,peaks:P||peaks(b)});bufStore(r.id,b)}catch(e){missing.push(r.id)}nd++;if(todo.length>2)try{ovProg('open',nd/todo.length,`Opening audio ${nd} of ${todo.length}`)}catch(e){}};
 await Promise.all(todo.map(one));const lmiss=lks.length&&typeof pfLinksOpen==='function'?await pfLinksOpen(src,lks,Z,S0):lks.map(r=>r.id);if(typeof pfCoverUnpack==='function')await pfCoverUnpack(Z,S0);
 const J={};if(lost.length||missing.length||Z.scanned)setTimeout(()=>{if(J.pfRep)return;/* P5: the repair sheet took over */try{toast((lost.length?`${lost.length} track${lost.length>1?'s':''} could not be read and ${lost.length>1?'were':'was'} left out (${lost.slice(0,3).join(', ')}). `:'')+(missing.length?`${missing.length} recording${missing.length>1?'s are':' is'} damaged and will play silent. `:'')+(Z.scanned?'The end of the file was damaged; the rest was recovered. ':'')+'Save to keep a repaired copy.')}catch(e){}},1600);
 return Object.assign(J,{format:'fortuan-song',formatVersion:M.formatVersion,app:M.writer&&M.writer.app,saved:M.saved,name:M.name,project:S0,view,audio:rows,manifest:M,
  pf:{fileId:M.fileId,saveSeq:M.saveSeq|0,created:M.created},pfZ:Z,pfMissing:missing,pfLinkMiss:lmiss||[],pfLost:lost,pfScanned:!!Z.scanned})}
async function pfIsV2(f){try{const src=f&&f.pfSrc||pfSrcBlob(f),u=await src.read(0,4);return u.length===4&&pfU32(u,0)===0x04034b50}catch(e){return false}}
/* the browser keeps the last 2 saves of a song in its private storage (OPFS) before a save replaces the file */
async function pfBrowserBackup(h,fileId){try{if(!navigator.storage||!navigator.storage.getDirectory||!fileId)return;const f=await h.getFile();if(!f.size)return;
  const r=await navigator.storage.getDirectory(),b=await r.getDirectoryHandle('backups',{create:true}),d=await b.getDirectoryHandle(fileId.replace(/[^\w-]/g,''),{create:true});
  const nm=Date.now()+'.421',fh=await d.getFileHandle(nm,{create:true}),w=await fh.createWritable();await w.write(f);await w.close();
  const L=[];for await(const k of d.keys())L.push(k);L.sort();for(const k of L.slice(0,Math.max(0,L.length-2)))await d.removeEntry(k)}catch(e){}}
/* the desktop writes through the main process: temp file next to the song, flush, check, backup of the previous save, swap */
async function pfDeskWrite(F,path,blob,fileId){const t=await F.saveBegin(path);try{for(let o=0;o<blob.size;o+=4<<20)await F.saveWrite(t,new Uint8Array(await blob.slice(o,o+(4<<20)).arrayBuffer()));
  return await F.saveCommit(t,{fileId:fileId||'',backupsInApp:!!(typeof UI!=='undefined'&&UI.pfBakApp),pics:typeof pfPicOpts==='function'?pfPicOpts():null})}catch(e){try{await F.saveAbort(t)}catch(_){}throw e}}
/* Save and Save as. The first Save of an old .audiolab project writes Name.421 next to it and leaves the old file as it was. */
async function pfWriteProject(p,asNew,o){if(!p)return false;o=o||{};const F=pfIsDesk(),base=fileSafe(String(p.name||'').replace(PF_EXT,'')),c0=p.chg||0,q=!!o.quiet;let conv=false;
 const done=(fn,path,M,dl)=>{const k0=typeof pfJKey==='function'?pfJKey(p):null;p.file=fn;if(path)p.path=path;p.fileId=M.fileId;p.saveSeq=M.saveSeq;p.created=M.created;p.dirty=(p.chg||0)!==c0;p.savedAt=Date.now();p.name=fn.replace(PF_EXT,'');
  if(k0&&!p.dirty)pfJournalAfterSave(p,[k0,pfJKey(p)]);renderTabs();saveProjects();if(!q)toast(dl?`Saved ${fn} to your Downloads folder.`:conv?`Saved as ${fn}. The old file was not changed.`:`Saved ${fn}.`);return true};
 const fail=e=>{if(q)return false;try{askChoice('Could not save',`${e&&e.message?e.message+' ':''}Your song was not changed.`,[{label:'OK',v:1,cls:'pri'}])}catch(_){toast('Could not save. Your song was not changed.')}return false};
 if(F){let path=!asNew&&p.path&&/\.421$/i.test(p.path)?p.path:null;
  if(!path&&!asNew&&p.path&&/\.audiolab$/i.test(p.path)){try{path=await F.sibling(p.path);conv=!!path}catch(e){}}
  if(!path){if(q)return false;path=await F.saveDialog(base+'.421',p.path||'');if(!path)return false}
  try{const old=await pfOldOf(p),{blob,M}=await pfPack(p,{old,target:path});await pfDeskWrite(F,path,blob,M.fileId);try{F.addRecent&&F.addRecent(path)}catch(e){}return done(String(path).split(/[\\/]/).pop(),path,M)}catch(e){return fail(e)}}
 let h=asNew?null:FH.get(p.id);if(h&&!/\.421$/i.test(h.name||'')){h=null;conv=!asNew}
 if(q&&!h)return false;
 if(h){try{let ok=true;if(h.queryPermission&&(await h.queryPermission({mode:'readwrite'}))!=='granted')ok=!q&&(await h.requestPermission({mode:'readwrite'}))==='granted';
   if(ok){const old=await pfOldOf(p),{blob,M}=await pfPack(p,{old});await pfBrowserBackup(h,p.fileId);const w=await h.createWritable();await w.write(blob);await w.close();return done(h.name,null,M)}}catch(e){if(e&&e.pf)return fail(e)}if(q)return false;h=null}
 if(window.showSaveFilePicker){try{const o={suggestedName:base+'.421',id:'fortuan-song',types:[{description:'Fortuan 4:2:1 song',accept:{[PF_MIME]:['.421']}}]};const h0=FH.get(p.id);if(h0)o.startIn=h0;
   const old=await pfOldOf(p);h=await showSaveFilePicker(o);const{blob,M}=await pfPack(p,{old});const w=await h.createWritable();await w.write(blob);await w.close();FH.set(p.id,h);idbPut('h',p.id,h);return done(h.name,null,M)}catch(e){if(e&&e.name==='AbortError')return false;if(e&&e.pf)return fail(e)}}
 const nm=await askText('Save as (goes to your Downloads folder)',base);if(nm==null||!nm.trim())return false;const fn=fileSafe(nm.replace(PF_EXT,''))+'.421',{blob,M}=await pfPack(p,{}),a=document.createElement('a');
 a.href=URL.createObjectURL(blob);a.download=fn;document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},5000);return done(fn,null,M,true)}
async function pfOpenDialog(){const F=pfIsDesk();if(F&&F.openDialog){const path=await F.openDialog();if(path)await pfOpenPath(path);return true}return false}
function pfOpenFail(f,e){if(e&&e.pfMsg){try{askChoice('Cannot open '+f.name,e.pfMsg,[{label:'OK',v:1,cls:'pri'}]);return}catch(_){}toast(e.pfMsg);return}toast(`${f.name} is not a Fortuan 4:2:1 song, or it is damaged.`)}
/* pf-p1 end */
