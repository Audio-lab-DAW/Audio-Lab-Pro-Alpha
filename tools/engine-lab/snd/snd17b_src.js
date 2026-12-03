/* ==SND17b-js== FM6 (task SND-17b, lane L, N3): a six-operator FM instrument. Plain arithmetic (+ - * /, floor, sqrt, exp, sin, cos),
   a 4096-point sine table with linear reading, one worklet 'al-fm6' (the pooled voice engine of Vector FM: same messages), 16 voices.
   Hi-Fi runs every voice at twice the rate with the kit's halfband (less aliasing at high levels). */
const FM6ALG=[
 {n:'Stack',t:'One tall chain: 6 bends 5, 5 bends 4, and so on down to 1, which you hear. The classic harsh, rich FM',c:[0],m:[[1],[2],[3],[4],[5],[]]},
 {n:'Pairs',t:'Three separate pairs: 2 bends 1, 4 bends 3, 6 bends 5. You hear 1, 3 and 5. Good for electric pianos',c:[0,2,4],m:[[1],[],[3],[],[5],[]]},
 {n:'Two towers',t:'Two chains of three: 3 to 2 to 1 and 6 to 5 to 4. You hear 1 and 4. Good for brass and leads',c:[0,3],m:[[1],[2],[],[4],[5],[]]},
 {n:'Fan out',t:'Operator 6 bends all of 1 to 5 at once, and you hear all five. A dense, metallic family of tones',c:[0,1,2,3,4],m:[[5],[5],[5],[5],[5],[]]},
 {n:'Fan in',t:'Operators 2 to 6 all bend operator 1, which you hear. A bright, busy tone',c:[0],m:[[1,2,3,4,5],[],[],[],[],[]]},
 {n:'Organ',t:'No bending at all: six sine waves added together, like drawbars. Set each Level and Ratio',c:[0,1,2,3,4,5],m:[[],[],[],[],[],[]]},
 {n:'Bell',t:'Two voices: 3 bends 1, and 6 bends 5 bends 2, with 4 bending 3. You hear 1 and 2. Inharmonic and bell-like',c:[0,1],m:[[2],[4],[3],[],[5],[]]},
 {n:'Twin fans',t:'3 bends 1 and 2, and 6 bends 4 and 5. You hear 1, 2, 4 and 5. Wide, moving pads',c:[0,1,3,4],m:[[2],[2],[],[5],[5],[]]}];
FM6ALG.forEach(a=>{a.cr=[0,0,0,0,0,0];a.ci=[0,0,0,0,0,0];a.c.forEach((k,i)=>{a.cr[k]=1;a.ci[k]=i})});
/* the worklet: the function is turned into text and run in the audio thread. ALG is the table above. */
function sndFm6Proc(ALG){
 const TS=4096,TAU=6.283185307179586,LN2=.6931471805599453,CK=64,NV=16,SN=new Float64Array(TS+2);
 for(let i=0;i<=TS+1;i++)SN[i]=Math.sin(TAU*i/TS);
 class Fm6 extends AudioWorkletProcessor{
  constructor(o){super();this.pp=new Map();this.pend=[];this.vo=[];this.dead=0;this.cnt=0;this.live=0;this.pc=0;this.ln=0;this.ck=0;this.P=null;this.act=new Float32Array(6);
   this.port.onmessage=e=>this.apply(e.data);const po=(o&&o.processorOptions)||{};for(const d of(po.msgs||[]))this.apply(d)}
  apply(d){
   if(d.P){this.pp.set(d.id,d.P);if(this.pp.size>64){const k=this.pp.keys().next().value;this.pp.delete(k)}if(d.sw){this.P=d.P;for(const v of this.vo)v.P=d.P}}
   if(d.n)for(const q of d.n)this.pend.push(q);
   if(d.off){const tg=d.off[0];for(let k=this.pend.length-1;k>=0;k--)if(this.pend[k][5]===tg)this.pend.splice(k,1);for(const v of this.vo)if(v.tag===tg){v.fOff=0;if(d.off[1])v.kill=1}}
   if(d.x){this.pend.length=0;for(const v of this.vo)v.kill=1}
   if(d.live)this.live=1;if(d.die){this.dead=1;this.vo.length=0;this.pend.length=0}}
  start(q,off,f0){const P=this.pp.get(q[4]);if(!P)return;let act=0,old=null;
   for(const v of this.vo)if(!v.kill){act++;if(!old||v.born<old.born)old=v}
   if(act>=NV&&old)old.kill=1;
   if(!this.vo.length)this.ck=off;
   const A=()=>new Float64Array(6);
   this.P=P;this.vo.push({P:P,hz:q[2],vel:q[3],tag:q[5]||0,born:this.cnt++,off:off,go:0,fOff:f0+off+Math.round(q[1]*sampleRate),kill:0,kg:1,t:0,lv:0,done:0,
    ph:A(),inc:A(),y:A(),cL:A(),cR:A(),md:A(),dL:A(),dR:A(),dM:A(),f1:0,f2:0,hl:null,hr:null})}
  /* the settings of one voice for the next 64 samples: pitch of every operator, loudness of the heard ones, strength of the bending ones */
  ctl(v,fr,adv,first){const P=v.P,AL=ALG[P.alg],dt=CK/sampleRate,sr=sampleRate,held=fr<v.fOff&&!v.kill;let en;
   if(v.kill&&adv){v.kg-=.25;if(v.kg<=0){v.kg=0;v.done=1}}
   if(held){if(adv)v.t+=dt;en=v.t<P.att?v.t/P.att:v.t<P.att+P.dec?1-(1-P.sus)*(v.t-P.att)/P.dec:P.sus;v.lv=en}
   else{if(adv)v.lv*=Math.exp(-dt*5/P.rel);en=v.lv;if(en<1e-4){en=0;v.lv=0;v.done=1}}
   en*=v.kg;
   const ie=(1-P.ei+P.ei*en)*(1-P.vi+P.vi*v.vel),nc=AL.c.length,gn=v.vel*P.gain/Math.sqrt(nc),act=this.act;
   for(let k=0;k<6;k++){let f=v.hz*Math.exp((P.oc+P.t[k]/1200)*LN2)*P.r[k];if(f>sr*.45)f=sr*.45;v.inc[k]=f/sr;
    let tL=0,tR=0,tM=0;
    if(AL.cr[k]){const pn=nc>1?(AL.ci[k]/(nc-1)*2-1)*P.wd:0,x=(pn+1)*Math.PI/4,g=P.l[k]*en*gn;tL=g*Math.cos(x);tR=g*Math.sin(x);const a=P.l[k]*en;if(a>act[k])act[k]=a}
    else{tM=3*P.l[k]*P.l[k]*ie;const a=P.l[k]*P.l[k]*ie;if(a>act[k])act[k]=a}
    if(first){v.cL[k]=tL;v.cR[k]=tR;v.md[k]=tM;v.dL[k]=0;v.dR[k]=0;v.dM[k]=0}
    else{v.dL[k]=(tL-v.cL[k])/CK;v.dR[k]=(tR-v.cR[k])/CK;v.dM[k]=(tM-v.md[k])/CK}}}
  render(v,L,R,i0,n){const P=v.P,AL=ALG[P.alg],hq=P.hq?1:0,H=hq?2:1,ih=1/H,fb=P.fb,ph=v.ph,inc=v.inc,y=v.y,cL=v.cL,cR=v.cR,md=v.md,dL=v.dL,dR=v.dR,dM=v.dM,cr=AL.cr,M=AL.m;
   if(hq&&!v.hl){v.hl=new SNDK.Half(SNDK.HB2);v.hr=new SNDK.Half(SNDK.HB2)}
   let f1=v.f1,f2=v.f2;
   for(let j=0;j<n;j++){
    for(let k=0;k<6;k++){cL[k]+=dL[k];cR[k]+=dR[k];md[k]+=dM[k]}
    let al=0,ar=0,bl=0,br=0;
    for(let h=0;h<H;h++){let sl=0,sr=0;
     for(let k=5;k>=0;k--){let pm=0;const ms=M[k];for(let q=0;q<ms.length;q++){const s=ms[q];pm+=y[s]*md[s]}
      if(k===5&&fb>0)pm+=fb*(f1+f2)*.5;
      let p=ph[k]+pm;p-=Math.floor(p);const f=p*TS,ii=f|0,yy=SN[ii]+(SN[ii+1]-SN[ii])*(f-ii);y[k]=yy;
      let q2=ph[k]+inc[k]*ih;if(q2>=1)q2-=1;ph[k]=q2;
      if(cr[k]){sl+=yy*cL[k];sr+=yy*cR[k]}}
     f2=f1;f1=y[5];
     if(h){bl=sl;br=sr}else{al=sl;ar=sr}}
    if(hq){al=v.hl.down(al,bl);ar=v.hr.down(ar,br)}
    L[i0+j]+=al;R[i0+j]+=ar}
   v.f1=f1;v.f2=f2}
  process(ins,outs){const out=outs[0],L=out[0],R=out[1]||out[0],N=L.length,sr=sampleRate,f0=currentFrame,vo=this.vo;if(this.dead)return true;
   if(this.pend.length){const pd=this.pend;let due=null;for(let k=pd.length-1;k>=0;k--){const s0=Math.round(pd[k][0]*sr);if(s0<f0+N){(due||(due=[])).push([s0,pd[k]]);pd.splice(k,1)}}
    if(due){if(due.length>1)due.sort((a,b)=>a[0]-b[0]);for(const d of due)this.start(d[1],Math.max(0,Math.min(N-1,d[0]-f0)),f0)}}
   if(vo.length){let i=0;
    while(i<N){if(this.ck<=0){for(const v of vo)if(v.go)this.ctl(v,f0+i,1,0);this.ck=CK}
     let n=Math.min(N-i,this.ck);
     for(const v of vo)if(!v.go){if(v.off<=i){v.go=1;this.ctl(v,f0+i,0,1)}else if(v.off-i<n)n=v.off-i}
     for(let k=0;k<vo.length;k++)if(vo[k].go)this.render(vo[k],L,R,i,n);
     i+=n;this.ck-=n}
    for(let k=vo.length-1;k>=0;k--){const v=vo[k];v.off=0;if(v.done)vo.splice(k,1)}
    if(R===L)for(let i=0;i<N;i++)L[i]*=.5}
   if(this.live){this.pc+=N;if(this.pc>=sr/30){this.pc=0;let s=0;for(let k=0;k<6;k++)s+=this.act[k];if(s>0||this.ln){this.ln=s>0?1:0;this.port.postMessage({fm:Float32Array.from(this.act)})}this.act.fill(0)}}
   return true}}
 registerProcessor('al-fm6',Fm6)}
function sndFm6WL(){return '/* ===== AudioLab FM6 (task SND-17b) ===== */\n('+sndFm6Proc.toString()+')('+JSON.stringify(FM6ALG)+');\n'}
{const _w=sndWL;sndWL=function(){return _w()+sndFm6WL()}}
/* main thread */
const FM6S=new WeakMap(),FM6V=new WeakMap();
const FM6P={gain:[0,1,.6,'x%'],att:[.001,5,.005,'s',1],dec:[.005,8,.8,'s',1],sus:[0,1,.6,'x%'],rel:[.01,8,.3,'s',1],fb:[0,100,0,'%'],ei:[0,100,60,'%'],vi:[0,100,40,'%'],wd:[0,100,40,'%'],cpit:[-24,24,0,'st'],cfin:[-50,50,0,'ct']};
const FM6L={gain:'Gain',att:'Attack',dec:'Decay',sus:'Sustain',rel:'Release',fb:'Feedback',ei:'Env > Mod',vi:'Vel > Mod',wd:'Width',cpit:'Pitch',cfin:'Fine'};
const FM6TIP={gain:'The loudness of the whole instrument.',att:'How long the heard operators take to fade in. Short is a hit, long is a swell.',dec:'How long the sound takes to fall from its peak to the Sustain level.',
 sus:'The level held while you keep a key down. 0 makes every note die away by itself, like a bell or a pluck.',rel:'How long the sound rings after you let go of the key.',
 fb:'Operator 6 bends itself. Adds a bright, buzzy edge that grows from a soft saw towards noise. 0 is off. With Hi-Fi on the whole instrument also runs at twice the rate, so loud, bright settings are cleaner.',
 ei:'How much the bending operators follow the loudness. High: the sound is bright at the start and gets softer as it dies, like a struck bell or piano. 0: the tone stays the same.',
 vi:'How much a harder key press brightens the tone. 0: every key sounds the same.',wd:'How far apart the heard operators are placed in the stereo field.',cpit:'Moves every operator up or down in semitones.',cfin:'Fine tuning of the whole instrument in cents.'};
for(let k=1;k<=6;k++){FM6P['r'+k]=[.25,16,1,'rx',1];FM6P['l'+k]=[0,100,k===1?100:0,'%'];FM6P['t'+k]=[-50,50,0,'ct'];FM6L['r'+k]=FM6L['l'+k]=FM6L['t'+k]='Op '+k;
 FM6TIP['r'+k]='Pitch of operator '+k+' as a multiple of the note you play. 1 is the note itself, 2 an octave up, whole numbers sound in tune, numbers in between (3.5, 2.76) give bell-like, out-of-tune tones.';
 FM6TIP['l'+k]='Operator '+k+': how loud it is when it is heard, or how strongly it bends the operators it is joined to. The picture shows which: the bottom row is heard, the rows above bend the ones below.';
 FM6TIP['t'+k]='Detunes operator '+k+' in cents. A few cents make a slow, chorus-like shimmer.'}
const FM6TABS=[['l','Level'],['r','Ratio'],['t','Fine'],['s','Sound'],['e','Envelope']];
function fm6OK(I){return!!I&&I.preset==='fm6'}
function fm6Par(I,og){const g=k=>I[k]??FM6P[k][2],r=[],l=[],t=[];for(let k=1;k<=6;k++){r.push(g('r'+k));l.push(g('l'+k)/100);t.push(g('t'+k))}
 return{gain:g('gain')*(og||1)*.95,att:Math.max(.001,g('att')),dec:Math.max(.005,g('dec')),sus:g('sus'),rel:Math.max(.01,g('rel')),alg:clamp(Math.round(+I.alg||0),0,7),fb:g('fb')/100,ei:g('ei')/100,vi:g('vi')/100,wd:g('wd')/100,
  oc:g('cpit')/12+g('cfin')/1200,r,l,t,hq:sqHq(I)}}
function fm6SendP(st,I,c,noOg){const P=fm6Par(I,noOg||!I.og?1:Math.pow(10,I.og/20)),sig=JSON.stringify(P);if(sig!==st.sig){st.sig=sig;st.pid=st.nid++;pvSend(st,{P,id:st.pid,sw:c===ctx?1:0})}return st.pid}
function fm6Play(c,I,ch,p,w,dur,v,tag,noOg){const key=ch.triv?ch.dest:ch.in,st=pvState(c,key,'al-fm6',FM6S),id=fm6SendP(st,I,c,noOg);if(!id)return null;
 if(c===ctx){st.I=I;st.noOg=noOg;if(!st.hk){st.hk=1;pvSend(st,{live:1});const hook=n=>{if(st.node)st.node.port.onmessage=e=>{if(e.data&&e.data.fm)FM6V.set(st.I,{t:performance.now(),fm:e.data.fm})};else if(n<200)setTimeout(()=>hook(n+1),50)};hook(0)}}
 if(!st.nb){st.nb=[];if(c===ctx)queueMicrotask(()=>pvFlush(st))}st.nb.push([w,Math.max(.005,dur),440*Math.pow(2,(p-69)/12),Math.max(0,Math.min(1.5,v)),id,tag||0,p]);
 if(c===ctx){reg(c,st.stub||(st.stub={stop(){st.nb=null;pvSend(st,{x:1})},onended:null}));if(!ch.triv&&!st.tmo)st.tmo=setTimeout(()=>pvDrop(c,st),Math.max(0,(ch.end-c.currentTime)*1000)+20000)}
 hitMark(c,I,w,p,tag?.3:dur);return st}
function fm6Tail(I){I.r=Math.max(.05,(I.rel??FM6P.rel[2])*1.9)}
function fm6Push(I){fm6Tail(I);if(!ctx)return;const m=FM6S.get(ctx);if(!m)return;for(const st of m.values())if(st.I===I)fm6SendP(st,I,ctx,st.noOg)}
const FM6PRE={};
{const f6=(k,n,o)=>{const p={n,alg:o.alg||0};for(const q in o){if(q==='r'||q==='l'||q==='t')o[q].forEach((x,i)=>{p[q+(i+1)]=x});else if(q!=='alg')p[q]=o[q]}FM6PRE[k]=p};
 f6('init','Init',{alg:0,l:[100,0,0,0,0,0],att:.005,dec:.5,sus:.8,rel:.2,ei:0,gain:.6});
 f6('ep','Electric piano',{alg:1,r:[1,14,1,1,1,1],l:[90,30,70,42,26,18],t:[0,0,0,0,6,0],ei:85,att:.002,dec:2.4,sus:.05,rel:.5,wd:55,gain:.7});
 f6('tine','Tine piano',{alg:1,r:[1,7,1,2,1,1],l:[85,38,55,30,24,0],t:[0,0,5,0,-5,0],ei:100,att:.001,dec:1.4,sus:.05,rel:.5,wd:50,gain:.7});
 f6('bell','Glass bell',{alg:1,r:[1,3.51,2,1.41,3,5.4],l:[100,55,50,40,25,22],ei:100,att:.001,dec:4,sus:0,rel:3.5,wd:60,gain:.6});
 f6('tubular','Tower bell',{alg:6,r:[1,2.4,1.41,3.5,1,2.76],l:[100,55,60,40,35,45],ei:100,att:.001,dec:5,sus:0,rel:4,cpit:-12,gain:.6});
 f6('metal','Metal hit',{alg:3,r:[1,1.4,2.76,5.4,8.9,11.2],l:[70,60,50,40,35,70],ei:100,att:.001,dec:1.2,sus:0,rel:1,fb:25,gain:.45});
 f6('marimba','Marimba',{alg:1,r:[1,4,1,10,2,1],l:[100,34,35,22,15,0],ei:100,att:.001,dec:.5,sus:0,rel:.3,gain:.7});
 f6('clav','Clav',{alg:1,r:[1,3,1,5,2,2],l:[90,45,60,40,30,20],ei:100,att:.001,dec:.25,sus:.1,rel:.15,fb:30,gain:.65});
 f6('brass','Brass',{alg:2,r:[1,1,1,1,1,1],l:[100,55,30,80,45,25],t:[0,0,0,4,0,0],ei:60,att:.06,dec:.3,sus:.8,rel:.25,gain:.6});
 f6('lead','Soft lead',{alg:0,r:[1,1,2,1,1,1],l:[100,60,28,0,0,0],ei:30,att:.01,dec:.3,sus:.8,rel:.2,fb:20,wd:20,gain:.6});
 f6('psylead','Psy lead',{alg:0,r:[1,1,2,1,1,1],l:[100,70,45,18,0,0],ei:40,att:.003,dec:.3,sus:.75,rel:.12,fb:35,wd:20,gain:.6});
 f6('fmbass','FM bass',{alg:0,r:[1,1,1,1,1,1],l:[100,55,0,0,0,0],ei:70,att:.002,dec:.3,sus:.7,rel:.1,fb:15,cpit:-24,gain:.7});
 f6('slap','Slap bass',{alg:1,r:[1,1,1,7,1,1],l:[100,60,0,50,0,0],ei:100,att:.001,dec:.18,sus:.5,rel:.1,cpit:-24,fb:10,gain:.7});
 f6('organ','Drawbar organ',{alg:5,r:[.5,1,2,3,4,6],l:[70,100,70,45,35,25],ei:0,vi:0,att:.006,dec:.1,sus:1,rel:.08,wd:30,gain:.55});
 f6('glass','Glass pad',{alg:7,r:[1,1,1,2,2,2],l:[80,80,30,70,70,26],t:[-8,8,0,-3,3,0],ei:30,vi:20,att:.6,dec:1,sus:.85,rel:1.6,wd:85,gain:.55});
 f6('saw','Feedback saw',{alg:0,r:[1,1,1,1,1,1],l:[100,25,25,25,25,60],ei:0,att:.01,dec:.3,sus:.9,rel:.15,fb:60,wd:20,gain:.6});
 f6('riser','Metal riser',{alg:3,r:[1,1.4,2.76,5.4,8.9,3.7],l:[60,55,50,45,40,80],t:[0,3,-3,5,-5,0],ei:100,vi:0,att:2.5,dec:2,sus:1,rel:2,fb:45,wd:80,gain:.45});
}
const FM6SRC=Object.assign({},FM6PRE);
const fm6Params=k=>{const p={...(FM6PRE[k]||FM6PRE.init)};delete p.n;const d={alg:0,kf:true,ftab:'l'};for(const q in FM6P)d[q]=FM6P[q][2];const o=Object.assign(d,p);fm6Tail(o);return o};
/* the browser's preset list: group, tooltip, role flags */
function PS_FM6(h){const{meta,trim,reset,op}=h;
 const L=[['init','Init','One sine wave, Operator 1. Raise Operator 2 (Level tab) to hear FM start. Any key.','L'],['ep','Keys','A soft FM electric piano from three pairs. Chords from C3 to C5.','K'],['tine','Keys','A tine piano: a high modulator and a quick fade of the brightness. Chords from C3 to C5.','K'],
  ['marimba','Keys','A wooden mallet: short, hollow and bright at the start. C3 to C6.','P'],['clav','Keys','A plucky clavinet with a little feedback. C3 to C5.','P'],['organ','Keys','Six drawbars of pure sine waves. Chords from C3 to C5.','K'],
  ['bell','Bells','A glass bell from three pairs with out-of-tune ratios. C4 to C6.','K'],['tubular','Bells','A big tower bell, one octave down. C3 to C5.','K'],['metal','FX','A metallic hit with a long ring. Any key from C3.','F'],
  ['brass','Lead','FM brass: the brightness follows the loudness, 60 ms attack. C3 to C5.','L'],['lead','Lead','A soft, near pure lead with a touch of feedback. C4 to C6.','L'],['psylead','Psytrance','A resonant FM lead with feedback. C4 to C6.','pL'],
  ['fmbass','Bass','A clean FM bass, two octaves down. C3 to C4.','BX'],['slap','Bass','A slap bass with a click from a 7 times operator. C3 to C4.','BX'],
  ['glass','Pad','A wide pad from two fans, slightly detuned. Chords from C3 to C5.','D'],['saw','Pad','A saw-like tone made by feedback alone. C3 to C5.','D'],['riser','FX','A metallic noise that rises over 2.5 s: hold a note for a build-up.','F']];
 reset(FM6PRE);
 for(const[k,g,t,f] of L){const p=FM6SRC[k];if(!p)continue;const q=Object.assign({},p);if(k!=='init')q.gain=Math.min(1,trim('fm6',k,q.gain??.6));FM6PRE[k]=q;meta('fm6',k,g,t,op(f))}}
/* the picture: the six operators laid out by the algorithm. Heard ones sit in the bottom row, the ones that bend them above. */
const fm6Col=k=>'hsl('+((252+k*43)%360)+',90%,70%)';
function fm6Lay(AL,w,h){const dep=[0,0,0,0,0,0];for(let k=0;k<6;k++){if(AL.cr[k])continue;let d=0;for(let j=0;j<k;j++)if(AL.m[j].includes(k))d=Math.max(d,dep[j]);dep[k]=d+1}
 const R=Math.max(...dep)+1,bw=Math.min(66,Math.max(34,(w-24)/6.6)),bh=Math.min(46,Math.max(24,(h-40)/(R+.5)-10)),x0=bw/2+12,x1=w-bw/2-12,pos=[];
 const rows=[];for(let d=0;d<R;d++)rows.push([]);for(let k=0;k<6;k++)rows[dep[k]].push(k);
 const car=rows[0],xs=[];car.forEach((k,i)=>{xs[k]=car.length>1?x0+(x1-x0)*i/(car.length-1):(x0+x1)/2});
 for(let d=1;d<R;d++){for(const k of rows[d]){const dst=[];for(let j=0;j<k;j++)if(AL.m[j].includes(k))dst.push(xs[j]);xs[k]=dst.length?dst.reduce((a,b)=>a+b,0)/dst.length:(x0+x1)/2}
  const r=rows[d].slice().sort((a,b)=>xs[a]-xs[b]);for(let i=1;i<r.length;i++)if(xs[r[i]]<xs[r[i-1]]+bw+8)xs[r[i]]=xs[r[i-1]]+bw+8;
  const ov=xs[r[r.length-1]]-x1;if(ov>0)for(const k of r)xs[k]-=ov}
 const top=28,bot=h-bh/2-26;for(let k=0;k<6;k++)pos[k]={x:xs[k],y:R>1?bot-(bot-top-bh/2)*dep[k]/(R-1):(top+bot)/2+4};
 return{pos,bw,bh,dep,R}}
function fm6Draw(g,w,h,I,tm,act,age,hit){const P=fm6Par(I,1),AL=FM6ALG[P.alg],lv=FM6V.get(I),live=!!lv&&performance.now()-lv.t<450,a=live?lv.fm:null,thumb=w<400||(typeof IBCTX!=='undefined'&&IBCTX);
 g.fillStyle='#05050c';g.fillRect(0,0,w,h);
 const Y=fm6Lay(AL,w,h),pos=Y.pos,bw=Y.bw,bh=Y.bh;
 g.lineWidth=1.4;
 for(let j=0;j<6;j++)for(const s of AL.m[j]){const A=pos[s],B=pos[j];g.strokeStyle=fm6Col(s);g.globalAlpha=.3+.5*(a?Math.min(1,a[s]*1.5):P.l[s]);g.beginPath();g.moveTo(A.x,A.y+bh/2);g.lineTo(B.x,B.y-bh/2);g.stroke()
  g.fillStyle=fm6Col(s);g.beginPath();g.moveTo(B.x,B.y-bh/2);g.lineTo(B.x-3.5,B.y-bh/2-6);g.lineTo(B.x+3.5,B.y-bh/2-6);g.fill()}
 const oy=h-18;g.globalAlpha=.25;g.fillStyle='#fff';g.fillRect(10,oy,w-20,1);
 for(const k of AL.c){g.globalAlpha=.4;g.strokeStyle=fm6Col(k);g.beginPath();g.moveTo(pos[k].x,pos[k].y+bh/2);g.lineTo(pos[k].x,oy);g.stroke()}
 g.globalAlpha=1;
 for(let k=0;k<6;k++){const {x,y}=pos[k],c=AL.cr[k],act2=a?Math.min(1,a[k]*1.4):P.l[k],col=fm6Col(k);
  g.fillStyle='rgba(255,255,255,.04)';g.strokeStyle=col;g.globalAlpha=.35+.65*(a?.25+.75*act2:.7);g.lineWidth=c?2:1.2;g.beginPath();g.roundRect(x-bw/2,y-bh/2,bw,bh,6);g.fill();g.stroke();
  g.globalAlpha=.2+.45*(a?act2:P.l[k]);g.fillStyle=col;g.beginPath();g.roundRect(x-bw/2+2,y+bh/2-5,Math.max(2,(bw-4)*P.l[k]),3,1.5);g.fill();g.globalAlpha=1;
  if(a){g.globalAlpha=.08+.3*act2;g.fillStyle=col;g.beginPath();g.roundRect(x-bw/2,y-bh/2,bw,bh,6);g.fill();g.globalAlpha=1}
  g.fillStyle='#fff';g.textAlign='center';g.font='600 '+(thumb?11:13)+'px Inter,system-ui,sans-serif';g.fillText(String(k+1),x,y-(bh>30?1:-3));
  if(bh>30){g.fillStyle='rgba(255,255,255,.6)';g.font='500 '+(thumb?9:10)+'px Inter,system-ui,sans-serif';g.fillText('x'+(+P.r[k].toFixed(2)),x,y+11)}
  if(k===5&&P.fb>0){g.strokeStyle=col;g.globalAlpha=.4+.5*P.fb;g.lineWidth=1.3;g.beginPath();g.arc(x+bw/2,y-bh/4,5+4*P.fb,-1.2,2.3);g.stroke();g.globalAlpha=1}}
 g.textAlign='left';g.fillStyle='rgba(255,255,255,.55)';g.font='500 11px Inter,system-ui,sans-serif';
 if(!thumb){g.fillText(AL.n,12,16);g.fillText(live?'Out':'Out. Preview: play a note to see the operators light up',12,h-4)}
 g.textAlign='start'}
function fm6Dev(t,I,kn){const thumb=typeof IBCTX!=='undefined'&&IBCTX,open=I.kOpen!==false,tab=I.ftab||'l',
  K=k=>ctl('kn','fx:f6:'+k,FM6L[k],specD(FM6P[k]),()=>I[k]??FM6P[k][2],v=>{I[k]=v;fm6Push(I);changed(false)}),
  sg=(k,cur,opts,tip)=>`<div class="seg" title="${esc(tip)}">${opts.map(([v,l])=>`<button data-f6b="${k}:${v}"${String(cur)===String(v)?' class="on"':''}>${l}</button>`).join('')}</div>`,
  six=p=>[1,2,3,4,5,6].map(k=>K(p+k)).join('');
 if(thumb)return instShell(t,I,'FM6',`<canvas class="ivz" data-k="fm6_main" style="width:560px;height:150px;border-radius:7px;display:block"></canvas>`,'emth');
 let body='';
 if(open){const tabs=sg('tab',tab,FM6TABS,'Choose what the knobs below show: the Level, Ratio or Fine tuning of the six operators, the Sound, or the Envelope'),
   alg=I.alg|0,sel=`<select data-f6s="alg" title="${esc('Algorithm: which operators bend which. '+FM6ALG[alg].t)}" aria-label="Algorithm">${FM6ALG.map((a,i)=>`<option value="${i}"${i===alg?' selected':''}>${esc((i+1)+' '+a.n)}</option>`).join('')}</select>`;
  let row;if(tab==='l'||tab==='r'||tab==='t')row=`<div class="emk vgk">${six(tab)}</div>`;
  else if(tab==='s')row=`<div class="emr"><span class="eml">Algorithm</span>${sel}</div><div class="emk vgk">${['fb','ei','vi','wd','gain'].map(K).join('')}</div>`;
  else row=`<div class="emk vgk">${['att','dec','sus','rel','cpit','cfin'].map(K).join('')}</div>`;
  body=`<div class="pzks emc"><div class="emr emtabs">${tabs}</div>${row}</div>`}
 return instShell(t,I,'FM6',`<canvas class="ivz" data-k="fm6_main" title="The six operators. The bottom row is what you hear, the rows above bend the ones below them. A bar under each box shows its Level, a number its Ratio. The boxes light up while you play."></canvas>${body}`,'emd vgd vfd pbx')}
function fm6Init(){PRESETS.fm6={name:'FM6',cat:'Synths',desc:'A six-operator FM synth. Six sine waves that bend each other in eight arrangements: electric pianos, bells, brass, bass and pads',...fm6Params('init'),ipk:'init'};IPRE.fm6=[FM6PRE,fm6Params];
 LOGO.fm6=['#7ad9ff','#a98bff','<rect x="9" y="7" width="12" height="9" rx="2.5" stroke-width="2"/><rect x="27" y="7" width="12" height="9" rx="2.5" stroke-width="2"/><rect x="18" y="32" width="12" height="9" rx="2.5" stroke-width="2"/><path d="M15 16v6q0 3 5 5l4 3M33 16v6q0 3-5 5l-4 3" stroke-width="1.5"/>','FM6'];
 PZDEV.fm6=fm6Dev;PL2.fm6_main=fm6Draw;IHIDE.add('fm6');
 try{const gB=IBG.find(g=>g[2].includes('wtab'));if(gB&&!gB[2].includes('fm6'))gB[2].splice(gB[2].indexOf('vfm')+1||gB[2].indexOf('wtab')+1,0,'fm6');IBWIDE.add('fm6');PHAUTO.fm6='chords'}catch(e){console.error('AudioLab fm6 browser',e)}
 {const _s=synth0;synth0=function(c,I,dest,p,w,dur,v){if(fm6OK(I)){if(c===ctx||c._wl){if(PVCH&&!CAPTS)fm6Play(c,I,PVCH,p,w,dur,v);else fm6Play(c,I,{triv:false,dest,in:dest,end:w+dur+9},p,w,dur,v,0,1)}return}return _s(c,I,dest,p,w,dur,v)}}
 {const _v=voiceOn;voiceOn=function(t,p,v){if(t&&fm6OK(t.inst)){ensureCtx();if(ctx.state!=='running')ctx.resume();let N=NODES.get(t.id);if(!N){syncGraph();N=NODES.get(t.id)}if(!N)return null;
   const tag=PVTAG++,st=fm6Play(ctx,t.inst,{triv:true,dest:N.in,in:N.in,end:0},p,ctx.currentTime+.002,3600,v||.85,tag);if(!st)return null;pvFlush(st);return{off(fast){pvSend(st,{off:[tag,fast?1:0]})}}}return _v.apply(this,arguments)}}
 if(typeof OfflineAudioContext!=='undefined'&&!OfflineAudioContext.prototype._fm6){const sr0=OfflineAudioContext.prototype.startRendering;OfflineAudioContext.prototype.startRendering=function(){const m=FM6S.get(this);if(m)for(const st of m.values())st.fin&&st.fin();return sr0.apply(this,arguments)};OfflineAudioContext.prototype._fm6=1}
 const cur=()=>{const t=curT();return t&&t.inst&&t.inst.preset==='fm6'?t:null};
 fxin.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('[data-f6b]');if(!b)return;const t=cur();if(!t)return;const I=t.inst,[k,v]=b.dataset.f6b.split(':');if(k==='tab'){I.ftab=v;renderFx()}});
 fxin.addEventListener('change',e=>{const s=e.target.closest&&e.target.closest('select[data-f6s]');if(!s)return;const t=cur();if(!t)return;const I=t.inst;pushUndo();I[s.dataset.f6s]=+s.value;fm6Push(I);changed(false);renderFx()},true);
 {const _rf=renderFx;renderFx=function(){const r=_rf.apply(this,arguments);try{for(const el of fxin.querySelectorAll('[data-c^="fx:f6:"]')){const k=el.dataset.c.slice(6);if(FM6TIP[k])el.title=FM6L[k]+': '+FM6TIP[k]+' Drag to change, double-click to reset.'}}catch(e){}return r}}}
/* ==/SND17b-js== */
