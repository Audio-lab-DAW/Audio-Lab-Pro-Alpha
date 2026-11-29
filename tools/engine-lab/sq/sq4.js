/* ===== lane N (task SQ4): the Limiter style "True peak 4x" (Q13), the export safety limiter on it at -1 dBTP (Q14), the export report (Q15) =====
   SQTP is one limiter core used in two places: in the worklet bundle (al-limit runs it when its style is 'tp4', one guarded line in lane L's
   processor) and on the main thread for the export (postProc). Detection: ITU-R BS.1770-5 Annex 2 (4x, 48 taps, the meter's coefficients),
   on both channels linked, with a min-hold and a moving average over the look-ahead. Final stage: a 4x oversampled clip done as an error
   signal (the 4x stream above the ceiling, low-passed back to the base rate by the same filter and subtracted), so a signal under the ceiling
   passes untouched apart from the delay. Latency: look-ahead + 6 (detection) + 12 (clip) samples, reported through the fxLat wrap below. */
const SQTP_SRC=`
const SQTPH=new Float64Array([0.001708984375,0.010986328125,-0.0196533203125,0.033203125,-0.0594482421875,0.1373291015625,0.97216796875,-0.102294921875,0.047607421875,-0.026611328125,0.014892578125,-0.00830078125,-0.0291748046875,0.029296875,-0.0517578125,0.089111328125,-0.16650390625,0.465087890625,0.77978515625,-0.2003173828125,0.1015625,-0.0582275390625,0.0330810546875,-0.0189208984375,-0.0189208984375,0.0330810546875,-0.0582275390625,0.1015625,-0.2003173828125,0.77978515625,0.465087890625,-0.16650390625,0.089111328125,-0.0517578125,0.029296875,-0.0291748046875,-0.00830078125,0.014892578125,-0.026611328125,0.047607421875,-0.102294921875,0.97216796875,0.1373291015625,-0.0594482421875,0.033203125,-0.0196533203125,0.010986328125,0.001708984375]);
const SQHP=(()=>{const h=new Float64Array(48);for(let p=0;p<4;p++)for(let k=0;k<12;k++)h[4*k+p]=SQTPH[p*12+k]*.25;return h})();
class SQTP{constructor(sr){this.sr=sr;this.D=Math.ceil(sr*.011)+32;this.dl=[new Float32Array(this.D),new Float32Array(this.D)];this.w=0;
  this.hq=[new Float64Array(24),new Float64Array(24)];this.yq=[new Float64Array(24),new Float64Array(24)];this.qw=0;this.yr=[new Float64Array(16),new Float64Array(16)];
  this.E=[new Float64Array(64),new Float64Array(64)];this.ez=99;this.sp=0;this.L=-1;this.e1=1;this.e2=1;this.n=0;this.ip=0;this.op=0;this.mn=1;this.cut=0}
 reset(L){this.L=L;this.W=L+1;this.ring=new Float64Array(this.W).fill(1);this.sum=this.W;const Q=this.Q=2*this.W+4;this.dq=new Float64Array(Q);this.dv=new Float64Array(Q);this.qh=0;this.qt=0}
 lat(){return this.L+18}
 /* the largest of the four 4x points between q[w+5] and q[w+6] (q holds the last 12 samples twice, oldest first) */
 seg(q,w){let m=0;for(let p=0;p<48;p+=12){let s=0;for(let k=0;k<12;k++)s+=SQTPH[p+k]*q[w+11-k];if(s<0)s=-s;if(s>m)m=s}return m}
 run(L,R,oL,oR,n,p){const dB=x=>Math.pow(10,x/20),gi=dB(p.gain||0),go=dB(p.out||0),ce=dB(p.ceil??-.3),cl=ce*go,
   look=Math.max(1,Math.min(Math.round(.01*this.sr),Math.round((p.look||2)*this.sr/1000)));if(look!==this.L)this.reset(look);
   const rel=Math.max(5,p.rel||120)/1000,rc1=1-Math.exp(-1/(rel*.12*this.sr)),rc2=1-Math.exp(-1/(rel*this.sr)),D=this.D,Q=this.Q,W=this.W,d0=look+6,
   hA=this.hq[0],hB=this.hq[1],yA=this.yq[0],yB=this.yq[1],rA=this.yr[0],rB=this.yr[1],EA=this.E[0],EB=this.E[1],HP=SQHP;
  for(let i=0;i<n;i++){const l=L[i]*gi,r=R[i]*gi,qw=this.qw;
   /* detection: BS.1770 true peak of the segment around the sample 6 back, both channels linked */
   hA[qw]=hA[qw+12]=l;hB[qw]=hB[qw+12]=r;const w=qw===11?0:qw+1;
   let a=0;for(let k=w;k<w+12;k++){const u=hA[k]<0?-hA[k]:hA[k],v=hB[k]<0?-hB[k]:hB[k];if(u>a)a=u;if(v>a)a=v}
   let sg=Math.max(Math.abs(hA[w+5]),Math.abs(hA[w+6]),Math.abs(hB[w+5]),Math.abs(hB[w+6]));if(a*2.0229>ce&&sg<a*2.0229)sg=Math.max(sg,this.seg(hA,w),this.seg(hB,w));
   const pk=sg>this.sp?sg:this.sp;this.sp=sg;if(pk>this.ip)this.ip=pk;const need=pk>ce?ce/pk:1;
   while(this.qt!==this.qh&&this.dv[(this.qt-1+Q)%Q]>=need)this.qt=(this.qt-1+Q)%Q;this.dq[this.qt]=this.n;this.dv[this.qt]=need;this.qt=(this.qt+1)%Q;
   while(this.dq[this.qh]<=this.n-W)this.qh=(this.qh+1)%Q;const m=this.dv[this.qh],kk=this.n%W;this.sum+=m-this.ring[kk];this.ring[kk]=m;const ga=Math.min(1,this.sum/W);
   this.e1=ga<this.e1?ga:this.e1+(ga-this.e1)*rc1;this.e2=ga<this.e2?ga:this.e2+(ga-this.e2)*rc2;const g=ga>=1&&this.e1>=1&&this.e2>=1?1:(this.e1+this.e2)*.5;
   this.dl[0][this.w]=l;this.dl[1][this.w]=r;const rp=(this.w-d0+D)%D,yl=this.dl[0][rp]*g*go,yr=this.dl[1][rp]*g*go;this.w=(this.w+1)%D;if(g<this.mn)this.mn=g;
   /* the 4x clip as an error signal */
   yA[qw]=yA[qw+12]=yl;yB[qw]=yB[qw+12]=yr;const t=(this.n*4)&63;let b=0;for(let k=w;k<w+12;k++){const u=yA[k]<0?-yA[k]:yA[k],v=yB[k]<0?-yB[k]:yB[k];if(u>b)b=u;if(v>b)b=v}
   if(b*2.0229>cl){let any=0;for(let ph=0;ph<4;ph++){let s=0,z=0;const o=ph*12;for(let k=0;k<12;k++){s+=SQTPH[o+k]*yA[w+11-k];z+=SQTPH[o+k]*yB[w+11-k]}
     const ea=s>cl?s-cl:s<-cl?s+cl:0,eb=z>cl?z-cl:z<-cl?z+cl:0;EA[(t+ph)&63]=ea;EB[(t+ph)&63]=eb;if(ea||eb)any=1}if(any)this.ez=0;else this.ez++}
   else{EA[t]=EA[(t+1)&63]=EA[(t+2)&63]=EA[(t+3)&63]=0;EB[t]=EB[(t+1)&63]=EB[(t+2)&63]=EB[(t+3)&63]=0;this.ez++}
   const ri=this.n&15,dl12=(this.n-12)&15;rA[ri]=yl;rB[ri]=yr;let ol=rA[dl12],or=rB[dl12];
   if(this.ez<14){let da=0,db=0;const t1=t+1;for(let k=0;k<48;k++){const j=(t1-k)&63;da+=HP[k]*EA[j];db+=HP[k]*EB[j]}ol-=da;or-=db;this.cut++}
   ol=ol>cl?cl:ol<-cl?-cl:ol;or=or>cl?cl:or<-cl?-cl:or;oL[i]=ol;oR[i]=or;const ap=Math.max(Math.abs(ol),Math.abs(or));if(ap>this.op)this.op=ap;
   this.qw=w;this.n++}}}
`;
window.SQ_WL=(window.SQ_WL||'')+SQTP_SRC;
const SQTP=new Function(SQTP_SRC+';return SQTP')();
/* the measurement for the export report: BS.1770 true peak, inter-sample overs (4x points above 0 dBTP) and samples at or past full scale */
function sqTpScan(ch){const H=new Function(SQTP_SRC+';return SQTPH')(),r={tp:0,overs:0,clip:0};for(const a of ch){const n=a.length;for(let i=0;i<n;i++){const v=a[i]<0?-a[i]:a[i];if(v>r.tp)r.tp=v;if(v>=1)r.clip++;
   if(i>=6&&i+6<n){let mx=0;for(let k=i-5;k<=i+6;k++){const u=a[k]<0?-a[k]:a[k];if(u>mx)mx=u}if(mx*2.0229>r.tp||mx*2.0229>1)for(let p=0;p<48;p+=12){let s=0;for(let k=0;k<12;k++)s+=H[p+k]*a[i+6-k];if(s<0)s=-s;if(s>r.tp)r.tp=s;if(s>1)r.overs++}}}}return r}
/* the export safety limiter (Q14): SQTP at -1 dBTP, only when the render goes above it (everything under the ceiling stays bit for bit) */
function sqExLimit(ch,sr){const pre=sqTpScan(ch),ceil=-1;if(!(pre.tp>Math.pow(10,ceil/20)))return{on:false,pre};
  const L=new SQTP(sr),p={gain:0,out:0,ceil:ceil-.02,look:1.5,rel:80};L.run(new Float32Array(1),new Float32Array(1),new Float32Array(1),new Float32Array(1),0,p);const lat=L.lat(),n=ch[0].length,B=4096,
   iL=new Float32Array(B),iR=new Float32Array(B),oL=new Float32Array(B),oR=new Float32Array(B),a=ch[0],b=ch[1],outA=new Float32Array(n),outB=a===b?outA:new Float32Array(n);
  for(let s=0;s<n+lat;s+=B){const m=Math.min(B,n+lat-s);for(let i=0;i<m;i++){const j=s+i;iL[i]=j<n?a[j]:0;iR[i]=j<n?b[j]:0}L.run(iL,iR,oL,oR,m,p);for(let i=0;i<m;i++){const j=s+i-lat;if(j>=0&&j<n){outA[j]=oL[i];if(outB!==outA)outB[j]=oR[i]}}}
  a.set(outA);if(b!==a)b.set(outB);return{on:true,pre,gr:-20*Math.log10(Math.max(1e-9,L.mn))}}
/* the report of one export: postProc stores each job's figures here; doExport adds the text to export-info.txt and shows one notification */
const SQX={jobs:[]};
function sqExNote(lim,ch,bits){const r=sqTpScan(ch);r.lim=lim;r.bits=bits;SQX.jobs.push(r);return r}
function sqExReport(stems){const J=SQX.jobs;SQX.jobs=[];if(!J.length)return'';const f=v=>v>0?(20*Math.log10(v)).toFixed(2):'-inf',tp=Math.max(...J.map(j=>j.tp)),ov=J.reduce((s,j)=>s+j.overs,0),cl=J.reduce((s,j)=>s+j.clip,0),
   lim=J.filter(j=>j.lim&&j.lim.on),gr=lim.length?Math.max(...lim.map(j=>j.lim.gr)):0,fl=J.some(j=>j.bits>=32);
  const lt=lim.length?`Safety limiter: caught the peaks above -1 dBTP${stems?' in '+lim.length+' of '+J.length+' files':''} (up to ${gr.toFixed(1)} dB)`:'Safety limiter: did not touch the file'+(stems?'s':'');
  const txt=`True peak: ${f(tp)} dBTP\nInter-sample overs (above 0 dBTP, 4x): ${ov}\nClipped samples (at or past full scale): ${cl}${fl&&cl?' (a 32-bit float file keeps them; 16 and 24-bit files would clip)':''}\n${lt}\n`;
  const ok=tp<=1&&!cl,msg=(ok?'Export report: ':'Export report, check the peaks: ')+`true peak ${f(tp)} dBTP, ${ov} inter-sample over${ov===1?'':'s'}, ${cl} clipped sample${cl===1?'':'s'}.`+(lim.length?` The safety limiter caught up to ${gr.toFixed(1)} dB.`:'');
  try{(window.OV_HOOKS&&OV_HOOKS.notify?OV_HOOKS.notify:toast)(window.OV_HOOKS&&OV_HOOKS.notify?{text:msg}:msg)}catch(e){}return txt}
/* the latency of the new style for delay compensation (lane K's fxLat, wrapped, not changed) */
{const f0=fxLat;fxLat=function(f,sr){if(f&&f.on&&f.type==='limit'&&f.p&&f.p.style==='tp4')return Math.max(1,Math.min(Math.round(.01*sr),Math.round((f.p.look||2)*sr/1000)))+18;return f0(f,sr)}}
window.SQ_HOOKS=Object.assign(window.SQ_HOOKS||{},{tp:SQTP,tpScan:sqTpScan,exLimit:sqExLimit,exReport:sqExReport});
/* ===== end of lane N SQ4 ===== */
