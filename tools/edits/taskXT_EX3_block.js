/* ===================== DEVICE FILES: FORMAT, CHECKER, BUILDER (v0.670, task XT-EX3) =====================
   A device file (.audiolabdevice, JSON, docs/extensions-plan.md stage 2) is read as DATA by xtDvCheck: ids, counts, ranges and feedback loops are
   checked, a formula such as "$time / 1000" is parsed and walked by our own small evaluator (never eval, never new Function), unknown keys are
   ignored and listed, a newer format is refused. xtDvBuild(ctx, d, vals) makes the audio graph from a checked description and returns
   {in, out, userIn, userOut, analyser, set(vals, now), bypass(b), dispose()}; ctx may be a live AudioContext or an OfflineAudioContext, the graph is the
   same and deterministic (no random numbers), so a bounce equals the live sound. NOTHING calls it yet: no user device is placed on a track before the
   safety stage (EX5) and the frame (EX4) exist. Hook XT_HOOKS.devices. */
const XT_DV={MAXP:16,MAXB:24,MAXW:64,FM:1,
  BLK:{gain:{gain:[0,4,1]},delay:{time:[0,2,.25]},filter:{freq:[20,20000,1000],q:[.1,20,.7],gain:[-24,24,0]},drive:{amount:[0,100,30]},pan:{pan:[-1,1,0]},comp:{threshold:[-60,0,-20],ratio:[1,20,4],attack:[.001,.5,.01],release:[.01,1,.15]},reverb:{size:[.2,6,2]},lfo:{rate:[.01,20,1],depth:[0,20000,1]}},
  MODES:['lowpass','highpass','bandpass','notch','peaking','lowshelf','highshelf','allpass'],SHAPES:['sine','triangle','square','sawtooth'],
  DISP:['spectrum','scope'],TARGET:{gain:['gain'],delay:['time'],filter:['freq','q','gain'],pan:['pan']}};
const XT_DVFN={sin:[1,Math.sin],cos:[1,Math.cos],tan:[1,Math.tan],tanh:[1,Math.tanh],atan:[1,Math.atan],abs:[1,Math.abs],sqrt:[1,Math.sqrt],exp:[1,Math.exp],log:[1,Math.log],floor:[1,Math.floor],ceil:[1,Math.ceil],round:[1,Math.round],sign:[1,Math.sign],
  min:[2,Math.min],max:[2,Math.max],pow:[2,Math.pow],clamp:[3,(x,a,b)=>x<a?a:x>b?b:x],blend:[3,(a,b,t)=>a+(b-a)*t],db:[1,x=>Math.pow(10,x/20)]};
function xtDvLex(src){const out=[];let i=0;const n=src.length;if(n>200)throw{msg:'a formula can have at most 200 characters'};
  while(i<n){const ch=src[i];if(ch===' '||ch==='\t'||ch==='\n'||ch==='\r'){i++;continue}
    let m;if((m=/^(\d+\.?\d*(?:e[-+]?\d+)?|\.\d+)/i.exec(src.slice(i,i+32)))){out.push({t:'num',v:parseFloat(m[1])});i+=m[1].length;continue}
    if((m=/^\$?[A-Za-z_]\w*/.exec(src.slice(i,i+64)))){out.push({t:'id',v:m[0].replace(/^\$/,'')});i+=m[0].length;continue}
    const two=src.slice(i,i+2);if(['<=','>=','==','!=','&&','||'].includes(two)){out.push({t:two});i+=2;continue}
    if('+-*/%<>!(),'.includes(ch)){out.push({t:ch});i++;continue}
    throw{msg:'unexpected character "'+ch+'"'}}
  out.push({t:'end'});return out}
function xtDvParse(toks){let p=0,depth=0;const peek=()=>toks[p],next=()=>toks[p++],is=t=>toks[p].t===t,
    eat=t=>{if(!is(t)){const k=toks[p];throw{msg:'expected "'+t+'" but found '+(k.t==='end'?'the end':'"'+(k.v!==undefined?k.v:k.t)+'"')}}return next()};
  const bin=(sub,ops)=>()=>{let a=sub();while(ops.includes(peek().t)){const op=next().t;a={t:'bin',op,a,b:sub()}}return a};
  const prim=()=>{if(++depth>40)throw{msg:'the formula is nested too deeply'};const k=next();let r;
    if(k.t==='num')r={t:'num',v:k.v};else if(k.t==='('){r=expr();eat(')')}
    else if(k.t==='id'){if(is('(')){next();const args=[];if(!is(')'))do args.push(expr());while(is(',')&&next());eat(')');r={t:'call',n:k.v,args}}else r={t:'id',n:k.v}}
    else throw{msg:'unexpected '+(k.t==='end'?'end of the formula':'"'+k.t+'"')};depth--;return r};
  const un=()=>{if(is('-')){next();return{t:'un',op:'-',a:un()}}if(is('!')){next();return{t:'un',op:'!',a:un()}}return prim()};
  const mul=bin(un,['*','/','%']),add=bin(mul,['+','-']),cmp=bin(add,['<','>','<=','>=','==','!=']),and=bin(cmp,['&&']),expr=bin(and,['||']);
  return{peek,is,expr}}
/* "$time / 1000" -> function(values) -> number. Walks the tree; names must be knobs of the device. */
function xtDvExpr(src,names){const P=xtDvParse(xtDvLex(String(src)));const ast=P.expr();if(!P.is('end'))throw{msg:'unexpected "'+(P.peek().v!==undefined?P.peek().v:P.peek().t)+'"'};
  const chk=a=>{if(a.t==='id'){if(a.n!=='pi'&&!names.includes(a.n))throw{msg:'unknown knob "$'+a.n+'"'}}
    else if(a.t==='call'){const f=XT_DVFN[a.n];if(!f)throw{msg:'unknown function '+a.n+'()'};if(a.args.length!==f[0])throw{msg:a.n+'() takes '+f[0]+' value'+(f[0]===1?'':'s')};a.args.forEach(chk)}
    else{a.a&&chk(a.a);a.b&&chk(a.b)}};chk(ast);
  const ev=(a,v)=>{switch(a.t){case'num':return a.v;case'id':return a.n==='pi'?Math.PI:v[a.n];case'un':return a.op==='-'?-ev(a.a,v):(ev(a.a,v)===0?1:0);
      case'call':return XT_DVFN[a.n][1](...a.args.map(x=>ev(x,v)));
      case'bin':{const x=ev(a.a,v),y=ev(a.b,v);switch(a.op){case'+':return x+y;case'-':return x-y;case'*':return x*y;case'/':return x/y;case'%':return x%y;case'<':return+(x<y);case'>':return+(x>y);
        case'<=':return+(x<=y);case'>=':return+(x>=y);case'==':return+(x===y);case'!=':return+(x!==y);case'&&':return+(x!==0&&y!==0);default:return+(x!==0||y!==0)}}}};
  return v=>ev(ast,v)}
/* the checker: returns {d, errs, warns}. errs = the device is not built; warns = built, with a correction. d is the clean description. */
function xtDvCheck(o){const E=[],W=[];if(!o||typeof o!=='object'||Array.isArray(o))return{d:null,errs:['The file must be one object in curly brackets.'],warns:W};
  if(o.format!=='audiolab.device')E.push('"format" must be "audiolab.device".');
  if(typeof o.formatVersion==='number'&&o.formatVersion>XT_DV.FM)E.push('This file is from a newer Fortuan 4:2:1 (format '+o.formatVersion+'); this version reads format '+XT_DV.FM+'. Update the app to use it.');
  else if(o.formatVersion!==XT_DV.FM)E.push('"formatVersion" must be '+XT_DV.FM+'.');
  const known={format:1,formatVersion:1,id:1,name:1,kind:1,author:1,version:1,params:1,blocks:1,wires:1,display:1,layout:1,presets:1,minApp:1};
  for(const k of Object.keys(o))if(!known[k])W.push('"'+k+'" is not part of a device file and was ignored.');
  if(o.minApp!==undefined&&parseFloat(o.minApp)>parseFloat(VERSION))E.push('This device needs version '+o.minApp+' or newer (this is '+VERSION+').');
  const idRe=/^[a-z][a-z0-9_]*$/i;
  const d={format:'audiolab.device',formatVersion:XT_DV.FM,id:String(o.id||'user.device').toLowerCase().replace(/[^a-z0-9._-]/g,'-').slice(0,60),name:String(o.name||'My device').slice(0,40),kind:'effect',author:String(o.author||'').slice(0,48),
    version:/^\d+\.\d+\.\d+$/.test(o.version)?o.version:'1.0.0',params:[],blocks:[],wires:[],presets:{}};
  if(o.id===undefined)W.push('The file has no "id"; "user.device" was used. Ids never change after a device is shared, so give it one.');
  if(o.kind&&o.kind!=='effect')W.push('Only "effect" devices work in this version; instruments come later.');
  if(!Array.isArray(o.params))E.push('"params" must be a list.');
  else{if(o.params.length>XT_DV.MAXP)W.push('Only the first '+XT_DV.MAXP+' knobs are used.');
    for(const p of o.params.slice(0,XT_DV.MAXP)){if(!p||!idRe.test(String(p.id||''))){E.push('A knob needs an "id" made of letters, digits and _ (found '+JSON.stringify(p&&p.id)+').');continue}
      if(d.params.some(q=>q.id===p.id)){E.push('Two knobs are called "'+p.id+'".');continue}
      const mn=+p.min,mx=+p.max;if(!isFinite(mn)||!isFinite(mx)||mx<=mn){E.push('Knob "'+p.id+'": "max" must be larger than "min".');continue}
      let cv=p.curve==='log'?'log':'lin';if(cv==='log'&&mn<=0){W.push('Knob "'+p.id+'": a log curve needs min above 0; using a straight curve.');cv='lin'}
      let df=+p.default;if(!isFinite(df))df=mn;if(df<mn||df>mx){W.push('Knob "'+p.id+'": default '+df+' is outside '+mn+' to '+mx+'; moved inside.');df=clamp(df,mn,mx)}
      d.params.push({id:p.id,name:String(p.name||p.id).slice(0,14),min:mn,max:mx,default:df,unit:String(p.unit||'').slice(0,5),curve:cv})}}
  const names=d.params.map(p=>p.id);
  if(!Array.isArray(o.blocks))E.push('"blocks" must be a list.');
  else{if(o.blocks.length>XT_DV.MAXB)E.push('A device can have at most '+XT_DV.MAXB+' blocks.');
    for(const b of o.blocks.slice(0,XT_DV.MAXB)){if(!b||!idRe.test(String(b.id||''))||b.id==='in'||b.id==='out'){E.push('A block needs its own "id" (found '+JSON.stringify(b&&b.id)+'); "in" and "out" are taken.');continue}
      if(d.blocks.some(q=>q.id===b.id)){E.push('Two blocks are called "'+b.id+'".');continue}
      const spec=XT_DV.BLK[b.type];if(!spec){E.push('Block "'+b.id+'": type "'+b.type+'" does not exist. Types: '+Object.keys(XT_DV.BLK).join(', ')+'.');continue}
      const nb={id:b.id,type:b.type,props:{},fn:{}};
      if(b.type==='filter'){nb.mode=XT_DV.MODES.includes(b.mode)?b.mode:'lowpass';if(b.mode&&nb.mode!==b.mode)W.push('Block "'+b.id+'": mode "'+b.mode+'" is unknown; using lowpass.')}
      if(b.type==='lfo')nb.shape=XT_DV.SHAPES.includes(b.shape)?b.shape:'sine';
      for(const k of Object.keys(b))if(!['id','type','mode','shape'].includes(k)&&!spec[k])W.push('Block "'+b.id+'": "'+k+'" is not a setting of '+b.type+'; ignored.');
      for(const[k,[lo,hi,df]]of Object.entries(spec)){const v=b[k]===undefined?df:b[k];
        try{nb.fn[k]=typeof v==='number'&&isFinite(v)?(()=>v):xtDvExpr(v,names)}catch(e){E.push('Block "'+b.id+'", '+k+': '+(e.msg||e.message)+'.');nb.fn[k]=()=>df}nb.props[k]=[lo,hi]}
      d.blocks.push(nb)}}
  const bm=Object.fromEntries(d.blocks.map(b=>[b.id,b]));
  if(!Array.isArray(o.wires))E.push('"wires" must be a list of [from, to] pairs.');
  else{if(o.wires.length>XT_DV.MAXW)E.push('A device can have at most '+XT_DV.MAXW+' wires.');
    for(const w of o.wires.slice(0,XT_DV.MAXW)){if(!Array.isArray(w)||w.length!==2){E.push('Each wire is a pair like ["in", "d"].');continue}
      const[a,b]=w.map(String),bs=b.split('.'),bt=bs[0],bp=bs[1];
      if(a!=='in'&&!bm[a]){E.push('Wire from "'+a+'": no such block.');continue}if(a==='out'){E.push('"out" cannot be the start of a wire.');continue}
      if(bt!=='out'&&!bm[bt]){E.push('Wire to "'+b+'": no such block.');continue}if(bt==='in'){E.push('"in" cannot be the end of a wire.');continue}
      if(bp){const tb=bm[bt];if(!tb){E.push('Wire to "'+b+'": "out" has no settings.');continue}
        if(!(XT_DV.TARGET[tb.type]||[]).includes(bp)){E.push('Wire to "'+b+'": '+tb.type+' has no "'+bp+'" to move.');continue}
        if(a==='in'||bm[a].type!=='lfo')W.push('Wire to "'+b+'": usually only an lfo moves a setting.')}
      else if(bm[bt]&&bm[bt].type==='lfo'){E.push('Block "'+bt+'" is an lfo: nothing can be wired into it.');continue}
      else if(a!=='in'&&bm[a].type==='lfo'){E.push('The lfo "'+a+'" must go to a setting, like "'+bt+'.gain".');continue}
      d.wires.push([a,bt,bp||null])}}
  /* every feedback loop must pass through a delay; gains inside a loop are capped at 95% */
  const adj={};for(const[a,b,p]of d.wires)if(!p&&a!=='in'&&b!=='out')(adj[a]=adj[a]||[]).push(b);
  const inLoop=new Set(),state={},stack=[];let noDelay=null;
  const dfs=u=>{state[u]=1;stack.push(u);for(const v of adj[u]||[]){if(state[v]===1){const cyc=stack.slice(stack.indexOf(v));cyc.forEach(x=>inLoop.add(x));if(!cyc.some(x=>bm[x].type==='delay'))noDelay=cyc}else if(!state[v])dfs(v)}stack.pop();state[u]=2};
  d.blocks.forEach(b=>{if(!state[b.id])dfs(b.id)});
  if(noDelay)E.push('The loop '+noDelay.join(' → ')+' → '+noDelay[0]+' has no delay in it. A feedback loop needs a delay block.');
  for(const id of inLoop){const b=bm[id];if(b.type==='gain'){b.props.gain=[0,.95];b.capped=true}}
  if([...inLoop].some(id=>bm[id].capped))W.push('Gain inside a feedback loop is capped at 95% so the loop cannot run away.');
  if(!d.wires.some(w=>w[1]==='out'))E.push('Nothing is wired to "out", so the device would be silent.');
  const ds=o.display||{};d.display={type:XT_DV.DISP.includes(ds.type)?ds.type:'spectrum'};
  const ly=o.layout||{},lst=a=>(Array.isArray(a)?a:[]).filter(x=>names.includes(x));d.layout={style:'dock',dock:lst(ly.dock).slice(0,8),more:lst(ly.more)};
  if(!d.layout.dock.length)d.layout.dock=names.slice(0,6);d.layout.more=d.layout.more.filter(x=>!d.layout.dock.includes(x));
  for(const n of names)if(!d.layout.dock.includes(n)&&!d.layout.more.includes(n))d.layout.more.push(n);
  if(o.presets&&typeof o.presets==='object'&&!Array.isArray(o.presets))for(const[k,v]of Object.entries(o.presets).slice(0,32))if(Array.isArray(v)&&v[1]&&typeof v[1]==='object')d.presets[k]=[String(v[0]).slice(0,30),v[1]];
  return{d,errs:E,warns:W}}
/* values for every knob: start values, or a preset / given values moved inside each knob's range */
function xtDvVals(d,given){const v={};for(const p of d.params){const g=given&&typeof given[p.id]==='number'&&isFinite(given[p.id])?given[p.id]:p.default;v[p.id]=clamp(g,p.min,p.max)}return v}
function xtDvDrive(am){const k=1+am*.4,n=1024,c=new Float32Array(n),t=Math.tanh(k);for(let i=0;i<n;i++){const x=i/(n-1)*2-1;c[i]=Math.tanh(k*x)/t}return c}
/* the reverb tail: seeded, so two builds (live, bounce, export) sound the same */
function xtDvIR(c,sec){const n=Math.floor(c.sampleRate*sec),b=c.createBuffer(2,n,c.sampleRate);let s=0x2545F491;
  for(let ch=0;ch<2;ch++){const d=b.getChannelData(ch);for(let i=0;i<n;i++){s^=s<<13;s^=s>>>17;s^=s<<5;d[i]=((s>>>0)/2147483648-1)*Math.pow(1-i/n,2.6)*.5}}return b}
/* the audio graph of a checked description. Not connected anywhere: the caller wires .in and .out. ctx: AudioContext or OfflineAudioContext. */
function xtDvBuild(c,d,vals){const i=c.createGain(),o=c.createGain(),dry=c.createGain(),wet=c.createGain(),an=c.createAnalyser();an.fftSize=2048;an.smoothingTimeConstant=.75;
  dry.gain.value=0;i.connect(dry);dry.connect(o);wet.connect(o);o.connect(an);
  const N={},lfos=[],all=[],last={};
  for(const b of d.blocks){let n;switch(b.type){case'gain':n=c.createGain();break;case'delay':n=c.createDelay(2.05);break;case'filter':n=c.createBiquadFilter();n.type=b.mode;break;
      case'drive':n=c.createWaveShaper();n.oversample='2x';break;case'pan':n=c.createStereoPanner();break;case'comp':n=c.createDynamicsCompressor();break;case'reverb':n=c.createConvolver();break;
      case'lfo':{const os=c.createOscillator(),g=c.createGain();os.type=b.shape;os.connect(g);os.start();n=g;n._osc=os;lfos.push(os);break}}
    N[b.id]=n;all.push(n)}
  const AP={gain:{gain:'gain'},delay:{time:'delayTime'},filter:{freq:'frequency',q:'Q',gain:'gain'},pan:{pan:'pan'}};
  for(const[a,b,p]of d.wires){const src=a==='in'?i:N[a];if(p){const tb=d.blocks.find(x=>x.id===b);src.connect(N[b][AP[tb.type][p]])}else src.connect(b==='out'?wet:N[b])}
  const set=(v,now)=>{const t=c.currentTime,w=(ap,x)=>now?ap.setValueAtTime(x,t):ap.setTargetAtTime(x,t,.02);
    for(const b of d.blocks){const n=N[b.id],val=k=>{let x=b.fn[k](v);if(!isFinite(x))x=b.props[k][0];return clamp(x,b.props[k][0],b.props[k][1])};
      switch(b.type){case'gain':w(n.gain,val('gain'));break;case'delay':w(n.delayTime,val('time'));break;case'filter':w(n.frequency,val('freq'));w(n.Q,val('q'));w(n.gain,val('gain'));break;case'pan':w(n.pan,val('pan'));break;
        case'comp':w(n.threshold,val('threshold'));w(n.ratio,val('ratio'));w(n.attack,val('attack'));w(n.release,val('release'));break;
        case'drive':{const a=Math.round(val('amount'));if(last[b.id]!==a){last[b.id]=a;n.curve=xtDvDrive(a)}break}
        case'reverb':{const s=Math.round(val('size')*5)/5;if(last[b.id]!==s){last[b.id]=s;n.buffer=xtDvIR(c,s)}break}
        case'lfo':w(n._osc.frequency,val('rate'));w(n.gain,val('depth'));break}}};
  set(vals||xtDvVals(d),true);
  return{in:i,out:o,userIn:i,userOut:wet,analyser:an,set,
    bypass(b){const t=c.currentTime;dry.gain.setTargetAtTime(b?1:0,t,.01);wet.gain.setTargetAtTime(b?0:1,t,.01)},
    dispose(){for(const os of lfos)try{os.stop()}catch(e){}for(const n of all)try{n.disconnect()}catch(e){}try{i.disconnect();o.disconnect()}catch(e){}}}}
/* read a file's text: JSON errors are explained in plain words; the file is never run */
function xtDvRead(text){let o;try{o=JSON.parse(String(text))}catch(e){return{d:null,errs:['The text is not valid JSON: '+e.message+'.'],warns:[]}}return xtDvCheck(o)}
XT_HOOKS.devices={check:xtDvCheck,read:xtDvRead,build:xtDvBuild,vals:xtDvVals,expr:xtDvExpr,limits:{params:XT_DV.MAXP,blocks:XT_DV.MAXB,wires:XT_DV.MAXW,formatVersion:XT_DV.FM}};
