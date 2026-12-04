/* v0.6xx (task FT-F34, lane I2): genre starter projects. Four ready-to-play songs to start from: psytrance in the Electric Universe
   style (145 BPM, A minor, melodic twister lead over a rolling bass), full-on (145, G), progressive (138, F, offbeat bass, plucks) and
   techno (130, A, offbeat bass, acid line). Each has the whole form as sections (DJ intro and outro of kick and hats, build, breakdown,
   drop) with clips in every section, so Play sounds at once. Only instruments and effects 421Brain plays: Kick designer, Psy Bass,
   Acid, Drum kit, the basic synth (pad, pluck), Pro EQ, Echo delay, Space reverb. Shown on the start screen (Genre starters) and as the
   command file.genreStarter; the .421 files of the four are in templates/genre/ (made by tools/ui-tests/taskFT_F34.py). */
const FT34={G:{
  psy:{n:'Psytrance, Electric Universe style',t:'Psytrance',d:'145 BPM in A minor: rolling bass, twisting lead, pads. Long DJ intro.',bpm:145,root:45,kick:'psyroll',bass:'fract',bp:'kbbb',lead:'acid',lp:'psy',
    seq:[0,0,12,0,3,0,7,0,5,0,10,0,3,7,0,12],prog:[0,0,-4,-2],form:[['Intro','intro',32],['Build-up','build',16],['Breakdown','break',16],['Drop','drop',32],['Break 2','break',8],['Drop 2','drop',32],['Outro','intro',16]]},
  full:{n:'Full-on psytrance',t:'Full-on',d:'145 BPM in G minor: bright rolling bass, melodic pluck arp.',bpm:145,root:43,kick:'psyzap',bass:'fobr',bp:'kbbb',lead:'pluck',lp:'',
    seq:[0,3,7,12,7,3,0,3,7,10,15,10,7,3,7,12],prog:[0,-4,-2,-5],form:[['Intro','intro',16],['Build-up','build',16],['Breakdown','break',16],['Drop','drop',32],['Outro','intro',16]]},
  prog:{n:'Progressive psytrance',t:'Progressive',d:'138 BPM in F minor: offbeat bass, plucks with delay.',bpm:138,root:41,kick:'melodic',bass:'progoff',bp:'off2',lead:'pluck',lp:'',
    seq:[0,-1,7,-1,3,-1,10,-1,0,-1,7,-1,5,-1,3,-1],prog:[0,0,-4,-2],form:[['Intro','intro',32],['Groove','groove',32],['Breakdown','break',16],['Drop','drop',32],['Outro','intro',16]]},
  techno:{n:'Techno',t:'Techno',d:'130 BPM in A minor: offbeat bass, acid line, open hats.',bpm:130,root:45,kick:'techno',bass:'prog',bp:'off1',lead:'acid',lp:'classic',
    seq:[0,-1,12,0,-1,3,0,-1,10,0,-1,7,0,12,-1,0],prog:[0,0,0,0],form:[['Intro','intro',16],['Groove','groove',32],['Breakdown','break',16],['Drop','drop',32],['Outro','intro',16]]}},
  ORD:['psy','full','prog','techno'],SC:{intro:'#4cc9f0',build:'#f5c84c',groove:'#3ecf8e',break:'#b583ff',drop:'#ff6b6b'},
  PARTS:{intro:['kick','hats'],build:['kick','bass','hats','lead'],groove:['kick','bass','hats','lead'],break:['pad','pluck','lead'],drop:['kick','bass','hats','lead','pad','pluck']}};
/* the notes of one part for one section (beats from the clip's start); bar = the song bar the section starts on */
function ftF34Notes(g,part,kind,bars){const G=FT34.G[g],n=[],chord=b=>G.prog[Math.floor((b%8)/2)],beats=bars*4;
  if(part==='kick'){for(let b=0;b<beats;b++)n.push({p:36,s:b,l:.25,v:.98});return n}
  if(part==='bass'){const on=G.bp==='kbbb'?[.25,.5,.75]:G.bp==='off2'?[.5,.75]:[.5];
    for(let b=0;b<beats;b++){const r=G.root+chord(Math.floor(b/4));on.forEach((o,i)=>n.push({p:r,s:b+o,l:G.bp==='off1'?.4:.2,v:[.9,.75,.82][i]||.85}))}return n}
  if(part==='hats'){const clap=kind!=='intro';for(let b=0;b<beats;b++){n.push({p:46,s:b+.5,l:.2,v:g==='techno'?.62:.55});
      if(g!=='techno'||kind==='drop')n.push({p:42,s:b+.25,l:.1,v:.28},{p:42,s:b+.75,l:.1,v:.32});if(clap&&b%2===1)n.push({p:39,s:b,l:.2,v:.8})}
    if(kind!=='intro')n.push({p:49,s:0,l:1,v:.7});return n}
  if(part==='pad'){for(let bar=0;bar<bars;bar+=2){const o=chord(bar),c=o===0?[0,3,7]:o===-4?[-4,0,3]:o===-2?[-2,2,5]:[-5,-2,2];c.forEach(x=>n.push({p:G.root+12+x,s:bar*4,l:8,v:.6}))}return n}
  if(part==='pluck'){for(let b=0;b<beats;b++){const o=chord(Math.floor(b/4)),up=[0,3,7,12].map(x=>G.root+24+o+x);for(let k=0;k<2;k++)n.push({p:up[(b*2+k)%4],s:b+k*.5,l:.35,v:k?.58:.72})}return n}
  if(part==='lead'){const L=G.lead==='acid'?G.root+12:G.root+24;for(let b=0;b<beats;b++){const o=chord(Math.floor(b/4));for(let k=0;k<4;k++){const x=G.seq[((b%4)*4+k)%16];if(x<0)continue;
      n.push({p:L+o+x+(kind==='drop'&&b%16>=12?2:0),s:b+k*.25,l:.2,v:k===0?.9:.7})}}return n}
  return n}
/* builds the song (a fresh S) for genre g without touching the open project */
function ftF34Make(g){const G=FT34.G[g];if(!G)throw new Error('no such genre starter: '+g);const keep=S;let NS;
  try{NS={bpm:G.bpm,loop:true,click:false,master:0,tracks:[],sections:[]};S=NS;
    const T=(kind,pre,name,col,ex)=>{const t=mkTrack(kind,pre,name,col);if(ex)Object.assign(t.inst,ex);NS.tracks.push(t);return t};
    const tr={kick:T('inst','kick','Kick','#ff6b6b',{...kickParams(G.kick)}),bass:T('inst','psyb',g==='techno'?'Offbeat bass':'Rolling bass','#4c8dff',{...psbParams(G.bass),ipk:G.bass}),
      hats:T('inst','drums','Hats and clap','#f5c84c',{gain:.75}),
      lead:G.lead==='acid'?T('inst','acid',g==='techno'?'Acid line':'Twister lead','#ff9a3c',{...acidParams(G.lp),ipk:G.lp,gain:.28}):T('inst','pluck','Lead pluck','#ff9a3c',{gain:.34}),
      pad:T('inst','pad','Pad','#b583ff'),pluck:T('inst','pluck','Arp','#4cc9f0',{gain:.3})};
    ensurePads(tr.hats.inst);
    let at=0;for(const[name,kind,bars]of G.form){NS.sections.push({id:rid(),name,start:at,len:bars*4,color:FT34.SC[kind]});
      for(const part of FT34.PARTS[kind]){if(part==='lead'&&kind==='break'&&g!=='psy')continue;const notes=ftF34Notes(g,part,kind,bars);if(notes.length)tr[part].clips.push(mkClip({start:at,len:bars*4,name:name,notes}))}
      at+=bars*4}
    const eq=mkFx('eq');if(eq.p.bands&&eq.p.bands[0]){eq.p.bands[0].on=true;eq.p.bands[0].f=38}tr.bass.fx.push(eq);
    const dl=mkFx('delay');dl.p.sync=g==='prog'?'1/4 dotted':'1/8 dotted';dl.p.mix=g==='prog'?30:20;const rl=mkFx('reverb');rl.p.mix=18;tr.lead.fx.push(dl,rl);
    const rp=mkFx('reverb');rp.p.decay=4.5;rp.p.mix=40;tr.pad.fx.push(rp);const da=mkFx('delay');da.p.ping=true;da.p.mix=22;tr.pluck.fx.push(da,mkFx('reverb'));
    NS.ftGenre=g}finally{S=keep}return NS}
function ftF34Open(g){const G=FT34.G[g];if(!G)return false;let NS;try{NS=ftF34Make(g)}catch(e){toast('The starter could not be made: '+(e&&e.message||e));return false}
  if(typeof pFull==='function'&&pFull())return false;const id='p'+rid();PJ.list.push({id,name:G.t+' starter',S:NS});try{saveProjects()}catch(e){}
  try{if(typeof WS==='object'&&WS.on)wsClose()}catch(e){}switchProject(id);try{if(typeof wsDropBlank==='function')wsDropBlank(id)}catch(e){}
  toast(`New project from the ${G.t} starter: ${G.bpm} BPM, ${NS.sections.length} sections. Press Space to play.`);return true}
function ftF34Menu(x,y){openMenu(x,y,FT34.ORD.map(g=>{const G=FT34.G[g];return{label:G.n,sub:G.d,act:()=>ftF34Open(g)}}))}
function ftF34Tiles(){return FT34.ORD.map(g=>{const G=FT34.G[g];return`<button class="wsTile" data-a="ftgen" data-g="${g}" title="A new project from the ${esc(G.n)} starter: ${esc(G.d)}"><b>${esc(G.t)}</b><small>${G.bpm} BPM</small></button>`}).join('')}
/* one compact row of four, so the start screen's column keeps its height (the column would squeeze its other tiles) */
{const st=document.createElement('style');st.textContent='.ws .wsG.ftg34{grid-template-columns:repeat(4,minmax(0,1fr));flex-shrink:0}.ws .wsG.ftg34 .wsTile{padding:6px 10px;gap:1px}';document.head.appendChild(st)}
/* the start screen: a Genre starters row above My templates */
{const _b=wsBuild;wsBuild=function(){const had=!!document.getElementById('wsS'),el=_b.apply(this,arguments);try{if(!had&&el&&!el.querySelector('[data-a="ftgen"]')){const my=el.querySelector('#wsMy'),h=my&&my.previousElementSibling;
  if(h){const t=document.createElement('div');t.className='wsT2 wsRise';t.textContent='Genre starters';const gr=document.createElement('div');gr.className='wsG wsRise ftg34';gr.innerHTML=ftF34Tiles();h.before(t,gr)}}}catch(e){}return el}}
{const _a=wsAct;wsAct=async function(b){if(b&&b.dataset&&b.dataset.a==='ftgen'){ftF34Open(b.dataset.g);return}return _a.apply(this,arguments)}}
FT_HOOKS.genres={list:()=>FT34.ORD.map(g=>({id:g,name:FT34.G[g].n,bpm:FT34.G[g].bpm})),make:ftF34Make,open:ftF34Open,menu:ftF34Menu};
