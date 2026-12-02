/* ==SND13-js== v0.000 (task SND-13, lane L): Hall, a new reverb device (N1). One worklet processor, al-snd-hall:
   - an 8-line feedback delay network (Jot): prime delay lengths, a fast Walsh-Hadamard mixing matrix (orthogonal, so the loop only loses what the
     decay and the damping take), per-line gain from the decay time (RT60: g = exp(-ln(1000) * length / (sr * decay))), per-line one-pole damping
     (the highs decay faster), the input through pre-delay, a low cut and four Schroeder allpasses per side (Diffusion), the left input into the even
     lines and the right input into the odd lines, two decorrelated stereo taps out, Width as mid/side;
   - Hall (long lines, 32 to 115 ms at 44.1 kHz) and Plate (short, dense lines 8 to 25 ms, brighter and diffuse); Size scales the lines (a slewed read, so
     moving Size glides without clicks); Modulation moves every line's read point (parabolic LFO, own phase and rate per line) so the tail never rings;
   - Shimmer: the tail goes through an octave-up shifter (two read heads crossfaded by a triangle) and is fed back into the lines;
   - Freeze: the input closes and the loop gain goes to 1 (smoothed), the tail holds as a pad;
   - Duck: the dry input's envelope (5 ms attack, 300 ms release) lowers the wet sound, so the reverb blooms after the notes;
   - mix as a crossfade (dry 1 - mix, wet mix), output gain; sleeps after 1 s of silence in and out.
   Plain arithmetic for NB (exp, floor, abs, doubles, no FMA); the worklet and the main thread run the same code. Own implementation of the published
   FDN structure (Jot and Chaigne 1991, Dattorro's allpass chain idea). */
function sndHallCore(){
  const TAU=6.283185307179586,LN1000=6.907755278982137,S8=0.35355339059327373,
   LH=[1553,1867,2237,2677,3187,3733,4339,5051],LP=[353,419,503,577,673,761,853,1013],AP=[[142,107,379,277],[151,113,397,283]],WG=1.3;
  const p2=n=>{let k=1;while(k<n)k<<=1;return k};
  class Engine{
    constructor(sr){this.sr=sr;const r=sr/44100;this.r=r;this.m=[];this.b=[];for(let i=0;i<8;i++){const L=p2(Math.ceil(LH[i]*2*r)+64);this.b.push(new Float64Array(L));this.m.push(L-1)}
      this.cur=new Float64Array(8);this.dz=new Float64Array(8);this.ph=new Float64Array(8);for(let i=0;i<8;i++){this.cur[i]=LH[i]*r;this.ph[i]=i/8*2-1}
      const pl=p2(Math.ceil(.5*sr)+8);this.pL=new Float64Array(pl);this.pR=new Float64Array(pl);this.pm=pl-1;this.pw=0;
      this.al=[];this.ar=[];this.apw=[0,0,0,0,0,0,0,0];for(let j=0;j<4;j++){const a=Math.round(AP[0][j]*r),b=Math.round(AP[1][j]*r);this.al.push(new Float64Array(a+1));this.ar.push(new Float64Array(b+1))}
      this.hpL=0;this.hpR=0;this.w=0;this.e=0;this.fz=0;this.sh=0;
      this.W=Math.floor(.05*sr);const sl=p2(2*this.W+16);this.sb=new Float64Array(sl);this.sm=sl-1;this.sw=0;this.sp=0;this.quiet=0;this.sleep=false;this.rms=0;this.o=new Float64Array(8)}
    clear(){for(const a of this.b)a.fill(0);this.pL.fill(0);this.pR.fill(0);for(const a of this.al)a.fill(0);for(const a of this.ar)a.fill(0);this.dz.fill(0);this.sb.fill(0);this.hpL=this.hpR=0;this.e=0}
    block(iL,iR,oL,oR,n,P){
      const sr=this.sr,r=this.r,g=k=>P[k][0],mode=g('mode')>=.5?1:0,size=g('size'),dec=g('decay'),preS=Math.min(this.pm-2,Math.floor(g('pdl')*.001*sr)),damp=g('damp'),lc=g('lowcut'),
       diffu=g('diff'),mod=g('mod'),rate=g('rate'),shT=g('shim'),fzT=g('freeze')>=.5?1:0,duck=g('duck'),wid=g('width'),mix=g('mix'),out=Math.exp(g('out')*0.11512925464970229);
      let pk=0;for(let i=0;i<n;i++){const a=iL[i],b=iR[i];pk=Math.max(pk,a<0?-a:a,b<0?-b:b)}
      if(this.sleep){if(pk<1e-7&&fzT===0){for(let i=0;i<n;i++){oL[i]=iL[i]*(1-mix)*out;oR[i]=iR[i]*(1-mix)*out}return}this.sleep=false}
      this.fz+=(fzT-this.fz)*.1;if(this.fz<1e-4)this.fz=0;if(this.fz>.9999)this.fz=1;const fz=this.fz;this.sh+=(shT-this.sh)*.1;if(this.sh<1e-4)this.sh=0;const sh=this.sh;
      const LS=mode?LP:LH,tl=this.cur,tg=new Float64Array(8),gl=new Float64Array(8);
      for(let i=0;i<8;i++){tg[i]=LS[i]*size*r;const sec=this.cur[i]/sr,gg=Math.exp(-LN1000*sec/dec);gl[i]=gg+(1-gg)*fz}
      const cd=Math.exp(-TAU*Math.min(damp,.45*sr)/sr),cdd=cd*(1-fz),ca=Math.exp(-1/(.005*sr)),cr=Math.exp(-1/(.3*sr)),ahp=1-Math.exp(-TAU*lc/sr),
       gap=(mode?Math.max(diffu,.6):diffu)*.72,ing=(1-fz),mdep=mod*(mode?10:16)*r,pinc=rate/sr*2*(1.0),W=this.W,winc=1/W;
      const b=this.b,m=this.m,dz=this.dz,ph=this.ph,pL=this.pL,pR=this.pR,pm=this.pm,sb=this.sb,smk=this.sm,al=this.al,ar=this.ar,apw=this.apw,o=this.o;let pw=this.pw,w=this.w,e=this.e,hpL=this.hpL,hpR=this.hpR,sw=this.sw,sp=this.sp,rms=0;
      const dry=1-mix,wet=mix*WG*out,nn=sh;
      for(let s=0;s<n;s++){
        const xl=iL[s],xr=iR[s],ax=(xl<0?-xl:xl),ay=(xr<0?-xr:xr),pkk=ax>ay?ax:ay;e=pkk>e?e+(pkk-e)*(1-ca):e+(pkk-e)*(1-cr);
        pL[pw&pm]=xl;pR[pw&pm]=xr;const rd=(pw-preS)&pm;let vl=pL[rd],vr=pR[rd];pw++;
        hpL+=ahp*(vl-hpL);hpR+=ahp*(vr-hpR);vl-=hpL;vr-=hpR;
        for(let j=0;j<4;j++){const A=al[j],B=ar[j],ia=apw[j],ib=apw[4+j];let d=A[ia],u=vl-gap*d;vl=d+gap*u;A[ia]=u;apw[j]=ia+1>=A.length?0:ia+1;
          d=B[ib];u=vr-gap*d;vr=d+gap*u;B[ib]=u;apw[4+j]=ib+1>=B.length?0:ib+1}
        vl*=ing;vr*=ing;
        // the lines: a slewed length, a modulated read point, damping, loop gain
        let sum=0;for(let i=0;i<8;i++){const t=tl[i];tl[i]=t+(tg[i]-t)*.0002;let x=ph[i]+pinc*(1+.06*i);if(x>1)x-=2;ph[i]=x;
          let len=t+mdep*(x<0?4*x*(1+x):4*x*(1-x));/* parabolic sine, -1..1 */if(len<2)len=2;const ip=Math.floor(len),fr=len-ip,q=(w-ip)&m[i],bf=b[i],y=bf[q]*(1-fr)+bf[(q-1)&m[i]]*fr;o[i]=y;sum+=y;
          dz[i]=dz[i]*cdd+y*(1-cdd)}
        // the loop's feedback after the damping and the gain; line 0's share is the average of the whole feedback vector (the matrix's first column)
        const f0=dz[0]*gl[0],f1=dz[1]*gl[1],f2=dz[2]*gl[2],f3=dz[3]*gl[3],f4=dz[4]*gl[4],f5=dz[5]*gl[5],f6=dz[6]*gl[6],f7=dz[7]*gl[7];
        // shimmer: the all-lines component of the feedback (equal to f0) is swapped for its octave-up copy (two read heads, linear crossfade, gain at most 1); a swap never adds energy, so the loop stays as stable as without it
        let sv=0;if(nn>0){sb[sw&smk]=f0;sw++;let p1=sp,p2_=sp+.5;if(p2_>=1)p2_-=1;const d1=W*(1-p1),d2=W*(1-p2_),t1=1-Math.abs(2*p1-1),w1=t1,w2=1-t1;
          let ia=Math.floor(d1),fa=d1-ia;const a1=sb[(sw-1-ia)&smk]*(1-fa)+sb[(sw-2-ia)&smk]*fa;ia=Math.floor(d2);fa=d2-ia;const a2=sb[(sw-1-ia)&smk]*(1-fa)+sb[(sw-2-ia)&smk]*fa;
          sv=(a1*w1+a2*w2-f0)*S8*nn;sp+=winc;if(sp>=1)sp-=1}
        // damping filters were stored in dz; mix with the Hadamard matrix
        const a0=f0+f1,a1=f0-f1,a2=f2+f3,a3=f2-f3,a4=f4+f5,a5=f4-f5,a6=f6+f7,a7=f6-f7,b0=a0+a2,b1=a1+a3,b2=a0-a2,b3=a1-a3,b4=a4+a6,b5=a5+a7,b6=a4-a6,b7=a5-a7;
        const w_=w,wl=vl*.5+sv,wr=vr*.5+sv;
        b[0][w_&m[0]]=(b0+b4)*S8+wl;b[1][w_&m[1]]=(b1+b5)*S8+wr;b[2][w_&m[2]]=(b2+b6)*S8+wl;b[3][w_&m[3]]=(b3+b7)*S8+wr;
        b[4][w_&m[4]]=(b0-b4)*S8+wl;b[5][w_&m[5]]=(b1-b5)*S8+wr;b[6][w_&m[6]]=(b2-b6)*S8+wl;b[7][w_&m[7]]=(b3-b7)*S8+wr;w++;
        const tL=(o[0]+o[2]+o[4]+o[6]-o[1]-o[3]-o[5]-o[7])*.5,tR=(o[0]+o[1]-o[2]-o[3]+o[4]+o[5]-o[6]-o[7])*.5,M=(tL+tR)*.5,Sd=(tL-tR)*.5*wid,gw=1-duck*Math.min(1,e*3);
        const yl=(M+Sd)*gw,yr=(M-Sd)*gw;oL[s]=xl*dry*out+yl*wet;oR[s]=xr*dry*out+yr*wet;rms+=yl*yl+yr*yr}
      this.w=w&0x3fffffff;this.pw=pw&0x3fffffff;this.sw=sw&0x3fffffff;this.sp=sp;this.e=e;this.hpL=hpL;this.hpR=hpR;
      for(let i=0;i<8;i++){if(dz[i]<1e-30&&dz[i]>-1e-30)dz[i]=0}
      this.rms=rms/n;if(pk===0&&rms/n<1e-14&&fz===0){this.quiet+=n;if(this.quiet>=sr){this.sleep=true;this.clear()}}else this.quiet=0}
    ring(){return this.rms}}
  return{v:1,Engine,WG}}
const SNDH_D=[['mode',0,0,1],['size',1,.5,2],['decay',2.8,.2,30],['pdl',20,0,500],['damp',7000,500,20000],['lowcut',80,20,1000],['diff',.7,0,1],['mod',.35,0,1],['rate',.6,.05,3],
  ['shim',0,0,1],['freeze',0,0,1],['duck',0,0,1],['width',1,0,2],['mix',.3,0,1],['out',0,-24,24]];
function sndHallWL(){return '\n/* ===== AudioLab Hall reverb (task SND-13) ===== */\nconst SNDH=('+sndHallCore.toString()+')();\n'+
  "const SNDHD="+JSON.stringify(SNDH_D)+";registerProcessor('al-snd-hall',class extends AudioWorkletProcessor{static get parameterDescriptors(){return SNDHD.map(([name,d,a,b])=>({name,defaultValue:d,minValue:a,maxValue:b,automationRate:'k-rate'}))}"+
  "constructor(){super();this.e=new SNDH.Engine(sampleRate)}"+
  "process(ins,outs,P){const i=ins[0]||[],o=outs[0];if(!o||!o[0])return true;const n=o[0].length,z=this.z&&this.z.length===n?this.z:(this.z=new Float32Array(n));this.e.block(i[0]||z,i[1]||i[0]||z,o[0],o[1]||o[0],n,P);return true}});\n"}
{const _w=sndWL;sndWL=function(){return _w()+sndHallWL()}}
/* main thread: the device's settings into the processor's parameters */
const SNDH_MODES=[['hall','Hall'],['plate','Plate']];
function sndHallMap(p){return{mode:p.mode==='plate'?1:0,size:(+p.size||1),decay:+p.decay,pdl:+p.pdl,damp:+p.damp,lowcut:+p.lowcut,diff:(+p.diff)/100,mod:(+p.mod)/100,rate:+p.rate,shim:(+p.shim||0)/100,
  freeze:p.freeze?1:0,duck:(+p.duck||0)/100,width:(+p.width)/100,mix:(+p.mix)/100,out:+p.out||0}}
function sndHallNode(c){const i=c.createGain(),out=c.createGain(),an=c.createAnalyser();an.fftSize=2048;out.connect(an);const O={};for(const d of SNDH_D)O[d[0]]=d[1];
  const X={in:i,out,an,node:null,o:O,cur:{},set(p){this.cur=p;const v=sndHallMap(p),n=this.node;for(const q in v)if(v[q]===v[q]){O[q]=v[q];if(n){const a=n.parameters.get(q);try{a.setValueAtTime(v[q],c.currentTime)}catch(e){a.value=v[q]}}}}};
  const mk=()=>{if(X.node)return;try{const pd={};for(const q in O)pd[q]=O[q];const n=new AudioWorkletNode(c,'al-snd-hall',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[2],channelCount:2,channelCountMode:'explicit',parameterData:pd});
    try{i.disconnect(out)}catch(e){}i.connect(n);n.connect(out);X.node=n}catch(e){console.warn('AudioLab Hall',e)}};
  i.connect(out);if(typeof OfflineAudioContext!=='undefined'&&c instanceof OfflineAudioContext){(c._pre=c._pre||[]).push(mk);if(!c._wl)wlLoad(c)}else if(c._wl)mk();else{(c._wlq=c._wlq||[]).push(mk);wlLoad(c)}return X}
const SNDH_TIP={mode:'Type|Hall: a big room with a long, smooth tail. Plate: a bright, dense metal plate with no early gaps.',size:'Size|How big the space is. Small is tight and quick, large is wide and slow. It glides when you move it.',
 decay:'Decay|How long the tail takes to fade away (to 60 dB down).',pdl:'Pre-delay|A short gap before the reverb starts, so the dry sound stays clear.',damp:'Damping|How fast the highs die away. Low values give a dark, soft tail.',
 lowcut:'Low cut|Removes the lows before the reverb, so the tail stays clean and does not muddy the bass.',diff:'Diffusion|How smeared the start of the tail is. High is smooth, low shows single echoes.',mod:'Modulation|Slow movement inside the reverb, so the tail never rings or flutters.',
 rate:'Mod rate|The speed of that movement.',shim:'Shimmer|Feeds the tail back one octave higher, for a bright, rising glow.',freeze:'Freeze|Holds the tail as it is, like a pad, and shuts the input.',
 duck:'Duck|The reverb gets quieter while the dry sound plays and blooms back after it.',width:'Width|0 % is mono, 100 % is normal, 200 % is extra wide.',mix:'Mix|How much reverb you hear against the dry sound.',out:'Output|Level after the reverb, in dB.'};
function sndHallP(o){return Object.assign({mode:'hall',size:1,decay:2.8,pdl:20,damp:7000,lowcut:80,diff:70,mod:35,rate:.6,shim:0,freeze:0,duck:0,width:100,mix:30,out:0},o||{})}
function sndDefHall(){
 ND('hall',{name:'Hall',vw:620,grp:['Delay & space','#4cc9f0'],desc:'Hall: a smooth reverb with hall and plate types, shimmer, freeze and ducking',
  hint:'Drag the dots: sideways for decay and pre-delay, the bright dot for damping',
  logo:['#4cc9f0','#7a7bff','<path d="M4 34V18l20-10 20 10v16" stroke-width="2.6"/><path d="M12 34V22M24 34V16M36 34V22" stroke-width="2.2" opacity=".7"/>','HALL'],
  p:{size:[.5,2,1,'x'],decay:[.2,30,2.8,'s'],pdl:[0,500,20,'ms'],damp:[500,20000,7000,'Hz',1],lowcut:[20,1000,80,'Hz',1],diff:[0,100,70,'%'],mod:[0,100,35,'%'],rate:[.05,3,.6,'Hz'],shim:[0,100,0,'%'],duck:[0,100,0,'%'],width:[0,200,100,'%'],mix:[0,100,30,'%'],out:[-24,24,0,'dB']},
  dial:['size','decay','pdl','damp','lowcut','diff','mod','rate','shim','duck','width','mix','out'],lab:{size:'Size',decay:'Decay',pdl:'Pre-delay',damp:'Damping',lowcut:'Low cut',diff:'Diffusion',mod:'Modulation',rate:'Mod rate',shim:'Shimmer',duck:'Duck',width:'Width',mix:'Mix',out:'Output'},
  init:{mode:'hall',freeze:0},sel:[['mode','Type',SNDH_MODES],['freeze','Freeze',null,'chk']],
  pre:mergePre(PRS('Halls',[['init','Warm hall',sndHallP()],['concert','Concert hall',sndHallP({size:1.2,decay:3.2,pdl:25,damp:6000,mix:28})],['cathedral','Cathedral',sndHallP({size:1.8,decay:9,pdl:40,damp:3800,mod:50,mix:34})],['small','Small room',sndHallP({size:.55,decay:.7,pdl:5,damp:8000,diff:55,mod:15,mix:22})]]),
   PRS('Plates',[['plate','Bright plate',sndHallP({mode:'plate',size:1,decay:2,pdl:0,damp:12000,diff:85,mod:30,mix:26})],['vplate','Vocal plate',sndHallP({mode:'plate',size:.9,decay:1.6,pdl:12,damp:9000,lowcut:180,mix:22})],['snare','Snare plate',sndHallP({mode:'plate',size:.7,decay:1.1,pdl:0,damp:11000,mix:30})]]),
   PRS('Creative',[['shimmer','Shimmer pad',sndHallP({size:1.4,decay:7,pdl:30,damp:9000,mod:60,shim:55,mix:40})],['bloom','Ducked bloom',sndHallP({size:1.3,decay:4.5,pdl:15,duck:70,mix:45})],['dark','Dark drone',sndHallP({size:1.7,decay:14,damp:2200,lowcut:120,mod:55,mix:45})],['wide','Wide and short',sndHallP({size:.8,decay:1.4,width:170,mix:25})]])),
  node:c=>sndHallNode(c),
  draw:(g,w,h,f,X)=>{const p=f.p,pre=p.pdl/1000,T=(vd&&vd.f===f&&vd.T)||Math.max(1,(p.decay+pre)*1.15),xs=t=>t/T*w,bot=h-6,top=18;vbg(g,w,h);
   g.strokeStyle='rgba(255,255,255,.07)';for(let s=0;s<T;s+=.5){g.beginPath();g.moveTo(xs(s),0);g.lineTo(xs(s),h);g.stroke()}
   if(X&&X.an)spectrum(g,w,h,X.an,'rgba(76,201,240,.16)',40);
   const hiDec=p.decay*Math.pow(Math.max(.05,p.damp/20000),.45),lv=X&&X.an?level(X.an):0,gl=clamp(lv*5,0,1),fr=p.freeze?1:0;
   const curve=(dec,col,fill)=>{g.beginPath();g.moveTo(xs(pre),bot);for(let x=xs(pre);x<=w;x+=2){const t=x/w*T-pre,y=fr?top+4:top+Math.min(1,60*t/dec/60)*(bot-top);g.lineTo(x,y)}g.lineTo(w,bot);g.closePath();g.fillStyle=fill;g.fill();
    g.beginPath();for(let x=xs(pre);x<=w;x+=2){const t=x/w*T-pre,y=fr?top+4:top+Math.min(1,t/dec)*(bot-top);x===xs(pre)?g.moveTo(x,y):g.lineTo(x,y)}g.strokeStyle=col;g.lineWidth=1.8;g.stroke()};
   curve(p.decay,'#4cc9f0',`rgba(76,201,240,${.16+.25*gl})`);curve(hiDec,'#b583ff',`rgba(181,131,255,${.1+.2*gl})`);
   g.fillStyle='#fff';g.fillRect(xs(pre)-1,top-6,2,bot-top+6);g.beginPath();g.arc(xs(pre),top-6,4,0,7);g.fill();
   txt(g,(p.mode==='plate'?'Plate':'Hall')+' · decay '+fmt(p.decay,'s')+' · pre '+Math.round(p.pdl)+' ms'+(p.shim>0?' · shimmer '+Math.round(p.shim)+'%':'')+(p.duck>0?' · duck '+Math.round(p.duck)+'%':'')+(fr?' · FROZEN':''),8,14,'rgba(255,255,255,.7)',11)},
  hnd:(p,w,h)=>{const pre=p.pdl/1000,T=(vd&&vd.T)||Math.max(1,(p.decay+pre)*1.15),xs=t=>t/T*w,bot=h-6,top=18,hiDec=p.decay*Math.pow(Math.max(.05,p.damp/20000),.45),mixY=top+(1-p.mix/100)*(bot-top);
   return[{x:xs(pre),y:top-6,c:'#ffffff',l:'Pre-delay',v:Math.round(p.pdl)+' ms',drag:x=>{p.pdl=clamp(x/w*T*1000,0,500)}},
    {x:Math.min(w-8,xs(pre+p.decay)),y:bot-4,c:'#4cc9f0',l:'Decay',v:fmt(p.decay,'s'),drag:x=>{p.decay=clamp(x/w*T-pre,.2,30)}},
    {x:Math.min(w-8,xs(pre+hiDec)),y:bot-14,c:'#b583ff',l:'Damping',v:fmtHz(p.damp),drag:x=>{const hd=clamp(x/w*T-pre,.05,p.decay);p.damp=clamp(20000*Math.pow(hd/p.decay,1/.45),500,20000)}},
    {x:w-14,y:mixY,c:'#3ecf8e',l:'Mix',v:Math.round(p.mix)+'%',drag:(x,y)=>{p.mix=clamp((1-(y-top)/(bot-top))*100,0,100)}}]}});
 try{const c=FXCAT.find(x=>x[0]==='Space & time');if(c&&!c[1].includes('hall'))c[1].push('hall')}catch(e){}
 try{if(typeof FXIC==='object'&&!FXIC.hall)FXIC.hall='<path d="M3 20V10l9-5 9 5v10"/><path d="M8 20v-7M12 20V9M16 20v-7" opacity=".7"/>'}catch(e){}}
{const _nd=ND;ND=function(type,d){const r=_nd.apply(this,arguments);if(type==='afilt'&&!FXDEF.hall)sndDefHall();return r}}
{const _rf=renderFx;renderFx=function(){const r=_rf.apply(this,arguments);try{const fx=document.getElementById('fxin'),t=typeof curT==='function'&&curT();if(fx&&t&&t.fx)for(const f of t.fx){if(f.type!=='hall')continue;const D=fx.querySelector(`.dev[data-id="${f.id}"]`);if(!D)continue;
   for(const k in SNDH_TIP){const e=D.querySelector(`[data-c="fx:${f.id}:${k}"]`)||D.querySelector(`select[data-x="${k}"]`)||D.querySelector(`input[data-x="${k}"]`);if(e&&!e.title&&!e.dataset.tip)e.title=SNDH_TIP[k].split('|')[1]}}}catch(e){}return r}}
/* ==SND13-js-end== */
