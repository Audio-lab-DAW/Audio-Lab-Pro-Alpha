/* task NB tempo (5 Dec, task NP 7's 'NB needs': tempo-synced devices follow the tempo map in 421Brain, alengine 0.57). Task NP 7
   puts every beat the page hands 421Brain on the engine's straight line (w = secOf(b)*S.bpm/60); this adds the song's own
   tempo to that scene as 'tmap': [[w, song beat, bpm], ...] at every tempo point, just before each one (a step), and every
   1/8 beat inside a ramp. Each block, 421Brain gives its devices and instruments the song's tempo and beat there (delays,
   echoes, LFOs, the Sidechain's pump, step sequencers, arpeggios and VST3 instruments' host tempo follow the map). No tempo
   map: the scene goes as before (no 'tmap'). Names nbTm... */
function nbTmTable(){try{if(!(typeof tmapOn==='function'&&tmapOn()))return null;const P=tmapSegs(),T=[],w=b=>secOf(b)*S.bpm/60,E=1e-6;let left=8192;
  for(let i=0;i<P.length;i++){const p=P[i],n=P[i+1];T.push([w(p.b),p.b,p.bpm]);if(!n)break;
    if(p.ramp){const L=n.b-p.b,k=Math.min(Math.max(0,left),Math.max(1,Math.ceil(L*8)));left-=k;for(let j=1;j<k;j++){const b=p.b+L*j/k;T.push([w(b),b,bpmAt(b)])}}
    if(n.b-E>p.b)T.push([w(n.b-E),n.b-E,p.ramp?n.bpm:p.bpm])}
  return T.length>1?T:null}catch(e){return null}}
try{const _sc=npTmScene;npTmScene=function(sc){const o=_sc.apply(this,arguments);try{const T=nbTmTable();if(T&&o&&typeof o==='object'&&o!==sc)o.tmap=T}catch(e){}return o}}catch(e){}
/* end of task NB tempo */
