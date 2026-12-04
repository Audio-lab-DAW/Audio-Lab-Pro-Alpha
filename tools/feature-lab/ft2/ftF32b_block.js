/* v0.6xx (task FT-F32b, lane I2): DAWproject import. A .dawproject from Bitwig, Studio One, Cubase or this app opens as a new project:
   tempo (and the tempo map), tracks (note tracks, audio tracks, folder tracks as groups, effect channels as returns, the master), volume,
   pan, mute, solo, sends pre or post, MIDI clips with notes and velocities (clips inside clips flattened, looped clips unrolled), audio clips
   with offsets, fades and warps (the audio decoded exactly from WAV or FLAC and kept inside the song), markers as sections, automation of
   volume, pan, the master and device knobs, song info from metadata.xml. Fortuan devices come back from devices/*.json exactly; the
   standard EQ, Compressor, Gate and Limiter become ours; instruments of other apps get a stand-in; plug-ins are left out. A report says
   what was left out. All file reading happens first, then the song is built in one go (the open song is never touched).
   On PF_HOOKS (zipReader, xml, decodeAudio, addAudio). Command file.importDawproject; FT_HOOKS.dawproject.import / read / importReport.
   NB needs: VST3 and CLAP plug-ins named in a DAWproject (Vst3Plugin, ClapPlugin with deviceID and State) loaded by 421Brain's host. */
const FT32B={last:null,MAXB:12,EQT:{highPass:'highpass',lowPass:'lowpass',lowShelf:'lowshelf',highShelf:'highshelf',bell:'peaking',notch:'notch',bandPass:'bandpass'},
  STD:{Compressor:['comp',{Threshold:['threshold',1],Ratio:['ratio',1],Attack:['attack',1000],Release:['release',1000],OutputGain:['makeup',1]}],
    NoiseGate:['gate',{Threshold:['thr',1],Range:['floor',1],Ratio:['ratio',1],Attack:['att',1000],Release:['rel',1000]}],
    Limiter:['limit',{Threshold:['ceil',1],InputGain:['gain',1],OutputGain:['out',1],Attack:['look',1000],Release:['rel',1000]}]},
  PLUG:{Vst3Plugin:'VST3',Vst2Plugin:'VST2',ClapPlugin:'CLAP',AuPlugin:'AU'}};
function ftF32bKids(e,n){const o=[];if(e)for(const c of e.children)if(!n||c.tagName===n)o.push(c);return o}
function ftF32bKid(e,n){if(e)for(const c of e.children)if(c.tagName===n)return c;return null}
function ftF32bNum(e,a,d){const v=e&&e.getAttribute(a);if(v==null||v==='')return d;const x=parseFloat(v);return isFinite(x)?x:d}
function ftF32bStr(e,a){return e&&e.getAttribute(a)||''}
/* reads a .dawproject (File or Blob) into a new song: {S, name, report}; opens nothing */
async function ftF32Import(file){const R={version:'',tracks:0,clips:0,notes:0,audio:0,points:0,plugins:{},devices:{},stand:{},missing:[],skipAuto:0,clipAuto:0,
    loops:0,audioLoops:0,expr:0,sig:null,seconds:false,other:{},resampled:0};
  const Z=await PF_HOOKS.zipReader(file);if(!Z.has('project.xml'))throw new Error('This file has no project.xml, so it is not a DAWproject file.');
  const P=PF_HOOKS.xml(await Z.text('project.xml')).documentElement;if(!P||P.tagName!=='Project')throw new Error('project.xml does not hold a DAWproject project.');
  R.version=ftF32bStr(P,'version');let MD=null;if(Z.has('metadata.xml')){try{MD=PF_HOOKS.xml(await Z.text('metadata.xml')).documentElement}catch(e){}}
  /* 1. every file first: device settings and audio (the song is built afterwards without waiting) */
  const states=new Map(),auds=new Map();
  for(const st of P.getElementsByTagName('State')){const p=ftF32bStr(st,'path');if(!p||states.has(p))continue;states.set(p,null);
    if(st.getAttribute('external')!=='true'&&Z.has(p)&&Z.size(p)<4*2**20){try{states.set(p,JSON.parse(await Z.text(p)))}catch(e){}}}
  for(const fe of P.getElementsByTagName('File')){const p=ftF32bStr(fe,'path');if(!p||auds.has(p))continue;auds.set(p,null);if(fe.getAttribute('external')==='true'||!Z.has(p))continue;
    try{const A=await PF_HOOKS.decodeAudio(await Z.get(p),p);if(A.resampled)R.resampled++;
      auds.set(p,{id:PF_HOOKS.addAudio(A.F,A.sr,p.split('/').pop().replace(/\.[a-z0-9]{2,5}$/i,'')),dur:A.len/A.sr});R.audio++}catch(e){}}
  /* 2. the song */
  const T=ftF32bKid(P,'Transport'),te=ftF32bKid(T,'Tempo'),ts=ftF32bKid(T,'TimeSignature'),bpm=clamp(ftF32bNum(te,'value',120),20,999);
  if(ts&&(ftF32bNum(ts,'numerator',4)!==4||ftF32bNum(ts,'denominator',4)!==4))R.sig=ftF32bNum(ts,'numerator',4)+'/'+ftF32bNum(ts,'denominator',4);
  const NS={bpm,loop:false,click:false,master:0,tracks:[],sections:[],mfx:[],pauto:{}},keep=S;
  const cv=(x,u)=>{if(u==='seconds'){R.seconds=true;return x*bpm/60}return x},num=ftF32bNum,str=ftF32bStr,idOf=e=>e&&e.getAttribute('id'),oth=k=>{R.other[k]=(R.other[k]||0)+1};
  const PM=new Map()/* parameter id -> {aid, n} */,TRM=new Map()/* Track element id -> track or 'master' */,CHM=new Map()/* Channel id -> track or 'master' */,sendQ=[],destQ=[];
  try{S=NS;
    const fxOf=(dev,tk)=>{const tag=dev.tagName,nm=str(dev,'deviceName')||str(dev,'name')||tag,en=ftF32bKid(dev,'Enabled'),on=!en||str(en,'value')!=='false';
      const st=ftF32bKid(dev,'State'),J=st?states.get(str(st,'path')):null,bind=(k,e,mul,m)=>{const d=FXDEF[m.type].p&&FXDEF[m.type].p[k];if(d&&idOf(e))PM.set(idOf(e),{aid:'f:'+tk+':'+m.id+':'+k,n:x=>specD(d).n(x*mul)})};
      if(str(dev,'deviceVendor')==='Fortuan'&&J&&J.type&&FXDEF[J.type]){const m=mkFx(J.type);Object.assign(m.p,J.p||{});m.on=J.on!==false&&on;
        for(const rp of ftF32bKids(ftF32bKid(dev,'Parameters')))bind(str(rp,'name'),rp,1,m);
        const S2=FT32B.STD[tag];if(S2&&S2[0]===m.type)for(const[el,[k,mul]]of Object.entries(S2[1]))bind(k,ftF32bKid(dev,el),mul,m);return m}
      if(tag==='Equalizer'){const m=mkFx('eq'),B=[];m.on=on;
        for(const b of ftF32bKids(dev,'Band')){const t=FT32B.EQT[str(b,'type')];if(!t){oth('EQ bands of an unknown type');continue}const be=ftF32bKid(b,'Enabled'),ord=num(b,'order',0);
          B.push({t,f:clamp(num(ftF32bKid(b,'Freq'),'value',1000),10,24000),g:clamp(num(ftF32bKid(b,'Gain'),'value',0),-48,48),q:clamp(num(ftF32bKid(b,'Q'),'value',.7),.05,40),
            on:!be||str(be,'value')!=='false',sl:/pass/.test(t)?(ord>0?Math.min(96,ord*6):24):12,pl:'st'})}
        if(B.length>FT32B.MAXB){oth('EQ bands past the twelfth');B.length=FT32B.MAXB}if(B.length)m.p.bands=B;const og=ftF32bKid(dev,'OutputGain');if(og)m.p.out=num(og,'value',0);return m}
      const S2=FT32B.STD[tag];if(S2){const m=mkFx(S2[0]);m.on=on;for(const[el,[k,mul]]of Object.entries(S2[1])){const e=ftF32bKid(dev,el);if(!e)continue;
          const v=num(e,'value',null);if(v!=null)m.p[k]=v*mul;bind(k,e,mul,m)}return m}
      const pk=FT32B.PLUG[tag],key=pk?nm+' ('+pk+')':nm;if(pk)R.plugins[key]=(R.plugins[key]||0)+1;else R.devices[key]=(R.devices[key]||0)+1;return null};
    const lin=(e,x)=>{const u=str(e,'unit');return u==='decibel'?(x<=-150?0:Math.pow(10,x/20)):x};
    const panOf=(e,x)=>{const u=str(e,'unit');return clamp(u==='normalized'||(u!=='linear'&&num(e,'min',0)>=0)?x*2-1:x,-1,1)};
    const dbOf=g=>g<=1e-6?-60:clamp(20*Math.log10(g),-60,12);
    const chanSet=(t,ch,devs)=>{const vol=ftF32bKid(ch,'Volume'),pan=ftF32bKid(ch,'Pan'),mu=ftF32bKid(ch,'Mute');
      if(vol){t.vol=clamp(lin(vol,num(vol,'value',.8)),0,2);if(idOf(vol))PM.set(idOf(vol),{aid:'t:'+t.id+':vol',n:x=>SPEC_VOL.n(clamp(lin(vol,x),0,2))})}
      if(pan){t.pan=panOf(pan,num(pan,'value',.5));if(idOf(pan))PM.set(idOf(pan),{aid:'t:'+t.id+':pan',n:x=>SPEC_PAN.n(panOf(pan,x))})}
      t.mute=!!mu&&str(mu,'value')==='true';t.solo=str(ch,'solo')==='true';
      for(const d of devs)if(str(d,'deviceRole')!=='instrument'){const m=fxOf(d,t.id);if(m)t.fx.push(m)}
      for(const sd of ftF32bKids(ftF32bKid(ch,'Sends'),'Send')){const v=ftF32bKid(sd,'Volume'),en=ftF32bKid(sd,'Enable');if(en&&str(en,'value')==='false')continue;
        sendQ.push({t,dest:str(sd,'destination'),pre:str(sd,'type')==='pre',lv:v?clamp(lin(v,num(v,'value',0)),0,2):0})}
      const ds=str(ch,'destination');if(ds)destQ.push({t,ds})};
    const instOf=devs=>{for(const d of devs){if(str(d,'deviceRole')!=='instrument')continue;const st=ftF32bKid(d,'State'),J=st?states.get(str(st,'path')):null;
        if(str(d,'deviceVendor')==='Fortuan'&&J&&J.inst&&PRESETS[J.inst.preset])return{inst:J.inst};
        const pk=FT32B.PLUG[d.tagName];return{foreign:(str(d,'deviceName')||str(d,'name')||d.tagName)+(pk?' ('+pk+')':'')}}return null};
    const standIn=(nm,col,why)=>{const pre=/drum|kit|kick|808|909|perc|battery|rack|beat/i.test(why||nm)?'drums':'saw',t=mkTrack('inst',pre,nm,col);if(pre==='drums')ensurePads(t.inst);
      const k=(why||'no instrument')+' → '+PRESETS[pre].name;R.stand[k]=(R.stand[k]||0)+1;return t};
    const walk=(el,parent)=>{const ch=ftF32bKid(el,'Channel'),role=str(ch,'role'),ct=str(el,'contentType').split(/\s+/).filter(Boolean),kids=ftF32bKids(el,'Track'),nm=str(el,'name')||'Track',col=ftF32Col(str(el,'color'))||undefined;
      if(role==='master'){TRM.set(idOf(el),'master');CHM.set(idOf(ch),'master');const vol=ftF32bKid(ch,'Volume');
        if(vol){NS.master=Math.round(dbOf(lin(vol,num(vol,'value',1)))*10)/10;if(idOf(vol))PM.set(idOf(vol),{aid:'m:master',n:x=>SPEC_MASTER.n(dbOf(lin(vol,x)))})}
        for(const d of ftF32bKids(ftF32bKid(ch,'Devices'))){const m=fxOf(d,'master');if(m)NS.mfx.push(m)}kids.forEach(k=>walk(k,parent));return}
      const kind=role==='effect'?'return':kids.length||role==='submix'||ct.includes('tracks')?'group':ct.includes('notes')?'inst':ct.includes('audio')||ch?'audio':null;
      if(!kind){oth('tracks of type '+(ct.join(' ')||'unknown'));return}
      const devs=ch?ftF32bKids(ftF32bKid(ch,'Devices')):[];let t;
      if(kind==='inst'){const I=instOf(devs);if(I&&I.inst){t=mkTrack('inst',I.inst.preset,nm,col);t.inst=JSON.parse(JSON.stringify(I.inst))}else t=standIn(nm,col,I&&I.foreign)}
      else{t=mkTrack('audio',null,nm,col);t.kind=kind}
      if(parent)t.grp=parent.id;NS.tracks.push(t);R.tracks++;TRM.set(idOf(el),t);if(ch){CHM.set(idOf(ch),t);chanSet(t,ch,devs)}
      kids.forEach(k=>walk(k,kind==='group'?t:parent))};
    for(const el of ftF32bKids(ftF32bKid(P,'Structure')))if(el.tagName==='Track')walk(el,null);else if(el.tagName==='Channel')oth('channels outside a track')
    for(const q of sendQ){const r=CHM.get(q.dest);if(!r||r==='master'||r.kind!=='return'||!(q.lv>0))continue;(q.t.sends=q.t.sends||{})[r.id]=q.lv;if(q.pre)(q.t.sendPre=q.t.sendPre||{})[r.id]=true}
    for(const q of destQ){const g=CHM.get(q.ds);if(g&&g!=='master'&&g.kind==='group'&&g!==q.t&&!q.t.grp)q.t.grp=g.id}
    /* the arrangement */
    const twins=new Map(),place=(t,need)=>{if(t.kind===need)return t;const k=t.id+need;if(twins.has(k))return twins.get(k);
      const n=need==='inst'?standIn(t.name+' notes',t.color,'notes on an audio track'):mkTrack('audio',null,t.name+' audio',t.color);if(t.grp)n.grp=t.grp;else if(t.kind==='group')n.grp=t.id;
      NS.tracks.splice(NS.tracks.indexOf(t)+1,0,n);R.tracks++;twins.set(k,n);return n};
    const autoQ=[],clipIn=(cl,tk,unit)=>{if(!tk||tk==='master'){oth('clips on the master or outside a track');return}
      const start=Math.max(0,cv(num(cl,'time',0),unit)),len=cv(num(cl,'duration',0),unit),cu=str(cl,'contentTimeUnit')||unit,off=cv(num(cl,'playStart',0),cu);if(!(len>0))return;
      const name=str(cl,'name')||tk.name||'Clip',mute=str(cl,'enable')==='false',notes=[];let au=null;
      const collect=(el,shift,u,lo,hi)=>{for(const c of el.children){const g=c.tagName;
        if(g==='Notes'){for(const n of ftF32bKids(c,'Note')){const s=cv(num(n,'time',0),u)+shift;if(s<lo-1e-9||s>=hi-1e-9)continue;if(n.children.length)R.expr++;
            notes.push({p:clamp(Math.round(num(n,'key',60)),0,127),s,l:Math.max(1/128,Math.min(cv(num(n,'duration',.25),u),hi-s)),v:clamp(num(n,'vel',.8),0,1)})}}
        else if(g==='Lanes')collect(c,shift,str(c,'timeUnit')||u,lo,hi);
        else if(g==='Clips'){const iu=str(c,'timeUnit')||u;for(const ic of ftF32bKids(c,'Clip')){if(str(ic,'enable')==='false')continue;const it=cv(num(ic,'time',0),iu),id=cv(num(ic,'duration',0),iu),icu=str(ic,'contentTimeUnit')||iu;
            collect(ic,shift+it-cv(num(ic,'playStart',0),icu),icu,Math.max(lo,shift+it),Math.min(hi,shift+it+id))}}
        else if(g==='Audio'||g==='Warps'){if(!au)au=c}else if(g==='Points')R.clipAuto++}};
      collect(cl,0,cu,-Infinity,Infinity);
      const ls=cl.getAttribute('loopStart'),le=cl.getAttribute('loopEnd'),L0=ls!=null?cv(parseFloat(ls),cu):0,L1=le!=null?cv(parseFloat(le),cu):NaN;
      const fu=str(cl,'fadeTimeUnit')||unit;
      if(au){const W=au.tagName==='Warps'?au:null,A=W?ftF32bKid(W,'Audio'):au,fe=ftF32bKid(A,'File'),src=fe&&auds.get(str(fe,'path'));
        if(!src){R.missing.push(str(cl,'name')||str(fe,'path')||name);return}if(isFinite(L1)&&L1-L0>0&&len>L1-off+1e-6)R.audioLoops++;
        const t=place(tk,'audio'),c=mkClip({start,len,off,name:str(cl,'name')||(BUFS.get(src.id)||{}).name||name,buf:src.id,dur:src.dur,gain:0,fi:Math.max(0,cv(num(cl,'fadeInTime',0),fu)),fo:Math.max(0,cv(num(cl,'fadeOutTime',0),fu)),mute});
        if(W){const wu=str(W,'timeUnit')||cu,wc=str(W,'contentTimeUnit')||'seconds',pts=ftF32bKids(W,'Warp').map(w=>({b:cv(num(w,'time',0),wu),s:clamp(wc==='beats'?num(w,'contentTime',0)*60/bpm:num(w,'contentTime',0),0,src.dur)})).sort((a,b)=>a.b-b.b);
          for(let i=1;i<pts.length;i++)if(pts[i].b<=pts[i-1].b)pts[i].b=pts[i-1].b+.001;
          const nat=pts.length===2&&Math.abs(pts[0].b)<1e-6&&Math.abs(pts[0].s)<1e-6&&Math.abs(pts[1].b-pts[1].s*bpm/60)<=1e-6*Math.max(1,pts[1].b);
          if(pts.length>=2&&!nat)c.warp={on:true,pts}}
        t.clips.push(c);R.clips++;return}
      let N=notes;if(isFinite(L1)&&L1-L0>1e-6&&off+len>L1+1e-6){const L=L1-L0,base=notes.filter(n=>n.s>=L0-1e-9&&n.s<L1-1e-9);N=notes.filter(n=>n.s<L1-1e-9);
        for(let k=0;L1+k*L<off+len;k++)for(const n of base){const s=n.s-L0+L1+k*L;if(s<off+len)N.push({...n,s,l:Math.min(n.l,L1+(k+1)*L-s)})}R.loops++}
      if(!N.length&&!notes.length&&!cl.getElementsByTagName('Notes').length){oth('clips with content this app does not read');return}
      const t=place(tk,'inst');N.sort((a,b)=>a.s-b.s||a.p-b.p);t.clips.push(mkClip({start,len,off,name,notes:N,mute}));R.clips++;R.notes+=N.length};
    const lanes=(el,tk,unit)=>{for(const c of el.children){const g=c.tagName;
      if(g==='Lanes')lanes(c,c.hasAttribute('track')?TRM.get(str(c,'track')):tk,str(c,'timeUnit')||unit);
      else if(g==='Clips'){const u=str(c,'timeUnit')||unit;for(const cl of ftF32bKids(c,'Clip'))clipIn(cl,tk,u)}
      else if(g==='Points')autoQ.push({e:c,unit:str(c,'timeUnit')||unit});
      else if(g==='Notes'||g==='Audio'||g==='Warps')oth('content placed straight on a lane');}};
    const AR=ftF32bKid(P,'Arrangement'),AL=ftF32bKid(AR,'Lanes'),AU=str(AL,'timeUnit')||'beats';if(AL)lanes(AL,null,AU);
    for(const{e,unit}of autoQ){const tg=ftF32bKid(e,'Target'),M=PM.get(str(tg,'parameter'));if(!M){R.skipAuto++;continue}const u=str(e,'timeUnit')||unit,pts=[];
      for(const q of ftF32bKids(e)){if(!/Point$/.test(q.tagName))continue;const s=q.getAttribute('value');let v=s==='true'?1:s==='false'?0:parseFloat(s);if(!isFinite(v))continue;
        pts.push({b:Math.max(0,cv(num(q,'time',0),u)),v:clamp(M.n(v),0,1)})}
      if(!pts.length)continue;pts.sort((a,b)=>a.b-b.b);const A=NS.pauto[M.aid]=(NS.pauto[M.aid]||[]).concat(pts);A.sort((a,b)=>a.b-b.b);R.points+=pts.length}
    const TA=ftF32bKid(AR,'TempoAutomation');if(TA){const u=str(TA,'timeUnit')||AU,pts=ftF32bKids(TA).filter(q=>/Point$/.test(q.tagName)).map(q=>({b:Math.max(0,cv(num(q,'time',0),u)),bpm:clamp(num(q,'value',bpm),20,999),ramp:str(q,'interpolation')==='linear'})).sort((a,b)=>a.b-b.b);
      if(pts.length&&pts[0].b<1e-6){NS.bpm=pts[0].bpm;if(pts[0].ramp)NS.tempoRamp0=true;pts.shift()}if(pts.length)NS.tempo=pts}
    if(ftF32bKid(AR,'TimeSignatureAutomation'))oth('time signature changes');
    const end=Math.max(16,...NS.tracks.flatMap(t=>t.clips.map(c=>c.start+c.len))),MK=ftF32bKid(AR,'Markers'),mu=str(MK,'timeUnit')||AU;
    const marks=ftF32bKids(MK,'Marker').map(m=>({b:Math.max(0,cv(num(m,'time',0),mu)),name:str(m,'name')||'Marker',color:ftF32Col(str(m,'color'))})).sort((a,b)=>a.b-b.b);
    marks.forEach((m,i)=>{const nx=i+1<marks.length?marks[i+1].b:m.b+Math.ceil(Math.max(end-m.b,16)/4)*4;if(nx-m.b>1e-6)NS.sections.push({id:rid(),name:m.name.slice(0,60),start:m.b,len:nx-m.b,color:m.color||'#4cc9f0'})});
  }finally{S=keep}
  const tx=n=>{const e=MD&&ftF32bKid(MD,n);return e?String(e.textContent||'').trim():''},info={};
  if(tx('Title'))info.title=tx('Title').slice(0,200);if(tx('Artist'))info.artist=tx('Artist').slice(0,200);if(tx('Album'))info.album=tx('Album').slice(0,200);
  if(tx('Genre'))info.tags=tx('Genre').split(/\s*[,;]\s*/).filter(Boolean).slice(0,24);
  {const lines=tx('Comment').split('\n'),k=lines.findIndex(l=>/^Key: /.test(l));if(k>=0){info.key=lines[k].slice(5).trim().slice(0,24);lines.splice(k,1)}const n=lines.join('\n').trim();if(n)info.notes=n}
  if(Object.keys(info).length)NS.info=info;NS.ftDawproject={from:str(ftF32bKid(P,'Application'),'name')||'',v:R.version};
  const name=(info.title||String(file&&file.name||'DAWproject').replace(/\.dawproject$/i,'')).slice(0,80);FT32B.last=R;return{S:NS,name,report:R}}
/* the import report, in plain words */
function ftF32ImpReport(R){const L=[],list=o=>Object.entries(o).map(([k,n])=>n>1?k+' ×'+n:k).join(', '),pl=(n,w)=>n+' '+w+(n===1?'':'s');
  L.push(`${pl(R.tracks,'track')}, ${pl(R.clips,'clip')}, ${pl(R.notes,'note')}, ${pl(R.audio,'audio file')}, ${pl(R.points,'automation point')}.`);
  if(Object.keys(R.stand).length)L.push('Instruments from other apps got a stand-in you can swap: '+list(R.stand)+'.');
  if(Object.keys(R.plugins).length)L.push('Plug-ins left out: '+list(R.plugins)+'.');
  if(Object.keys(R.devices).length)L.push('Devices of other apps left out: '+list(R.devices)+'.');
  if(R.missing.length)L.push('Audio not inside the file, so these clips were left out: '+R.missing.slice(0,6).join(', ')+(R.missing.length>6?' and '+(R.missing.length-6)+' more':'')+'.');
  if(R.skipAuto)L.push(pl(R.skipAuto,'automation lane')+' of plug-ins, sends or note expressions left out.');if(R.clipAuto)L.push(pl(R.clipAuto,'clip automation lane')+' left out.');
  if(R.loops)L.push(pl(R.loops,'looped MIDI clip')+' written out as repeated notes.');if(R.audioLoops)L.push(pl(R.audioLoops,'looped audio clip')+' play once; repeat them with copies.');
  if(R.expr)L.push(pl(R.expr,'note')+' with expressions came across as plain notes.');if(R.sig)L.push('Time signature '+R.sig+': Fortuan 4:2:1 shows bars of 4/4; every note stays at its place.');
  if(R.resampled)L.push(pl(R.resampled,'audio file')+' in a format other than WAV or FLAC went through the browser and may be resampled.');
  const o=Object.keys(R.other);if(o.length)L.push('Also left out: '+list(R.other)+'.');return L}
async function ftF32ImportFile(f){if(!f)return false;if(typeof pFull==='function'&&pFull())return false;toast('Reading the DAWproject file…');let r;
  try{r=await ftF32Import(f)}catch(e){askChoice('Could not open the DAWproject',(e&&e.message||String(e))+' Nothing was changed.',[{label:'OK',v:1,cls:'pri'}]);return false}
  const id='p'+rid();PJ.list.push({id,name:r.name,S:r.S,dirty:true});try{saveProjects()}catch(e){}try{if(typeof WS==='object'&&WS.on)wsClose()}catch(e){}switchProject(id);
  try{if(typeof wsDropBlank==='function')wsDropBlank(id)}catch(e){}
  askChoice('DAWproject opened','Opened as a new project, '+r.name+'. '+ftF32ImpReport(r.report).join(' ')+' Save it to keep it as a Fortuan 4:2:1 song.',[{label:'OK',v:1,cls:'pri'}]);return true}
async function ftF32ImportPick(){let f=null;
  if(window.showOpenFilePicker){try{const[h]=await showOpenFilePicker({id:'fortuan-dawproject',types:[{description:'DAWproject',accept:{'application/zip':['.dawproject']}}]});f=await h.getFile()}catch(e){if(e&&e.name==='AbortError')return false;f=null}}
  if(!f)f=await new Promise(res=>{const i=document.createElement('input');i.type='file';i.accept='.dawproject';i.onchange=()=>res(i.files&&i.files[0]||null);i.click()});
  return ftF32ImportFile(f)}
Object.assign(FT_HOOKS.dawproject,{import:ftF32ImportFile,pick:ftF32ImportPick,read:ftF32Import,importReport:ftF32ImpReport,lastImport:()=>FT32B.last});
