/* v0.526 (task FT-S1): time verbs (UX1 pick S1, on F2's arranger moves). One range across every track: draw it with Alt + right-drag on the
   clips (the dashed box; if no range is drawn the selected clips' span is used, then the loop). Duplicate time puts a copy of the range right
   after it and moves everything after it later; Insert time opens an empty gap of the same length at the start of the range; Delete time removes
   the range and closes the gap. All three go through ftAmEdit (clips of every track, automation, tempo and signature changes, sections and the
   loop move together), one undo step each. L loops the range (L again turns it off; Mod+L stays MIDI learn). Commands time.loop (L), time.duplicate
   (Mod+Shift+D), time.insert, time.delete. Hook FT_HOOKS.timeVerbs = {range(), duplicate(), insert(), del(), loop()}. Nothing runs while idle. */
function ftTvRange(){let a=null,b=null,src='';
  if(typeof SELR!=='undefined'&&SELR&&SELR.b1-SELR.b0>FTAM.E){a=SELR.b0;b=SELR.b1;src='range'}
  else if(SELCS&&SELCS.size){let lo=1e12,hi=-1;for(const t of S.tracks)for(const c of t.clips)if(SELCS.has(c.id)){lo=Math.min(lo,c.start);hi=Math.max(hi,c.start+c.len)}if(hi>lo){a=lo;b=hi;src='clips'}}
  if(a==null&&S.loopRange&&S.loopRange.b-S.loopRange.a>FTAM.E){a=S.loopRange.a;b=S.loopRange.b;src='loop'}
  return a==null?null:{a:Math.max(0,a),b:Math.max(0,b),src}}
function ftTvNeed(){const r=ftTvRange();if(!r||r.b-r.a<=FTAM.E)toast('Draw a time range first: Alt + right-drag over the clips. It covers every track.');return r&&r.b-r.a>FTAM.E?r:null}
const ftTvBars=L=>{const p=barPos(0).len||4,n=L/p;return Math.abs(n-Math.round(n))<.001?Math.round(n)+' bar'+(Math.round(n)===1?'':'s'):+(+L).toFixed(2)+' beats'};
function ftTvSel(a,b){try{SELCS.clear()}catch(e){}if(typeof SELR!=='undefined'){const o=SELR;SELR={b0:a,b1:b,r0:o?Math.min(o.r0,o.r1):0,r1:o?Math.max(o.r0,o.r1):Math.max(0,S.tracks.length-1)}}dirty=true}
function ftTvDup(){const r=ftTvNeed();if(!r)return false;const L=r.b-r.a;if(!ftAmEdit('copy',r.a,L,r.b))return false;ftTvSel(r.b,r.b+L);toast(`Duplicated ${ftTvBars(L)} on every track, right after the range. Everything after it moved later. Undo brings it back.`);return true}
function ftTvIns(){const r=ftTvNeed();if(!r)return false;const L=r.b-r.a;if(!ftAmEdit('insert',r.a,L))return false;ftTvSel(r.a,r.b);toast(`Inserted ${ftTvBars(L)} of empty time on every track. Everything after it moved later. Undo brings it back.`);return true}
function ftTvDel(){const r=ftTvNeed();if(!r)return false;const L=r.b-r.a;if(!ftAmEdit('delete',r.a,L))return false;try{selClear()}catch(e){}toast(`Deleted ${ftTvBars(L)} on every track and closed the gap. Undo brings it back.`);return true}
function ftTvLoop(){const r=ftTvRange();if(!r){toast('Select clips or draw a range first (Alt + right-drag), then press L to loop it.');return false}
  const lr=S.loopRange,same=!!(lr&&!lr.id&&Math.abs(lr.a-r.a)<1e-6&&Math.abs(lr.b-r.b)<1e-6&&S.loop);
  if(same){S.loop=false;S.loopRange=null;syncTransportUI();if(play.on){stop();start()}changed(false);toast('Loop is off. The whole song plays again.');return true}
  S.loopRange={a:r.a,b:r.b};S.loop=true;if(!play.on)pos=r.a;syncTransportUI();dirty=true;if(play.on){stop();start()}changed(false);toast(`Looping ${ftTvBars(r.b-r.a)} (bar ${barPos(r.a).bar+1}). Press L again to turn it off.`);return true}
try{for(const[id,l,d,ic,run] of[['time.loop','Loop the selected range or clips','L','M4 9V7a2 2 0 0 1 2-2h8l-2-2M16 11v2a2 2 0 0 1-2 2H6l2 2',ftTvLoop],
  ['time.duplicate','Duplicate time (the range, on every track)','Mod+Shift+D','M3 6h7v8H3zM10 6h7v8h-7',ftTvDup],
  ['time.insert','Insert time (empty gap the size of the range)','','M10 4v12M4 7v6M16 7v6M7 10h6',ftTvIns],
  ['time.delete','Delete time (the range, closing the gap)','','M4 10h12M7 5l-3 5 3 5M13 5l3 5-3 5',ftTvDel]]){SCA.push({id,g:'edit',l,d,ic,run});SCM.set(id,SCA[SCA.length-1])}}catch(e){}
FT_HOOKS.timeVerbs={range:ftTvRange,duplicate:ftTvDup,insert:ftTvIns,del:ftTvDel,loop:ftTvLoop};
