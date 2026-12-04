/* v0.6xx (task FT-F32a, lane I2): DAWproject export. The open song becomes a .dawproject file (DAWproject 1.0, checked against
   Project.xsd and MetaData.xsd of github.com/bitwig/dawproject, MIT) that Bitwig, Studio One, Cubase and other hosts open: tempo (and the
   tempo map), 4/4, tracks with their channels (volume, pan, mute, solo, sends pre or post, groups as folder tracks with a submix channel,
   returns as effect channels, the master), MIDI clips with notes and velocities, audio clips as 32-bit float WAV inside the file (exact)
   with warps for their speed, clip fades and offsets, sections as markers, automation of volume, pan, master and device knobs, song
   info in metadata.xml. EQ, Compressor, Gate and Limiter become the standard DAWproject devices; every other device and instrument is
   written as a Fortuan device with its settings in devices/*.json (other apps show it as missing). The report says what was dropped.
   On PF_HOOKS (zipWriter, audioOf, encodeAudio, songInfo); no change to the .421 file. Command file.exportDawproject; FT_HOOKS.dawproject.
   NB needs: nothing (the export reads the song, not the engine). */
const FT32={V:'1.0',last:null,UNIT:{dB:'decibel',Hz:'hertz','%':'percent',s:'seconds',st:'semitones'},
  EQT:{highpass:'highPass',lowpass:'lowPass',lowshelf:'lowShelf',highshelf:'highShelf',peaking:'bell',notch:'notch',bandpass:'bandPass'}};
function ftF32Esc(s){return String(s==null?'':s).replace(/[\x00-\x08\x0b\x0c\x0e-\x1f￾￿]/g,'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&apos;'})[c])}
function ftF32Num(v){v=+v;if(!isFinite(v))v=0;const r=Math.round(v*1e9)/1e9;return String(Object.is(r,-0)?0:r)}
/* a tiny XML tree: E(name, attrs, ...children); attributes with null or undefined are left out */
function ftF32E(n,a,...k){return{n,a:a||{},k:k.flat(9).filter(Boolean)}}
function ftF32Ser(e,ind){ind=ind||'';let s=ind+'<'+e.n;for(const[k,v]of Object.entries(e.a))if(v!=null&&v!=='')s+=' '+k+'="'+ftF32Esc(typeof v==='number'?ftF32Num(v):v)+'"';
  if(e.t!=null)return s+'>'+ftF32Esc(e.t)+'</'+e.n+'>\n';if(!e.k.length)return s+'/>\n';return s+'>\n'+e.k.map(c=>ftF32Ser(c,ind+'  ')).join('')+ind+'</'+e.n+'>\n'}
function ftF32Col(c){c=String(c||'');if(/^#[0-9a-f]{6}$/i.test(c))return c.toLowerCase();if(/^#[0-9a-f]{3}$/i.test(c))return('#'+c[1]+c[1]+c[2]+c[2]+c[3]+c[3]).toLowerCase();return null}
/* builds the project: {xml, meta, files:[{path, bytes}], report:{...}}; reads S, changes nothing */
async function ftF32Build(o){o=o||{};const PS=S,R={devices:{},instruments:{},curves:0,autoSkip:{},nex:0,mutedNotes:0,missing:[],gain:0,tracks:0,clips:0,notes:0,audio:0,points:0};
  let nid=0;const ID=()=>'id'+(++nid),files=[],used=new Set(),bufPath=new Map(),pid=new Map()/* automation id -> parameter element id */;
  const tempoId=ID(),tempo=ftF32E('Tempo',{id:tempoId,name:'Tempo',unit:'bpm',value:PS.bpm||120,min:20,max:999}),sigE=ftF32E('TimeSignature',{id:ID(),numerator:4,denominator:4});
  const devState=(obj)=>{const path='devices/'+String(files.filter(f=>f.path.startsWith('devices/')).length+1).padStart(3,'0')+'.json';files.push({path,bytes:new TextEncoder().encode(JSON.stringify(obj)),deflate:true});return ftF32E('State',{path})};
  /* one device of a track (t) or of the master (t null): the standard DAWproject device when one fits, else a Fortuan device */
  const device=(t,m)=>{const G=FXDEF[m.type]||{},nm=G.name||m.type,role=G.midi?'noteFX':'audioFX',devId=ID(),P=m.p||{},sec=ms=>(+ms||0)/1000;
    const params=[];let pi=0;
    for(const[k,d]of Object.entries(G.p||{})){if(typeof P[k]!=='number')continue;const id=ID();pid.set('f:'+(t?t.id:'master')+':'+m.id+':'+k,{id,v:x=>specD(d).v(x)});
      params.push(ftF32E('RealParameter',{id,name:k,parameterID:pi++,unit:FT32.UNIT[d[3]]||'linear',value:P[k],min:d[0],max:d[1]}))}
    const base={id:devId,name:nm,deviceName:nm,deviceRole:role,deviceVendor:'Fortuan',deviceID:'fortuan.'+m.type,loaded:'true'};
    const head=[params.length?ftF32E('Parameters',{},params):null,ftF32E('Enabled',{id:ID(),name:'On/Off',value:m.on===false?'false':'true'}),devState({type:m.type,on:m.on!==false,p:P})];
    if(m.type==='eq'){const B=(P.bands||[]).filter(b=>FT32.EQT[b.t]).map((b,i)=>ftF32E('Band',{type:FT32.EQT[b.t],order:/pass/.test(b.t)&&b.sl?Math.max(1,Math.round(b.sl/6)):undefined},
        ftF32E('Freq',{id:ID(),unit:'hertz',value:b.f}),ftF32E('Gain',{id:ID(),unit:'decibel',value:b.g||0}),ftF32E('Q',{id:ID(),unit:'linear',value:b.q||.7}),ftF32E('Enabled',{id:ID(),value:b.on?'true':'false'})));
      return ftF32E('Equalizer',base,head,B,ftF32E('OutputGain',{id:ID(),unit:'decibel',value:P.out||0}))}
    if(m.type==='comp')return ftF32E('Compressor',base,head,ftF32E('Attack',{id:ID(),unit:'seconds',value:sec(P.attack)}),ftF32E('AutoMakeup',{id:ID(),value:'false'}),
      ftF32E('OutputGain',{id:ID(),unit:'decibel',value:P.makeup||0}),ftF32E('Ratio',{id:ID(),unit:'linear',value:P.ratio||1}),ftF32E('Release',{id:ID(),unit:'seconds',value:sec(P.release)}),ftF32E('Threshold',{id:ID(),unit:'decibel',value:P.threshold||0}));
    if(m.type==='gate')return ftF32E('NoiseGate',base,head,ftF32E('Attack',{id:ID(),unit:'seconds',value:sec(P.att)}),ftF32E('Range',{id:ID(),unit:'decibel',value:P.floor??-80}),
      ftF32E('Ratio',{id:ID(),unit:'linear',value:P.ratio||2}),ftF32E('Release',{id:ID(),unit:'seconds',value:sec(P.rel)}),ftF32E('Threshold',{id:ID(),unit:'decibel',value:P.thr??-40}));
    if(m.type==='limit')return ftF32E('Limiter',base,head,ftF32E('Attack',{id:ID(),unit:'seconds',value:sec(P.look)}),ftF32E('InputGain',{id:ID(),unit:'decibel',value:P.gain||0}),
      ftF32E('OutputGain',{id:ID(),unit:'decibel',value:P.out||0}),ftF32E('Release',{id:ID(),unit:'seconds',value:sec(P.rel)}),ftF32E('Threshold',{id:ID(),unit:'decibel',value:P.ceil??-.3}));
    R.devices[nm]=(R.devices[nm]||0)+1;return ftF32E('BuiltinDevice',base,head)};
  const instDev=t=>{const I=t.inst;if(!I)return null;const nm=(PRESETS[I.preset]&&PRESETS[I.preset].name)||I.preset||'Instrument';R.instruments[nm]=(R.instruments[nm]||0)+1;
    return ftF32E('BuiltinDevice',{id:ID(),name:nm,deviceName:nm,deviceRole:'instrument',deviceVendor:'Fortuan',deviceID:'fortuan.inst.'+I.preset,loaded:'true'},
      ftF32E('Enabled',{id:ID(),name:'On/Off',value:'true'}),devState({inst:I}))};
  /* channels: every track gets one; ids first, so sends and destinations can point at channels written later */
  const CH=new Map(),TR=new Map();for(const t of PS.tracks){CH.set(t.id,ID());TR.set(t.id,ID())}const masterCh=ID(),masterTr=ID();
  const gOf=t=>{const g=t.grp&&PS.tracks.find(x=>x.id===t.grp);return g&&g.kind==='group'&&g!==t?g:null};
  const chan=(t)=>{const role=t.kind==='group'?'submix':t.kind==='return'?'effect':'regular',g=gOf(t),volId=ID(),panId=ID();
    pid.set('t:'+t.id+':vol',{id:volId,v:x=>SPEC_VOL.v(x)});pid.set('t:'+t.id+':pan',{id:panId,v:x=>(SPEC_PAN.v(x)+1)/2});
    const dev=[instDev(t),...(t.fx||[]).map(m=>device(t,m))].filter(Boolean),sends=[];
    if(t.kind!=='return')for(const[r,lv]of Object.entries(t.sends||{})){if(!(lv>0)||!CH.has(r))continue;const rt=PS.tracks.find(x=>x.id===r);if(!rt||rt.kind!=='return')continue;
      sends.push(ftF32E('Send',{id:ID(),name:rt.name,destination:CH.get(r),type:(t.sendPre||{})[r]?'pre':'post'},ftF32E('Volume',{id:ID(),name:'Send',unit:'linear',value:lv,min:0,max:2})))}
    return ftF32E('Channel',{id:CH.get(t.id),name:t.name,role,audioChannels:2,destination:g?CH.get(g.id):masterCh,solo:t.solo?'true':'false'},
      dev.length?ftF32E('Devices',{},dev):null,ftF32E('Mute',{id:ID(),name:'Mute',value:t.mute?'true':'false'}),ftF32E('Pan',{id:panId,name:'Pan',unit:'normalized',value:((+t.pan||0)+1)/2,min:0,max:1}),
      sends.length?ftF32E('Sends',{},sends):null,ftF32E('Volume',{id:volId,name:'Volume',unit:'linear',value:+t.vol||0,min:0,max:2}))};
  const ctype=t=>t.kind==='group'?'tracks':t.kind==='inst'?'notes':'audio';
  const track=t=>{R.tracks++;return ftF32E('Track',{id:TR.get(t.id),name:t.name,color:ftF32Col(t.color),contentType:ctype(t),loaded:'true'},chan(t),PS.tracks.filter(x=>gOf(x)===t).map(track))};
  const struct=PS.tracks.filter(t=>!gOf(t)).map(track);
  pid.set('m:master',{id:ID(),v:x=>{const db=SPEC_MASTER.v(x);return db<=-60?0:Math.pow(10,db/20)}});
  const mDev=(PS.mfx||[]).map(m=>device(null,m));
  struct.push(ftF32E('Track',{id:masterTr,name:'Master',contentType:'audio',loaded:'true'},ftF32E('Channel',{id:masterCh,name:'Master',role:'master',audioChannels:2,solo:'false'},
    mDev.length?ftF32E('Devices',{},mDev):null,ftF32E('Mute',{id:ID(),name:'Mute',value:'false'}),ftF32E('Pan',{id:ID(),name:'Pan',unit:'normalized',value:.5,min:0,max:1}),
    ftF32E('Volume',{id:pid.get('m:master').id,name:'Volume',unit:'linear',value:(PS.master??0)<=-60?0:Math.pow(10,(PS.master??0)/20),min:0,max:2}))));
  /* the arrangement: one lane per track with its clips and its automation */
  const bpm=PS.bpm||120;
  const audioFile=async id=>{if(bufPath.has(id))return bufPath.get(id);const A=await PF_HOOKS.audioOf(id,{wait:o.wait??60000});if(!A){bufPath.set(id,null);return null}
    const e=BUFS.get(id);let nm=fileSafe(String(e&&e.name||'Audio '+(bufPath.size+1)).replace(/\.[a-z0-9]{2,4}$/i,'')).replace(/[^\w .()-]+/g,'_').slice(0,60)||'Audio',p='audio/'+nm+'.wav';
    for(let j=2;used.has(p.toLowerCase());j++)p='audio/'+nm+' '+j+'.wav';used.add(p.toLowerCase());
    const bytes=await PF_HOOKS.encodeAudio(A.F,A.sr,'wav32f');files.push({path:p,bytes,deflate:false});const r={path:p,sr:A.sr,ch:A.ch,dur:A.len/A.sr};bufPath.set(id,r);R.audio++;return r};
  const clipE=async(t,c)=>{const at={time:+c.start||0,duration:+c.len||0,playStart:+c.off||0,contentTimeUnit:'beats',name:c.name||undefined,enable:c.mute?'false':undefined};
    if(c.notes){const N=[];for(const n of c.notes){if(n.m){R.mutedNotes++;continue}if(n.nex)R.nex++;N.push(ftF32E('Note',{time:+n.s||0,duration:Math.max(1e-6,+n.l||0),channel:0,key:Math.max(0,Math.min(127,Math.round(n.p))),vel:Math.max(0,Math.min(1,n.v??.8)),rel:.5}))}
      R.notes+=N.length;R.clips++;return ftF32E('Clip',at,ftF32E('Notes',{id:ID()},N))}
    if(c.buf==null)return null;const A=await audioFile(c.buf);if(!A){R.missing.push(c.name||t.name);return null}
    if(c.gain)R.gain++;if(c.fi||c.fo)Object.assign(at,{fadeTimeUnit:'beats',fadeInTime:+c.fi||0,fadeOutTime:+c.fo||0});
    const W=c.warp&&c.warp.on&&Array.isArray(c.warp.pts)&&c.warp.pts.length>1?c.warp.pts.map(q=>ftF32E('Warp',{time:+q.b,contentTime:+q.s})):[ftF32E('Warp',{time:0,contentTime:0}),ftF32E('Warp',{time:A.dur*bpm/60,contentTime:A.dur})];
    R.clips++;return ftF32E('Clip',at,ftF32E('Warps',{id:ID(),timeUnit:'beats',contentTimeUnit:'seconds'},ftF32E('Audio',{id:ID(),timeUnit:'seconds',channels:A.ch,sampleRate:A.sr,duration:A.dur},ftF32E('File',{path:A.path})),W))};
  const points=(aid)=>{const P=(PS.pauto||{})[aid],T=pid.get(aid);if(!Array.isArray(P)||!P.length)return null;if(!T){const k=aid.split(':')[0];R.autoSkip[k]=(R.autoSkip[k]||0)+1;return null}
    const pts=P.slice().sort((a,b)=>a.b-b.b).map(q=>{if(q.c)R.curves++;R.points++;return ftF32E('RealPoint',{time:+q.b||0,value:T.v(+q.v||0),interpolation:'linear'})});
    return ftF32E('Points',{id:ID(),timeUnit:'beats'},ftF32E('Target',{parameter:T.id}),pts)};
  const lanes=[];
  for(const t of PS.tracks){const C=[];for(const c of(t.clips||[]).slice().sort((a,b)=>a.start-b.start)){const e=await clipE(t,c);if(e)C.push(e)}
    const A=Object.keys(PS.pauto||{}).filter(k=>{const m=/^(?:t|f):([^:]+):/.exec(k);return m&&m[1]===t.id}).map(points).filter(Boolean);
    if(C.length||A.length)lanes.push(ftF32E('Lanes',{id:ID(),track:TR.get(t.id)},C.length?ftF32E('Clips',{id:ID()},C):null,A))}
  {const A=Object.keys(PS.pauto||{}).filter(k=>k==='m:master'||k.startsWith('f:master:')).map(points).filter(Boolean);if(A.length)lanes.push(ftF32E('Lanes',{id:ID(),track:masterTr},A))}
  for(const k of Object.keys(PS.pauto||{}))if(!/^(?:t|f|m):/.test(k)&&(PS.pauto[k]||[]).length){const x=k.split(':')[0];R.autoSkip[x]=(R.autoSkip[x]||0)+1}
  const marks=(PS.sections||[]).slice().sort((a,b)=>a.start-b.start).map(s=>ftF32E('Marker',{time:+s.start||0,name:s.name||'Section',color:ftF32Col(s.color)}));
  let tempoAuto=null;try{if(typeof tmapOn==='function'&&tmapOn()){const G=tmapSegs();tempoAuto=ftF32E('TempoAutomation',{id:ID(),timeUnit:'beats',unit:'bpm'},ftF32E('Target',{parameter:tempoId}),
    G.map((g,i)=>ftF32E('RealPoint',{time:g.b,value:g.bpm,interpolation:g.ramp?'linear':'hold'})))}}catch(e){}
  const arr=ftF32E('Arrangement',{id:ID()},ftF32E('Lanes',{id:ID(),timeUnit:'beats'},lanes),marks.length?ftF32E('Markers',{id:ID()},marks):null,tempoAuto);
  const proj=ftF32E('Project',{version:FT32.V},ftF32E('Application',{name:'Fortuan 4:2:1',version:typeof VERSION==='string'?VERSION:'0'}),ftF32E('Transport',{},tempo,sigE),ftF32E('Structure',{},struct),arr);
  const I=PF_HOOKS.songInfo?PF_HOOKS.songInfo(PS):{},tx=(n,v)=>{if(!v)return null;const e=ftF32E(n,{});e.t=String(v);return e};
  const cmt=[I.key?'Key: '+I.key:'',I.notes||''].filter(Boolean).join('\n');
  const meta=ftF32E('MetaData',{},tx('Title',I.title||(curP()&&curP().name)||''),tx('Artist',I.artist),tx('Album',I.album),tx('Genre',(I.tags||[]).join(', ')),tx('Comment',cmt));
  const head='<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n';
  return{xml:head+ftF32Ser(proj),meta:head+ftF32Ser(meta),files,report:R}}
/* the ZIP: project.xml and metadata.xml first, then the device settings and the audio (stored, audio barely shrinks) */
async function ftF32Pack(B){const W=PF_HOOKS.zipWriter(),te=new TextEncoder();await W.add('project.xml',te.encode(B.xml),{deflate:true});await W.add('metadata.xml',te.encode(B.meta),{deflate:true});
  for(const f of B.files){if(f.deflate)await W.add(f.path,f.bytes,{deflate:true});else W.raw(f.path,new Blob([f.bytes]),{method:0,crc:pfCrc(f.bytes),usize:f.bytes.length})}return W.finish()}
/* the report, in plain words: what other apps get and what was left out */
function ftF32Report(R){const L=[],list=o=>Object.entries(o).map(([k,n])=>n>1?k+' ×'+n:k).join(', ');
  const pl=(n,w)=>n+' '+w+(n===1?'':'s');L.push(`${pl(R.tracks,'track')}, ${pl(R.clips,'clip')}, ${pl(R.notes,'note')}, ${pl(R.audio,'audio file')}, ${pl(R.points,'automation point')}.`);
  if(Object.keys(R.instruments).length)L.push('Instruments written as Fortuan devices (other apps show them as missing; the notes come across): '+list(R.instruments)+'.');
  if(Object.keys(R.devices).length)L.push('Effects written as Fortuan devices (other apps show them as missing): '+list(R.devices)+'. EQ, Compressor, Gate and Limiter come across as standard devices.');
  if(R.missing.length)L.push('Left out, the audio is missing: '+R.missing.slice(0,6).join(', ')+(R.missing.length>6?' and '+(R.missing.length-6)+' more':'')+'.');
  if(R.curves)L.push(R.curves===1?'1 curved automation segment became a straight line.':R.curves+' curved automation segments became straight lines.');
  const sk=Object.values(R.autoSkip).reduce((a,b)=>a+b,0);if(sk)L.push(sk+(sk===1?' automation lane of an instrument knob, a macro or a send was':' automation lanes of instrument knobs, macros or sends were')+' left out.');
  if(R.gain)L.push(R.gain+(R.gain===1?' clip has':' clips have')+' clip gain, which DAWproject 1.0 has no place for.');if(R.nex)L.push(R.nex+(R.nex===1?' note':' notes')+' with slides or pressure go across as plain notes.');
  if(R.mutedNotes)L.push(R.mutedNotes+(R.mutedNotes===1?' muted note was':' muted notes were')+' left out.');return L}
async function ftF32Export(){const p=curP(),base=fileSafe(String(p&&p.name||'Song').replace(/\.(421|audiolab)$/i,'')),fn=base+'.dawproject';let h=null;
  if(window.showSaveFilePicker){try{h=await showSaveFilePicker({suggestedName:fn,id:'fortuan-dawproject',types:[{description:'DAWproject',accept:{'application/zip':['.dawproject']}}]})}catch(e){if(e&&e.name==='AbortError')return false;h=null}}
  toast('Writing the DAWproject file…');let B,blob;try{B=await ftF32Build();blob=await ftF32Pack(B)}catch(e){askChoice('Could not export the DAWproject',(e&&e.message||String(e))+' Your song was not changed.',[{label:'OK',v:1,cls:'pri'}]);return false}
  FT32.last=B.report;let where=fn+' in your Downloads folder';
  if(h){const w=await h.createWritable();await w.write(blob);await w.close();where=h.name}else pfDownload(blob,fn);
  askChoice('DAWproject exported','Saved as '+where+'. '+ftF32Report(B.report).join(' '),[{label:'OK',v:1,cls:'pri'}]);return true}
FT_HOOKS.dawproject={build:ftF32Build,pack:ftF32Pack,report:ftF32Report,export:ftF32Export,last:()=>FT32.last};
