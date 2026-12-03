// for: task H37
// task PF P2: the FLAC and f32z codecs in Node, checked against ffmpeg when it is installed. node tools/engine-lab/pf/p2_codec_node.js
const fs=require('fs'),path=require('path'),os=require('os'),cp=require('child_process');
eval(fs.readFileSync(path.join(__dirname,'p2_lib.js'),'utf8'));const L=pfCodecLib();let N=0,F=0;
const ok=(c,m,d)=>{N++;if(!c)F++;console.log((c?'ok   ':'FAIL ')+m+(d!==undefined?'   '+JSON.stringify(d).slice(0,200):''))};
const rng=s=>()=>{s^=s<<13;s^=s>>>17;s^=s<<5;return (s>>>0)/2**32};
function mk(ch,len,bits,kind,seed){const r=rng(seed||7),m=bits===16?32768:8388608,F=[];for(let c=0;c<ch;c++){const f=new Float32Array(len);for(let i=0;i<len;i++){let v;
  if(kind==='sine')v=Math.sin(i*(c+1)/37)*0.7+0.05*Math.sin(i/3.1);else if(kind==='noise')v=r()*2-1;else if(kind==='silence')v=0;else if(kind==='loud')v=i%2?1:-1;else v=Math.sin(i/50)*0.5+(r()-0.5)*0.01;
  f[i]=(Math.max(-m,Math.min(m-1,Math.round(v*m)))||0)/m}F.push(f)}return F}
const same=(A,B)=>A.length===B.length&&A.every((a,c)=>{const x=new Uint32Array(a.buffer),y=new Uint32Array(B[c].buffer);if(x.length!==y.length)return false;for(let i=0;i<x.length;i++)if(x[i]!==y[i])return false;return true});
const hasFF=(()=>{try{cp.execFileSync('ffmpeg',['-version'],{stdio:'ignore'});return true}catch(e){return false}})();
(async()=>{
 for(const[ch,len,bits,kind]of[[2,48000*5,16,'sine'],[2,48000*3+77,24,'mix'],[1,1000,16,'noise'],[2,100,24,'loud'],[6,20000,24,'sine'],[2,4096*3,16,'silence'],[1,2,16,'noise'],[8,5000,16,'mix']]){
  const A=mk(ch,len,bits,kind,ch*len),t=Date.now(),e=await L.enc(A,48000),te=Date.now()-t,t2=Date.now(),D=await L.dec(e.bytes===undefined?'':e.enc,e.bytes,{sr:48000,ch,len}),td=Date.now()-t2;
  ok((len<8?e.enc==='f32z':e.enc==='flac'+bits)&&same(A,D),`${ch} ch ${len} frames ${bits}-bit ${kind}: ${e.enc}, back bit for bit`,{size:+(e.bytes.length/(ch*len*4)).toFixed(3),te,td});
  if(hasFF&&e.enc.startsWith('flac')){const fn=path.join(os.tmpdir(),'pf'+N+'.flac');fs.writeFileSync(fn,e.bytes);
   try{const out=cp.execFileSync('ffmpeg',['-v','error','-i',fn,'-f',bits===16?'s16le':'s32le','-acodec',bits===16?'pcm_s16le':'pcm_s32le','-'],{maxBuffer:1<<30});
    const v=bits===16?new Int16Array(out.buffer,out.byteOffset,out.length/2):new Int32Array(out.buffer,out.byteOffset,out.length/4),sh=bits===16?1:256,m=bits===16?32768:8388608;let good=v.length===ch*len;
    for(let i=0;good&&i<len;i++)for(let c=0;c<ch;c++)if(v[i*ch+c]/sh!==Math.round(A[c][i]*m)){good=false;break}try{fs.unlinkSync(fn)}catch(_){}ok(good,'  ffmpeg decodes it to the same samples',v.length)}catch(x){ok(false,'  ffmpeg decodes it',String(x.stderr||x).slice(0,200))}}}
 // float audio never goes to FLAC; NaN, -0, Infinity, denormals and >1.0 survive f32z
 const f=new Float32Array(9000);const w=new Uint32Array(f.buffer);const r=rng(3);for(let i=0;i<f.length;i++)f[i]=Math.sin(i/9)*0.3+r()*1e-6;w[0]=0x7fc00001;w[1]=0x80000000;w[2]=0x7f800000;w[3]=1;f[4]=3.5;
 const e=await L.enc([f],44100),D=await L.dec(e.enc,e.bytes,{sr:44100,ch:1,len:f.length});ok(e.enc==='f32z'&&same([f],D),'float audio with NaN, -0, Infinity, denormals and 3.5: f32z, bit for bit');
 const z=new Float32Array(100);z[5]=-0;const e2=await L.enc([z],48000);ok(e2.enc==='f32z','a -0 sample keeps the buffer out of FLAC (it would come back as +0)');
 const g=new Float32Array(100);g[1]=0.25+2**-25;ok(L.intBits([g])===0,'a value between 24-bit steps is float');g[1]=0.5+1/2**23;ok(L.intBits([g])===24,'an exact 24-bit value is 24-bit');
 // damaged FLAC: a flipped byte is caught by the frame checksums
 const A=mk(2,30000,16,'sine',5),e3=await L.enc(A,48000),bad=e3.bytes.slice();bad[bad.length>>1]^=0x40;let caught=false;try{await L.dec('flac16',bad,{sr:48000,ch:2,len:30000})}catch(x){caught=true}ok(caught,'a flipped byte inside FLAC audio is caught');
 let cut=false;try{await L.dec('flac16',e3.bytes.subarray(0,e3.bytes.length-100),{sr:48000,ch:2,len:30000})}catch(x){cut=true}ok(cut,'cut-off FLAC audio is caught');
 // speed on 60 s of 24-bit stereo
 const B=mk(2,48000*60,24,'mix',11);let t=Date.now();const e4=await L.enc(B,48000);const te=Date.now()-t;t=Date.now();await L.dec(e4.enc,e4.bytes,{sr:48000,ch:2,len:48000*60});const td=Date.now()-t;
 console.log(`     60 s of 24-bit stereo: ${e4.enc} ${(100*e4.bytes.length/(48000*60*8)).toFixed(1)} % of float; encode+check ${te} ms, decode ${td} ms (cloud, one core)`);
 console.log(`\n${N-F}/${N} passed`);process.exit(F?1:0)})();
