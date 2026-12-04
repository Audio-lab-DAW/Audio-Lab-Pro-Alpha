/* v0.600 (task FT-F7b, lane I2): recording over earlier clips keeps them as takes. When a recording (audio, or notes outside the
   overdub mode) lands on clips already on the track, the part under the new take becomes Take 1 under the track and the new
   recording Take 2 (it plays). Recording again over the same range adds Take 3 and so on. The take lanes, comping by dragging,
   click for a whole take, Flatten, Undo and saving are lane J's (v0.434) and FT-F7a's; the comp is ordinary clips, so playback,
   export, freeze and 421Brain play it with no change. Works with every recording path (browser, lane J's worklet, 421Brain),
   because it looks at the clips the recording added once recStop has finished.
   Data: t.tk = {id, ftB:1, a, L, name, P:[{k, x0, x1, cl:[clip copies, start in beats from a]}], comp:[{x0,x1,k}]}. */
const FTF7B={snap:null,FADE:.015};
function ftF7bKind(c){return c&&!c.steps?(c.notes?'n':c.buf?'a':null):null}
/* the parts of clips that lie in a..b, cut out of the track (splitClip keeps every clip property right) */
function ftF7bCarve(t,O,a,b){for(const o of O)o.ftF7bSrc=o.id;const tg=c=>c.ftF7bSrc!=null;
 for(const c of[...t.clips])if(tg(c)&&c.start<a&&c.start+c.len>a)splitClip(t,c,a);
 for(const c of[...t.clips])if(tg(c)&&c.start<b&&c.start+c.len>b)splitClip(t,c,b);
 const out=t.clips.filter(c=>tg(c)&&c.start>=a-.011&&c.start+c.len<=b+.011&&c.start<b-1e-9&&c.start+c.len>a+1e-9);
 t.clips=t.clips.filter(c=>!out.includes(c));for(const c of t.clips)delete c.ftF7bSrc;return out}
function ftF7bCopy(c,a){const q=JSON.parse(JSON.stringify(c));q.start=c.start-a;delete q.ltTk;delete q.ltPass;delete q.ftF7bSrc;return q}
/* one recording C on track t over the clips O: a new take set, or one more lane on the take set over the same range */
function ftF7bTake(t,C,O){const a=C.start,L=C.len,T0=t.tk,kd=ftF7bKind(C);
 if(T0&&T0.ftB&&Math.abs(T0.a-a)<1e-6&&Math.abs(T0.L-L)<1e-6&&O.every(o=>o.ltTk===T0.id)){
  t.clips=t.clips.filter(c=>c!==C&&!O.includes(c));const k=Math.max(...T0.P.map(p=>p.k))+1;T0.P.push({k,x0:0,x1:L,cl:[ftF7bCopy(C,a)]});T0.comp=[{x0:0,x1:L,k}];return T0}
 if(T0){const old=T0.id;for(const c of t.clips)if(c.ltTk===old)delete c.ltTk}
 const part=ftF7bCarve(t,O,a,a+L);   /* the pieces splitClip makes copy the tag */
 t.clips=t.clips.filter(c=>c!==C);if(!part.length)return null;
 const x0=Math.max(0,Math.min(...part.map(c=>c.start))-a),x1=Math.min(L,Math.max(...part.map(c=>c.start+c.len))-a);
 const T={id:rid(),ftB:1,kd,a,L,name:(C.name||t.name+' take'),P:[{k:1,x0,x1,cl:part.map(c=>ftF7bCopy(c,a))},{k:2,x0:0,x1:L,cl:[ftF7bCopy(C,a)]}],comp:[{x0:0,x1:L,k:2}]};t.tk=T;return T}
/* the clips a recording added (not the loop take lanes' comp clips) and what they cover */
function ftF7bAfter(snap){const done=[];
 for(const t of S.tracks){const was=snap.get(t.id);if(!was)continue;const nw=t.clips.filter(c=>!was.has(c.id)&&!c.ltTk&&ftF7bKind(c));
  for(const C of nw){const kd=ftF7bKind(C);if(kd==='n'&&UI.ftF7ov)continue;
   const O=t.clips.filter(o=>o!==C&&!nw.includes(o)&&!o.mute&&ftF7bKind(o)===kd&&o.start<C.start+C.len-1e-6&&o.start+o.len>C.start+1e-6);if(!O.length)continue;
   const T=ftF7bTake(t,C,O);if(!T)continue;t.lanes=[...T.P.slice().reverse().map(p=>'tk:'+p.k),...(t.lanes||[]).filter(k=>!/^tk:/.test(k))];ltTkApply(t);done.push({t,n:T.P.length});break}}
 return done}
{const _rs=recStart;recStart=function(){try{FTF7B.snap=new Map(S.tracks.map(t=>[t.id,new Set(t.clips.map(c=>c.id))]))}catch(e){FTF7B.snap=null}return _rs.apply(this,arguments)}}
{const _rp=recStop;recStop=async function(){const snap=(REC.on||(typeof NBR!=='undefined'&&NBR.on))?FTF7B.snap:null;FTF7B.snap=null;const r=await _rp.apply(this,arguments);
  if(snap){try{const d=ftF7bAfter(snap);if(d.length){renderHeaders();changed(true);ltTkBump();
   toast('Recorded over earlier clips: they are kept as take lanes under the track'+(d.length>1?'s':'')+', the new take plays. Click a lane to use it, or drag across part of it.',{track:d[0].t.id})}}catch(e){console.warn('FT-F7b',e)}}
  return r}}
/* the comp: the parts of each lane's clips inside its pieces, short fades at the joins of audio */
{const _ap=ltTkApply;ltTkApply=function(t){const T=t&&t.tk;if(!T||!T.ftB)return _ap.apply(this,arguments);
  const old=t.clips.filter(c=>c.ltTk===T.id),sel=old.some(c=>c.id===selC);t.clips=t.clips.filter(c=>c.ltTk!==T.id);let first=null;
  T.comp.forEach((s,i)=>{const ln=T.P.find(p=>p.k===s.k);if(!ln)return;const A=T.a+s.x0,B=T.a+s.x1,lf=i>0&&Math.abs(T.comp[i-1].x1-s.x0)<1e-9,rt=i<T.comp.length-1&&Math.abs(T.comp[i+1].x0-s.x1)<1e-9;
   for(const q of ln.cl){const qa=T.a+q.start;if(qa>=B-1e-9||qa+q.len<=A+1e-9)continue;const tmp={clips:[]},c=JSON.parse(JSON.stringify(q));c.id=rid();c.start=qa;tmp.clips.push(c);
    splitClip(tmp,c,A);for(const p of[...tmp.clips])splitClip(tmp,p,B);
    for(const p of tmp.clips){if(p.start<A-.011||p.start+p.len>B+.011)continue;p.id=rid();p.ltTk=T.id;p.ltPass=s.k;
     if(!p.notes){const F=Math.min(FTF7B.FADE,p.len/4);if(lf&&Math.abs(p.start-A)<.011)p.fi=Math.max(p.fi||0,F);if(rt&&Math.abs(p.start+p.len-B)<.011)p.fo=Math.max(p.fo||0,F)}
     t.clips.push(p);if(!first)first=p}}});
  if(sel&&first)selC=first.id;changed(true);ltTkBump()}}
/* what each lane holds, in its row (drawn with the arrangement, nothing per frame) */
function ftF7bDraw(g,w,h){for(let i=0;i<S.tracks.length;i++){const t=S.tracks[i],T=t.tk;if(!T||!T.ftB||!t.lanes||HIDT.has(t))continue;let lo=127,hi=0;
 for(const p of T.P)for(const q of p.cl)for(const n of q.notes||[]){if(n.p<lo)lo=n.p;if(n.p>hi)hi=n.p}const rg=Math.max(6,hi-lo);
 t.lanes.forEach((key,j)=>{if(!/^tk:/.test(key))return;const top=AY+TRY[i]+V.th+j*LH-V.y;if(top>h||top+LH<AY)return;const ln=ltTkLane(t,key);if(!ln)return;
  const used=T.comp.filter(s=>s.k===ln.k),inU=b=>used.some(s=>b>=T.a+s.x0-1e-9&&b<T.a+s.x1-1e-9),cy=top+LH/2,hh=LH/2-3;
  for(const q of ln.cl){const qa=T.a+q.start,xa=X0+(qa-V.x)*V.ppb,xb=X0+(qa+q.len-V.x)*V.ppb;if(xb<X0||xa>w)continue;
   g.fillStyle='rgba(255,255,255,.16)';g.fillRect(Math.max(X0,xa),top+LH-3,Math.min(w,xb)-Math.max(X0,xa),1);
   if(q.notes){for(const pass of[0,1]){g.fillStyle=pass?'rgba(255,240,240,.92)':'rgba(200,200,210,.4)';for(const n of q.notes){if(n.m||n.s<q.off||n.s>=q.off+q.len)continue;const nb=qa+n.s-q.off;if(inU(nb)!==!!pass)continue;
      const x=X0+(nb-V.x)*V.ppb;if(x>w)continue;const ww=Math.max(2,Math.min(n.l,q.off+q.len-n.s)*V.ppb);if(x+ww<X0)continue;const y=top+LH-5-((n.p-lo)/rg)*(LH-19);g.fillRect(Math.max(X0,x),Math.round(y),ww-Math.max(0,X0-x),2)}}}
   else{const Pk=ltTkPeaks(q.buf);if(!Pk)continue;const spb=60/S.bpm*Pk.sr/512,c0=Math.max(X0,Math.floor(xa)),c1=Math.min(w,Math.ceil(xb));
    for(const pass of[0,1]){g.beginPath();for(let x=c0;x<c1;x++){const b=V.x+(x+.5-X0)/V.ppb;if(inU(b)!==!!pass)continue;const s0=(V.x+(x-X0)/V.ppb-qa+(q.off||0)),s1=s0+1/V.ppb;
      let i0=Math.max(0,Math.floor(s0*spb)),i1=Math.min(Pk.pk.length,Math.max(i0+1,Math.floor(s1*spb))),m=0;for(let z=i0;z<i1;z++)if(Pk.pk[z]>m)m=Pk.pk[z];if(!m)continue;const y=Math.max(.5,Math.min(1,m)*hh);g.rect(x,cy-y,1,2*y)}
     g.fillStyle=pass?'rgba(255,240,240,.9)':'rgba(200,200,210,.35)';g.fill()}}}})}}
{const _td=ltTkDraw;ltTkDraw=function(g,w,h){const r=_td.apply(this,arguments);try{ftF7bDraw(g,w,h)}catch(e){}return r}}
FT_HOOKS.takes.overRecord=t=>!!(t&&t.tk&&t.tk.ftB);
