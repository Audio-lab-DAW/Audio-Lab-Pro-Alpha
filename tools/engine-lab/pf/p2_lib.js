/* task PF (H37) P2: the audio codecs, written by us (no WASM, no licence question). One function so the same code runs on the page and in
   the worker pool (the worker gets pfCodecLib.toString()). FLAC: fixed predictors 0 to 4, partitioned Rice coding, stereo decorrelation,
   CRC-8 and CRC-16 per frame; the decoder also reads LPC subframes and wasted bits (any FLAC file). f32z: as in P1 (delta on the 32-bit
   patterns, 4 byte planes, deflate-raw). The ladder: exact 16-bit -> flac16, exact 24-bit -> flac24, else f32z (bit for bit, NaN and -0 too).
   WavPack for 32-bit float was left out: no small BSD build we could ship today; float stays f32z (spec, open question 3, the fallback). */
function pfCodecLib(){
 const C8=new Uint8Array(256),C16=new Uint16Array(256);
 for(let i=0;i<256;i++){let c=i;for(let k=0;k<8;k++)c=c&128?((c<<1)^7)&255:(c<<1)&255;C8[i]=c;let d=i<<8;for(let k=0;k<8;k++)d=d&32768?((d<<1)^0x8005)&65535:(d<<1)&65535;C16[i]=d}
 const crc8=(u,a,b)=>{let c=0;for(let i=a;i<b;i++)c=C8[c^u[i]];return c},crc16=(u,a,b)=>{let c=0;for(let i=a;i<b;i++)c=((c<<8)&65535)^C16[(c>>8)^u[i]];return c};
 function BW(cap){let u=new Uint8Array(cap),p=0,acc=0,n=0;
  const w=(v,b)=>{if(b>24){const h=Math.floor(v/16777216);w(h,b-24);v-=h*16777216;b=24}acc=(acc<<b)|v;n+=b;
   while(n>=8){n-=8;if(p>=u.length){const x=new Uint8Array(u.length*2);x.set(u);u=x}u[p++]=(acc>>>n)&255}acc&=(1<<n)-1};
  const rice=(uu,s0,s1,k)=>{const mk=2**k;for(let i=s0;i<s1;i++){const v=uu[i],q=Math.floor(v/mk),b=q+1+k;
    if(b<=24){acc=(acc<<b)|(mk+v-q*mk);n+=b;while(n>=8){n-=8;if(p>=u.length){const x=new Uint8Array(u.length*2);x.set(u);u=x}u[p++]=(acc>>>n)&255}acc&=(1<<n)-1}
    else{let z=q;while(z>=24){w(0,24);z-=24}w(1,z+1);if(k)w(v-q*mk,k)}}};
  return{w,rice,ws:(v,b)=>w(v<0?v+2**b:v,b),pad:()=>{if(n)w(0,8-n)},pos:()=>p,get u(){return u},bytes:()=>u.slice(0,p)}}
 function BR(u,p){let bp=0;const end=u.length;
  const r=n=>{let v=0;while(n>0){if(p>=end)throw new Error('flac: cut off');const av=8-bp,t=av<n?av:n;v=v*(1<<t)+((u[p]>>(av-t))&((1<<t)-1));bp+=t;n-=t;if(bp===8){bp=0;p++}}return v};
  return{r,rs:n=>{const v=r(n);return v>=2**(n-1)?v-2**n:v},
   un:()=>{let q=0;for(;;){if(p>=end)throw new Error('flac: cut off');if(bp===0&&u[p]===0){q+=8;p++;continue}const av=8-bp,b=(u[p]>>(av-1))&1;bp++;if(bp===8){bp=0;p++}if(b)return q;q++}},
   rice:(x,i,n,k)=>{const mk=2**k;for(let t=0;t<n;t++){let q=0;for(;;){if(p>=end)throw new Error('flac: cut off');const by=(u[p]<<bp)&255;if(by===0){q+=8-bp;bp=0;p++;continue}
     const z=Math.clz32(by)-24;q+=z;bp+=z+1;if(bp===8){bp=0;p++}break}let v=q*mk;if(k){let m=k,lo=0;while(m>0){if(p>=end)throw new Error('flac: cut off');const av=8-bp,tk=av<m?av:m;lo=lo*(1<<tk)+((u[p]>>(av-tk))&((1<<tk)-1));bp+=tk;m-=tk;if(bp===8){bp=0;p++}}v+=lo}
     x[i++]=v%2?-(v+1)/2:v/2}return i},
   align:()=>{if(bp){bp=0;p++}},get p(){return p},set p(x){p=x;bp=0}}}
 /* one subframe: constant, fixed order 0..4 or verbatim, whichever is smallest */
 let SD=null,SU=null;const P2=new Float64Array(32);for(let i=0;i<32;i++)P2[i]=2**i;
 function sub(W,x,a,bs,sbps){let same=true;for(let i=1;i<bs;i++)if(x[a+i]!==x[a]){same=false;break}
  if(same){W.w(0,8);W.ws(x[a],sbps);return}
  if(!SD||SD[0].length<bs)SD=[0,1,2,3,4].map(()=>new Int32Array(Math.max(bs,4096)));const d=SD;for(let i=0;i<bs;i++)d[0][i]=x[a+i];
  for(let k=1;k<=4;k++){const p=d[k-1],q=d[k];for(let i=k;i<bs;i++)q[i]=p[i]-p[i-1]}
  let bo=0,bc=Infinity;for(let k=0;k<=Math.min(4,bs-1);k++){let s=0;const q=d[k];for(let i=4<bs?4:k;i<bs;i++)s+=q[i]<0?-q[i]:q[i];if(s<bc){bc=s;bo=k}}
  const res=d[bo],n=bs-bo;if(!SU||SU.length<n)SU=new Float64Array(Math.max(n,4096));const uu=SU;for(let i=0;i<n;i++){const v=res[bo+i];uu[i]=v>=0?2*v:-2*v-1}
  let po=0;while(po<6&&bs%(1<<(po+1))===0&&(bs>>(po+1))>bo)po++;
  let sm=new Float64Array(1<<po);{const ps=bs>>po;for(let j=0;j<(1<<po);j++){const s0=j?j*ps-bo:0,s1=(j+1)*ps-bo;let t=0;for(let i=s0;i<s1;i++)t+=uu[i];sm[j]=t}}
  let best=null;for(let o=po;o>=0;o--){if(o<po){const h=new Float64Array(1<<o);for(let j=0;j<h.length;j++)h[j]=sm[2*j]+sm[2*j+1];sm=h}const np=1<<o,ps=bs>>o,ks=[];let bits=0,big=false;
   for(let j=0;j<np;j++){const s=sm[j],m=j?ps:ps-bo,mean=s/(m||1);
    let k=0;while(k<30&&P2[k+1]<=mean)k++;let c=Infinity,bk=0;for(let t=k>0?k-1:0;t<=k+1&&t<=30;t++){const cc=m*(t+1)+s/P2[t];if(cc<c){c=cc;bk=t}}
    ks.push(bk);bits+=c;if(bk>14)big=true}bits+=np*(big?5:4);if(!best||bits<best.bits)best={o,ks,bits,big}}
  if(best.bits+bo*sbps>=bs*sbps){W.w(2,8);for(let i=0;i<bs;i++)W.ws(x[a+i],sbps);return}
  W.w((8+bo)<<1,8);for(let i=0;i<bo;i++)W.ws(x[a+i],sbps);
  const pb=best.big?5:4;W.w(best.big?1:0,2);W.w(best.o,4);const np=1<<best.o,ps=bs>>best.o;
  for(let j=0;j<np;j++){const k=best.ks[j];W.w(k,pb);W.rice(uu,j?j*ps-bo:0,(j+1)*ps-bo,k)}}
 function cost(x,a,bs){const s=[0,0,0,0,0],q=[0,0,0,0];for(let i=0;i<bs;i++){let v=x[a+i];if(i>=4)s[0]+=v<0?-v:v;for(let k=0;k<4;k++){const t=v-q[k];q[k]=v;v=t;if(i>=4)s[k+1]+=v<0?-v:v}}return Math.min(s[0],s[1],s[2],s[3],s[4])}
 function utf8(W,v){if(v<128){W.w(v,8);return}let n=v<0x800?2:v<0x10000?3:v<0x200000?4:v<0x4000000?5:6;const by=[];for(let i=1;i<n;i++){by.unshift(128|(v&63));v=Math.floor(v/64)}
  by.unshift(((0xff00>>n)&255)|v);for(const b of by)W.w(b,8)}
 /* FLAC encode: C = Int32Array per channel (1 to 8), bps 16 or 24 */
 function flacEnc(C,sr,bps){const ch=C.length,len=C[0].length,BS=4096,W=BW(Math.max(1024,len*ch*(bps>>3)+4096));
  W.w(0x664c6143,32);W.w(128,8);W.w(34,24);W.w(BS,16);W.w(BS,16);W.w(0,24);W.w(0,24);W.w(sr,20);W.w(ch-1,3);W.w(bps-1,5);W.w(len,36);for(let i=0;i<16;i++)W.w(0,8);
  let S=null,M=null;if(ch===2){S=new Int32Array(len);M=new Int32Array(len);const L=C[0],R=C[1];for(let i=0;i<len;i++){S[i]=L[i]-R[i];M[i]=(L[i]+R[i])>>1}}
  for(let a=0,f=0;a<len;a+=BS,f++){const bs=Math.min(BS,len-a),st=W.pos();let as=ch-1;
   if(ch===2&&bs>8){const cL=cost(C[0],a,bs),cR=cost(C[1],a,bs),cS=cost(S,a,bs),cM=cost(M,a,bs),o=[[cL+cR,1],[cL+cS,8],[cR+cS,9],[cM+cS,10]];o.sort((x,y)=>x[0]-y[0]);as=o[0][1]}
   W.w(0x3ffe,14);W.w(0,2);W.w(7,4);W.w(0,4);W.w(as,4);W.w(bps===16?4:6,3);W.w(0,1);utf8(W,f);W.w(bs-1,16);W.w(crc8(W.u,st,W.pos()),8);
   if(as===8){sub(W,C[0],a,bs,bps);sub(W,S,a,bs,bps+1)}else if(as===9){sub(W,S,a,bs,bps+1);sub(W,C[1],a,bs,bps)}else if(as===10){sub(W,M,a,bs,bps);sub(W,S,a,bs,bps+1)}
   else for(let c=0;c<ch;c++)sub(W,C[c],a,bs,bps);
   W.pad();W.w(crc16(W.u,st,W.pos()),16)}
  return W.bytes()}
 /* FLAC decode (any FLAC stream): returns {sr, ch, bps, len, C: Int32Array per channel} */
 function flacDec(u,maxLen){if(u.length<42||u[0]!==0x66||u[1]!==0x4c||u[2]!==0x61||u[3]!==0x43)throw new Error('flac: no header');
  let p=4,info=null;for(;;){if(p+4>u.length)throw new Error('flac: cut off');const last=u[p]>>7,ty=u[p]&127,n=u[p+1]<<16|u[p+2]<<8|u[p+3];p+=4;
   if(ty===0){const B=BR(u,p);B.r(16);B.r(16);B.r(24);B.r(24);info={sr:B.r(20),ch:B.r(3)+1,bps:B.r(5)+1,len:B.r(36)}}p+=n;if(last)break}
  if(!info)throw new Error('flac: no stream info');const{ch,bps}=info;let len=info.len;if(!len||len>maxLen)throw new Error('flac: size');
  const C=[];for(let c=0;c<ch;c++)C.push(new Int32Array(len));const B=BR(u,p);let at=0;
  const resid=(x,a,bs,ord)=>{const m=B.r(2);if(m>1)throw new Error('flac: residual');const pb=m?5:4,esc=m?31:15,po=B.r(4),np=1<<po,ps=bs>>po;let i=a+ord;
   for(let j=0;j<np;j++){const n=j?ps:ps-ord;if(n<0)throw new Error('flac: partition');const k=B.r(pb);
    if(k===esc){const nb=B.r(5);for(let t=0;t<n;t++)x[i++]=nb?B.rs(nb):0}else i=B.rice(x,i,n,k)}};
  while(at<len){const st=B.p;if(B.r(14)!==0x3ffe)throw new Error('flac: frame sync');B.r(1);B.r(1);const bc=B.r(4),sc=B.r(4),as=B.r(4),zc=B.r(3);B.r(1);
   let b0=B.r(8);if(b0>=128){let n=0;while(b0&(128>>n))n++;for(let i=1;i<n;i++)B.r(8)}
   let bs=bc===1?192:bc>=2&&bc<=5?576<<(bc-2):bc===6?B.r(8)+1:bc===7?B.r(16)+1:bc>=8?256<<(bc-8):0;if(!bs)throw new Error('flac: block size');
   if(sc===12)B.r(8);else if(sc===13||sc===14)B.r(16);const fb=[bps,8,12,0,16,20,24,32][zc];const hc=B.p;if(crc8(u,st,hc)!==B.r(8))throw new Error('flac: header checksum');
   if(at+bs>len)throw new Error('flac: too long');
   const T=[];for(let c=0;c<ch;c++){const side=(as===8&&c===1)||(as===9&&c===0)||(as===10&&c===1);let sb=fb+(side?1:0);const x=new Float64Array(bs);
    B.r(1);const ty=B.r(6);let wa=0;if(B.r(1)){wa=B.un()+1;sb-=wa}
    if(ty===0){const v=B.rs(sb);x.fill(v)}else if(ty===1){for(let i=0;i<bs;i++)x[i]=B.rs(sb)}
    else if(ty>=8&&ty<=12){const o=ty-8;for(let i=0;i<o;i++)x[i]=B.rs(sb);resid(x,0,bs,o);
     for(let i=o;i<bs;i++)x[i]+=o===1?x[i-1]:o===2?2*x[i-1]-x[i-2]:o===3?3*x[i-1]-3*x[i-2]+x[i-3]:o===4?4*x[i-1]-6*x[i-2]+4*x[i-3]-x[i-4]:0}
    else if(ty>=32){const o=ty-31;for(let i=0;i<o;i++)x[i]=B.rs(sb);const pr=B.r(4)+1;if(pr===16)throw new Error('flac: lpc');const sh=B.rs(5),cf=[];for(let i=0;i<o;i++)cf.push(B.rs(pr));resid(x,0,bs,o);
     const dv=2**sh;for(let i=o;i<bs;i++){let s=0;for(let j=0;j<o;j++)s+=cf[j]*x[i-1-j];x[i]+=Math.floor(s/dv)}}
    else throw new Error('flac: subframe');if(wa)for(let i=0;i<bs;i++)x[i]*=2**wa;T.push(x)}
   B.align();const fe=B.p;if(crc16(u,st,fe)!==B.r(16))throw new Error('flac: frame checksum');
   if(as===8)for(let i=0;i<bs;i++)T[1][i]=T[0][i]-T[1][i];else if(as===9)for(let i=0;i<bs;i++)T[0][i]+=T[1][i];
   else if(as===10)for(let i=0;i<bs;i++){const s=T[1][i],m=T[0][i]*2+(s&1);T[0][i]=(m+s)/2;T[1][i]=(m-s)/2}
   for(let c=0;c<ch;c++)C[c].set(T[c],at);at+=bs}
  return{sr:info.sr,ch,bps,len,C}}
 async function deflate(u){return new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(new CompressionStream('deflate-raw'))).arrayBuffer())}
 async function inflate(u,max){const r=new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate-raw')).getReader(),parts=[];let n=0;
  for(;;){const{done,value}=await r.read();if(done)break;n+=value.length;if(n>max){try{r.cancel()}catch(e){}throw new Error('f32z: too big')}parts.push(value)}
  const o=new Uint8Array(n);let k=0;for(const v of parts){o.set(v,k);k+=v.length}return o}
 const put32=(u,i,v)=>{u[i]=v&255;u[i+1]=v>>>8&255;u[i+2]=v>>>16&255;u[i+3]=v>>>24&255},get32=(u,i)=>(u[i]|u[i+1]<<8|u[i+2]<<16|u[i+3]<<24)>>>0;
 async function f32zEnc(F,sr){const ch=F.length,len=F[0].length,pl=new Uint8Array(ch*len*4);
  for(let c=0;c<ch;c++){const w=new Uint32Array(F[c].buffer,F[c].byteOffset,len),o=c*len*4,o1=o+len,o2=o1+len,o3=o2+len;let pv=0;
   for(let i=0;i<len;i++){const x=w[i],v=(x-pv)>>>0;pv=x;pl[o+i]=v&255;pl[o1+i]=v>>>8&255;pl[o2+i]=v>>>16&255;pl[o3+i]=v>>>24}}
  const body=await deflate(pl),u=new Uint8Array(16+body.length);u.set([70,90,48,49]);put32(u,4,sr);put32(u,8,ch);put32(u,12,len);u.set(body,16);return u}
 async function f32zDec(u,row){if(u.length<16||u[0]!==70||u[1]!==90||u[2]!==48||u[3]!==49)throw new Error('audio header damaged');
  const sr=get32(u,4),ch=get32(u,8),len=get32(u,12);if(sr!==row.sr||ch!==row.ch||len!==row.len)throw new Error('audio header does not match the table');
  const pl=await inflate(u.subarray(16),ch*len*4);if(pl.length!==ch*len*4)throw new Error('audio is cut off');const F=[];
  for(let c=0;c<ch;c++){const f=new Float32Array(len),w=new Uint32Array(f.buffer),o=c*len*4,o1=o+len,o2=o1+len,o3=o2+len;let pv=0;
   for(let i=0;i<len;i++){pv=(pv+(pl[o+i]|pl[o1+i]<<8|pl[o2+i]<<16|pl[o3+i]<<24))>>>0;w[i]=pv}F.push(f)}return F}
 /* exact integers? returns 16, 24 or 0 (then the audio is float and goes to f32z) */
 function intBits(F){let b=16;for(const f of F){for(let i=0;i<f.length;i++){const v=f[i];if(b===16){const k=v*32768;if(k===Math.floor(k)&&k>=-32768&&k<=32767&&!(v===0&&1/v<0))continue;b=24}
    const k=v*8388608;if(!(k===Math.floor(k)&&k>=-8388608&&k<=8388607&&!(v===0&&1/v<0)))return 0}}return b}
 /* the ladder: F = Float32Array per channel; returns {enc, bytes} */
 async function enc(F,sr,o){o=o||{};const len=F[0].length;
  if(o.flac!==false&&F.length<=8&&sr<=655350&&len>=(o.minLen||0)){const b=intBits(F);if(b){const m=b===16?32768:8388608,C=F.map(f=>{const x=new Int32Array(len);for(let i=0;i<len;i++)x[i]=f[i]*m;return x});
    const bytes=flacEnc(C,sr,b);let same=true;try{const D=flacDec(bytes,len);for(let c=0;c<C.length&&same;c++){const a=C[c],q=D.C[c];for(let i=0;i<len;i++)if(a[i]!==q[i]){same=false;break}}}catch(e){same=false}
    if(same&&bytes.length<len*F.length*4)return{enc:'flac'+b,bytes}}}
  return{enc:'f32z',bytes:await f32zEnc(F,sr)}}
 async function dec(enc,u,row){if(enc==='f32z')return f32zDec(u,row);if(enc!=='flac16'&&enc!=='flac24')throw new Error('needs an audio decoder this app does not have');
  const D=flacDec(u,row.len);if(D.sr!==row.sr||D.ch!==row.ch||D.len!==row.len||D.bps!==(enc==='flac16'?16:24))throw new Error('audio header does not match the table');
  const m=1/(enc==='flac16'?32768:8388608);return D.C.map(x=>{const f=new Float32Array(D.len);for(let i=0;i<D.len;i++)f[i]=x[i]*m;return f})}
 return{flacEnc,flacDec,f32zEnc,f32zDec,intBits,enc,dec,crc16}}
