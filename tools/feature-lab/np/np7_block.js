/* v0.000 (task NP 7, lane V): songs with a tempo map (bpm changes, ramps) play, export, record and bounce in 421Brain. The engine
   counts beats at one tempo (the scene's bpm, S.bpm); before, a tempo map played every change at the song's first tempo and the
   export (nbBounceOk's tempo test) and stems fell back to the web engine. Now, while a tempo map is on, everything the page
   hands the engine is put on the engine's straight beat line: a beat b goes as w(b) = secOf(b)*S.bpm/60 (the same second at the
   first tempo; before the first change w(b) = b). Through one wrapper of nbApi (cached, a Proxy): the scene of 'project' and
   'bounce' (MIDI clips' start, length and notes, their pitch bend and controller lanes, audio clips' start; their source spans
   and fades are seconds already), 'bounce' from/to and its automation, 'play' beat, 'loop' a/b, 'auto' lanes' points; the
   takes coming back ('rec' events, record off, the takes of a crash) go the other way (beatOf). A changed tempo map sends the
   project, the lanes and the loop again (and a playing song starts again from the playhead). Tempo-synced devices and
   instruments still follow the song's first tempo (the engine has one bpm). A clip's Bounce and a Freeze keep their own rules
   (task NP 6, the warp is off inside them). No tempo map: nothing changes (the same calls, bit for bit); the web engine is
   unchanged. Names np..., NPTM. */
const NPTM={n:0,skip:0,key:'',sent:0,last:null,P:new WeakMap()};
function npTmOn(){try{return !NPTM.skip&&typeof tmapOn==='function'&&tmapOn()}catch(e){return false}}
function npTmW(b){b=+b||0;return secOf(b)*S.bpm/60}
function npTmU(w){return beatOf((+w||0)*60/S.bpm)}
function npTmClip(c){if(!c||typeof c!=='object')return c;const cs=+c.s||0,cl=c.l==null?1e9:+c.l,off=+c.off||0,s=npTmW(cs),e=npTmW(cs+cl),o=Object.assign({},c,{s,l:Math.max(1e-6,e-s),off:0});
  if(Array.isArray(c.notes))o.notes=c.notes.filter(n=>n&&(+n.s||0)>=off&&(+n.s||0)<off+cl).map(n=>{const a=cs+(+n.s||0)-off,z=Math.min(a+(n.l==null?.25:+n.l),cs+cl),wa=npTmW(a);return Object.assign({},n,{s:wa-s,l:Math.max(1e-4,npTmW(z)-wa)})});
  if(c.cc&&typeof c.cc==='object'){o.cc={};for(const k in c.cc){const L=c.cc[k];o.cc[k]=Array.isArray(L)?L.filter(q=>q&&(+q.b)>=off&&(+q.b)<=off+cl).map(q=>Object.assign({},q,{b:npTmW(cs+(+q.b)-off)-s})):L}}
  return o}
function npTmScene(sc){if(!sc||!Array.isArray(sc.nodes))return sc;NPTM.sent++;
  return Object.assign({},sc,{nodes:sc.nodes.map(n=>{if(!n||(!n.clips&&!n.aclips))return n;const o=Object.assign({},n);
    if(Array.isArray(n.clips))o.clips=n.clips.map(npTmClip);
    if(Array.isArray(n.aclips))o.aclips=n.aclips.map(a=>Object.assign({},a,{at:npTmW(a.at)}));return o})})}
function npTmAuto(js){if(js==null)return js;let L;try{L=typeof js==='string'?JSON.parse(js):js}catch(e){return js}if(!Array.isArray(L))return js;
  const W=L.map(o=>{if(!o||!Array.isArray(o.pts))return o;const p=o.pts.slice();for(let i=0;i<p.length;i+=3)p[i]=npTmW(p[i]);return Object.assign({},o,{pts:p})});
  return typeof js==='string'?JSON.stringify(W):W}
function npTmTakes(r){if(!r||!Array.isArray(r.takes)||!npTmOn())return r;return Object.assign({},r,{takes:r.takes.map(q=>q&&q.beat!=null?Object.assign({},q,{beat:npTmU(q.beat)}):q)})}
function npTmArgs(c,a){if(!a||typeof a!=='object'||!npTmOn())return a;
  if(c==='play'&&a.beat!=null)return Object.assign({},a,{beat:Math.max(0,npTmW(a.beat))});
  if(c==='loop'&&a.on)return Object.assign({},a,{a:npTmW(a.a),b:npTmW(a.b)});
  if(c==='auto'&&a.list!=null)return Object.assign({},a,{list:npTmAuto(a.list)});
  return a}
function npTmApi(A){if(!A||typeof A!=='object')return A;let P=NPTM.P.get(A);if(P)return P;
  /* the target is an empty object (the bridge's API object may be frozen: a Proxy on it could not hand back wrapped functions) */
  const o=A;P=new Proxy({},{has(_,k){return k in o},get(_,k){const v=o[k];if(typeof v!=='function')return v;
    if(k==='project')return(sc,bufs,...r)=>v.call(o,npTmOn()?npTmScene(sc):sc,bufs,...r);
    if(k==='bounce')return(sc,bufs,opt,...r)=>{if(!npTmOn())return v.call(o,sc,bufs,opt,...r);const q=Object.assign({},opt);if(q.from!=null)q.from=npTmW(q.from);if(q.to!=null)q.to=npTmW(q.to);if(q.auto!=null)q.auto=npTmAuto(q.auto);NPTM.last={from:q.from,to:q.to};return v.call(o,npTmScene(sc),bufs,q,...r)};
    if(k==='cmd')return(c,a,...r)=>v.call(o,c,npTmArgs(c,a),...r);
    if(k==='record'||k==='recList')return(...a)=>Promise.resolve(v.apply(o,a)).then(npTmTakes);
    if(k==='on')return(f,...r)=>v.call(o,e=>f(e&&e.ev==='rec'?npTmTakes(e):e),...r);
    return v.bind(o)}});
  NPTM.P.set(A,P);return P}
try{const _api=nbApi;nbApi=function(){return npTmApi(_api.apply(this,arguments))}}catch(e){}
/* the export and stems take a song with a tempo map too (nbBounceOk's tempo test was the only reason they went to the web engine) */
try{const _ok=nbBounceOk;nbBounceOk=function(b0,b1,only){if(_ok.apply(this,arguments))return true;try{return !!(npTmOn()&&NBE.on&&NBE.ready&&!only&&nbApi()&&nbApi().bounce)}catch(e){return false}}}catch(e){}
/* a clip's Bounce and a Freeze (task NP 6) keep their own timing rules: no warp inside them */
try{const _bx=npBxRender;npBxRender=async function(){NPTM.skip++;try{return await _bx.apply(this,arguments)}finally{NPTM.skip--}}}catch(e){}
/* a changed tempo map (or first tempo) while 421Brain plays: the project, the lanes and the loop go again */
function npTmWatch(){try{if(typeof NBE!=='object'||!NBE.on||!NBE.ready)return;const k=npTmOn()?tmapKey()+'|'+S.bpm:'';if(k===NPTM.key)return;const was=NPTM.key;NPTM.key=k;
  if(was===''&&k==='')return;NBE.sent='';NBA.pre='';NBA.sent='';NBE.loop='\u0000';NPTM.n++;if(play.on&&NBE.last)NBE.last.pass=-1}catch(e){}}
setInterval(npTmWatch,400);
/* end of task NP 7 */
