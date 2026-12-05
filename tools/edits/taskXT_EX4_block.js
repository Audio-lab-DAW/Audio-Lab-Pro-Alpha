/* ===================== USER DEVICES: FRAME, MY DEVICES, PRESETS (v0.685, task XT-EX4) =====================
   A device file checked by EX3 (xtDvCheck) becomes a device of its own type 'xu_<id>' in the same display-first frame as the built-in devices:
   sideways title, a host-drawn display (spectrum or scope), the dock knobs of the file's layout, a preset list, buttons Test / Save file / Reset safety.
   It lives in "My devices" (device browser and the add menu); the library is kept in this browser (localStorage 'audiolab-xtu') and every device placed on
   a track also carries its file (fx.xd), so the project reopens on a computer that does not have it. The sound ALWAYS goes through the safety stage (EX5):
   the only way to build it here is XT_HOOKS.devices.buildSafe. Offline renders wait for the build, so a bounce equals the live sound.
   Commands device.import, device.new. XT_HOOKS.userDevices. Nothing runs per frame while idle (the display draws only when the device frame draws). */
const XTU={KEY:'audiolab-xtu',GRP:'My devices',COL:'#b583ff',lib:[],dev:{},src:{}};
const xtuTypeOf=d=>'xu_'+d.id.replace(/[^a-z0-9]/g,'_');
function xtuLoad(){try{const a=JSON.parse(localStorage.getItem(XTU.KEY)||'[]');XTU.lib=Array.isArray(a)?a.filter(x=>x&&x.o&&typeof x.o==='object').slice(0,64):[]}catch(e){XTU.lib=[]}}
function xtuStore(){try{localStorage.setItem(XTU.KEY,JSON.stringify(XTU.lib))}catch(e){}}
const xtuVals=(d,p)=>xtDvVals(d,p);
function xtuNode(c,type){const d=XTU.dev[type],i=c.createGain(),o=c.createGain(),X={in:i,out:o,an:null,dv:null,st:null,why:'',p:null,
    set(p){X.p=p;if(X.dv)X.dv.set(xtuVals(d,p),false)},resync(){}};
  const off=typeof OfflineAudioContext!=='undefined'&&c instanceof OfflineAudioContext;
  const pr=XT_HOOKS.devices.buildSafe(c,d,xtuVals(d,null),st=>{X.st=st}).then(r=>{if(!r.ok){X.why=r.why;return}
    X.dv=r;X.an=r.analyser;i.connect(r.in);r.out.connect(o);r.set(xtuVals(d,X.p),true)}).catch(e=>{X.why='This device could not be built.'});
  if(off)(c._xtuQ=c._xtuQ||[]).push(pr);
  return X}
if(typeof OfflineAudioContext!=='undefined'&&!OfflineAudioContext.prototype._xtu){const sr0=OfflineAudioContext.prototype.startRendering;OfflineAudioContext.prototype._xtu=1;
  OfflineAudioContext.prototype.startRendering=function(){const q=this._xtuQ,a=arguments,me=this;if(q&&q.length){this._xtuQ=null;return Promise.all(q).then(()=>sr0.apply(me,a))}return sr0.apply(this,arguments)}}
function xtuDraw(g,w,h,f){const d=XTU.dev[f.type],L=lkT();vbg(g,w,h);if(!d){txt(g,'Device file missing',10,20,L.mut,10);return}
  const X=vizInst(f);txt(g,d.name.toUpperCase(),10,14,XTU.COL,9);
  if(!X||!X.an){txt(g,X&&X.why?X.why:'Play the song to see the sound',w/2,h/2,L.mut,10,'center');return}
  if(d.display.type==='scope'){const B=xtuDraw.b||(xtuDraw.b=new Float32Array(2048));X.an.getFloatTimeDomainData(B);g.strokeStyle='rgba(181,131,255,.9)';g.lineWidth=1.4;g.beginPath();
    for(let k=0;k<w;k++){const v=B[Math.floor(k/w*1024)];const y=h/2-clamp(v,-1,1)*(h/2-6);k?g.lineTo(k,y):g.moveTo(k,y)}g.stroke()}
  else spectrum(g,w,h,X.an,'rgba(181,131,255,.2)',10);
  if(X.st&&X.st.held)txt(g,'Muted until you press Reset safety',w-8,14,'#ff7a59',9,'right');
  else if(X.st&&X.st.muted)txt(g,'The safety stage muted this device',w-8,14,'#ff7a59',9,'right');
  else if(X.st&&X.st.gr<.9)txt(g,'Safety limiter '+(20*Math.log10(X.st.gr)).toFixed(1)+' dB',w-8,14,L.mut,9,'right')}
function xtuFile(d,o){const s=JSON.stringify(o,null,2),b=new Blob([s],{type:'application/json'}),a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=(d.name.replace(/[^A-Za-z0-9 _-]/g,'').trim()||'device')+'.audiolabdevice';document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},500)}
function xtuReg(d,o){const type=xtuTypeOf(d),p={},lab={};
  for(const q of d.params){p[q.id]=q.curve==='log'?[q.min,q.max,q.default,q.unit,1]:[q.min,q.max,q.default,q.unit];lab[q.id]=q.name}
  const dflt=xtuVals(d,null),pre={};
  pre.default=['Presets|Default',Object.assign({},dflt)];
  for(const[k,v]of Object.entries(d.presets||{}))pre['p_'+k]=['Presets|'+v[0],Object.assign({},dflt,xtuVals(d,v[1]))];
  XTU.dev[type]=d;XTU.src[type]=o;
  FXDEF[type]={name:d.name,viz:1,p,dial:d.layout.dock.slice(0,8),vw:420,lab,xtu:1};FXPRE[type]=pre;
  NDN[type]=xtuNode;VIZX[type]=xtuDraw;vizHelp[type]='The display shows the sound of this device. Every sound passes the safety limiter.';
  FXDESC[type]=(d.author?'By '+d.author+'. ':'')+'A device from a file (version '+d.version+')';
  LOGO[type]=[XTU.COL,'#4cc9f0','<path d="M6 30c5-14 9-14 14 0s9 14 14 0" stroke-width="2.2" fill="none"/>','MINE'];
  FXBTN[type]=[['tst','Test','Run a short test sound through this device and say what it did'],['sav','Save file','Save this device as a .audiolabdevice file'],['rst','Reset safety','Let the device sound again after the safety stage muted it']];
  NACT[type]={tst:f=>{xtSgTest(d,xtuVals(d,f.p)).then(r=>toast(r.sentence))},sav:f=>xtuFile(d,o),rst:f=>{const X=vizInst(f);if(X&&X.dv)X.dv.reset();toast('Safety stage reset')}};
  let g=FBG.find(x=>x[0]===XTU.GRP);if(!g){g=[XTU.GRP,XTU.COL,[]];FBG.push(g)}if(!g[2].includes(type))g[2].push(type);
  let c=FXCAT.find(x=>x[0]===XTU.GRP);if(!c){c=[XTU.GRP,[]];FXCAT.push(c)}if(!c[1].includes(type))c[1].push(type);
  return type}
function xtuAdd(text,quiet){const r=XT_HOOKS.devices.read(text);if(!r.d||r.errs.length){toast(r.errs[0]||'This file is not a device.');return null}
  let o;try{o=JSON.parse(String(text))}catch(e){return null}
  const type=xtuReg(r.d,o),i=XTU.lib.findIndex(x=>x.o&&String(x.o.id||'').toLowerCase().replace(/[^a-z0-9._-]/g,'-').slice(0,60)===r.d.id);
  const e={o,at:Date.now()};if(i>=0)XTU.lib[i]=e;else XTU.lib.push(e);xtuStore();
  toast('"'+r.d.name+'" is in My devices'+(r.warns.length&&!quiet?' ('+r.warns[0]+')':''));try{if(typeof renderFx==='function')renderFx()}catch(x){}return type}
function xtuImport(){const i=document.createElement('input');i.type='file';i.accept='.audiolabdevice,.json,application/json';i.onchange=()=>{const f=i.files&&i.files[0];if(f)f.text().then(xtuAdd)};i.click()}
const XTU_STARTER={format:'audiolab.device',formatVersion:1,id:'user.warm-echo',name:'Warm echo',kind:'effect',author:'',version:'1.0.0',
  params:[{id:'time',name:'Time',min:40,max:1200,default:330,unit:'ms',curve:'log'},{id:'feedback',name:'Feedback',min:0,max:90,default:48,unit:'%'}],
  blocks:[{id:'d',type:'delay',time:'$time / 1000'},{id:'fb',type:'gain',gain:'$feedback / 100'}],wires:[['in','d'],['d','fb'],['fb','d'],['d','out'],['in','out']],
  display:{type:'spectrum'},layout:{style:'dock',dock:['time','feedback'],more:[]},presets:{slap:['Slapback',{time:95,feedback:10}]}};
function xtuNew(){let o=JSON.parse(JSON.stringify(XTU_STARTER)),n=1;while(XTU.lib.some(x=>x.o&&x.o.id===o.id)){n++;o.id='user.warm-echo-'+n;o.name='Warm echo '+n}return xtuAdd(JSON.stringify(o),true)}
/* a project keeps each user device's file with the device; a device missing from this browser's library is rebuilt from it */
function xtuHeal(St){try{const T=(St&&St.tracks||[]).concat(St&&St.mfx?[{fx:St.mfx}]:[],St&&St.returns?St.returns:[]);let n=0;
  for(const t of T)for(const f of(t&&t.fx)||[]){if(!f||!f.xd||FXDEF[f.type])continue;const r=XT_HOOKS.devices.check(f.xd);if(r.d&&!r.errs.length&&xtuTypeOf(r.d)===f.type){xtuReg(r.d,f.xd);n++}}
  return n}catch(e){return 0}}
{const _mk=mkFx;mkFx=function(type){const f=_mk.apply(this,arguments);if(f&&XTU.src[type])f.xd=JSON.parse(JSON.stringify(XTU.src[type]));return f}}
try{const _ch=changed;changed=function(){try{xtuHeal(S)}catch(e){}return _ch.apply(this,arguments)}}catch(e){}
xtuLoad();for(const e of XTU.lib){try{const r=XT_HOOKS.devices.check(e.o);if(r.d&&!r.errs.length)xtuReg(r.d,e.o)}catch(x){}}
xtuHeal(S);
try{SCA.push({id:'device.import',g:'view',l:'Add a device from a file',d:'',ic:'M3 6h5l2 2h7v8H3z',run:()=>{xtuImport();return true}});SCM.set('device.import',SCA[SCA.length-1]);
  SCA.push({id:'device.new',g:'view',l:'New device in My devices',d:'',ic:'M10 4v12M4 10h12',run:()=>{xtuNew();return true}});SCM.set('device.new',SCA[SCA.length-1])}catch(e){}
XT_HOOKS.userDevices={add:xtuAdd,import:xtuImport,newDevice:xtuNew,heal:xtuHeal,types:()=>Object.keys(XTU.dev),lib:()=>XTU.lib.slice(),draw:xtuDraw};
