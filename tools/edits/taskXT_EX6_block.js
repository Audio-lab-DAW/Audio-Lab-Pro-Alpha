/* ===================== SCRIPT DEVICES: EFFECTS (v0.690, task XT-EX6) =====================
   A device file may carry a "script" (text) instead of blocks. The small language (docs/script-language.md): a header with name and param lines, then
   init:, block:, sample: sections. xtScCompile turns it into JavaScript that only holds what the compiler itself wrote (variables are slots in a private
   array, mem[i] is a masked index, functions come from a fixed list; fetch, window, this, strings, arrow functions and templates do not compile).
   Loops have a written-out count, so the steps per sample are known before it runs: above 2000 the script is refused.
   Before it is built the compiled code processes one second of test sound in a Worker (killed after 4 s; refused above 25% of one core).
   On the audio thread xtScHost times each block: 6 blocks over 1.5 times the block's duration and the script is bypassed (sound passes untouched);
   bad numbers clear its memory and start it again. The sound then passes the safety stage (EX5) like every user device: xtSgBuild builds it.
   The worklet module is added per script and per context (live and offline alike), so a bounce equals what was heard. Hook XT_HOOKS.scripts. */
const XT_SC={MEM:131072,MAXOPS:2000,MAXPRE:25,MAXSRC:20000,RES:[],comp:new Map(),pre:new Map(),n:0};
function xtScLex(src,line0){const out=[];let i=0,line=line0||1;const n=src.length;
 while(i<n){const ch=src[i];if(ch==='\n'){line++;i++;continue}if(ch===' '||ch==='\t'||ch==='\r'){i++;continue}
  if(ch==='/'&&src[i+1]==='/'){while(i<n&&src[i]!=='\n')i++;continue}
  let m;if((m=/^(\d+\.?\d*(?:e[-+]?\d+)?|\.\d+)/i.exec(src.slice(i,i+32)))){out.push({t:'num',v:parseFloat(m[1]),line});i+=m[1].length;continue}
  if((m=/^\$?[A-Za-z_]\w*/.exec(src.slice(i,i+64)))){out.push({t:'id',v:m[0].replace(/^\$/,''),line});i+=m[0].length;continue}
  const two=src.slice(i,i+2);if(['<=','>=','==','!=','&&','||','..'].includes(two)){out.push({t:two,line});i+=2;continue}
  if('+-*/%<>!=(){}[];,:'.includes(ch)){out.push({t:ch,line});i++;continue}
  throw{line,msg:`unexpected character "${ch}"`}}
 out.push({t:'end',line});return out}
function xtScParser(toks){let p=0;const peek=()=>toks[p],next=()=>toks[p++],is=t=>toks[p].t===t,
  eat=t=>{if(!is(t)){const k=toks[p];throw{line:k.line,msg:`expected "${t}" but found ${k.t==='end'?'the end':'"'+(k.v??k.t)+'"'}`}}return next()};
 const bin=(sub,ops)=>()=>{let a=sub();while(ops.includes(peek().t)){const op=next().t;a={t:'bin',op,a,b:sub()}}return a};
 const prim=()=>{const k=next();if(k.t==='num')return{t:'num',v:k.v};if(k.t==='('){const e=expr();eat(')');return e}
   if(k.t==='id'){if(is('(')){next();const args=[];if(!is(')'))do args.push(expr());while(is(',')&&next());eat(')');return{t:'call',n:k.v,args,line:k.line}}
     if(k.v==='mem'&&is('[')){next();const a=expr();eat(']');return{t:'mem',a}}return{t:'id',n:k.v,line:k.line}}
   throw{line:k.line,msg:`unexpected ${k.t==='end'?'end':'"'+k.t+'"'}`}};
 const un=()=>{if(is('-')){next();return{t:'un',op:'-',a:un()}}if(is('!')){next();return{t:'un',op:'!',a:un()}}return prim()};
 const mul=bin(un,['*','/','%']),add=bin(mul,['+','-']),cmp=bin(add,['<','>','<=','>=','==','!=']),and=bin(cmp,['&&']),expr=bin(and,['||']);
 return{peek,next,is,eat,expr}}
const XT_SCFN={sin:[1,Math.sin],cos:[1,Math.cos],tan:[1,Math.tan],tanh:[1,Math.tanh],atan:[1,Math.atan],abs:[1,Math.abs],sqrt:[1,Math.sqrt],exp:[1,Math.exp],log:[1,Math.log],floor:[1,Math.floor],ceil:[1,Math.ceil],round:[1,Math.round],sign:[1,Math.sign],
 min:[2,Math.min],max:[2,Math.max],pow:[2,Math.pow],clamp:[3,(x,a,b)=>x<a?a:x>b?b:x],blend:[3,(a,b,t)=>a+(b-a)*t],db:[1,x=>Math.pow(10,x/20)],noise:[0,()=>Math.random()*2-1]};
XT_SC.RES=['in0','in1','out0','out1','sr','pi','mem','if','else','loop','name','param','init','block','sample','window','self','globalThis','this','process','require','import','eval','Function','fetch','document'];
function xtScCompile(src){const errs=[],res={ok:false,errs,name:'Script device',params:[],ops:0};const lines=src.split('\n');let i=0;
 const fail=(line,msg)=>{errs.push(`Line ${line}: ${msg}.`)};
 for(;i<lines.length;i++){const raw=lines[i].replace(/\/\/.*$/,'').trim();if(!raw)continue;if(/^(init|block|sample)\s*:$/.test(raw))break;let m;
  if((m=/^name\s+(.+)$/.exec(raw)))res.name=m[1].slice(0,40);
  else if((m=/^param\s+([a-z][a-z0-9_]*)\s+(-?[\d.]+)\s*\.\.\s*(-?[\d.]+)\s*=\s*(-?[\d.]+)\s*([^\s]*)?\s*(log)?$/i.exec(raw))){const[,id,a,b,d,u,lg]=m,mn=+a,mx=+b;let df=+d,unit=u||'',cv=lg?'log':'lin';if(unit==='log'&&!lg){unit='';cv='log'}
   if(XT_SC.RES.includes(id)||XT_SCFN[id])fail(i+1,`"${id}" is a reserved word and cannot be a knob name`);else if(res.params.some(p=>p.id===id))fail(i+1,`two knobs are called "${id}"`);else if(!(mx>mn))fail(i+1,'the range must go from low to high, like 0..100');else if(res.params.length>=16)fail(i+1,'a script can have at most 16 knobs');
   else{if(cv==='log'&&mn<=0)cv='lin';res.params.push({id,name:id[0].toUpperCase()+id.slice(1),min:mn,max:mx,default:clamp(df,mn,mx),unit:unit.slice(0,5),curve:cv})}}
  else fail(i+1,`expected "name …", "param id low..high = start unit" or a section (init: block: sample:), found "${raw.slice(0,30)}"`)}
 const secs={init:'',block:'',sample:''},start={};let cur=null;
 for(;i<lines.length;i++){const m=/^\s*(init|block|sample)\s*:\s*(\/\/.*)?$/.exec(lines[i]);if(m){cur=m[1];if(start[cur]){fail(i+1,`there are two "${cur}:" sections`)}start[cur]=i+2;continue}secs[cur]+=lines[i]+'\n'}
 if(!start.sample)errs.push('The script needs a "sample:" section.');
 const pidx=Object.assign(Object.create(null),Object.fromEntries(res.params.map((p,k)=>[p.id,k]))),vars=Object.create(null);let nv=0;
 const vref=(n,line)=>{if(!(n in vars)){if(nv>=256)throw{line,msg:'too many variables (256 at most)'};vars[n]=nv++}return`v[${vars[n]}]`};
 function gen(sec){const P=xtScParser(xtScLex(secs[sec],start[sec]||1));let ops=0,depth=0;const inS=sec==='sample';
  const ex=a=>{switch(a.t){case'num':return'('+String(a.v)+')';
    case'id':{const n=a.n;if(n in pidx)return`p[${pidx[n]}]`;if(n==='sr')return'sr';if(n==='pi')return'3.141592653589793';if(n==='in0'||n==='in1'||n==='out0'||n==='out1'){if(!inS)throw{line:a.line,msg:`${n} only exists in the sample: section`};return n}
      if(XT_SC.RES.includes(n)||XT_SCFN[n])throw{line:a.line,msg:`"${n}" is not something a script can use`};return vref(n,a.line)}
    case'un':ops++;return a.op==='-'?`(-${ex(a.a)})`:`(${ex(a.a)}===0?1:0)`;
    case'mem':ops+=2;return`m[(${ex(a.a)})&${XT_SC.MEM-1}]`;
    case'call':{const f=XT_SCFN[a.n];if(!f)throw{line:a.line,msg:`there is no function ${a.n}(). Functions: ${Object.keys(XT_SCFN).join(', ')}`};if(a.args.length!==f[0])throw{line:a.line,msg:`${a.n}() takes ${f[0]} value${f[0]===1?'':'s'}`};ops+=['sin','cos','tan','tanh','exp','log','pow','atan','db','noise'].includes(a.n)?6:2;return`f_${a.n}(${a.args.map(ex).join(',')})`}
    case'bin':{ops++;const x=ex(a.a),y=ex(a.b);switch(a.op){case'+':case'-':case'*':case'/':case'%':return`(${x}${a.op}${y})`;case'==':return`(${x}===${y}?1:0)`;case'!=':return`(${x}!==${y}?1:0)`;case'&&':return`((${x}!==0&&${y}!==0)?1:0)`;case'||':return`((${x}!==0||${y}!==0)?1:0)`;default:return`(${x}${a.op}${y}?1:0)`}}}};
  const block=()=>{P.eat('{');let s='',o0=ops;while(!P.is('}')){if(P.is('end'))throw{line:P.peek().line,msg:'a "{" is never closed'};s+=stmt()}P.eat('}');return s};
  const stmt=()=>{const k=P.peek();if(k.t!=='id')throw{line:k.line,msg:`expected a statement, found "${k.v??k.t}"`};
   if(k.v==='if'){P.next();P.eat('(');const c=ex(P.expr());P.eat(')');ops++;const o0=ops;let s=`if(${c}!==0){${block()}}`;const oa=ops-o0;if(P.is('id')&&P.peek().v==='else'){P.next();ops=o0;s+=`else{${P.is('id')&&P.peek().v==='if'?stmt():block()}}`;ops=o0+Math.max(oa,ops-o0)}return s}
   if(k.v==='loop'){P.next();P.eat('(');const n=P.next();if(n.t!=='num'||n.v!==Math.floor(n.v)||n.v<1||n.v>64)throw{line:n.line,msg:'loop(…) needs a whole number from 1 to 64 written out, so the cost is known before it runs'};P.eat(')');if(++depth>3)throw{line:k.line,msg:'loops can be nested 3 deep at most'};const o0=ops,L='q'+depth,body=block();depth--;ops=o0+(ops-o0+1)*n.v;return`for(let ${L}=0;${L}<${n.v};${L}++){${body}}`}
   if(k.v==='mem'){P.next();P.eat('[');const a=ex(P.expr());P.eat(']');P.eat('=');const e=ex(P.expr());P.eat(';');ops+=3;return`m[(${a})&${XT_SC.MEM-1}]=${e};`}
   P.next();const n=k.v;if(!P.is('='))throw{line:k.line,msg:P.is('(')?`"${n}(…)" cannot stand alone; a script can only set its own variables`:`expected "=" after "${n}"`};P.next();
   let lhs;if(n==='out0'||n==='out1'){if(!inS)throw{line:k.line,msg:`${n} only exists in the sample: section`};lhs=n}else if(n in pidx)throw{line:k.line,msg:`"${n}" is a knob; a script reads knobs but cannot move them`};else if(XT_SC.RES.includes(n)||XT_SCFN[n])throw{line:k.line,msg:`"${n}" cannot be set by a script`};else lhs=vref(n,k.line);
   const e=ex(P.expr());P.eat(';');ops++;return`${lhs}=${e};`};
  let out='';while(!P.is('end'))out+=stmt();return{js:out,ops}}
 const js={};for(const s of['init','block','sample']){try{const r=gen(s);js[s]=r.js;if(s==='sample')res.ops=r.ops;if(s==='block')res.blockOps=r.ops}catch(e){if(e&&e.msg)fail(e.line||start[s]||1,e.msg);else throw e;js[s]=''}}
 if(errs.length)return res;
 res.opsTotal=res.ops+Math.ceil((res.blockOps||0)/128);
 if(res.opsTotal>XT_SC.MAXOPS){errs.push(`Too heavy: up to ${res.opsTotal.toLocaleString('en')} steps for every sample; the limit is ${XT_SC.MAXOPS.toLocaleString('en')}. Use smaller loops.`);res.tooHeavy=true;return res}
 const helpers=Object.keys(XT_SCFN).map(k=>({clamp:'function f_clamp(x,a,b){return x<a?a:x>b?b:x}',blend:'function f_blend(a,b,t){return a+(b-a)*t}',db:'function f_db(x){return Math.pow(10,x/20)}',noise:'function f_noise(){return Math.random()*2-1}'}[k]||`const f_${k}=Math.${k};`)).join('');
 res.kernel=`"use strict";${helpers}function makeKernel(sr){const v=new Float64Array(${Math.max(1,nv)}),m=new Float32Array(${XT_SC.MEM}),p=new Float64Array(${Math.max(1,res.params.length)});return{v,m,p,init(){${js.init}},block(){${js.block}},run(I0,I1,O0,O1,n){let nan=0;for(let i=0;i<n;i++){const in0=I0[i],in1=I1[i];let out0=in0,out1=in1;${js.sample}if(out0===out0&&out1===out1){O0[i]=out0>8?8:out0<-8?-8:out0;O1[i]=out1>8?8:out1<-8?-8:out1}else{nan++;O0[i]=0;O1[i]=0}}return nan}}}`;
 res.ok=true;return res}
/* the processor that hosts a compiled script inside the audio thread: timing, watchdog, reset on bad numbers */
function xtScHost(NAME,PD){const now=(typeof performance!=='undefined'&&performance.now)?()=>performance.now():()=>Date.now(),coarse=!(typeof performance!=='undefined'&&performance.now);
 registerProcessor(NAME,class extends AudioWorkletProcessor{static get parameterDescriptors(){return PD}
  constructor(){super();this.k=makeKernel(sampleRate);this.t=new Float64Array(this.k.p.length);this.first=true;this.acc=0;this.nb=0;this.strk=0;this.byp=false;this.nan=0;this.z=new Float32Array(128);
   this.port.onmessage=e=>{if(e.data&&e.data.reset){this.byp=false;this.strk=0;this.nan=0}}}
  process(ins,outs,pr){const I=ins[0],O=outs[0],n=O[0].length;if(this.z.length<n)this.z=new Float32Array(n);const I0=I[0]||this.z,I1=I[1]||I0,O0=O[0],O1=O[1]||O[0];
   const t=this.t,p=this.k.p;for(let i=0;i<PD.length;i++){const a=pr['p'+i];t[i]=a&&a.length?a[0]:PD[i].defaultValue}
   if(this.first){p.set(t);this.k.init();this.first=false}
   if(this.byp){O0.set(I0);if(O[1])O1.set(I1);return true}
   const t0=now();for(let i=0;i<PD.length;i++)p[i]+=(t[i]-p[i])*.3;this.k.block();const nan=this.k.run(I0,I1,O0,O1,n);const dt=now()-t0,blk=n/sampleRate*1000;
   if(nan){this.nan+=nan;this.k.v.fill(0);this.k.m.fill(0);this.k.init()}
   if(dt>blk*1.5){this.strk+=1;if(this.strk>=6){this.byp=true;this.port.postMessage({trip:true})}}else if(this.strk>0)this.strk-=.02;
   this.acc+=dt;this.nb++;if(this.nb>=96){this.port.postMessage({cpu:this.acc/(this.nb*blk),nan:this.nan,coarse});this.acc=0;this.nb=0}return true}})}
function xtScBenchBody(){self.onmessage=e=>{const sr=48000,k=makeKernel(sr);k.p.set(e.data.p);k.init();const n=128,I0=new Float32Array(n),I1=new Float32Array(n),O0=new Float32Array(n),O1=new Float32Array(n);let best=1e9,nan=0,peak=0,ph=0;
  for(let pass=0;pass<3;pass++){const t0=performance.now();for(let b=0;b<375;b++){for(let i=0;i<n;i++){ph+=.0288;const s=.5*Math.sin(ph)+.25*(Math.random()*2-1);I0[i]=s;I1[i]=s*.9}k.block();const q=k.run(I0,I1,O0,O1,n);if(pass===2){nan+=q;for(let i=0;i<n;i++){const a=O0[i]<0?-O0[i]:O0[i];if(a>peak)peak=a}}}best=Math.min(best,performance.now()-t0)}
  postMessage({ms:best,nan,peak})}}

XT_SC.RES.push('constructor','prototype','__proto__','Math','Infinity','NaN','undefined','null','true','false','var','let','const','function','return','new','delete');
const xtScHash=s=>{let h=2166136261;for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)}return(h>>>0).toString(36)};
/* compile once per text */
function xtScGet(src){src=String(src);let r=XT_SC.comp.get(src);if(!r){if(src.length>XT_SC.MAXSRC){r={ok:false,errs:['The script is too long (at most '+XT_SC.MAXSRC+' characters).'],params:[],name:'Script device'}}
  else{try{r=xtScCompile(src)}catch(e){r={ok:false,errs:['The script could not be read: '+(e&&(e.msg||e.message)||e)+'.'],params:[],name:'Script device'}}}
  if(XT_SC.comp.size>64)XT_SC.comp.clear();XT_SC.comp.set(src,r)}return r}
/* the check of a device file with a script: knobs come from the script's param lines */
function xtScPart(o,d,E,W){const r=xtScGet(o.script);
  if(Array.isArray(o.params)&&o.params.length)W.push('This file has a script, so its knobs come from the script\'s "param" lines; "params" was ignored.');
  if(Array.isArray(o.blocks)&&o.blocks.length||Array.isArray(o.wires)&&o.wires.length)W.push('This file has a script, so "blocks" and "wires" were ignored.');
  for(const e of r.errs||[])E.push(e);
  if(r.ok){d.params=r.params.map(p=>Object.assign({},p));if(o.name===undefined)d.name=String(r.name||'Script device').slice(0,40);
    if(o.id===undefined){d.id='user.'+String(d.name).toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'').slice(0,40);const i=W.findIndex(x=>/has no "id"/.test(x));if(i>=0)W.splice(i,1)}}
  d.script=String(o.script);d.blocks=[];d.wires=[];
  const names=d.params.map(p=>p.id),ds=o.display||{};d.display={type:XT_DV.DISP.includes(ds.type)?ds.type:'scope'};
  const ly=o.layout||{},lst=a=>(Array.isArray(a)?a:[]).filter(x=>names.includes(x));d.layout={style:'dock',dock:lst(ly.dock).slice(0,8),more:lst(ly.more)};
  if(!d.layout.dock.length)d.layout.dock=names.slice(0,6);d.layout.more=d.layout.more.filter(x=>!d.layout.dock.includes(x));
  for(const n of names)if(!d.layout.dock.includes(n)&&!d.layout.more.includes(n))d.layout.more.push(n);
  if(o.presets&&typeof o.presets==='object'&&!Array.isArray(o.presets))for(const[k,v]of Object.entries(o.presets).slice(0,32))if(Array.isArray(v)&&v[1]&&typeof v[1]==='object')d.presets[k]=[String(v[0]).slice(0,30),v[1]];
  return{d,errs:E,warns:W}}
/* the module of one script: the kernel and the host, registered under a name made from the text */
const xtScName=src=>'al-xs-'+xtScHash(src);
function xtScModule(r,name){return r.kernel+';('+xtScHost.toString()+')('+JSON.stringify(name)+','+JSON.stringify(r.params.map((p,i)=>({name:'p'+i,defaultValue:p.default,minValue:p.min,maxValue:p.max,automationRate:'k-rate'})))+')'}
/* test run in a Worker, off the audio thread; result cached for the session. {ms,nan,peak,pct} or {timeout} or {err} */
function xtScBench(src,vals){const r=xtScGet(src);if(!r.ok)return Promise.resolve({err:'does not compile'});
  const key=xtScHash(src)+':'+JSON.stringify(vals||{}),hit=XT_SC.pre.get(key);if(hit)return hit;
  const pv=r.params.map(p=>{const g=vals&&typeof vals[p.id]==='number'&&isFinite(vals[p.id])?vals[p.id]:p.default;return clamp(g,p.min,p.max)});
  const pr=new Promise(res=>{let w,u;try{u=URL.createObjectURL(new Blob([r.kernel+';('+xtScBenchBody.toString()+')()'],{type:'text/javascript'}));w=new Worker(u)}catch(e){res({err:'no-worker'});return}
    const to=setTimeout(()=>{w.terminate();URL.revokeObjectURL(u);res({timeout:true})},4000);
    w.onmessage=e=>{clearTimeout(to);w.terminate();URL.revokeObjectURL(u);const x=e.data||{};x.pct=x.ms!=null?x.ms/10:null;res(x)};
    w.onerror=e=>{clearTimeout(to);w.terminate();URL.revokeObjectURL(u);res({err:e.message||'error'})};w.postMessage({p:pv})});
  if(XT_SC.pre.size>64)XT_SC.pre.clear();XT_SC.pre.set(key,pr);pr.then(x=>{r.pre=x});return pr}
/* the builder of a script device: same shape as xtDvBuild (in, out, set, bypass, analyser, dispose), plus cost {live,coarse,trip,nan,pre,ops} */
async function xtScBuild(c,d,vals){const r=xtScGet(d.script);if(!r.ok)throw new Error(r.errs[0]||'The script does not compile.');
  const v0=vals||xtDvVals(d),pre=await xtScBench(d.script,xtDvVals(d,null));
  if(pre.timeout||(pre.pct!=null&&pre.pct>XT_SC.MAXPRE))throw new Error('This script is too heavy: one second of sound took '+(pre.timeout?'more than 4 seconds':Math.round(pre.ms)+' ms')+' to work out.');
  const name=xtScName(d.script);c._xtScP=c._xtScP||{};
  if(!c._xtScP[name]){let u=URL.createObjectURL(new Blob([xtScModule(r,name)],{type:'text/javascript'}));c._xtScP[name]=c.audioWorklet.addModule(u).then(()=>URL.revokeObjectURL(u),e=>{URL.revokeObjectURL(u);delete c._xtScP[name];throw e})}
  await c._xtScP[name];
  const i=c.createGain(),o=c.createGain(),dry=c.createGain(),wet=c.createGain(),an=c.createAnalyser();an.fftSize=2048;an.smoothingTimeConstant=.75;
  dry.gain.value=0;i.connect(dry);dry.connect(o);wet.connect(o);o.connect(an);
  const nd=new AudioWorkletNode(c,name,{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[2],channelCount:2,channelCountMode:'explicit'});
  const cost={live:null,coarse:false,trip:false,nan:0,pre:pre.pct,ops:r.opsTotal||r.ops||0,peak:pre.peak,onTrip:null};
  nd.port.onmessage=e=>{const m=e.data||{};if(m.cpu!=null){cost.live=m.cpu*100;cost.coarse=!!m.coarse;cost.nan=m.nan|0}if(m.trip&&!cost.trip){cost.trip=true;if(cost.onTrip)try{cost.onTrip()}catch(x){}}};
  i.connect(nd);nd.connect(wet);
  const set=(vv,now)=>{const t=c.currentTime;d.params.forEach((p,k)=>{const g=vv&&typeof vv[p.id]==='number'&&isFinite(vv[p.id])?vv[p.id]:p.default,ap=nd.parameters.get('p'+k);if(!ap)return;now?ap.setValueAtTime(clamp(g,p.min,p.max),t):ap.setTargetAtTime(clamp(g,p.min,p.max),t,.02)})};
  set(v0,true);
  return{in:i,out:o,userIn:i,userOut:wet,analyser:an,set,cost,
    reset(){cost.trip=false;nd.port.postMessage({reset:1})},
    bypass(b){const t=c.currentTime;dry.gain.setTargetAtTime(b?1:0,t,.01);wet.gain.setTargetAtTime(b?0:1,t,.01)},
    dispose(){try{nd.port.onmessage=null;nd.disconnect();i.disconnect();o.disconnect()}catch(e){}}}}
/* wrap a plain script text (.alscript) as a device file; a file that already is JSON stays as it is */
function xtScWrap(text,fname){text=String(text);if(/^\s*\{/.test(text))return text;const r=xtScGet(text),nm=r.name&&r.name!=='Script device'?r.name:String(fname||'script').replace(/\.[^.]*$/,'');
  return JSON.stringify({format:'audiolab.device',formatVersion:XT_DV.FM,id:'user.'+nm.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'').slice(0,40),name:nm.slice(0,40),kind:'effect',script:text})}
/* the cost meter of the device display: steps per sample, the test run, live; drawn only when the device frame draws */
function xtScMeter(g,w,h,d,X){const L=lkT(),r=xtScGet(d.script),c=X&&X.dv&&X.dv.cost,rows=[['Steps',(c?c.ops:r.opsTotal||0)/XT_SC.MAXOPS,((c?c.ops:r.opsTotal||0)).toLocaleString('en')],
  ['Test',c&&c.pre!=null?c.pre/XT_SC.MAXPRE:0,c&&c.pre!=null?(c.pre<.1?'<0.1%':c.pre.toFixed(1)+'%'):'-'],['Live',c&&c.live!=null?c.live/XT_SC.MAXPRE:0,c&&c.live!=null?(c.live<.1?'<0.1%':c.live.toFixed(1)+'%')+(c.coarse?' ~':''):'-']];
  const st=w<330,cw=st?w-16:Math.floor((w-16)/3),bw=Math.max(16,cw-(st?90:72));for(let k=0;k<3;k++){const x=st?8:8+k*cw,y=st?h-8-(2-k)*13:h-9,f=clamp(rows[k][1]/2,0,1);
    txt(g,rows[k][0],x,y,L.mut,8);g.fillStyle='rgba(181,131,255,.15)';g.fillRect(x+30,y-6,bw,5);g.fillStyle=rows[k][1]>1?'#ff7a59':rows[k][1]>.5?'#ffc857':'#b583ff';g.fillRect(x+30,y-6,bw*f,5);txt(g,rows[k][2],x+34+bw,y,L.mut,8)}
  if(c&&c.trip)txt(g,'Switched off: too slow. Press Reset safety to try again',w-8,26,'#ff7a59',9,'right')}
XT_HOOKS.scripts={compile:xtScGet,wrap:xtScWrap,bench:xtScBench,build:xtScBuild,limits:XT_SC};
