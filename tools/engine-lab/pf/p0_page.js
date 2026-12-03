/* task PF (H37) P0: the .421 container. A ZIP file written and read by our own code (spec docs/project-file-v2-spec.md, sections 2, 10 and 15,
   and the Opus review at its top). A Source is {size, read(offset,length) -> Promise<Uint8Array>}: a browser File or Blob (pfSrcBlob) or a file
   on the desktop read in ranges through the main process (pfSrcHost), so a big song is never held whole in memory. */
const PF_LIM={fileMax:64*2**30,entries:100000,cdMax:64*2**20,nameMax:200,ratio:200,ratioFree:1<<20,entryMax:4*2**30,json:64*2**20,manifest:16*2**20,history:32*2**20,png:4*2**20,cover:8*2**20,depth:64};
const PF_CRCT=(()=>{const t=new Uint32Array(2048);for(let n=0;n<256;n++){let c=n;for(let k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;t[n]=c>>>0}for(let n=0;n<256;n++){let c=t[n];for(let k=1;k<8;k++){c=t[c&255]^(c>>>8);t[k*256+n]=c>>>0}}return t})();
function pfCrc(u,crc){const T=PF_CRCT,n=u.length;let c=~(crc>>>0||0),i=0;
 for(;i+8<=n;i+=8){const a=c^(u[i]|u[i+1]<<8|u[i+2]<<16|u[i+3]<<24);c=T[1792+(a&255)]^T[1536+(a>>>8&255)]^T[1280+(a>>>16&255)]^T[1024+(a>>>24)]^T[768+u[i+4]]^T[512+u[i+5]]^T[256+u[i+6]]^T[u[i+7]]}
 for(;i<n;i++)c=T[(c^u[i])&255]^(c>>>8);return ~c>>>0}
function pfErr(kind,msg,part){const e=new Error(msg);e.pf=kind;if(part)e.part=part;return e}
/* task PF P8: names of a ZIP made by another app (a .dawproject or stems from another host): spaces and any language allowed; still never a path
   that leaves the folder (no leading /, no .., no backslash, no drive colon) and no control characters */
function pfNameLoose(n){return typeof n==='string'&&n.length>0&&n.length<=400&&!/[\x00-\x1f\x7f\\:*?"<>|]/.test(n)&&n[0]!=='/'&&n.split('/').every(s=>s&&s!=='.'&&s!=='..'&&s.trim()===s)}
function pfNameOk(n){return typeof n==='string'&&n.length>0&&n.length<=PF_LIM.nameMax&&/^[A-Za-z0-9._\/-]+$/.test(n)&&n[0]!=='/'&&n.split('/').every(s=>s&&s!=='.'&&s!=='..')}
async function pfDeflate(u){return new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(new CompressionStream('deflate-raw'))).arrayBuffer())}
/* inflate with a hard cap: stops reading as soon as the output passes max (a deflate bomb never allocates its claimed size) */
async function pfInflate(u,max,part){const r=new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate-raw')).getReader(),parts=[];let n=0;
 try{for(;;){const{done,value}=await r.read();if(done)break;n+=value.length;if(n>max){try{r.cancel()}catch(e){}throw pfErr('size','expands beyond its stated size',part)}parts.push(value)}}catch(e){if(e.pf)throw e;throw pfErr('damaged','does not decompress',part)}
 const o=new Uint8Array(n);let k=0;for(const p of parts){o.set(p,k);k+=p.length}return o}
/* JSON from a file: size cap, strict UTF-8, nesting depth at most 64, and the keys __proto__, constructor and prototype dropped */
function pfJSON(u,max,part){if(u.length>(max||PF_LIM.json))throw pfErr('size','too big',part);let t;try{t=new TextDecoder('utf-8',{fatal:true}).decode(u)}catch(e){throw pfErr('damaged','is not text',part)}
 let d=0,m=0,s=false;for(let i=0;i<t.length;i++){const c=t.charCodeAt(i);if(s){if(c===92)i++;else if(c===34)s=false}else if(c===34)s=true;else if(c===123||c===91){if(++d>m)m=d}else if(c===125||c===93)d--}
 if(m>PF_LIM.depth)throw pfErr('size','is nested too deeply',part);try{return JSON.parse(t,(k,v)=>k==='__proto__'||k==='constructor'||k==='prototype'?undefined:v)}catch(e){throw pfErr('damaged','is not valid JSON',part)}}
function pfSrcBlob(b){return{size:b.size,name:b.name||'',blob:b,read:async(o,n)=>new Uint8Array(await b.slice(o,o+n).arrayBuffer())}}
function pfSrcHost(path,size){const F=window.audiolabDesktop&&window.audiolabDesktop.files;return{size,path,read:async(o,n)=>{const out=new Uint8Array(n);let k=0;
 while(k<n){const m=Math.min(16<<20,n-k),u=await F.read(path,o+k,m);if(!u||!u.length)break;out.set(u instanceof Uint8Array?u:new Uint8Array(u),k);k+=u.length}return k<n?out.subarray(0,k):out}}}
const pfU16=(u,i)=>u[i]|u[i+1]<<8,pfU32=(u,i)=>(u[i]|u[i+1]<<8|u[i+2]<<16|u[i+3]<<24)>>>0,pfU64=(u,i)=>pfU32(u,i)+pfU32(u,i+4)*4294967296;
function pfPut(u,i,v,n){for(let k=0;k<n;k++){u[i+k]=v%256;v=Math.floor(v/256)}}
/* the writer: every local header carries the real sizes and CRC (no data descriptors), so a reader can walk the entries from the start.
   o.base: the offset this Blob starts at (tests make a fake 5 GB file); o.force64 writes zip64 records even for a small file. */
function pfZipW(o){o=o||{};const base=o.base||0,F64=!!o.force64,NOK=o.loose?pfNameLoose:pfNameOk,parts=[],E=[],seen=new Set();let off=base;const dt=o.date||new Date();
 const tm=(dt.getHours()<<11)|(dt.getMinutes()<<5)|(dt.getSeconds()>>1),dd=((Math.max(1980,dt.getFullYear())-1980)<<9)|((dt.getMonth()+1)<<5)|dt.getDate(),te=new TextEncoder();
 const W={entries:E,
  async add(name,data,opt){opt=opt||{};const u=data instanceof Uint8Array?data:new Uint8Array(await data.arrayBuffer()),crc=pfCrc(u);let c=u,method=0;
   if(opt.deflate&&u.length>64){const d=await pfDeflate(u);if(d.length<u.length){c=d;method=8}}return W.raw(name,c,{method,crc,usize:u.length})},
  raw(name,data,i){if(!NOK(name))throw pfErr('name','bad entry name '+name);if(seen.has(name))throw pfErr('name','entry written twice '+name);seen.add(name);
   const nb=te.encode(name),csize=data instanceof Uint8Array?data.length:data.size,usize=i.usize,big=F64||csize>=0xFFFFFFFF||usize>=0xFFFFFFFF,h=new Uint8Array(30+nb.length+(big?20:0));
   pfPut(h,0,0x04034b50,4);pfPut(h,4,big?45:20,2);pfPut(h,6,nb.length>name.length?0x800:0,2);pfPut(h,8,i.method,2);pfPut(h,10,tm,2);pfPut(h,12,dd,2);pfPut(h,14,i.crc>>>0,4);
   pfPut(h,18,big?0xFFFFFFFF:csize,4);pfPut(h,22,big?0xFFFFFFFF:usize,4);pfPut(h,26,nb.length,2);pfPut(h,28,big?20:0,2);h.set(nb,30);
   if(big){const x=30+nb.length;pfPut(h,x,1,2);pfPut(h,x+2,16,2);pfPut(h,x+4,usize,8);pfPut(h,x+12,csize,8)}
   const e={name,nb,utf:nb.length>name.length,method:i.method,crc:i.crc>>>0,csize,usize,off,big};E.push(e);parts.push(h,data);off+=h.length+csize;return e},
  finish(){const cd=[],cdOff=off;let cdSize=0;
   for(const e of E){const z=F64||e.big||e.off>=0xFFFFFFFF,h=new Uint8Array(46+e.nb.length+(z?28:0));
    pfPut(h,0,0x02014b50,4);pfPut(h,4,45,2);pfPut(h,6,z?45:20,2);pfPut(h,8,e.utf?0x800:0,2);pfPut(h,10,e.method,2);pfPut(h,12,tm,2);pfPut(h,14,dd,2);pfPut(h,16,e.crc,4);
    pfPut(h,20,z?0xFFFFFFFF:e.csize,4);pfPut(h,24,z?0xFFFFFFFF:e.usize,4);pfPut(h,28,e.nb.length,2);pfPut(h,30,z?28:0,2);pfPut(h,42,z?0xFFFFFFFF:e.off,4);h.set(e.nb,46);
    if(z){const x=46+e.nb.length;pfPut(h,x,1,2);pfPut(h,x+2,24,2);pfPut(h,x+4,e.usize,8);pfPut(h,x+12,e.csize,8);pfPut(h,x+20,e.off,8)}cd.push(h);cdSize+=h.length}
   const z=F64||E.length>=0xFFFF||cdOff>=0xFFFFFFFF||cdSize>=0xFFFFFFFF,tail=[];
   if(z){const r=new Uint8Array(56),l=new Uint8Array(20),zo=cdOff+cdSize;pfPut(r,0,0x06064b50,4);pfPut(r,4,44,8);pfPut(r,12,45,2);pfPut(r,14,45,2);pfPut(r,24,E.length,8);pfPut(r,32,E.length,8);pfPut(r,40,cdSize,8);pfPut(r,48,cdOff,8);
    pfPut(l,0,0x07064b50,4);pfPut(l,8,zo,8);pfPut(l,16,1,4);tail.push(r,l)}
   const q=new Uint8Array(22);pfPut(q,0,0x06054b50,4);pfPut(q,8,z?0xFFFF:E.length,2);pfPut(q,10,z?0xFFFF:E.length,2);pfPut(q,12,z?0xFFFFFFFF:cdSize,4);pfPut(q,16,z?0xFFFFFFFF:cdOff,4);tail.push(q);
   return new Blob([...parts,...cd,...tail])}};
 return W}
function pfZip64x(x,need){/* the zip64 extra field: values present only for the fields that were 0xFFFFFFFF, in the order usize, csize, offset */
 const r={};for(let i=0;i+4<=x.length;){const id=pfU16(x,i),n=pfU16(x,i+2);if(id===1){let k=i+4;for(const f of need){if(k+8>i+4+n)break;r[f]=pfU64(x,k);k+=8}}i+=4+n}return r}
/* the reader: end record, zip64, central directory, all checked against the limits before anything big is read */
async function pfZipOpen(src,o){const NOK=o&&o.loose?pfNameLoose:pfNameOk;const N=src.size;if(N>PF_LIM.fileMax)throw pfErr('size','is bigger than 64 GB');if(N<22)throw pfErr('end','is too short to be a song file');
 const tl=Math.min(N,65557+20),tb=N-tl,t=await src.read(tb,tl);let at=-1;
 for(let i=t.length-22;i>=0;i--)if(t[i]===0x50&&t[i+1]===0x4b&&t[i+2]===5&&t[i+3]===6){const cl=pfU16(t,i+20);if(i+22+cl<=t.length){const co=pfU32(t,i+16),cs=pfU32(t,i+12);if(co===0xFFFFFFFF||cs===0xFFFFFFFF||co+cs<=tb+i){at=i;break}}}
 if(at<0)throw pfErr('end','has no end record');let n=pfU16(t,at+10),cs=pfU32(t,at+12),co=pfU32(t,at+16),z64=false;const eocd=tb+at;
 if(at>=20&&pfU32(t,at-20)===0x07064b50){const zo=pfU64(t,at-12);if(zo+56>eocd)throw pfErr('end','zip64 record out of range');const r=await src.read(zo,56);if(pfU32(r,0)!==0x06064b50)throw pfErr('end','zip64 record damaged');n=pfU64(r,32);cs=pfU64(r,40);co=pfU64(r,48);z64=true}
 else if(n===0xFFFF||cs===0xFFFFFFFF||co===0xFFFFFFFF)throw pfErr('end','zip64 locator missing');
 if(n>PF_LIM.entries)throw pfErr('size','has too many parts');if(cs>PF_LIM.cdMax)throw pfErr('size','table of parts too big');if(co+cs>eocd)throw pfErr('end','table of parts out of range');
 const c=await src.read(co,cs);if(c.length<cs)throw pfErr('end','table of parts cut off');const E=new Map(),td=new TextDecoder();let p=0,skipped=0;
 for(let k=0;k<n;k++){if(p+46>c.length||pfU32(c,p)!==0x02014b50)throw pfErr('end','table of parts damaged');const fl=pfU16(c,p+8),method=pfU16(c,p+10),crc=pfU32(c,p+16);let csize=pfU32(c,p+20),usize=pfU32(c,p+24),off=pfU32(c,p+42);
  const nl=pfU16(c,p+28),xl=pfU16(c,p+30),cl=pfU16(c,p+32);if(p+46+nl+xl+cl>c.length)throw pfErr('end','table of parts damaged');const name=td.decode(c.subarray(p+46,p+46+nl));
  const need=[];if(usize===0xFFFFFFFF)need.push('usize');if(csize===0xFFFFFFFF)need.push('csize');if(off===0xFFFFFFFF)need.push('off');
  if(need.length){const x=pfZip64x(c.subarray(p+46+nl,p+46+nl+xl),need);if(need.some(f=>x[f]==null))throw pfErr('end','zip64 sizes missing');if(x.usize!=null)usize=x.usize;if(x.csize!=null)csize=x.csize;if(x.off!=null)off=x.off}
  p+=46+nl+xl+cl;if(!NOK(name)){skipped++;continue}if(E.has(name))throw pfErr('name','has two parts with the same name');
  E.set(name,{name,method,crc,csize,usize,off,enc:!!(fl&1)})}
 const L=[...E.values()].sort((a,b)=>a.off-b.off);for(let i=0;i<L.length;i++){L[i].lim=i+1<L.length?L[i+1].off:co;if(L[i].off+30>L[i].lim)L[i].bad='overlap'}
 return{src,E,cdOff:co,n,z64,skipped}}
/* where an entry's bytes are, after checking its local header against the table (name, method, sizes inside its own space) */
async function pfZipLoc(Z,name){const e=Z.E.get(name);if(!e)throw pfErr('missing','is missing',name);if(e.bad)throw pfErr('damaged','overlaps another part',name);if(e.enc)throw pfErr('damaged','is encrypted',name);
 const h=await Z.src.read(e.off,30);if(h.length<30||pfU32(h,0)!==0x04034b50)throw pfErr('damaged','header damaged',name);const nl=pfU16(h,26),xl=pfU16(h,28),ds=e.off+30+nl+xl;
 const nm=await Z.src.read(e.off+30,nl);if(new TextDecoder().decode(nm)!==name||pfU16(h,8)!==e.method)throw pfErr('damaged','header does not match the table',name);
 if(ds+e.csize>e.lim)throw pfErr('damaged','runs into the next part',name);return{start:ds,csize:e.csize,usize:e.usize,method:e.method,crc:e.crc}}
/* read one entry: limits first (claimed size and expansion), then CRC */
async function pfZipGet(Z,name,max){const e=Z.E.get(name);if(!e)throw pfErr('missing','is missing',name);max=Math.min(max||PF_LIM.entryMax,PF_LIM.entryMax);
 if(e.usize>max)throw pfErr('size','is too big',name);if(e.method===8&&e.usize>PF_LIM.ratioFree&&e.usize>e.csize*PF_LIM.ratio)throw pfErr('size','expands too much',name);
 if(e.method!==0&&e.method!==8)throw pfErr('damaged','uses an unknown compression',name);if(e.method===0&&e.csize!==e.usize)throw pfErr('damaged','sizes disagree',name);
 const L=await pfZipLoc(Z,name),c=await Z.src.read(L.start,L.csize);if(c.length<L.csize)throw pfErr('damaged','is cut off',name);
 const u=e.method===8?await pfInflate(c,e.usize,name):c;if(u.length!==e.usize)throw pfErr('damaged','has the wrong size',name);if(pfCrc(u)!==e.crc)throw pfErr('damaged','checksum does not match',name);return u}
/* the repair scan: when the end of the file or its table is damaged, walk the local headers from the start and rebuild the table.
   Our writer always puts the sizes in the local header; a part cut off by a short file is left out. A later part of the same name wins. */
async function pfZipScan(src,o){const NOK=o&&o.loose?pfNameLoose:pfNameOk;const N=src.size,E=new Map(),td=new TextDecoder();let p=0,count=0,lost=0;
 const seek=async from=>{for(let o=from;o<N;o+=(1<<20)-3){const b=await src.read(o,Math.min(1<<20,N-o));for(let i=0;i+4<=b.length;i++)if(b[i]===0x50&&b[i+1]===0x4b&&b[i+2]===3&&b[i+3]===4)return o+i;if(b.length<4)break}return -1};
 while(p+30<=N&&count<PF_LIM.entries){const h=await src.read(p,30);if(pfU32(h,0)!==0x04034b50){const q=await seek(p+1);if(q<0)break;p=q;continue}
  const fl=pfU16(h,6),method=pfU16(h,8),crc=pfU32(h,14),nl=pfU16(h,26),xl=pfU16(h,28);let csize=pfU32(h,18),usize=pfU32(h,22);const nx=await src.read(p+30,nl+xl),name=td.decode(nx.subarray(0,nl)),ds=p+30+nl+xl;
  if(csize===0xFFFFFFFF||usize===0xFFFFFFFF){const need=[];if(usize===0xFFFFFFFF)need.push('usize');if(csize===0xFFFFFFFF)need.push('csize');const x=pfZip64x(nx.subarray(nl),need);if(x.usize!=null)usize=x.usize;if(x.csize!=null)csize=x.csize}
  if(fl&8){const q=await seek(ds);lost++;p=q<0?N:q;continue}/* sizes in a data descriptor: not written by us, skipped */
  count++;if(ds+csize>N){lost++;break}if(NOK(name))E.set(name,{name,method,crc,csize,usize,off:p,lim:ds+csize,enc:!!(fl&1)});else lost++;p=ds+csize}
 return{src,E,cdOff:N,n:E.size,z64:false,skipped:0,scanned:true,lost}}
/* open for reading: the table if it is sound, else the repair scan (the caller sees Z.scanned and offers "Save a repaired copy") */
async function pfZipRead(src,o){try{return await pfZipOpen(src,o)}catch(e){if(e.pf==='size'||e.pf==='name')throw e;const Z=await pfZipScan(src,o);if(!Z.E.size)throw e;Z.why=e.message;return Z}}
/* the desktop opens a double-clicked or dropped file by its path (no base64 through executeJavaScript, Opus review 6) */
async function pfOpenPath(p,name){const F=window.audiolabDesktop&&window.audiolabDesktop.files;if(!F||!F.stat)return false;const st=await F.stat(p),src=pfSrcHost(p,st.size),parts=[];
 name=name||String(p).split(/[\\/]/).pop();const h4=await src.read(0,4);/* task PF P1: a .421 is read in ranges, never whole */
 if(h4.length===4&&pfU32(h4,0)===0x04034b50){await openProjectBlob({name,size:st.size,lastModified:st.mtime||Date.now(),pfSrc:src,pfPath:p,slice:()=>new Blob([]),arrayBuffer:async()=>new ArrayBuffer(0)});return true}
 for(let o=0;o<st.size;o+=16<<20)parts.push(await src.read(o,Math.min(16<<20,st.size-o)));const fl=new File(parts,name,{lastModified:st.mtime||Date.now()});fl.pfPath=p;await openProjectBlob(fl);return true}
