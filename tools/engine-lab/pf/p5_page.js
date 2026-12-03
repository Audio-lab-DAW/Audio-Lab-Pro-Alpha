/* task PF (H37) P5a: song info and cover, info.json, the file's picture (preview/icon.png 512x512, preview/wide.png 1280x720), Check file...
   and the repair sheet for damaged parts. Spec sections 10 and 11 (with the Opus review). Samples (embed, link, smart, Collect All,
   missing files) are P5b. The pictures carry a PNG text chunk "Fortuan" with {title, bpm, key, length, tracks}, so tests and tools read
   them back without decoding pixels. The cover lives in the file as cover/cover.jpg or .png (stored, checked by SHA-256 = S.info.coverId). */
const PF_COV=new Map(),PF_REP={last:null,pick:null};
const pfKeys=['C','C#','Db','D','D#','Eb','E','F','F#','Gb','G','G#','Ab','A','A#','Bb','B'];
function pfInfoOf(PS){const i=PS&&PS.info&&typeof PS.info==='object'&&!Array.isArray(PS.info)?PS.info:{},s=(v,n)=>String(v==null?'':v).slice(0,n);
 return{title:s(i.title,200),artist:s(i.artist,200),album:s(i.album,200),key:s(i.key,24),tags:Array.isArray(i.tags)?i.tags.map(t=>s(t,40)).filter(Boolean).slice(0,24):[],
  notes:s(i.notes,20000),coverId:typeof i.coverId==='string'&&/^[0-9a-f]{64}$/.test(i.coverId)?i.coverId:null}}
function pfEndBeat(PS){let e=0;for(const t of PS.tracks||[])for(const c of (t&&t.clips)||[]){const x=(+c.start||0)+(+c.len||+c.dur||0);if(isFinite(x)&&x>e)e=x}return e}
function pfLenS(PS){const e=pfEndBeat(PS);if(PS===(typeof S!=='undefined'&&S)&&typeof secOf==='function'){try{const v=secOf(e);if(isFinite(v))return v}catch(_){}}return e*60/(+PS.bpm||120)}
const pfMMSS=s=>{s=Math.max(0,Math.round(s||0));return Math.floor(s/60)+':'+String(s%60).padStart(2,'0')};
async function pfSha(u){const d=new Uint8Array(await crypto.subtle.digest('SHA-256',u));let h='';for(const b of d)h+=b.toString(16).padStart(2,'0');return h}
/* info.json: what lists, Finder and Explorer show (spec 11) */
function pfInfoJson(p,PS,now){const I=pfInfoOf(PS);return{title:I.title||String(p.name||'').replace(PF_EXT,''),name:p.name,artist:I.artist,album:I.album,bpm:Math.round((+PS.bpm||0)*100)/100,key:I.key,
 length_s:Math.round(pfLenS(PS)*10)/10,tracks:(PS.tracks||[]).length,sig:PS.sig||PS.ts||null,tags:I.tags,notes:I.notes.slice(0,500),saved:now.toISOString(),app:'Fortuan 4:2:1 '+VERSION,coverHash:I.coverId}}
/* ---- the cover: JPEG or PNG, at most 8 MB and 8192 px read from the header before any decode, resized to 2048 px at most ---- */
function pfImgDims(u){if(u.length>24&&u[0]===0x89&&u[1]===0x50&&u[2]===0x4e&&u[3]===0x47)return{type:'png',w:(u[16]<<24|u[17]<<16|u[18]<<8|u[19])>>>0,h:(u[20]<<24|u[21]<<16|u[22]<<8|u[23])>>>0};
 if(u.length>4&&u[0]===0xff&&u[1]===0xd8){let i=2;while(i+9<u.length){if(u[i]!==0xff){i++;continue}const m=u[i+1],n=u[i+2]<<8|u[i+3];if(m>=0xc0&&m<=0xcf&&m!==0xc4&&m!==0xc8&&m!==0xcc)return{type:'jpg',h:u[i+5]<<8|u[i+6],w:u[i+7]<<8|u[i+8]};if(m===0xd8||m===0x01||(m>=0xd0&&m<=0xd7)){i+=2;continue}i+=2+n}return{type:'jpg',w:0,h:0}}
 return null}
async function pfCoverPrep(u){if(!(u instanceof Uint8Array))u=new Uint8Array(await u.arrayBuffer());if(u.length>PF_LIM.cover)throw pfErr('size','The picture is bigger than 8 MB.');
 const d=pfImgDims(u);if(!d)throw pfErr('damaged','Pick a JPEG or PNG picture.');if(!d.w||!d.h||d.w>8192||d.h>8192)throw pfErr('size','The picture is bigger than 8192 pixels or damaged.');
 if(d.w>2048||d.h>2048){const bm=await createImageBitmap(new Blob([u])),k=2048/Math.max(d.w,d.h),w=Math.round(d.w*k),h=Math.round(d.h*k),c=pfCanvas(w,h),g=c.getContext('2d');g.drawImage(bm,0,0,w,h);try{bm.close()}catch(e){}
  u=new Uint8Array(await (await pfCanvasBlob(c,d.type==='png'?'image/png':'image/jpeg',.9)).arrayBuffer());if(u.length>PF_LIM.cover)throw pfErr('size','The picture is bigger than 8 MB.')}
 return{u8:u,type:d.type,id:await pfSha(u)}}
async function pfIdbGet(st,k){try{const db=await idbOpen();return await new Promise(r=>{const q=db.transaction(st).objectStore(st).get(k);q.onsuccess=()=>r(q.result);q.onerror=()=>r(null)})}catch(e){return null}}
function pfCovKeep(c){PF_COV.set(c.id,{u8:c.u8,type:c.type});idbPut('audio','pfcov:'+c.id,{pfcov:c.u8,type:c.type})}/* bufRestore skips rows without .data */
async function pfCovGet(id){if(!id)return null;if(PF_COV.has(id))return PF_COV.get(id);const r=await pfIdbGet('audio','pfcov:'+id);if(r&&r.pfcov){const c={u8:r.pfcov instanceof Uint8Array?r.pfcov:new Uint8Array(r.pfcov),type:r.type};PF_COV.set(id,c);return c}return null}
async function pfCovBitmap(id){const c=await pfCovGet(id);if(!c)return null;try{return await createImageBitmap(new Blob([c.u8]))}catch(e){return null}}
/* pack: the cover after info.json; open: read it back and check its SHA-256 */
async function pfCoverPack(W,PS,old){const id=pfInfoOf(PS).coverId;if(!id)return null;const c=await pfCovGet(id);if(!c)return null;const n='cover/cover.'+(c.type==='png'?'png':'jpg');await W.add(n,c.u8);return n}
async function pfCoverUnpack(Z,S0){const id=pfInfoOf(S0).coverId;if(!id||PF_COV.has(id))return;for(const n of ['cover/cover.jpg','cover/cover.png']){if(!Z.E.has(n))continue;
 try{const u=await pfZipGet(Z,n,PF_LIM.cover);if(await pfSha(u)===id){pfCovKeep({u8:u.slice(),type:n.endsWith('png')?'png':'jpg',id});return}}catch(e){}}}
/* ---- the file's picture (spec 11): a fixed readable palette so it looks right in a light or dark Finder ---- */
function pfCanvas(w,h){if(typeof OffscreenCanvas!=='undefined')return new OffscreenCanvas(w,h);const c=document.createElement('canvas');c.width=w;c.height=h;return c}
function pfCanvasBlob(c,type,q){return c.convertToBlob?c.convertToBlob({type,quality:q}):new Promise((r,j)=>c.toBlob(b=>b?r(b):j(new Error('no picture')),type,q))}
const PF_PIC={bg:'#11141b',bg2:'#1a1f2a',ink:'#f3f5f8',dim:'#9aa3b2',acc:'#ffb84d',key:'#7fd4ff',line:'#2a3140',bar:'#202634'};
function pfPicData(p,PS){const I=pfInfoOf(PS);return{title:I.title||String(p&&p.name||'Untitled').replace(PF_EXT,''),artist:I.artist,bpm:Math.round(+PS.bpm||0),key:I.key,len:pfLenS(PS),tracks:(PS.tracks||[]).length,coverId:I.coverId}}
function pfWrap(g,t,maxW,lines){const w=String(t).split(/\s+/),out=[];let cur='';for(const x of w){const n=cur?cur+' '+x:x;if(g.measureText(n).width<=maxW||!cur)cur=n;else{out.push(cur);cur=x}if(out.length===lines)break}if(out.length<lines&&cur)out.push(cur);
 if(out.length===lines&&w.join(' ')!==out.join(' ')){let l=out[lines-1];while(l.length>1&&g.measureText(l+'…').width>maxW)l=l.slice(0,-1);out[lines-1]=l+'…'}
 return out.map(l=>{while(l.length>1&&g.measureText(l).width>maxW)l=l.slice(0,-2)+'…';return l})}
function pfRR(g,x,y,w,h,r){g.beginPath();g.moveTo(x+r,y);g.arcTo(x+w,y,x+w,y+h,r);g.arcTo(x+w,y+h,x,y+h,r);g.arcTo(x,y+h,x,y,r);g.arcTo(x,y,x+w,y,r);g.closePath()}
/* the mini arrangement: one thin bar per track with its clips in the track's colour; at most 24 tracks, then "+N" */
function pfArr(g,PS,x,y,w,h,font){const T=(PS.tracks||[]).filter(t=>t&&!t.hidden),n=Math.min(24,T.length),E=pfEndBeat(PS)||1;g.fillStyle=PF_PIC.bar;pfRR(g,x,y,w,h,8);g.fill();if(!n)return;
 const more=T.length>24,lw=more?w-44:w,rh=Math.max(2,Math.min(14,(h-12)/n)),gap=rh>5?2:1,y0=y+(h-n*rh)/2;
 for(let i=0;i<n;i++){const t=T[i],yy=y0+i*rh,col=typeof t.color==='string'&&/^#[0-9a-f]{3,8}$|^(rgb|hsl)a?\(/i.test(t.color)?t.color:'#6c7a92';g.fillStyle=col;
  for(const c of t.clips||[]){const s=(+c.start||0)/E,l=(+c.len||+c.dur||0)/E;if(!(l>0))continue;g.globalAlpha=.9;g.fillRect(x+8+s*(lw-16),yy+gap/2,Math.max(1.5,l*(lw-16)),rh-gap)}g.globalAlpha=1}
 if(more){g.fillStyle=PF_PIC.dim;g.font=font;g.textAlign='right';g.fillText('+'+(T.length-24),x+w-8,y+h/2+6);g.textAlign='left'}}
async function pfDrawIcon(p,PS,cov){const D=pfPicData(p,PS),c=pfCanvas(512,512),g=c.getContext('2d'),F='system-ui,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif';
 g.fillStyle=PF_PIC.bg;g.fillRect(0,0,512,512);g.fillStyle=PF_PIC.bg2;g.fillRect(0,0,512,8);
 const cv=cov===undefined?await pfCovBitmap(D.coverId):cov,tw=cv?316:448;if(cv){g.save();pfRR(g,356,28,128,128,16);g.clip();const k=Math.max(128/cv.width,128/cv.height);g.drawImage(cv,356+(128-cv.width*k)/2,28+(128-cv.height*k)/2,cv.width*k,cv.height*k);g.restore()}
 g.fillStyle=PF_PIC.ink;g.font='700 40px '+F;g.textBaseline='alphabetic';const L=pfWrap(g,D.title,tw,2);L.forEach((l,i)=>g.fillText(l,32,72+i*46));
 if(D.artist){g.fillStyle=PF_PIC.dim;g.font='500 22px '+F;g.fillText(pfWrap(g,D.artist,tw,1)[0],32,72+L.length*46+2)}
 const yb=258;g.fillStyle=PF_PIC.acc;g.font='800 92px '+F;g.fillText(String(D.bpm),30,yb);const bw=g.measureText(String(D.bpm)).width;g.fillStyle=PF_PIC.dim;g.font='600 22px '+F;g.fillText('BPM',38+bw,yb);const av=480-(38+bw+g.measureText('BPM').width+18);
 g.fillStyle=D.key?PF_PIC.key:PF_PIC.line;let fs=60;g.font='800 60px '+F;while(fs>22&&g.measureText(D.key||'-').width>av){fs-=2;g.font='800 '+fs+'px '+F}g.textAlign='right';g.fillText(D.key||'-',480,yb);g.textAlign='left';
 g.fillStyle=PF_PIC.ink;g.font='700 34px '+F;g.fillText(pfMMSS(D.len),32,312);g.fillStyle=PF_PIC.dim;g.font='500 22px '+F;g.textAlign='right';g.fillText(D.tracks+(D.tracks===1?' track':' tracks'),480,312);g.textAlign='left';
 pfArr(g,PS,24,334,464,128,'600 18px '+F);
 g.fillStyle=PF_PIC.dim;g.font='700 18px '+F;g.fillText('4:2:1',32,494);g.fillStyle=PF_PIC.line;g.fillRect(96,487,384,2);
 return pfPngTag(await pfCanvasBlob(c,'image/png'),D)}
async function pfDrawWide(p,PS,cov){const D=pfPicData(p,PS),c=pfCanvas(1280,720),g=c.getContext('2d'),F='system-ui,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif';
 g.fillStyle=PF_PIC.bg;g.fillRect(0,0,1280,720);g.fillStyle=PF_PIC.bg2;g.fillRect(0,0,1280,10);
 const cv=cov===undefined?await pfCovBitmap(D.coverId):cov,x0=cv?300:56;if(cv){g.save();pfRR(g,56,56,216,216,20);g.clip();const k=Math.max(216/cv.width,216/cv.height);g.drawImage(cv,56+(216-cv.width*k)/2,56+(216-cv.height*k)/2,cv.width*k,cv.height*k);g.restore()}
 g.fillStyle=PF_PIC.ink;g.font='700 56px '+F;const L=pfWrap(g,D.title,1180-x0,2);L.forEach((l,i)=>g.fillText(l,x0,112+i*62));if(D.artist){g.fillStyle=PF_PIC.dim;g.font='500 30px '+F;g.fillText(pfWrap(g,D.artist,1180-x0,1)[0],x0,112+L.length*62+4)}
 const yb=270;g.fillStyle=PF_PIC.acc;g.font='800 84px '+F;g.fillText(String(D.bpm),x0,yb);let w=g.measureText(String(D.bpm)).width;g.fillStyle=PF_PIC.dim;g.font='600 26px '+F;g.fillText('BPM',x0+w+10,yb);
 const xk=x0+w+100;g.fillStyle=D.key?PF_PIC.key:PF_PIC.line;let fs=84;g.font='800 84px '+F;while(fs>30&&g.measureText(D.key||'-').width>1224-260-xk){fs-=2;g.font='800 '+fs+'px '+F}g.fillText(D.key||'-',xk,yb);w=g.measureText(D.key||'-').width;
 g.fillStyle=PF_PIC.ink;g.font='700 48px '+F;g.fillText(pfMMSS(D.len),xk+w+70,yb);g.fillStyle=PF_PIC.dim;g.font='500 26px '+F;g.textAlign='right';g.fillText(D.tracks+(D.tracks===1?' track':' tracks'),1224,yb);g.textAlign='left';
 pfArr(g,PS,56,312,1168,340,'600 24px '+F);g.fillStyle=PF_PIC.dim;g.font='700 22px '+F;g.fillText('Fortuan 4:2:1',56,694);
 return pfPngTag(await pfCanvasBlob(c,'image/png'),D)}
/* a tEXt chunk "Fortuan" (ASCII JSON) before IEND: the numbers drawn into the picture, for tests and tools */
async function pfPngTag(blob,D){const u=new Uint8Array(await blob.arrayBuffer()),j=JSON.stringify({title:D.title,bpm:D.bpm,key:D.key,length:pfMMSS(D.len),length_s:Math.round(D.len*10)/10,tracks:D.tracks}).replace(/[^\x20-\x7e]/g,ch=>'\\u'+ch.charCodeAt(0).toString(16).padStart(4,'0'));
 const kw='Fortuan',body=new Uint8Array(4+kw.length+1+j.length);body.set(pfTe.encode('tEXt'),0);body.set(pfTe.encode(kw),4);body[4+kw.length]=0;body.set(pfTe.encode(j),5+kw.length);
 const ch=new Uint8Array(8+body.length+4),dv=new DataView(ch.buffer);dv.setUint32(0,body.length-4);ch.set(body,4);dv.setUint32(4+body.length,pfCrc(body)>>>0);
 const e=u.length-12;if(e<8||String.fromCharCode(u[e+4],u[e+5],u[e+6],u[e+7])!=='IEND')return u;const o=new Uint8Array(u.length+ch.length);o.set(u.subarray(0,e));o.set(ch,e);o.set(u.subarray(e),e+ch.length);return o}
/* pack: the two pictures right after mimetype (stored, plain local headers, so a Quick Look or Explorer reader finds them in the first 300 KB) */
async function pfPreviewPack(W,p,PS){if(typeof UI!=='undefined'&&UI.pfPics===false)return null;const t=performance.now();try{const cov=await pfCovBitmap(pfInfoOf(PS).coverId);
  const ic=await pfDrawIcon(p,PS,cov),wd=await pfDrawWide(p,PS,cov);try{cov&&cov.close()}catch(e){}if(ic.length>PF_LIM.png||wd.length>PF_LIM.png)return null;
  await W.add('preview/icon.png',ic);await W.add('preview/wide.png',wd);return{icon:ic.length,wide:wd.length,ms:Math.round(performance.now()-t)}}catch(e){return null}}
/* read the picture and info.json from the start of a file by walking local headers (no central directory needed): start screen, recent list, tests */
async function pfPreviewOf(src){const out={};let o=0;const end=Math.min(src.size,(PF_LIM.png*2)+(64<<10));
 for(let k=0;k<6&&o+30<=end;k++){const h=await src.read(o,30);if(h.length<30||pfU32(h,0)!==0x04034b50)break;const fl=pfU16(h,6),m=pfU16(h,8),cs=pfU32(h,18),us=pfU32(h,22),nl=pfU16(h,26),xl=pfU16(h,28);
  if(fl&8||m!==0||cs!==us||cs===0xFFFFFFFF||cs>PF_LIM.png)break;const nm=new TextDecoder().decode(await src.read(o+30,nl)),d0=o+30+nl+xl;
  if(nm==='preview/icon.png'||nm==='preview/wide.png'||nm==='info.json'){const u=await src.read(d0,cs);if(u.length===cs&&pfCrc(u)===pfU32(h,14)){if(nm==='info.json'){try{out.info=pfJSON(u,16<<10,nm)}catch(e){}}else out[nm.slice(8,-4)]=new Blob([u],{type:'image/png'})}}
  if(nm.startsWith('cover/')||nm.startsWith('obj/')||nm.startsWith('audio/'))break;o=d0+cs}return out}
/* ---- the Song info sheet (spec 11): fields, cover, a read-only line ---- */
function pfSheet(id,html,w){let m=document.getElementById(id);if(m)m.remove();m=document.createElement('div');m.id=id;m.className='modal';m.innerHTML=`<div class="sheet pfSh" role="dialog" style="width:min(${w||560}px,94vw)">${html}</div>`;document.body.appendChild(m);
 try{ovOpenerSave()}catch(e){}m.addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();e.stopPropagation();pfSheetClose(m)}});return m}
function pfSheetClose(m){if(m&&m.isConnected)m.remove();try{ovOpenerBack()}catch(e){}}
async function pfFileSize(p){try{const F=pfIsDesk();if(F&&p.path&&/\.421$/i.test(p.path))return(await F.stat(p.path)).size;const h=typeof FH!=='undefined'&&FH.get(p.id);if(h&&h.getFile)return(await h.getFile()).size}catch(e){}return null}
async function pfInfoSheet(p){p=p||curP();if(!p)return null;if(p!==curP())switchProject(p.id);const I=pfInfoOf(S),sz=await pfFileSize(p),q=v=>esc(String(v==null?'':v));
 const m=pfSheet('pfInfo',`<div class="sh"><b>Song info</b><span class="pfIs">${q(p.name)}</span></div>
  <div class="impb pfIb" style="display:grid;grid-template-columns:132px 1fr;gap:10px 14px;align-items:start;padding:0 16px">
   <div class="pfCv" style="grid-row:span 4;display:flex;flex-direction:column;gap:6px"><div id="pfCvBox" style="width:132px;height:132px;border-radius:12px;background:#202634;overflow:hidden;display:grid;place-items:center;color:#9aa3b2;font-size:12px;text-align:center">No cover</div>
    <button id="pfCvPick" title="A JPEG or PNG; it is stored inside the song file">Choose a picture…</button><button id="pfCvDel" hidden>Remove</button></div>
   <label>Title<input id="pfITitle" maxlength="200" value="${q(I.title)}" placeholder="${q(p.name)}" style="width:100%"></label>
   <label>Artist<input id="pfIArtist" maxlength="200" value="${q(I.artist)}" style="width:100%"></label>
   <label>Album<input id="pfIAlbum" maxlength="200" value="${q(I.album)}" style="width:100%"></label>
   <label>Key<input id="pfIKey" maxlength="24" value="${q(I.key)}" list="pfKeyL" placeholder="for example F# minor" style="width:100%"><datalist id="pfKeyL">${pfKeys.flatMap(k=>[k+' major',k+' minor']).map(k=>`<option value="${k}">`).join('')}</datalist></label>
   <label style="grid-column:1/3">Tags<input id="pfITags" value="${q(I.tags.join(', '))}" placeholder="techno, demo, v2 (commas between them)" style="width:100%"></label>
   <label style="grid-column:1/3">Notes<textarea id="pfINotes" rows="4" maxlength="20000" style="width:100%">${q(I.notes)}</textarea></label>
   <small class="pfIro" style="grid-column:1/3;opacity:.75">${pfMMSS(pfLenS(S))} long · ${Math.round(+S.bpm||0)} BPM · ${(S.tracks||[]).length} tracks${sz!=null?' · file '+pfMB(sz):''}${p.savedAt&&p.file?' · last saved '+new Date(p.savedAt).toLocaleString():' · not saved to a file yet'}. The picture in Finder and Explorer updates when you save.</small></div>
  <div class="sf"><span></span><button id="pfICancel">Cancel</button><button id="pfIDone" class="pri">Done</button></div>`,600);
 let cov=I.coverId;const box=m.querySelector('#pfCvBox'),del=m.querySelector('#pfCvDel'),show=async()=>{del.hidden=!cov;const c=cov&&await pfCovGet(cov);if(c){const u=URL.createObjectURL(new Blob([c.u8]));box.innerHTML=`<img src="${u}" alt="Cover" style="width:100%;height:100%;object-fit:cover">`}else box.textContent='No cover'};show();
 const pick=async f=>{if(!f)return;try{const c=await pfCoverPrep(f);pfCovKeep(c);cov=c.id;show()}catch(e){toast(e&&e.message||'That picture could not be used.')}};PF_REP.cover=pick;
 m.querySelector('#pfCvPick').onclick=()=>{const i=document.createElement('input');i.type='file';i.accept='image/jpeg,image/png';i.onchange=()=>pick(i.files&&i.files[0]);i.click()};
 box.addEventListener('dragover',e=>e.preventDefault());box.addEventListener('drop',e=>{e.preventDefault();e.stopPropagation();pick(e.dataTransfer.files&&e.dataTransfer.files[0])});
 del.onclick=()=>{cov=null;show()};m.querySelector('#pfICancel').onclick=()=>pfSheetClose(m);
 m.querySelector('#pfIDone').onclick=()=>{const v=s=>m.querySelector(s).value.trim(),N={title:v('#pfITitle'),artist:v('#pfIArtist'),album:v('#pfIAlbum'),key:v('#pfIKey'),tags:v('#pfITags').split(',').map(t=>t.trim()).filter(Boolean),notes:m.querySelector('#pfINotes').value,coverId:cov};
  pfSheetClose(m);pfInfoSet(N)};setTimeout(()=>{const t=m.querySelector('#pfITitle');if(t&&t.isConnected)t.focus()},30);return m}
/* one undo step for the whole sheet; nothing happens when nothing changed */
function pfInfoSet(N){const a=pfInfoOf(S),b=pfInfoOf({info:{...a,...N}});if(JSON.stringify(a)===JSON.stringify(b))return false;pushUndo();const o={};for(const k in b)if(k==='tags'?b[k].length:b[k])o[k]=b[k];if(Object.keys(o).length)S.info=o;else delete S.info;changed(true);return true}
/* ---- Check file... (spec 10): every part read and checked; damaged parts listed by what they are ---- */
async function pfSrcOf(p){const F=pfIsDesk();if(F&&p.path&&/\.421$/i.test(p.path)){const st=await F.stat(p.path);return pfSrcHost(p.path,st.size)}const h=typeof FH!=='undefined'&&FH.get(p.id);if(h&&/\.421$/i.test(h.name||'')&&h.getFile)return pfSrcBlob(await h.getFile());return null}
function pfPartName(n,M,S0){const a=(M&&M.audio||[]).find(r=>r.part===n||r.peaks===n);if(a){const nm=pfAudioName(a.id,S0)||a.name;return(n.startsWith('peaks/')?'Waveform of ':'Recording ')+(nm?'“'+nm+'”':a.id)}
 if(n.startsWith('obj/')){const R=M&&M.root,h=n.slice(4);if(R&&R.m===h)return'The song settings';const i=R&&R.t?R.t.indexOf(h):-1;if(i>=0)return'Track “'+((R.tn&&R.tn[i])||('Track '+(i+1)))+'”';if(M&&M.view===h)return'The view';return'A piece of an earlier version'}
 if(n==='history/index.json')return'The undo history';if(n.startsWith('preview/'))return'The picture for Finder and Explorer';if(n.startsWith('cover/'))return'The cover';if(n==='manifest.json')return'The table of contents';return n}
function pfAudioName(id,S0){S0=S0||S;for(const t of (S0&&S0.tracks)||[])for(const c of (t&&t.clips)||[])if(c&&c.buf===id)return(c.name&&c.name!==t.name?c.name+' on ':'')+(t.name||'a track');return''}
async function pfCheckFile(p,o){p=p||curP();o=o||{};if(!p)return null;const src=o.src||await pfSrcOf(p);if(!src){if(!o.quiet)toast('Save the song as a .421 first: Check file reads the song file.');return null}
 const t0=performance.now(),bad=[];let Z,M=null,n=0,bytes=0;try{Z=await pfZipRead(src)}catch(e){bad.push({part:'(the whole file)',what:'The file',why:e.message});return pfCheckShow(p,{bad,n,ok:false},o)}
 try{M=pfJSON(await pfZipGet(Z,'manifest.json',PF_LIM.manifest),PF_LIM.manifest,'manifest.json')}catch(e){bad.push({part:'manifest.json',what:'The table of contents',why:e.message})}
 const names=[...Z.E.keys()],all=names.length,TI=new Map((((M&&M.root)||{}).t||[]).map((h,i)=>[h,i])),TS=[];/* the file's own tracks name its recordings */for(const nm of names){n++;if(nm==='manifest.json')continue;try{const e=Z.E.get(nm),u=await pfZipGet(Z,nm,Math.max(e.usize,1));bytes+=u.length;
   if(nm.startsWith('obj/')){const tx=new TextDecoder().decode(u);if(await tmHash(tx)!==nm.slice(4))throw pfErr('damaged','checksum does not match',nm);if(TI.has(nm.slice(4))){try{TS[TI.get(nm.slice(4))]=JSON.parse(tx)}catch(e){}}}}
  catch(e){bad.push({part:nm,why:e.message})}if(!o.quiet&&all>20&&n%10===0)try{ovProg('pfchk',n/all,`Checking part ${n} of ${all}`)}catch(e){}}
 for(const r of (M&&M.audio)||[])if(typeof r.part==='string'&&!Z.E.has(r.part))bad.push({part:r.part,why:'is missing'});
 if(M){const R=M.root||{};for(const h of [R.m,...(R.t||[]),M.view].filter(x=>typeof x==='string'))if(!Z.E.has('obj/'+h))bad.push({part:'obj/'+h,why:'is missing'})}
 const S0=o.S||(TS.length?{tracks:TS.filter(Boolean)}:p===curP()?S:{tracks:[]});for(const b of bad)if(!b.what)b.what=pfPartName(b.part,M,S0);
 try{ovProg('pfchk','end')}catch(e){}const R={n:all,bytes,bad,scanned:!!Z.scanned,ok:!bad.length&&!Z.scanned,ms:Math.round(performance.now()-t0),M,Z};PF_REP.check=R;return o.quiet?R:pfCheckShow(p,R,o)}
async function pfCheckShow(p,R,o){const ask=PF_J.ask||askChoice;if(R.ok){await ask('The file is fine',`All ${R.n} parts of “${p.name}” were read and their checksums match (${pfMB(R.bytes)}).`,[{label:'OK',v:1,cls:'pri'}]);return R}
 const L=R.bad.slice(0,8).map(b=>`• ${b.what}: ${b.why}`).join('\n')+(R.bad.length>8?`\n• and ${R.bad.length-8} more`:'')+(R.scanned?'\n• The end of the file was damaged; the rest was found by reading it from the start.':'');
 const aud=R.bad.filter(b=>/^audio\//.test(b.part)).map(b=>((R.M&&R.M.audio)||[]).find(r=>r.part===b.part)).filter(Boolean);
 const v=await ask('Some parts are damaged',`${L}\n\nThe song you have open is not affected until you save. Saving writes a new file, so the damage is not copied.`,[{label:'OK',v:null},...(aud.length?[{label:'Look in the backups',v:'bk',cls:'pri'}]:[])]);
 if(v==='bk'){const r=await pfRepairFromBackups(p,aud.map(a=>a.id),{force:true});toast(r.fixed.length?`${r.fixed.length} recording${r.fixed.length>1?'s were':' was'} taken from a backup. Save to keep them.`:'No backup has an undamaged copy of these recordings.')}return R}
/* ---- repair (spec 10): a damaged recording is taken from the backups or the recovery journal (same id, same size, checksum OK), or replaced by a file ---- */
async function pfRepairFromBackups(p,ids,o){o=o||{};const need=new Set(ids.filter(id=>o.force||!(BUFS.has(id)&&BUFS.get(id).buf))),fixed=[],from={};if(!need.size)return{fixed,left:[]};ensureCtx();
 const put=(id,F,r,P,w)=>{const b=ctx.createBuffer(r.ch,r.len,r.sr);for(let c=0;c<r.ch;c++)b.copyToChannel(F[c],c);BUFS.set(id,{buf:b,peaks:P||peaks(b),pfNoRaw:true});try{bufStore(id,b)}catch(e){}need.delete(id);fixed.push(id);from[id]=w};
 const srcs=(o.srcs||[]).map(s=>({src:s,t:0,name:s.name||'a file'}));for(const b of await pfBackupList(p))srcs.push({src:b.file?pfSrcBlob(b.file):pfSrcHost(b.path,b.size),t:b.t,name:'the backup of '+pfWhen(b.t)});
 for(const B of srcs){if(!need.size)break;try{const Z=await pfZipRead(B.src),M=pfJSON(await pfZipGet(Z,'manifest.json',PF_LIM.manifest),PF_LIM.manifest,'manifest.json');if(p.fileId&&M.fileId&&M.fileId!==p.fileId&&!o.anyFile)continue;
   for(const r of M.audio||[]){if(!need.has(r.id)||typeof r.part!=='string'||!pfNameOk(r.part))continue;const want=o.rows&&o.rows.get(r.id);if(want&&(want.sr!==r.sr||want.ch!==r.ch||want.len!==r.len))continue;
    try{const{F}=await pfDecPart(Z,r);put(r.id,F,r,null,B.name)}catch(e){}}}catch(e){}}
 for(const id of [...need]){try{const j=await pfJGet('jaudio',id);if(j&&j.bytes){const r={sr:j.sr,ch:j.ch,len:j.len},F=await pfLib().dec(j.enc,j.bytes,r);put(id,F,r,null,'the recovery journal')}}catch(e){}}
 if(fixed.length){p.dirty=true;try{renderTabs();saveProjects();CLC&&CLC.clear&&CLC.clear();draw&&draw()}catch(e){}}return{fixed,left:[...need],from}}
async function pfRepairReplace(p,id,file){if(!file)return false;try{ensureCtx();const b=await ctx.decodeAudioData(await file.arrayBuffer());BUFS.set(id,{buf:b,peaks:peaks(b),pfNoRaw:true,name:file.name});try{bufStore(id,b)}catch(e){}
  p.dirty=true;try{renderTabs();saveProjects();CLC&&CLC.clear&&CLC.clear();draw&&draw()}catch(e){}return true}catch(e){toast(`${file.name} could not be read as audio.`);return false}}
/* after a .421 opens with damaged parts: one sheet instead of a toast */
async function pfRepairOpened(id,J){const miss=J&&J.pfMissing||[],lost=J&&J.pfLost||[];if(!miss.length&&!lost.length&&!(J&&J.pfScanned))return null;J.pfRep=true;
 await new Promise(r=>setTimeout(r,PF_REP.delay==null?1400:PF_REP.delay));const p=PJ.list.find(q=>q.id===id);if(!p)return null;
 const rows=new Map(((J.manifest&&J.manifest.audio)||[]).map(r=>[r.id,r])),ids=miss.filter(x=>rows.has(x));let found=null;
 if(ids.length){try{found=await pfRepairFromBackups(p,ids,{rows})}catch(e){found=null}}return pfRepairSheet(p,{ids,lost,scanned:!!J.pfScanned,found,rows,S0:J.project})}
function pfRepairSheet(p,R){const left=R.ids.filter(x=>!(R.found&&R.found.fixed.includes(x))),fx=R.found?R.found.fixed:[],q=s=>esc(String(s));
 const li=(id,ok)=>`<div class="asi" data-pfrid="${q(id)}"><span><b>${q(pfAudioName(id,R.S0)||(R.rows.get(id)||{}).name||id)}</b><small>${ok?'Taken from '+q(R.found.from[id]):'Damaged: it plays silent'}</small></span>${ok?'':`<button data-pfrep="${q(id)}" title="Pick an audio file to use instead">Replace with a file…</button>`}</div>`;
 const m=pfSheet('pfRep',`<div class="sh"><b>“${q(p.name)}” was partly damaged</b></div><div class="impb" style="padding:0 16px;max-height:52vh;overflow:auto">
   ${R.scanned?'<p>The end of the file was damaged. Fortuan read it from the start and found the rest.</p>':''}
   ${R.lost.length?`<p>${R.lost.length} track${R.lost.length>1?'s':''} could not be read and ${R.lost.length>1?'were':'was'} left out: ${q(R.lost.slice(0,6).join(', '))}. The Time Machine may hold an earlier version.</p>`:''}
   ${fx.length?`<p>${fx.length} damaged recording${fx.length>1?'s were':' was'} found undamaged in a backup or the recovery journal and put back.</p>`:''}
   ${R.ids.length?fx.map(id=>li(id,true)).join('')+left.map(id=>li(id,false)).join(''):''}
   <p style="opacity:.75">The damaged file is not changed. Save a repaired copy to keep the song as it is now.</p></div>
  <div class="sf"><span></span><button id="pfRepClose">${left.length?'Open without them':'OK'}</button><button id="pfRepSave" class="pri">Save a repaired copy…</button></div>`,560);
 m.querySelector('#pfRepClose').onclick=()=>pfSheetClose(m);m.querySelector('#pfRepSave').onclick=()=>{pfSheetClose(m);pfSaveCopy(p)};
 m.querySelectorAll('[data-pfrep]').forEach(b=>b.onclick=()=>{const id=b.dataset.pfrep,go=async f=>{if(await pfRepairReplace(p,id,f)){const r=b.closest('.asi');r.querySelector('small').textContent='Replaced with '+f.name;b.remove()}};
  if(PF_REP.pick)return PF_REP.pick(id).then(go);const i=document.createElement('input');i.type='file';i.accept='audio/*,.wav,.aif,.aiff,.flac,.mp3,.ogg,.m4a';i.onchange=()=>go(i.files&&i.files[0]);i.click()});
 PF_REP.last={ids:R.ids,fixed:fx,left,lost:R.lost,scanned:R.scanned};return m}
function pfP5UI(){const c=$('#pfPics');if(c){c.checked=UI.pfPics!==false;c.onchange=e=>{UI.pfPics=e.target.checked;saveUI()}}const a=$('#pfInfoB');if(a)a.onclick=()=>pfInfoSheet(curP());const k=$('#pfChkB');if(k)k.onclick=()=>pfCheckFile(curP())}
setTimeout(()=>{try{pfP5UI()}catch(e){}},460);
