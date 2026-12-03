/* v0.532 (task FH H36 part 2): Fit to headroom, the suggestions. For a moment over -1 dBFS, one suggestion per cause from fixed rules (no guessing), each with its reason:
   1. Kick and bass both mostly low (under 150 Hz) and within 6 dB of each other: duck the bass under the kick (Volume Shaper, as the Kick and bass lab's Lock does).
   2. One track with a sharp peak (crest over 12 dB), at least 30% of the moment, and a cut of 6 dB or less: a Clipper on it (H34).
   3. Three or more tracks of one group within 6 dB of each other: a Compressor on the group (one suggestion per group).
   4. Otherwise: lower that track by N dB (N from its own peak, in steps of 0.5 dB, at most 9 dB; more than that goes to the master).
   And always the plain way: lower the master by N dB. Nothing is applied here (part 3). Pure rules: FH_HOOKS.suggest(moment). Names: fhSug*, fhRole. */
const FH_TARGET=FH_HOT-.5;
/* a peak at the ceiling counts as over: the master's own ceiling holds it at -1.0 */
const fhOver=v=>v>FH_HOT-.05;
const fhRound5=v=>Math.ceil(v*2-1e-9)/2;
function fhRole(t){if(!t)return null;const n=String(t.name||''),pr=t.inst&&t.inst.preset||'';if(pr==='kick'||/\b(kick|bd|bassdrum)\b/i.test(n)||/kick/i.test(n)&&!/bass/i.test(n))return'kick';if(pr==='sbass'||/bass|sub\b|808/i.test(n)||/bass/i.test(pr))return'bass';return null}
const fhDbf=v=>(v<0?'−':'+')+(Math.round(Math.abs(v)*10)/10).toFixed(1);
function fhCut(m){return m.peak-FH_TARGET}
function fhTrim(m,q){const cut=Math.pow(10,m.peak/20)-Math.pow(10,FH_TARGET/20);if(!(cut>0))return null;if(cut>=q.amp*.9)return null;const g=1-cut/q.amp;const d=fhRound5(-20*Math.log10(g));return d>9?null:d}
function fhSuggest(m){const out=[];if(!m||!fhOver(m.peak))return out;const C=(m.causes||[]).filter(q=>q.amp>0),T=q=>trkById(q.id);
  let top=C.filter(q=>q.share>=.15).slice(0,3);if(!top.length)top=C.slice(0,1);const done=new Set(),cover=new Set();
  /* rule 1: kick and bass */
  const low=C.filter(q=>q.low>.6);let kick=null,bass=null;
  for(const a of low)for(const b of low){if(a===b||Math.abs(a.peak-b.peak)>6)continue;const ra=fhRole(T(a)),rb=fhRole(T(b));if(ra==='kick'&&rb==='bass'){kick=a;bass=b;break}}
  if(!kick&&low.length>=2&&Math.abs(low[0].peak-low[1].peak)<=6){const a=low[0],b=low[1];if(fhRole(T(a))!=='bass'||fhRole(T(b))!=='bass'){const ka=a.crest>=b.crest?a:b;kick=ka;bass=ka===a?b:a}}
  if(kick&&bass){out.push({kind:'duck',id:bass.id,src:kick.id,track:bass.name,from:kick.name,title:`Duck ${bass.name} under ${kick.name}`,
    why:`${kick.name} and ${bass.name} are both mostly under 150 Hz and within 6 dB of each other here (${fhDbf(kick.peak)} and ${fhDbf(bass.peak)} dBFS), so they add up at the same moment. Letting the bass step aside for each kick makes room instead of just lowering both. This is the Volume Shaper that the Kick and bass lab's Lock adds.`});done.add(bass.id);done.add(kick.id)}
  for(const q of top){if(done.has(q.id))continue;const t=T(q);if(!t)continue;const gr=grpOf(t);
    /* rule 3 first when it holds for this track's group */
    if(gr){const mates=C.filter(c=>{const u=T(c);return u&&u.grp===gr.id});const mx=Math.max(...mates.map(c=>c.peak));const close=mates.filter(c=>c.peak>=mx-6);
      if(close.length>=3){if(!cover.has(gr.id)){cover.add(gr.id);const sum=close.reduce((s,c)=>s+c.amp,0),gp=fhDbOf(sum),thr=Math.round(gp-6);
        out.push({kind:'comp',id:gr.id,track:gr.name,title:`Compress the group ${gr.name}`,thr,ratio:3,tracks:close.map(c=>c.id),why:`${close.length} tracks of the group ${gr.name} (${close.map(c=>c.name).join(', ')}) peak within 6 dB of each other at this moment. A compressor on the group (about ${thr} dBFS threshold, ratio 3:1) evens them out together instead of lowering each one.`});close.forEach(c=>done.add(c.id))}continue}}
    const cut=fhCut(m),trim=fhTrim(m,q);
    if(q.crest>12&&q.share>=.3&&cut<=6){out.push({kind:'clip',id:q.id,track:q.name,title:`Clip the peaks of ${q.name}`,cutDb:Math.round(cut*10)/10,
      why:`${q.name} has a sharp peak (${Math.round(q.crest)} dB between its peak and its average) and makes ${Math.round(q.share*100)}% of this moment. Cutting about ${Math.round(cut*10)/10} dB off its top with a Clipper takes the spike away and keeps its body at the same level.`});done.add(q.id);continue}
    if(trim!=null){out.push({kind:'trim',id:q.id,track:q.name,db:-trim,title:`Lower ${q.name} by ${trim} dB`,
      why:`${q.name} peaks at ${fhDbf(q.peak)} dBFS here and makes ${Math.round(q.share*100)}% of the moment. Lowering it ${trim} dB brings the master to about ${fhDbf(FH_TARGET)} dBFS (the song's own level for this moment; the exact figure depends on how the sounds add up).`});done.add(q.id)}
    else{if(!out.some(x=>x.kind==='master'))out.push({kind:'master',id:null,db:-fhRound5(fhCut(m)),title:`Lower the master by ${fhRound5(fhCut(m))} dB`,why:`${q.name} alone would need more than 9 dB of cut, which is too much for one track. The master is the simple way.`});done.add(q.id)}}
  if(!out.some(s=>s.kind==='master'))out.push({kind:'master',id:null,db:-fhRound5(fhCut(m)),title:`Or lower the master by ${fhRound5(fhCut(m))} dB`,why:`The plain way: every track stays as it is relative to the others and this moment lands at about ${fhDbf(FH_TARGET)} dBFS.`});
  return out}
function fhSongLine(R){if(!R||R.empty||!fhOver(R.peak))return'';const d=fhRound5(R.peak-FH_TARGET);return `<span title="Every moment of the song would then be under −1 dBFS. Open a moment to see finer options.">lowering the master by <b>${d} dB</b> brings the whole song under −1 dBFS</span>`}
const FH_KIND={duck:'Duck',clip:'Clip',comp:'Compress',trim:'Lower',master:'Master'};
function fhSugHtml(m){if(!m)return'';if(!fhOver(m.peak))return `<div class="fhs"><div class="fhe">This moment is under −1 dBFS: nothing to fit.</div></div>`;const S2=fhSuggest(m);
  return `<div class="fhs"><div class="fhsh" title="Fixed rules, not guesses: each line says why. Nothing is changed by looking.">Suggestions</div>`+S2.map((s,i)=>`<div class="fhg k-${s.kind}" data-s="${i}" title="${esc(s.why)}"><span class="fhk">${FH_KIND[s.kind]}</span><span class="fhgt"><b>${esc(s.title)}</b><small>${esc(s.why)}</small></span></div>`).join('')+`</div>`}
Object.assign(FH_HOOKS,{suggest:fhSuggest,role:fhRole});
