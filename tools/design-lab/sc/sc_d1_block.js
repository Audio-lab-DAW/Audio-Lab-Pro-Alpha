/* v0.437 (task SC-D1, lane G, science look): W5 the Update window and W6 the export window.
   W5: moons in resonance (4 : 2 : 1) in the header of Updates, moving only while it checks, downloads or restarts, still otherwise.
   W6: a spectrogram of what the export has rendered so far, built from the finished pieces (renderMixChunked calls scExpFeed once per piece, after
   the samples are copied; nothing is read from the audio path), columns at fixed places, an amber line at the front of the finished pieces,
   Hz marks, the render speed and the peak at Normal. Nothing in Light mode, with Science drawings off, or in the background freeze. */
const SCD={u:null,e:null};
function scMoons(g,w,h,t,k){const cx=w/2,cy=h/2-3,R=[9,15,21],W=[4,2,1],b=Math.PI*2/8;g.save();g.lineWidth=1;
  for(let i=0;i<3;i++){g.strokeStyle=SCI.A(SCI.C.LB,.34*k);g.beginPath();g.arc(cx,cy,R[i],0,Math.PI*2);g.stroke()}
  SCI.D.dot(g,cx,cy,2.6,SCI.A(SCI.C.AM,.95*k));
  for(let i=0;i<3;i++){const a=t*b*W[i]+i*2.1;SCI.D.dot(g,cx+Math.cos(a)*R[i],cy+Math.sin(a)*R[i],i===2?2.2:1.8,SCI.A(i===1?SCI.C.CY:SCI.C.OR,.95*k))}
  SCI.D.lab(g,'4:2:1',w/2,h-4,k,'center',8);g.restore()}
function scUpdOff(){if(SCD.u){SCD.u.stop();SCD.u=null}}
function scUpdSync(){const d=document.getElementById('updDlg');if(!d){scUpdOff();return}
  let cv=d.querySelector('#scUpdC');if(!SCI.on()){if(cv)cv.remove();scUpdOff();return}
  if(!cv){const x=d.querySelector('.updx');if(!x)return;cv=document.createElement('canvas');cv.id='scUpdC';cv.setAttribute('aria-hidden','true');x.before(cv)}
  const busy=!!UPD.busy;if(SCD.u&&SCD.u.cv!==cv)scUpdOff();
  if(!SCD.u)SCD.u=SCI.view({cv,place:'W5',move:busy,paint:(g,w,h,tm,k)=>scMoons(g,w,h,tm,k)});else SCD.u.setMove(busy)}
{const _up=updPaint;updPaint=function(){const x=_up.apply(this,arguments);try{scUpdSync()}catch(e){console.error('AudioLab science W5',e)}return x};
 const _uc=updClose;updClose=function(){scUpdOff();return _uc.apply(this,arguments)}}
/* W6 */
const SCE_NC=240,SCE_NB=48,SCE_N=1024,SCE_HW=(()=>{const a=new Float32Array(SCE_N);for(let i=0;i<SCE_N;i++)a[i]=.5-.5*Math.cos(2*Math.PI*i/(SCE_N-1));return a})();
function scExpBegin(tok,n,total,sr,t0){const W=document.getElementById('exWave');if(SCD.e&&SCD.e.v)SCD.e.v.stop();SCD.e=null;
  if(!W||W.hidden||!SCI.on()||!(SCI.level('W6')>0))return null;const old=W.querySelector('#scExC');if(old)old.remove();
  const cv=document.createElement('canvas');cv.id='scExC';cv.setAttribute('aria-hidden','true');W.appendChild(cv);
  const E={tok,n,total,sr,t0,S:SCI.D.spec(SCE_NC,SCE_NB),done:new Set(),pk:0,fr:0,cv,v:null};
  E.v=SCI.view({cv,place:'W6',move:false,paint:(g,w,h,tm,k)=>{const Y=5,H=h-24;E.S.draw(g,0,Y,w,H,k);
    if(E.fr>0&&E.fr<1){const lx=Math.round(E.fr*w)+.5;g.strokeStyle=SCI.A(SCI.C.AM,.9);g.lineWidth=1;g.beginPath();g.moveTo(lx,Y);g.lineTo(lx,Y+H);g.stroke()}
    if(k>=1){const ly=f=>Y+H*(1-Math.log(f/40)/Math.log(16000/40));for(const[f,s] of[[100,'100'],[1000,'1K'],[10000,'10K']])SCI.D.lab(g,s,4,ly(f),k,'left',8);
     const el=(performance.now()-E.t0)/1000,fx=E.done.size/E.n,sp=el>.3&&fx>0?(fx*E.total/E.sr)/el:0;if(sp>0)SCI.D.lab(g,'×'+(sp<10?sp.toFixed(1):Math.round(sp))+' REALTIME',w-6,Y+8,k,'right',8);
     if(E.pk>0)SCI.D.lab(g,'PEAK '+(20*Math.log10(E.pk)).toFixed(1)+' DB',w-6,Y+H-7,k,'right',8)}}});
  SCD.e=E;return E}
function scExpFeed(tok,k,n,total,sr,buf,skip,cnt,t0){let E=SCD.e;if(!E||E.tok!==tok){E=scExpBegin(tok,n,total,sr,t0);if(!E)return}if(!E.cv.isConnected||cnt<=0)return;
  const L=buf.getChannelData(0),R=buf.getChannelData(1),c0=Math.round(k*SCE_NC/n),c1=k===n-1?SCE_NC:Math.round((k+1)*SCE_NC/n),nc=Math.max(1,c1-c0),NY=sr/2,fl=40,fh=Math.min(16000,NY*.95),re=new Float64Array(SCE_N),im=new Float64Array(SCE_N),m=new Float32Array(SCE_NB);
  let pk=E.pk;for(let i=skip;i<skip+cnt;i++){const a=Math.abs(L[i]),b=Math.abs(R[i]);if(a>pk)pk=a;if(b>pk)pk=b}E.pk=pk;
  for(let c=c0;c<c0+nc&&c<SCE_NC;c++){const mid=skip+Math.floor((c-c0+.5)/nc*cnt),s0=mid-(SCE_N>>1);re.fill(0);im.fill(0);
    for(let i=0;i<SCE_N;i++){const j=s0+i;if(j>=skip&&j<skip+cnt)re[i]=(L[j]+R[j])*.5*SCE_HW[i]}
    fftIP(re,im);m.fill(0);
    for(let bin=1;bin<SCE_N/2;bin++){const f=bin*sr/SCE_N;if(f<fl||f>fh)continue;const bi=Math.min(SCE_NB-1,Math.floor(Math.log(f/fl)/Math.log(fh/fl)*SCE_NB)),mg=Math.hypot(re[bin],im[bin])/(SCE_N/4);if(mg>m[bi])m[bi]=mg}
    for(let q=0;q<SCE_NB;q++)m[q]=Math.max(0,Math.min(1,(20*Math.log10(m[q]+1e-9)+90)/70));
    E.S.put(c,m)}
  E.done.add(k);let f=0;while(f<n&&E.done.has(f))f++;E.fr=f/n;E.v.redraw()}
