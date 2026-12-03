/* v0.540 (task FT-S4): automation drawn over a time range, across clips, with shapes (UX1 pick S4, starred card). Draw a range (Alt + right-drag over the clips; with no range the
   selected clips' span, then the loop, are used), then right-click inside it on an open parameter lane: Fade in, Fade out, Swell, Dip or Hold, in the shape picked at the bottom of the
   menu (the seven shapes of F3). The points inside the range are replaced by two or three new ones; the points outside stay; the lane belongs to the track, so the line runs on across
   every clip under it without gaps. One undo step. Command auto.range opens the same menu on the first open parameter lane of the range. Hook FT_HOOKS.rangeDraw = {kinds, draw, range}.
   Names fts4*. Nothing runs while idle. */
const FTS4={shape:'lin'};
const FTS4_KINDS=[{k:'in',n:'Fade in',d:'from the bottom to the top'},{k:'out',n:'Fade out',d:'from the top to the bottom'},
  {k:'swell',n:'Swell',d:'up to the top in the middle and back'},{k:'dip',n:'Dip',d:'down to the bottom in the middle and back'},{k:'hold',n:'Hold',d:'one flat value over the range'}];
/* a right-click without a drag clears the range before the menu opens (the arranger's own rule), so the range is kept for a moment when the button goes down */
let FTS4_KEEP=null;
arr.addEventListener('pointerdown',e=>{if(e.button===2&&typeof SELR!=='undefined'&&SELR&&SELR.b1-SELR.b0>1e-6)FTS4_KEEP={s:{...SELR},t:performance.now()}},true);
function fts4Range(){if(FTS4_KEEP&&performance.now()-FTS4_KEEP.t<1500)return{a:FTS4_KEEP.s.b0,b:FTS4_KEEP.s.b1,src:'range'};const r=ftTvRange();return r&&r.b-r.a>1e-6?r:null}
function fts4Draw(id,r,kind,shk){const sh=FT_SHAPES.find(s=>s.k===(shk||FTS4.shape))||FT_SHAPES[0],c=sh.c;S.pauto=S.pauto||{};const old=S.pauto[id]||[],t=paOwner(id);
  if(!old.length&&!t)return 0;const e=1e-6,v0=envAt(old,r.a,.5),v1=envAt(old,r.b,.5),bef=old.filter(q=>q.b<r.a-e),aft=old.filter(q=>q.b>r.b+e),mid=(r.a+r.b)/2;let P;
  if(kind==='in')P=[{b:r.a,v:0},{b:r.b,v:1}];else if(kind==='out')P=[{b:r.a,v:1},{b:r.b,v:0}];
  else if(kind==='swell'||kind==='dip')P=[{b:r.a,v:v0},{b:mid,v:kind==='swell'?1:0},{b:r.b,v:v1}];else P=[{b:r.a,v:v0},{b:r.b,v:v0}];
  P.forEach((q,i)=>{if(i<P.length-1){const k=(P.length===3&&i===1)?-c:c;if(k)q.c=k}});
  const hold=bef.length&&Math.abs(bef[bef.length-1].v-P[0].v)>1e-6?[{b:r.a-1e-3,v:bef[bef.length-1].v}]:[];
  pushUndo();S.pauto[id]=[...bef,...hold,...P,...aft];if(t){t.lanes=t.lanes||[];if(!t.lanes.includes('p:'+id))t.lanes.push('p:'+id)}uvATouch('p:'+id,t);dirty=true;changed(false);return P.length}
function fts4Menu(cx,cy,id,r){const L=r.b-r.a;openMenu(cx,cy,[{head:'Draw over the range ('+ftTvBars(L)+')'},
  ...FTS4_KINDS.map(k=>({label:k.n,sub:k.d,act:()=>{if(fts4Draw(id,r,k.k))toast(k.n+' over '+ftTvBars(L)+' on this lane. Undo brings the old line back.')}})),
  {head:'Shape'},...FT_SHAPES.map(s=>({label:s.n,sub:s.d,check:FTS4.shape===s.k,act:()=>{FTS4.shape=s.k;toast('Shape: '+s.n+'. The next fade uses it.')}}))])}
function fts4Ctx(e){if((typeof RS!=='undefined'&&RS&&!RS.fake)||performance.now()-RSEND<450)return;const r=fts4Range();if(!r)return;const{x,y}=arrPt(e),H=paHit(x,y);if(H&&H.i>=0)return;
  const LA=laneAt(x,y);if(!LA||x<X0||!LA.k.startsWith('p:'))return;const b=V.x+(x-X0)/V.ppb;if(b<r.a||b>r.b)return;e.preventDefault();e.stopImmediatePropagation();if(FTS4_KEEP&&performance.now()-FTS4_KEEP.t<1500){SELR={...FTS4_KEEP.s};dirty=true}fts4Menu(e.clientX,e.clientY,LA.k.slice(2),r)}
arr.addEventListener('contextmenu',fts4Ctx,true);
function fts4Cmd(){const r=fts4Range();if(!r){toast('Draw a time range first (Alt + right-drag over the clips), then open a parameter lane on a track.');return false}
  const a=SELR?Math.min(SELR.r0,SELR.r1):0,z=SELR?Math.max(SELR.r0,SELR.r1):S.tracks.length-1;
  for(let i=a;i<=z;i++){const t=S.tracks[i];if(!t||!t.lanes)continue;const j=t.lanes.findIndex(k=>k.startsWith('p:'));if(j<0)continue;const bb=arr.getBoundingClientRect(),
    x=clamp(X0+((r.a+r.b)/2-V.x)*V.ppb,X0+10,bb.width-10),y=clamp(AY+TRY[i]+V.th+j*LH-V.y+LH/2,AY+4,bb.height-4);fts4Menu(bb.left+x,bb.top+y,t.lanes[j].slice(2),r);return true}
  toast('Open a parameter lane on a track in the range first (the lane button on the track).');return false}
try{SCA.push({id:'auto.range',g:'edit',l:'Draw automation over the range (fade, swell, dip, hold)',d:'',ic:'M3 15C7 15 8 5 17 5',run:fts4Cmd});SCM.set('auto.range',SCA[SCA.length-1])}catch(e){}
FT_HOOKS.rangeDraw={kinds:FTS4_KINDS,draw:fts4Draw,range:fts4Range};
