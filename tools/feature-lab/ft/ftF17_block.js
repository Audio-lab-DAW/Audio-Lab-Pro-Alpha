/* v0.594 (task FT-F17): Multi-shaper (starred card F17). The Volume Shaper's idea for four more things: a Filter (low-pass cutoff), Pan, Width and
   Crush (bit depth and sample-rate reduction), each with its own drawn curve that runs once per 1/4 note, 1/2 note, 1 bar or 2 bars, locked to the song
   (the song's beat, tempo map included, worked out for every sample in a small worklet of its own, so live and export agree). Every curve has a switch;
   a curve that is off costs nothing and leaves the sound as it is. The drawing, points and bends work like the Volume Shaper's. Nothing runs while the
   device is off. The helpers (tempo map, curve) are cut from the Volume Shaper's worklet text, so there is one copy of them. */
const FTMS={TG:[['flt','Filter','#5cc8ff','80 Hz','20 kHz'],['pan','Pan','#f5c84c','Left','Right'],['wid','Width','#b48cff','Mono','200%'],['crs','Crush','#ff7a59','Clean','3 bit']],
  TIP:{tg:'Which curve you draw. The switches next to it say which curves are heard.',res:'How sharp the filter is around its cutoff.'}};
const ftMsK=p=>(FTMS.TG.find(q=>q[0]===p.tg)||FTMS.TG[0]);
const ftMsPts=(p,k)=>p['pts_'+(k||p.tg||'flt')]||(p['pts_'+(k||p.tg||'flt')]=sp0([0,k==='crs'?0:k==='flt'||!k?1:.5,0,1,k==='crs'?0:k==='flt'||!k?1:.5,0]));
const FTMS_WL=`/* ===== AudioLab multi shaper (task FT-F17) ===== */
(()=>{${FTVS_WL.slice(FTVS_WL.indexOf('function sOf('),FTVS_WL.indexOf('/* FT-F16b: RBJ'))}
function lp(f,Q,sr){const w=2*Math.PI*Math.min(f,sr*.45)/sr,cs=Math.cos(w),al=Math.sin(w)/(2*Q),a0=1+al,b=(1-cs)/2;return[b/a0,2*b/a0,b/a0,-2*cs/a0,(1-al)/a0]}
class FtMs extends AudioWorkletProcessor{
 constructor(o){super();const po=(o&&o.processorOptions)||{};this.p=null;this.T=[{b:0,s:0,bpm:120,ramp:0}];this.A=[{t:0,b:0,s:0,on:1}];this.on=1;
  this.sv=[1,.5,.5,0];this.st=new Float64Array(4);this.co=lp(20000,.7,sampleRate);this.cn=0;this.hl=0;this.hr=0;this.hc=0;
  this.apply(po);for(const m of(po.q||[]))this.apply(m);this.port.onmessage=e=>this.apply(e.data)}
 apply(d){if(!d)return;if(d.tm&&d.tm.length)this.T=d.tm;if(d.p)this.p=d.p;
  if(typeof d.on==='number'){this.on=d.on;if(!d.on){const t=currentTime;this.A=this.A.filter((x,i)=>!i||x.t<=t);while(this.A.length>1&&this.A[1].t<=t)this.A.shift()}}
  if(d.a){const a=d.a;this.A=this.A.filter(x=>x.t<a.t);this.A.push({t:a.t,b:a.b,s:sOf(this.T,a.b),on:a.on==null?1:a.on})}
  if(d.tm)for(const a of this.A)a.s=sOf(this.T,a.b)}
 process(ins,outs){const I=ins[0]||[],O=outs[0],n=O[0].length,p=this.p,i0=I[0],i1=I[1]||I[0],o0=O[0],o1=O[1]||null;
  if(!p||!p.c){for(let c=0;c<O.length;c++){const s=c?i1:i0;if(s)O[c].set(s);else O[c].fill(0)}return true}
  const sr=sampleRate,F=currentFrame,T=this.T,A=this.A,cy=p.cb,ph=p.ph||0,sm=!!p.sm,k=p.k,flat=T.length<2,C=p.c,sv=this.sv,st=this.st,d=p.d;
  for(let i=0;i<n;i++){const tt=(F+i)/sr;while(A.length>1&&A[1].t<=tt){A.shift();this.on=A[0].on}const a=A[0];
   const beat=flat?a.b+(tt-a.t)*T[0].bpm/60:bOf(T,a.s+(tt-a.t));let q=beat/cy+ph;q-=Math.floor(q);
   let l=i0?i0[i]:0,r=i1?i1[i]:0;
   for(let j=0;j<4;j++){const c=C[j];if(!c)continue;const v=ev(c,q,sm),base=j===0?1:j===3?0:.5,t=base+(v-base)*d;sv[j]=k>=1?t:sv[j]+(t-sv[j])*k}
   if(C[0]){if((this.cn++&15)===0)this.co=lp(80*Math.pow(250,Math.max(0,Math.min(1,sv[0]))),p.q,sr);const c=this.co;
    let y=c[0]*l+st[0];st[0]=c[1]*l-c[3]*y+st[1];st[1]=c[2]*l-c[4]*y;l=y;y=c[0]*r+st[2];st[2]=c[1]*r-c[3]*y+st[3];st[3]=c[2]*r-c[4]*y;r=y}
   if(C[3]){const am=Math.max(0,Math.min(1,sv[3]));if(am>1e-4){const step=Math.pow(2,15-am*13),hold=1+Math.floor(am*am*24);if(this.hc<=0){this.hl=Math.round(l*step)/step;this.hr=Math.round(r*step)/step;this.hc=hold}this.hc--;l=this.hl;r=this.hr}else this.hc=0}
   if(C[2]){const w=Math.max(0,Math.min(2,sv[2]*2)),m=(l+r)*.5,s=(l-r)*.5*w;l=m+s;r=m-s}
   if(C[1]){const pn=Math.max(-1,Math.min(1,(sv[1]-.5)*2)),z=(pn+1)*Math.PI/4;l*=Math.cos(z)*Math.SQRT2;r*=Math.sin(z)*Math.SQRT2}
   o0[i]=l;if(o1)o1[i]=r}
  return true}}
registerProcessor('al-ftms',FtMs)})();`;
function ftMsLoad(c){if(c._ftmsP)return c._ftmsP;if(!c.audioWorklet)return c._ftmsP=Promise.resolve(false);
  if(!FTMS.url)FTMS.url=URL.createObjectURL(new Blob([FTMS_WL],{type:'application/javascript'}));
  return c._ftmsP=c.audioWorklet.addModule(FTMS.url).catch(()=>c.audioWorklet.addModule('data:application/javascript;base64,'+btoa(unescape(encodeURIComponent(FTMS_WL))))).then(()=>{c._ftmsOK=1;return true}).catch(e=>{console.warn('multi shaper worklet',e);return false})}
if(typeof OfflineAudioContext!=='undefined'&&!OfflineAudioContext.prototype._ftms){const sr0=OfflineAudioContext.prototype.startRendering;OfflineAudioContext.prototype._ftms=1;
  OfflineAudioContext.prototype.startRendering=function(){const q=this._ftmsQ;if(q&&q.length){this._ftmsQ=null;const me=this,args=arguments;return Promise.resolve(this._ftmsP).then(()=>{for(const f of q){try{f()}catch(e){console.warn('multi shaper',e)}}return sr0.apply(me,args)})}return sr0.apply(this,arguments)}}
const ftMsP=(p,sr)=>{const ms=+p.soft||0,c=FTMS.TG.map(q=>p['on_'+q[0]]?ftMsPts(p,q[0]).map(z=>({x:+z.x,y:+z.y,c:+z.c||0})):null);
  return{c:c.some(Boolean)?c:null,cb:ftVsBeats(p),ph:(+p.phase||0)/100,d:clamp((p.depth??100)/100,0,1),sm:!!p.smooth,k:ms>0?1-Math.exp(-1/(ms*sr/1000)):1,q:+p.res||.7}};
function ftMsNode(c){const i=c.createGain(),out=c.createGain();i.connect(out);
  const off=typeof OfflineAudioContext!=='undefined'&&c instanceof OfflineAudioContext,a0=ftVsAnchor(c);
  const X={in:i,out,node:null,p:null,q:[],
    send(m){if(X.node)X.node.port.postMessage(m);else X.q.push(m)},
    set(p){X.p=p;X.send({p:ftMsP(p,c.sampleRate)})},
    resync(){X.send({tm:ftVsTm(),a:ftVsAnchor(c)})}};
  const mk=()=>{if(X.node||!c._ftmsOK)return;try{const P=X.p?ftMsP(X.p,c.sampleRate):null;
    const n=new AudioWorkletNode(c,'al-ftms',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[2],channelCount:2,channelCountMode:'explicit',processorOptions:{p:P,tm:ftVsTm(),a:off?a0:ftVsAnchor(c),q:off?[]:X.q.filter(m=>!m.p)}});
    X.q=[];try{i.disconnect(out)}catch(e){}i.connect(n);n.connect(out);X.node=n}catch(e){console.warn('multi shaper node',e)}};
  if(off){(c._ftmsQ=c._ftmsQ||[]).push(mk);ftMsLoad(c)}else ftMsLoad(c).then(mk);
  return X}
const ftMsPre=(cyc,o)=>Object.assign({cyc,depth:100,soft:2,phase:0,res:.8,smooth:true,snap:'16',tg:'flt',on_flt:false,on_pan:false,on_wid:false,on_crs:false,
  pts_flt:sp0([0,1,0,1,1,0]),pts_pan:sp0([0,.5,0,1,.5,0]),pts_wid:sp0([0,.5,0,1,.5,0]),pts_crs:sp0([0,0,0,1,0,0])},o||{});
function ftMsApply(f){try{const X=vizInst(f);if(X)X.set(f.p)}catch(e){}}
function ftMsEdit(f,fn){pushUndo();fn(f.p,ftMsPts(f.p));ftMsApply(f);changed(false)}
const ftMsDef=k=>k==='flt'?1:k==='crs'?0:.5;
ND('ftms',{name:'Multi Shaper',vw:560,grp:['Modulation','#3ecf8e'],desc:'Draw how the filter, pan, width and crush move over every bar, locked to the song',
  hint:'Pick a curve (Filter, Pan, Width or Crush) and drag the white dots; the yellow dots bend a segment. Tick the curves you want to hear.',
  logo:['#5cc8ff','#f5c84c','<path d="M4 30c6-22 10 10 16-8s10 14 20-6" stroke-width="2.4"/><path d="M4 38h36" stroke-width="1.6"/>','MSHAPE'],
  p:{depth:[0,100,100,'%'],soft:[0,50,2,'ms'],phase:[0,100,0,'%'],res:[.5,8,.8,'']},dial:['depth','soft','phase','res'],lab:{depth:'Depth',soft:'Smooth',phase:'Offset',res:'Resonance'},
  init:ftMsPre('1',{on_flt:true,pts_flt:sp0([0,.15,.4,.98,1,0,1,1,0])}),
  sel:[['cyc','Length',FTVS.CYC.map(q=>[q[0],q[1]])],['tg','Curve',FTMS.TG.map(q=>[q[0],q[1]])],['on_flt','Filter',null,'chk'],['on_pan','Pan',null,'chk'],['on_wid','Width',null,'chk'],['on_crs','Crush',null,'chk'],['snap','Snap',[['16','1/16'],['32','1/32'],['0','Off']]],['smooth','Smooth segments',null,'chk']],
  btn:[['add','Add point','Add a point in the widest gap of this curve'],['rem','Remove point','Remove the last point inside this curve'],['flip','Invert','Turn this curve upside down'],['rev','Reverse','Mirror this curve in time'],['dbl','Double','The same curve twice in one cycle'],['flat','Flat','A flat line: this curve changes nothing']],
  act:{add:f=>ftMsEdit(f,(p,P)=>{let bi=0,bw=0;for(let i=0;i<P.length-1;i++){const w=P[i+1].x-P[i].x;if(w>bw){bw=w;bi=i}}if(bw<=0)return;const x=P[bi].x+bw/2;P.splice(bi+1,0,{x,y:shEval(P,x,p.smooth),c:0})}),
    rem:f=>ftMsEdit(f,(p,P)=>{if(P.length>2)P.splice(P.length-2,1)}),flip:f=>ftMsEdit(f,(p,P)=>P.forEach(q=>q.y=1-q.y)),
    rev:f=>ftMsEdit(f,(p,P)=>{p['pts_'+p.tg]=P.slice().reverse().map((q,i,a)=>({x:+(1-q.x).toFixed(6),y:q.y,c:-(a[i+1]?a[i+1].c||0:0)}))}),
    dbl:f=>ftMsEdit(f,(p,P)=>{const o=[];for(let r=0;r<2;r++)P.forEach((q,i)=>{if(r&&!i)return;o.push({x:(q.x+r)/2,y:q.y,c:q.c||0})});p['pts_'+p.tg]=o}),
    flat:f=>ftMsEdit(f,p=>{const v=ftMsDef(p.tg);p['pts_'+p.tg]=[{x:0,y:v,c:0},{x:1,y:v,c:0}]})},
  pre:mergePre(
    PRS('Filter',[['fup','Sweep up, 1 bar',ftMsPre('1',{on_flt:true,pts_flt:sp0([0,.1,.4,.98,1,0,1,1,0])})],['fdn','Sweep down, 1 bar',ftMsPre('1',{on_flt:true,pts_flt:sp0([0,1,-.4,1,.1,0])})],
      ['fpump','Pumping filter, 1/4',ftMsPre('1/4',{on_flt:true,res:2,pts_flt:sp0([0,.2,.4,.7,1,0,1,1,0])})],['f2','Slow rise, 2 bars',ftMsPre('2',{on_flt:true,res:1.5,pts_flt:sp0([0,.05,.5,.98,1,0,1,.05,0])})]]),
    PRS('Pan and width',[['ping','Ping-pong, 1/4',ftMsPre('1/4',{on_pan:true,tg:'pan',smooth:false,pts_pan:sp0([0,0,0,.5,0,0,.5,1,0,1,1,0])})],['apan','Auto pan, 1 bar',ftMsPre('1',{on_pan:true,tg:'pan',pts_pan:sp0(shSine(1).flatMap(q=>[q.x,q.y,q.c]))})],
      ['wopen','Open up, 2 bars',ftMsPre('2',{on_wid:true,tg:'wid',pts_wid:sp0([0,.25,.4,1,.75,0,1,.75,0])})],['mono','Mono drop, every beat',ftMsPre('1/4',{on_wid:true,tg:'wid',pts_wid:sp0([0,0,0,.15,0,0,.15,.5,0,1,.5,0])})]]),
    PRS('Crush',[['clast','Crush the last beat',ftMsPre('1',{on_crs:true,tg:'crs',smooth:false,pts_crs:sp0([0,0,0,.75,0,0,.75,.7,0,1,.7,0])})],['cstut','Stutter crush, 1/8',ftMsPre('1/4',{on_crs:true,tg:'crs',smooth:false,pts_crs:sp0([0,0,0,.5,0,0,.5,.6,0,1,.6,0])})]]),
    PRS('Combined',[['build','Build, 2 bars: filter, width and crush',ftMsPre('2',{on_flt:true,on_wid:true,on_crs:true,pts_flt:sp0([0,.1,.4,.98,1,0,1,1,0]),pts_wid:sp0([0,.5,0,1,.9,0]),pts_crs:sp0([0,0,0,.85,0,0,1,.5,0])})]])),
  node:(c)=>ftMsNode(c),
  draw:(g,w,h,f)=>{const p=f.p,P=ftMsPts(p),L=lkT(),x0=8,x1=w-8,T=16,B=h-16,W=x1-x0,H=B-T,X0=x=>x0+x*W,Y0=v=>T+(1-v)*H,cb=ftVsBeats(p),K=ftMsK(p),col=K[2];vbg(g,w,h);
    const n16=Math.round(cb*4);for(let k=0;k<=n16;k++){const x=Math.round(X0(k/n16))+.5;g.strokeStyle=k%4===0?L.gMaj:L.gMin;g.lineWidth=1;g.beginPath();g.moveTo(x,T);g.lineTo(x,B);g.stroke()}
    for(let k=0;k<=4;k++){const y=Math.round(T+k/4*H)+.5;g.strokeStyle=k%2?L.gMin:L.gMid;g.beginPath();g.moveTo(x0,y);g.lineTo(x1,y);g.stroke()}
    const SS=Math.max(64,Math.min(600,Math.floor(W))),d=clamp((p.depth??100)/100,0,1);
    for(const o of FTMS.TG){if(o[0]===K[0]||!p['on_'+o[0]])continue;const Q=ftMsPts(p,o[0]);g.beginPath();for(let k=0;k<=SS;k++){const x=X0(k/SS),y=Y0(shEval(Q,k/SS,p.smooth));k?g.lineTo(x,y):g.moveTo(x,y)}g.strokeStyle=o[2];g.globalAlpha=.35;g.lineWidth=1;g.stroke();g.globalAlpha=1}
    const ey=x=>{const v=shEval(P,x,p.smooth),b=ftMsDef(K[0]);return b+(v-b)*d};
    g.beginPath();g.moveTo(X0(0),B);for(let k=0;k<=SS;k++)g.lineTo(X0(k/SS),Y0(ey(k/SS)));g.lineTo(X0(1),B);g.closePath();g.globalAlpha=p['on_'+K[0]]?.14:.05;g.fillStyle=col;g.fill();g.globalAlpha=1;
    g.beginPath();for(let k=0;k<=SS;k++){const x=X0(k/SS),y=Y0(ey(k/SS));k?g.lineTo(x,y):g.moveTo(x,y)}g.strokeStyle=col;g.globalAlpha=p['on_'+K[0]]?1:.45;g.lineWidth=1.6;g.stroke();g.globalAlpha=1;
    let ph=null;if(play.on&&ctx){let q=curDisp()/cb+(+p.phase||0)/100;ph=q-Math.floor(q)}
    if(ph!=null){const x=Math.round(X0(ph))+.5;g.strokeStyle='rgba(255,255,255,.55)';g.lineWidth=1;g.beginPath();g.moveTo(x,T);g.lineTo(x,B);g.stroke();g.fillStyle='#fff';g.beginPath();g.arc(x,Y0(ey(ph)),3.5,0,7);g.fill()}
    const cn=(FTVS.CYC.find(q=>q[0]===String(p.cyc))||FTVS.CYC[0])[1];txt(g,K[1].toUpperCase(),x0,T-5,col,9);txt(g,cn+' per cycle, from the bar line'+(p['on_'+K[0]]?'':' (switched off)'),x0+52,T-5,L.mut,9);
    txt(g,K[4],x0+12,T+10,L.mut,8);txt(g,K[3],x0+12,B-3,L.mut,8)},
  hnd:(p,w,h)=>{const x0=8,x1=w-8,T=16,B=h-16,W=x1-x0,H=B-T,P=ftMsPts(p),o=[],cb=ftVsBeats(p),sn=+p.snap||0,step=sn?(4/sn)/cb:0,snap=x=>step?Math.round(x/step)*step:x;
    P.forEach((q,i)=>{const first=i===0,last=i===P.length-1;o.push({x:x0+q.x*W,y:T+(1-q.y)*H,c:'#fff',l:'Point '+(i+1),v:Math.round(q.y*100)+'%',sm:P.length>24?1:0,drag:(x,y)=>{q.y=clamp(1-(y-T)/H,0,1);if(first)P[P.length-1].y=q.y;if(last)P[0].y=q.y;if(!first&&!last){const lo=P[i-1].x,hi=P[i+1].x;q.x=+clamp(snap((x-x0)/W),lo,hi).toFixed(6)}}});
      if(!last&&(P[i+1].x-q.x)>.02){const mx=(q.x+P[i+1].x)/2,my=shEval(P,mx,p.smooth);o.push({x:x0+mx*W,y:T+(1-my)*H,c:'#f5c84c',l:'Bend',v:(q.c||0).toFixed(2),sm:1,drag:(x,y,w2,h2,dy,p0)=>{const c0=(p0&&p0['pts_'+p.tg]&&p0['pts_'+p.tg][i]?p0['pts_'+p.tg][i].c:0)||0;q.c=clamp(c0+(dy||0)/60*(P[i+1].y>q.y?1:-1),-1,1)}})}});return o}});
{const _tb=ndTb;ndTb=function(f){let s=_tb.apply(this,arguments);try{if(f&&f.type==='ftms')s=s.replace('<label>Curve <','<label title="'+FTMS.TIP.tg+'">Curve <').replace('<label>Length <','<label title="'+FTVS.TIP.cyc+'">Length <').replace('<label>Snap <','<label title="'+FTVS.TIP.snap+'">Snap <')}catch(e){}return s}}
FT_HOOKS.multiShaper={type:'ftms',beats:ftVsBeats,targets:FTMS.TG.map(q=>q[0]),valueAt:(p,k,beat)=>{const q0=beat/ftVsBeats(p)+(+p.phase||0)/100,q=q0-Math.floor(q0),d=clamp((p.depth??100)/100,0,1),b=ftMsDef(k);return b+(shEval(ftMsPts(p,k),q,p.smooth)-b)*d}};
