/* ===================== task PF P8 (H37, lane O): the shared ZIP and audio doors for DAWproject and stems =====================
   Spec section 14 and part P8. Lane C builds the DAWproject export and import (card FT-F32a) and the stems export (FT-F32b); this block only
   gives them the pieces the spec names, all on the song file's own ZIP code (pfZip*), so nothing touches the .421 container:
   PF_HOOKS.zipWriter(o)         a ZIP writer (names with spaces and any language allowed; UTF-8 flag set when needed; zip64 when big)
   PF_HOOKS.zipReader(file, o)   a ZIP from another app, read in ranges with the limits of spec 15 (never a path outside, never a bomb)
   PF_HOOKS.xml(bytes, max)      XML read safely (no DOCTYPE or entities, size and element caps)
   PF_HOOKS.audioOf(id, o)       a song recording as {sr, ch, len, F} (waits while it is still loading; null when missing)
   PF_HOOKS.encodeAudio(F, sr, fmt)   'wav16' | 'wav24' | 'wav32f' (exact float) | 'flac16' | 'flac24'  -> Uint8Array
   PF_HOOKS.decodeAudio(bytes, name)  WAV (PCM 8 to 32, float 32/64, extensible, RF64) and FLAC exactly; other formats through the browser
   PF_HOOKS.addAudio(F, sr, name)     a decoded file becomes a song recording (an id the Save keeps inside the song)
   PF_HOOKS.packStems(list, o)   the stems ZIP: one file per track, bus and master, all padded to one length from the same start, stems.json
   PF_HOOKS.songInfo(), coverOf()     title, artist, album, key, tags, notes and the cover bytes for metadata.xml
   PF_HOOKS.quantize(x, bits)    the float to integer step of wav16/24 and flac16/24 (lane N may replace it with dither) */
const PF_FOREIGN={entries:20000,xml:64*2**20,text:16*2**20,elements:2000000,audio:4*2**30,frames:2**31,channels:32};
function pfQuant(x,bits){const m=2**(bits-1),o=new Int32Array(x.length);for(let i=0;i<x.length;i++){let v=Math.round(x[i]*m);if(!(v===v))v=0;o[i]=v>m-1?m-1:v<-m?-m:v}return o}
/* a path written inside another app's project.xml: backslashes, ./ and case differences forgiven, never a step outside the ZIP */
function pfZipPath(p){p=String(p==null?'':p).replace(/\\/g,'/');
 const out=[];for(const s of p.split('/')){if(!s||s==='.')continue;if(s==='..')return null;out.push(s)}return out.length?out.join('/'):null}
function pfZipWriter(o){return pfZipW(Object.assign({loose:true},o||{}))}
async function pfZipReader(f,o){o=o||{};if(!f)throw pfErr('missing','no file');const src=typeof f.read==='function'&&f.size!=null?f:pfSrcBlob(f instanceof Blob?f:new Blob([f]));
 const Z=await pfZipRead(src,{loose:true});if(Z.E.size>(o.entries||PF_FOREIGN.entries))throw pfErr('size','has too many parts');
 const low=new Map();for(const n of Z.E.keys()){const k=n.toLowerCase();if(!low.has(k))low.set(k,n)}
 const find=p=>{const q=pfZipPath(p);if(!q)return null;return Z.E.has(q)?q:low.get(q.toLowerCase())||null};
 return{names:[...Z.E.keys()],scanned:!!Z.scanned,skipped:Z.skipped||0,find,has:p=>!!find(p),size:p=>{const n=find(p);return n?Z.E.get(n).usize:-1},
  get:async(p,max)=>{const n=find(p);if(!n)throw pfErr('missing','is missing',String(p));return pfZipGet(Z,n,Math.min(max||PF_FOREIGN.audio,PF_FOREIGN.audio))},
  text:async(p,max)=>{const n=find(p);if(!n)throw pfErr('missing','is missing',String(p));return new TextDecoder('utf-8').decode(await pfZipGet(Z,n,max||PF_FOREIGN.text))}}}
function pfXml(u,max){max=max||PF_FOREIGN.xml;const t=typeof u==='string'?u:new TextDecoder('utf-8').decode(u);if(t.length>max)throw pfErr('size','is too big');
 if(/<!DOCTYPE|<!ENTITY/i.test(t))throw pfErr('damaged','uses a DOCTYPE, which is not allowed');const d=new DOMParser().parseFromString(t,'application/xml');
 if(d.getElementsByTagName('parsererror').length)throw pfErr('damaged','is not valid XML');if(d.getElementsByTagName('*').length>PF_FOREIGN.elements)throw pfErr('size','has too many elements');return d}
async function pfAudioOf(id,o){o=o||{};const t0=Date.now(),wait=o.wait==null?120000:o.wait;
 for(;;){const e=typeof BUFS!=='undefined'&&BUFS.get(id);if(!e)return null;if(e.pfMissing)return null;const b=pfBuf(id);
  if(b){const F=[];for(let c=0;c<b.numberOfChannels;c++)F.push(b.getChannelData(c));return{id,sr:b.sampleRate,ch:b.numberOfChannels,len:b.length,F}}
  if(Date.now()-t0>wait)return null;await new Promise(r=>setTimeout(r,100))}}
/* WAV: a plain 44-byte header for up to 2 channels at 16 or 32-bit float, WAVE_FORMAT_EXTENSIBLE for 24-bit or more channels; float keeps every bit */
function pfWavEnc(F,sr,fmt){const ch=F.length,len=F[0].length,fl=fmt==='wav32f',bits=fl?32:fmt==='wav24'?24:16,by=bits/8,data=len*ch*by;
 if(data>0xFFFFFFFF-80)throw pfErr('size','is too long for a WAV file: choose FLAC');const ext=!fl&&(bits>16||ch>2),hl=ext?68:fl?58:44,u=new Uint8Array(hl+data),v=new DataView(u.buffer);
 const str=(o,s)=>{for(let i=0;i<s.length;i++)u[o+i]=s.charCodeAt(i)};str(0,'RIFF');v.setUint32(4,hl-8+data,true);str(8,'WAVE');str(12,'fmt ');
 const fs=ext?40:fl?18:16;v.setUint32(16,fs,true);v.setUint16(20,ext?0xFFFE:fl?3:1,true);v.setUint16(22,ch,true);v.setUint32(24,sr,true);v.setUint32(28,sr*ch*by,true);v.setUint16(32,ch*by,true);v.setUint16(34,bits,true);
 let o=20+fs;if(ext){v.setUint16(36,22,true);v.setUint16(38,bits,true);v.setUint32(40,ch===1?4:ch===2?3:0,true);u.set([1,0,0,0,0,0,16,0,128,0,0,170,0,56,155,113],44)}
 else if(fl){v.setUint16(36,0,true);str(38,'fact');v.setUint32(42,4,true);v.setUint32(46,len,true);o=50}
 str(o,'data');v.setUint32(o+4,data,true);o+=8;
 if(fl){const W=F.map(f=>new Uint32Array(f.buffer,f.byteOffset,len));for(let i=0;i<len;i++)for(let c=0;c<ch;c++){v.setUint32(o,W[c][i],true);o+=4}return u}
 const Q=F.map(f=>PF_HOOKS.quantize(f,bits));for(let i=0;i<len;i++)for(let c=0;c<ch;c++){const s=Q[c][i];u[o]=s&255;u[o+1]=s>>8&255;if(by===3)u[o+2]=s>>16&255;o+=by}return u}
async function pfEncodeAudio(F,sr,fmt){if(!F||!F.length||F.length>PF_FOREIGN.channels)throw pfErr('size','needs 1 to 32 channels');F=F.map(f=>f instanceof Float32Array?f:Float32Array.from(f));
 if(fmt==='wav16'||fmt==='wav24'||fmt==='wav32f')return pfWavEnc(F,sr,fmt);
 if(fmt==='flac16'||fmt==='flac24'){const bits=fmt==='flac16'?16:24,m=1/2**(bits-1),Q=F.map(f=>PF_HOOKS.quantize(f,bits));
  if(F.length>8)throw pfErr('size','FLAC holds at most 8 channels');
  const Fq=Q.map(q=>{const f=new Float32Array(q.length);for(let i=0;i<q.length;i++)f[i]=q[i]*m;return f});
  const r=await pfPoolRun(()=>({msg:{op:'enc',F:Fq,sr,o:{flac:true}},tr:Fq.map(f=>f.buffer)}));
  if(r.enc==='flac'+bits)return r.bytes instanceof Uint8Array?r.bytes:new Uint8Array(r.bytes);
  return pfLib().flacEnc(Q,sr,bits)}/* the ladder chose 16 bits for a 24-bit request (all samples fit) or f32z: write the asked depth directly */
 throw pfErr('damaged','unknown audio format '+fmt)}
function pfWavDec(u){const v=new DataView(u.buffer,u.byteOffset,u.byteLength),tag=String.fromCharCode(u[0],u[1],u[2],u[3]);if(u.length<12||(tag!=='RIFF'&&tag!=='RF64')||String.fromCharCode(u[8],u[9],u[10],u[11])!=='WAVE')return null;
 let p=12,fmt=null,ds64=0,data=null;while(p+8<=u.length){const id=String.fromCharCode(u[p],u[p+1],u[p+2],u[p+3]);let n=v.getUint32(p+4,true);
  if(id==='ds64'&&n>=24)ds64=v.getUint32(p+16,true)+v.getUint32(p+20,true)*4294967296;
  else if(id==='fmt '&&n>=16){let t=v.getUint16(p+8,true);if(t===0xFFFE&&n>=26)t=v.getUint16(p+32,true);fmt={t,ch:v.getUint16(p+10,true),sr:v.getUint32(p+12,true),bits:v.getUint16(p+22,true)}}
  else if(id==='data'){if(n===0xFFFFFFFF&&ds64)n=ds64;data={at:p+8,n:Math.min(n,u.length-p-8),short:n>u.length-p-8};break}
  p+=8+n+(n&1)}
 if(!fmt||!data)throw pfErr('damaged','is not a complete WAV file');const{t,ch,sr,bits}=fmt,by=bits>>3;
 if(ch<1||ch>PF_FOREIGN.channels||sr<1||sr>768000||!(t===1&&[8,16,24,32].includes(bits)||t===3&&(bits===32||bits===64)))throw pfErr('damaged','uses a WAV format this app does not read');
 const len=Math.floor(data.n/(ch*by));if(len*ch>PF_FOREIGN.frames)throw pfErr('size','is too long');const F=[];for(let c=0;c<ch;c++)F.push(new Float32Array(len));let o=data.at;
 for(let i=0;i<len;i++)for(let c=0;c<ch;c++){let s;
  if(t===3)s=bits===32?v.getFloat32(o,true):v.getFloat64(o,true);else if(bits===8)s=(u[o]-128)/128;else if(bits===16)s=v.getInt16(o,true)/32768;
  else if(bits===24)s=((u[o]|u[o+1]<<8|u[o+2]<<16)<<8>>8)/8388608;else s=v.getInt32(o,true)/2147483648;F[c][i]=s;o+=by}
 if(t===3&&bits===32){/* exact: copy the bit patterns (NaN payloads survive) */for(let c=0;c<ch;c++){const w=new Uint32Array(F[c].buffer);let q=data.at+c*4;for(let i=0;i<len;i++){w[i]=v.getUint32(q,true);q+=ch*4}}}
 return{sr,ch,len,F,bits,float:t===3,short:data.short}}
async function pfDecodeAudio(u,name){u=u instanceof Uint8Array?u:new Uint8Array(u);if(u.length>PF_FOREIGN.audio)throw pfErr('size','is too big',name);
 const w=pfWavDec(u);if(w)return w;
 if(u.length>=42&&u[0]===0x66&&u[1]===0x4c&&u[2]===0x61&&u[3]===0x43){try{const D=pfLib().flacDec(u,PF_FOREIGN.frames),m=1/2**(D.bps-1);
   return{sr:D.sr,ch:D.ch,len:D.len,bits:D.bps,float:false,F:D.C.map(x=>{const f=new Float32Array(D.len);for(let i=0;i<D.len;i++)f[i]=x[i]*m;return f})}}catch(e){/* an unusual FLAC: the browser below */}}
 const sr=typeof ctx!=='undefined'&&ctx&&ctx.sampleRate||48000;let b;try{b=await new OfflineAudioContext(1,1,sr).decodeAudioData(u.slice().buffer)}catch(e){throw pfErr('damaged','is not audio this app can read',name)}
 const F=[];for(let c=0;c<b.numberOfChannels;c++)F.push(b.getChannelData(c));return{sr:b.sampleRate,ch:b.numberOfChannels,len:b.length,F,resampled:true}}
function pfAddAudio(F,sr,name){const b=new AudioBuffer({numberOfChannels:F.length,length:Math.max(1,F[0].length),sampleRate:sr});F.forEach((f,c)=>b.copyToChannel(f,c));const id=addBuf(b);
 const e=BUFS.get(id);if(e&&name)e.name=String(name).slice(0,200);return id}
/* stems: every list item {name, F, sr, kind}; all must share the sample rate; shorter ones are padded with silence at the end, so every stem
   starts at the same sample (the caller renders them all from bar 1) and has the same length. Stored, not deflated (audio barely shrinks). */
async function pfPackStems(list,o){o=o||{};const fmt=o.fmt||'wav24';if(!Array.isArray(list)||!list.length)throw pfErr('missing','no stems');
 const sr=list[0].sr;if(list.some(s=>s.sr!==sr))throw pfErr('damaged','stems with different sample rates');const len=Math.max(...list.map(s=>s.F[0].length));
 const ext=fmt.startsWith('flac')?'.flac':'.wav',W=pfZipWriter(),used=new Set(),rows=[];
 for(let k=0;k<list.length;k++){const s=list[k];let nm=String(s.name||'Stem').replace(/[\x00-\x1f\x7f\\\/:*?"<>|]+/g,' ').replace(/\s+/g,' ').trim().slice(0,80)||'Stem';
  let file=String(k+1).padStart(2,'0')+' '+nm+ext;for(let j=2;used.has(file.toLowerCase());j++)file=String(k+1).padStart(2,'0')+' '+nm+' '+j+ext;used.add(file.toLowerCase());
  const F=s.F.map(f=>{if(f.length===len)return f;const g=new Float32Array(len);g.set(f);return g});let pk=0;for(const f of F)for(let i=0;i<f.length;i++){const a=Math.abs(f[i]);if(a>pk)pk=a}
  const u=await pfEncodeAudio(F,sr,fmt);W.raw(file,new Blob([u]),{method:0,crc:pfCrc(u),usize:u.length});
  rows.push({name:nm,file,kind:s.kind||'track',ch:F.length,peak:+pk.toFixed(6)});if(o.onProgress)try{o.onProgress(k+1,list.length)}catch(e){}}
 const J={format:'fortuan-stems',v:1,app:'Fortuan 4:2:1',sr,len,seconds:+(len/sr).toFixed(6),fmt,start:o.start||'bar 1',bpm:o.bpm??null,sig:o.sig||null,markers:o.markers||[],title:o.title||'',stems:rows};
 await W.add('stems.json',pfTe.encode(JSON.stringify(J,null,1)),{deflate:true});return W.finish()}
async function pfCoverOf(PS){const i=pfInfoOf(PS||S);const c=i.coverId?await pfCovGet(i.coverId):null;return c?{bytes:c.u8,type:c.type||'image/png'}:null}
Object.assign(PF_HOOKS,{zipWriter:pfZipWriter,zipReader:pfZipReader,zipPath:pfZipPath,xml:pfXml,audioOf:pfAudioOf,encodeAudio:pfEncodeAudio,decodeAudio:pfDecodeAudio,
 addAudio:pfAddAudio,packStems:pfPackStems,songInfo:PS=>pfInfoOf(PS||S),coverOf:pfCoverOf,limits:PF_FOREIGN});
if(!PF_HOOKS.quantize)PF_HOOKS.quantize=pfQuant;
/* pf-p8 end */
