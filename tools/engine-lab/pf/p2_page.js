/* task PF (H37) P2: the audio ladder on the page. Spec sections 5.1 and 5.2 (with the Opus review, item 9).
   pfCodecLib (FLAC and f32z, the same code in the page and in the workers), a worker pool (min(4, cores-1)), stored waveforms
   (peaks/<id>.pk), pfBuf (the accessor for later lazy loading). Songs open with every recording decoded in parallel in the workers. */
const PF_OPT={flac:true};
const PF_POOL={w:[],q:[],ok:null,n:0};let PF_LIB=null;const pfLib=()=>PF_LIB||(PF_LIB=pfCodecLib());
function pfPoolSize(){return Math.max(1,Math.min(4,(navigator.hardwareConcurrency||2)-1))}
function pfPoolInit(){if(PF_POOL.ok!==null)return PF_POOL.ok;try{const src='const L=('+pfCodecLib.toString()+')();onmessage=async e=>{const m=e.data;try{if(m.op==="enc"){const r=await L.enc(m.F,m.sr,m.o);postMessage({id:m.id,ok:1,enc:r.enc,bytes:r.bytes},[r.bytes.buffer])}else{const F=await L.dec(m.enc,m.bytes,m.row);postMessage({id:m.id,ok:1,F},F.map(f=>f.buffer))}}catch(x){postMessage({id:m.id,ok:0,err:String(x&&x.message||x)})}}';
  const u=URL.createObjectURL(new Blob([src],{type:'text/javascript'}));for(let i=0;i<pfPoolSize();i++){const w=new Worker(u);w.job=null;
   w.onmessage=e=>{const j=w.job;w.job=null;if(j){if(e.data.ok)j.res(e.data);else j.rej(pfErr('damaged',e.data.err))}pfPoolPump()};
   w.onerror=e=>{try{e.preventDefault()}catch(_){}const j=w.job;w.job=null;if(j)j.rej(pfErr('damaged','the audio worker stopped'));pfPoolPump()};PF_POOL.w.push(w)}PF_POOL.ok=true}catch(e){PF_POOL.ok=false}return PF_POOL.ok}
function pfPoolPump(){for(const w of PF_POOL.w){if(w.job||!PF_POOL.q.length)continue;const j=PF_POOL.q.shift();w.job=j;
  Promise.resolve().then(j.make).then(({msg,tr})=>{msg.id=++PF_POOL.n;w.postMessage(msg,tr||[])}).catch(e=>{if(w.job===j)w.job=null;j.rej(e);pfPoolPump()})}}
/* run one codec job: make() gives {msg, tr}; it is called only when a worker is free, so at most pfPoolSize() copies of audio are in flight */
function pfPoolRun(make){if(!pfPoolInit())return Promise.resolve().then(make).then(async({msg})=>msg.op==='enc'?pfLib().enc(msg.F,msg.sr,msg.o):{F:await pfLib().dec(msg.enc,msg.bytes,msg.row)});
 return new Promise((res,rej)=>{PF_POOL.q.push({make,res,rej});pfPoolPump()})}
function pfEncBuf(b){return pfPoolRun(()=>{const F=[];for(let c=0;c<b.numberOfChannels;c++)F.push(b.getChannelData(c).slice());return{msg:{op:'enc',F,sr:b.sampleRate,o:{flac:PF_OPT.flac}},tr:F.map(f=>f.buffer)}})}
function pfDecPart(Z,r){return pfPoolRun(async()=>{let u=await pfZipGet(Z,r.part,r.len*r.ch*4*1.1+(1<<20));if(u.byteOffset||u.byteLength!==u.buffer.byteLength)u=u.slice();
  return{msg:{op:'dec',enc:r.enc,bytes:u,row:{sr:r.sr,ch:r.ch,len:r.len}},tr:[u.buffer]}})}
const pfAudioPart=(id,enc)=>'audio/'+id+(enc==='f32z'?'.f32z':'.flac');
/* stored waveform: PKS1, u16 version, u8 channels, u32 N, u32 frames, then Int16 min/max pairs: the mix, then each channel (the arrays peaks() builds) */
function pfPeaksEnc(P,len){const N=P.length>>1,C=P.ch||[],u=new Uint8Array(15+4*N*(1+C.length)),dv=new DataView(u.buffer);u.set([80,75,83,49]);dv.setUint16(4,1,true);u[6]=C.length;dv.setUint32(7,N,true);dv.setUint32(11,len,true);
 let o=15;for(const a of [P,...C])for(let i=0;i<2*N;i++){dv.setInt16(o,Math.max(-32767,Math.min(32767,Math.round(a[i]*32767)))||0,true);o+=2}return u}
function pfPeaksDec(u,row){if(u.length<15||u[0]!==80||u[1]!==75||u[2]!==83||u[3]!==49)return null;const dv=new DataView(u.buffer,u.byteOffset,u.byteLength),nc=u[6],N=dv.getUint32(7,true);
 if(dv.getUint16(4,true)!==1||nc>2||N<1||N>100000||dv.getUint32(11,true)!==row.len||u.length!==15+4*N*(1+nc))return null;let o=15;
 const rd=()=>{const a=new Float32Array(2*N);for(let i=0;i<2*N;i++){a[i]=dv.getInt16(o,true)/32767;o+=2}return a};const P=rd();P.ch=[];for(let c=0;c<nc;c++)P.ch.push(rd());return P}
/* the accessor of spec 5.3: the decoded buffer, or null while it is loading or missing (the engine plays null as silence) */
function pfBuf(id){const e=typeof BUFS!=='undefined'&&BUFS.get(id);return e&&e.buf&&e.state!=='pending'?e.buf:null}
