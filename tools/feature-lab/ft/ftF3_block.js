/* v0.538 (task FT-F3): automation curve shapes per segment in the track lanes (starred-group card F3). Right-click the line between two points of a
   parameter lane: a menu names seven shapes (straight, slow start, slower start, fast start, faster start, hold then jump, jump then hold). A shape is
   the curve value `c` of the point on the left of the segment, the same number the drag handle and the clip envelope editor already write, so playback,
   export and the engine read it unchanged (envAt, crvF). When both ends of the clicked segment are selected, every segment between selected points
   gets the shape. One click is one undo step. Hook FT_HOOKS.curveShapes = {shapes, segAt, apply}; names ftc*. Nothing runs while idle. */
const FT_SHAPES=[{k:'lin',n:'Straight',c:0,d:'a straight line to the next point'},
  {k:'ein',n:'Slow start',c:.5,d:'stays low, then rises'},{k:'ein2',n:'Slower start',c:1,d:'stays low longer, then rises'},
  {k:'eout',n:'Fast start',c:-.5,d:'rises at once, then eases in'},{k:'eout2',n:'Faster start',c:-1,d:'rises very fast, then eases in'},
  {k:'hold',n:'Hold, then jump',c:5,d:'a step: keeps the first value, jumps at the next point'},{k:'jump',n:'Jump, then hold',c:-5,d:'a step: jumps at once, keeps the new value'}];
const ftcShapeOf=c=>{c=+c||0;let b=FT_SHAPES[0],bd=1e9;for(const s of FT_SHAPES){const d=Math.abs(s.c-c);if(d<bd){bd=d;b=s}}return bd<.06?b:null};
function ftcSegAt(x,y){const LA=laneAt(x,y);if(!LA||x<X0||!LA.k.startsWith('p:'))return null;const id=LA.k.slice(2),pts=(S.pauto||{})[id];if(!pts||pts.length<2)return null;
  const b=V.x+(x-X0)/V.ppb;let j=-1;for(let i=1;i<pts.length;i++)if(b>=pts[i-1].b&&b<=pts[i].b){j=i;break}if(j<1)return null;
  const a=pts[j-1],z=pts[j],py=v=>LA.top+3+(1-v)*(LH-6);let d=1e9;
  for(let dx=-5;dx<=5;dx+=1){const bb=clamp(b+dx/V.ppb,a.b,z.b),t=(bb-a.b)/Math.max(1e-9,z.b-a.b),v=a.v+(z.v-a.v)*crvF(t,a.c);d=Math.min(d,Math.abs(py(v)-y))}
  if(d>10)return null;return{id,LA,pts,j,a,z}}
function ftcApply(id,a,c,all){const set=uvAInSel(id)?PSEL.set:null;const T=[];
  if(all&&set&&set.size)for(const k of uvASelIds()){const L=(S.pauto||{})[k];if(!L)continue;for(let i=1;i<L.length;i++)if(set.has(L[i-1])&&set.has(L[i]))T.push([k,L[i-1]])}
  if(!T.length)T.push([id,a]);pushUndo();for(const[k,q]of T){if(c)q.c=c;else delete q.c;uvATouch('p:'+k,paOwner(k))}dirty=true;changed(false);return T.length}
function ftcMenu(e){if((typeof RS!=='undefined'&&RS&&!RS.fake)||performance.now()-RSEND<450)return;const{x,y}=arrPt(e),H=paHit(x,y);if(H&&H.i>=0)return;
  const g=ftcSegAt(x,y);if(!g)return;e.preventDefault();e.stopImmediatePropagation();const cur=ftcShapeOf(g.a.c),all=uvAInSel(g.id)&&PSEL.set.has(g.a)&&PSEL.set.has(g.z);
  openMenu(e.clientX,e.clientY,[{head:all?'Shape of the selected segments':'Shape of this segment'},...FT_SHAPES.map(s=>({label:s.n,sub:s.d,check:cur?cur.k===s.k:false,act:()=>{const n=ftcApply(g.id,g.a,s.c,all);toast(n>1?`${s.n}: ${n} segments. Undo brings them back.`:`${s.n}. Undo brings it back.`)}}))])}
arr.addEventListener('contextmenu',ftcMenu,true);
FT_HOOKS.curveShapes={shapes:FT_SHAPES,segAt:ftcSegAt,apply:ftcApply,shapeOf:ftcShapeOf};
