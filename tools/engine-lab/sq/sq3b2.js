/* ===== lane N (task SQ3b, part b): the pitched read in the grain worklets (the user's AE1 pick Q12; docs/quality-build.md) =====
   The Sampler's Grains mode (al-grain), Emit (al-emit) and Vector Grain (al-vgrain) read their sample with linear interpolation inside
   the worklet, at a pitch that can change every grain. With Hi-Fi on for the device, each read is a short windowed sinc instead
   (Kaiser, 8 zero crossings, beta 7, polyphase tables of 1024 phases, the nearest read; the cut-off lowered to 0.9 of
   the new Nyquist in quarter-octave bands when a grain plays faster, up to 4 times; each phase sums to 1). Hi-Fi off is the linear read as before.
   The read lives in the worklet bundle as SQRD (window.SQ_WL, one guarded term in wlLoad after lane J's LT_WL); each processor got one
   guarded term at its read (sq ? SQRD(...) : the old line). The device's Hi-Fi reaches the worklet in the parameter set the page sends
   (P.sq = 1 or 0). Emit with more than 32 sounding particles in a voice, and Vector Grain with more than 32 particles
   in all, read with a 4-point Hermite instead (SQR4), to stay light.
   emPar and vgPar are wrapped (their P is compared as JSON, so a change resends it); for the grain sampler the
   parameter message gets it while gvPlay runs, and its parameter cache is cleared when the device's Hi-Fi changes. */
window.SQ_WL=`/* lane N, task SQ3b part b: the Hi-Fi read for the grain worklets */
const SQRD=(()=>{const Z=8,PH=1024,BE=7;const i0=x=>{let s=1,t=1;for(let k=1;k<64;k++){const q=x/(2*k);t*=q*q;s+=t;if(t<1e-21*s)break}return s};const ib=i0(BE);
 /* bands: a grain at R input samples per output sample uses the smallest band >= R (1, then 2^(k/4) up to 4); each band a polyphase table
    of PH+1 phases (each normalised to a sum of 1), the nearest phase read (1/2048 of a sample at most) */
 const RB=[1];for(let k=1;k<=8;k++)RB.push(Math.pow(2,k/4));const K=[];
 const mk=R=>{const fc=(R>1?1/R:1)*.9,W=Math.ceil(Z/fc),T=2*W,h=new Float32Array((PH+1)*T);
  for(let p=0;p<=PH;p++){const fr=p/PH;let s=0;for(let t=0;t<T;t++){const u=Math.abs(t-W+1-fr)*fc;let v=0;if(u<Z){const r=u/Z;v=(u===0?1:Math.sin(Math.PI*u)/(Math.PI*u))*i0(BE*Math.sqrt(1-r*r))/ib}h[p*T+t]=v;s+=v}
   for(let t=0;t<T;t++)h[p*T+t]/=s}return{W,T,h}};
 return function(c,pos,inc,wrap){let R=inc<0?-inc:inc,b=0;while(b<8&&R>RB[b]*1.0001)b++;const k=K[b]||(K[b]=mk(RB[b])),n=c.length,W=k.W,T=k.T,h=k.h;
  const i=Math.floor(pos),o=((pos-i)*PH+.5|0)*T,j0=i-W+1;let s=0;
  if(j0>=0&&j0+T<=n){for(let t=0;t<T;t++)s+=h[o+t]*c[j0+t]}
  else for(let t=0;t<T;t++){let j=j0+t;if(wrap){j%=n;if(j<0)j+=n}else if(j<0||j>=n)continue;s+=h[o+t]*c[j]}
  return s}})();
/* the light Hi-Fi read for many grains at once (Emit or Vector Grain with more than 32 particles): 4-point Hermite */
const SQR4=(c,pos,wrap)=>{const n=c.length,i=Math.floor(pos),f=pos-i,g=j=>{if(wrap){j%=n;if(j<0)j+=n;return c[j]}return j>=0&&j<n?c[j]:0};
 const xm=g(i-1),x0=g(i),x1=g(i+1),x2=g(i+2),c1=.5*(x1-xm),c2=xm-2.5*x0+2*x1-.5*x2,c3=.5*(x2-xm)+1.5*(x0-x1);return((c3*f+c2)*f+c1)*f+x0};
`;
const SQW={on:-1,n:{p:0}};
{const _ep=emPar;emPar=function(I){const P=_ep.apply(this,arguments);try{if(P&&typeof P==='object')P.sq=sqOf(I)==='clean'?1:0}catch(e){}return P};
 const _vp=vgPar;vgPar=function(I){const P=_vp.apply(this,arguments);try{if(P&&typeof P==='object')P.sq=sqOf(I)==='clean'?1:0}catch(e){}return P};
 const _ps=pvSend;pvSend=function(st,m){if(SQW.on>=0&&m&&m.P&&typeof m.P==='object'&&m.P.sq===undefined){m.P.sq=SQW.on;SQW.n.p++}return _ps.apply(this,arguments)};
 const _gv=gvPlay;gvPlay=function(c,I,ch){if(!I||!ch)return _gv.apply(this,arguments);const q=sqOf(I)==='clean'?1:0;
  try{const st=pvState(c,ch.triv?ch.dest:ch.in,'al-grain',GVS);if(st&&st.sqq!==q){st.sqq=q;if(st.ids&&st.ids.clear)st.ids.clear()}}catch(e){}
  const k=SQW.on;SQW.on=q;try{return _gv.apply(this,arguments)}finally{SQW.on=k}};
 SQ.DEV['inst:sampler']='the notes it plays away from the sample\'s own pitch, and every grain, are read with a cleaner method, so high notes keep their top end without harsh extra tones.';
 SQ.DEV['inst:emit']='every grain is read with a cleaner method, so pitched grains keep their top end without harsh extra tones.';
 SQ.DEV['inst:vgrain']='every particle is read with a cleaner method, so pitched particles keep their top end without harsh extra tones.'}
/* ===== end of lane N SQ3b part b ===== */
