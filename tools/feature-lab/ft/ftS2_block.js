/* v0.549 (task FT-S2): loop a clip by dragging its corner notch. The small notch in the top right corner of a selected or hovered clip
   (zone 'loopn' in arrHit) is dragged to the right: the clip's content is repeated as linked copies (F1: edit one, all change) up to
   the dragged end, the last copy cut short. One undo step. Copies get no fade-in; only the last one keeps the fade-out. Moving the
   pointer back removes the copies again. Automation lanes repeat through F4's ftf4Repeat (range menu). */
const FTS2={max:256,min:.25};
FT_HOOKS.clipLoop=true;
function ftS2Build(ad,end){const c=ad.c,t=ad.t,L=ad.l0;
  if(ad.made)t.clips=t.clips.filter(q=>!ad.made.includes(q));ad.made=[];
  const total=end-ad.s0-L;if(total<FTS2.min-1e-9||L<FTS2.min){return 0}
  const lk=c.link||lkId();let at=ad.s0+L,n=0;
  while(at<end-1e-9&&n<FTS2.max){const left=end-at,len=Math.min(L,left);if(len<FTS2.min-1e-9)break;
    const k=JSON.parse(JSON.stringify(c));k.id=rid();k.start=at;k.len=len;k.link=lk;k.fi=0;
    k.fo=(at+len>=end-1e-9)?Math.min(ad.fo0||0,len):0;
    t.clips.push(k);ad.made.push(k);at+=len;n++}
  if(ad.made.length)c.link=lk;
  for(const k of ad.made)LK.base.set(k.id,lkSnap(k));LK.base.set(c.id,lkSnap(c));
  return n}
function ftS2Move(ad,b,e,x){if(!ad.pushed){if(Math.abs(x-ad.x0)<4)return;if(LK.S!==S)lkBaseAll();pushUndo();ad.pushed=true;ad.fo0=ad.c.fo||0}
  const end=Math.max(ad.s0+ad.l0,snapA(ad.s0+ad.l0+(b-ad.b0),e.altKey));ad.end=end;ad.n=ftS2Build(ad,end);dirty=true}
function ftS2Mark(g,c,G){if(G.w<30||G.h<16)return;if(!(c.id===selC||SELCS.has(c.id)||c.id===hovC))return;
  const s=10,x=G.x+G.w-s,y=G.y;g.save();g.globalAlpha=1;g.beginPath();g.moveTo(x,y);g.lineTo(x+s,y);g.lineTo(x+s,y+s);g.closePath();
  g.fillStyle='rgba(8,9,12,.62)';g.fill();g.strokeStyle='rgba(255,255,255,.92)';g.lineWidth=1.2;g.lineCap='round';
  g.beginPath();g.moveTo(x+s-6,y+2.2);g.lineTo(x+s-2.2,y+2.2);g.lineTo(x+s-2.2,y+6);g.stroke();g.restore()}
{const _d=drawClip;drawClip=function(g,t,c,G){const r=_d.apply(this,arguments);try{ftS2Mark(g,c,G)}catch(e){}return r}}
try{CUR.loopn='e-resize'}catch(e){}
