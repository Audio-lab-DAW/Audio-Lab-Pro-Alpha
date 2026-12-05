/* v0.6xx (task FT-F3b, lane I2): the S-curve, the shape F3 left out (one curve number c cannot hold it). Picking "S-curve" on a segment (F3's right-click
   menu) or as the shape of a range fade (S4's menu) puts a point in the middle of the segment, halfway in time and value: the first half gets
   Slow start (c 0.5), the second half Fast start (c -0.5), so the line leaves slowly, moves fastest in the middle and settles slowly. Plain points,
   so playback, renders, the .421 file and 421Brain read it unchanged (no NB needs). One undo step. A flat segment or one shorter than 1/64 beat
   stays straight. Hook FT_HOOKS.curveShapes.sCurve(id,a,all). Names ftF3b*. */
const FTF3B={c:.5,min:1/64};
FT_SHAPES.push({k:'s',n:'S-curve',c:'s',d:'slow start, fast middle, slow end (adds a point in the middle)'});
/* split the segment that starts at point a of lane id into two halves; returns the new middle point or null */
function ftF3bSplit(id,a){const L=(S.pauto||{})[id];if(!L)return null;const i=L.indexOf(a);if(i<0||i>=L.length-1)return null;const z=L[i+1];
  if(z.b-a.b<FTF3B.min||Math.abs(z.v-a.v)<1e-6){delete a.c;return null}
  const m={b:(a.b+z.b)/2,v:(a.v+z.v)/2,c:-FTF3B.c};a.c=FTF3B.c;L.splice(i+1,0,m);return m}
function ftF3bApply(id,a,all){const set=uvAInSel(id)?PSEL.set:null,T=[];
  if(all&&set&&set.size)for(const k of uvASelIds()){const L=(S.pauto||{})[k];if(!L)continue;for(let i=1;i<L.length;i++)if(set.has(L[i-1])&&set.has(L[i]))T.push([k,L[i-1]])}
  if(!T.length)T.push([id,a]);pushUndo();let n=0;
  for(const[k,q]of T){const m=ftF3bSplit(k,q);if(m){n++;if(set&&set.has(q))set.add(m)}uvATouch('p:'+k,paOwner(k))}dirty=true;changed(false);return Math.max(n,T.length)}
{const _a=ftcApply;ftcApply=function(id,a,c,all){return c==='s'?ftF3bApply(id,a,all):_a.apply(this,arguments)}}
/* S4's range fades: draw the fade straight, then turn each moving segment inside the range into an S (same undo step) */
{const _d=fts4Draw;fts4Draw=function(id,r,kind,shk){if((shk||FTS4.shape)!=='s')return _d.apply(this,arguments);const n=_d.call(this,id,r,kind,'lin');if(!n)return n;
  const L=(S.pauto||{})[id]||[],e=1e-6,A=L.filter((q,i)=>i<L.length-1&&q.b>=r.a-e&&L[i+1].b<=r.b+e);for(const q of A)ftF3bSplit(id,q);uvATouch('p:'+id,paOwner(id));return n}}
Object.assign(FT_HOOKS.curveShapes,{apply:ftcApply,sCurve:ftF3bApply,split:ftF3bSplit});FT_HOOKS.rangeDraw.draw=fts4Draw;
