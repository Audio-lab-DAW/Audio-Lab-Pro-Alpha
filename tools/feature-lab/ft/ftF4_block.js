/* v0.544 (task FT-F4): automation pieces you can repeat, stretch, cut and copy (card F4, "automation clips you can loop, cut and stretch"). The piece is the part of a parameter
   lane inside the range (Alt + right-drag, as for S4). Right-click inside the range on an open lane: Repeat the piece 1, 3 or 7 more times, Stretch it to half, double or four times
   the length (later points move with it), Cut it out and close the gap, Copy it, and Paste at the playhead (a copied piece fits any lane: values are 0 to 1 of the lane's own range).
   Every action writes ordinary points into S.pauto (uvAGrab and uvAPut of the view engine), so playback, export and the engine read it unchanged and nothing is saved in a new place.
   One undo step each. Command auto.piece opens the menu; hook FT_HOOKS.autoPiece = {repeat, stretch, cut, copy, paste}. Names ftf4*. Nothing runs while idle. */
const FTF4={clip:null};
function ftf4Lane(id){S.pauto=S.pauto||{};return S.pauto[id]=S.pauto[id]||[]}
function ftf4Done(id){const t=paOwner(id);if(t){t.lanes=t.lanes||[];if(!t.lanes.includes('p:'+id))t.lanes.push('p:'+id)}uvATouch('p:'+id,t);dirty=true;changed(false)}
function ftf4Repeat(id,r,n){const L=ftf4Lane(id),len=r.b-r.a;if(len<=1e-6||!L.length||n<1)return 0;const def=uvADef(id),pc=uvAGrab(L,r.a,r.b,def);pushUndo();
  for(let k=1;k<=n;k++)uvAPut(id,r.a+k*len,len,pc.map(q=>({...q})),def);ftf4Done(id);return n}
function ftf4Stretch(id,r,f){const L=ftf4Lane(id),len=r.b-r.a,e=1e-6;if(len<=e||!L.length||f<=0||Math.abs(f-1)<e)return 0;const def=uvADef(id),pc=uvAGrab(L,r.a,r.b,def),d=len*(f-1),
  lf=L.filter(q=>q.b<r.a-e),rt=L.filter(q=>q.b>r.b+e).map(q=>({...q,b:q.b+d}));pushUndo();
  L.splice(0,L.length,...lf,...pc.map(q=>({...q,b:r.a+q.b*f})),...rt);if(typeof SELR!=='undefined'&&SELR&&SELR.b0===r.a)SELR={...SELR,b1:r.a+len*f};ftf4Done(id);return f}
function ftf4Cut(id,r){const L=ftf4Lane(id),len=r.b-r.a,e=1e-6;if(len<=e||!L.length)return 0;const def=uvADef(id),va=envAt(L,r.a,def),vb=envAt(L,r.b,def),
  lf=L.filter(q=>q.b<r.a-e),rt=L.filter(q=>q.b>r.b+e).map(q=>({...q,b:q.b-len}));pushUndo();
  L.splice(0,L.length,...lf,{b:r.a,v:va},...(Math.abs(va-vb)>1e-4?[{b:r.a+1e-3,v:vb}]:[]),...rt);ftf4Done(id);return 1}
function ftf4Copy(id,r){const L=ftf4Lane(id);if(r.b-r.a<=1e-6||!L.length)return 0;FTF4.clip={len:r.b-r.a,pts:uvAGrab(L,r.a,r.b,uvADef(id)).map(q=>({...q}))};return FTF4.clip.pts.length}
function ftf4Paste(id,at){const c=FTF4.clip;if(!c)return 0;pushUndo();uvAPut(id,at,c.len,c.pts.map(q=>({...q})),uvADef(id));ftf4Done(id);return c.len}
function ftf4Items(id,r){const L=r.b-r.a,bars=ftTvBars(L);return[{head:'The piece ('+bars+')'},
  ...[[1,'Repeat once more'],[3,'Repeat 3 more times'],[7,'Repeat 7 more times']].map(([n,l])=>({label:l,sub:'copies the line of the range straight after it',act:()=>{if(ftf4Repeat(id,r,n))toast('The piece now runs '+(n+1)+' times. Undo brings the old line back.')}})),
  ...[[.5,'Stretch to half'],[2,'Stretch to double'],[4,'Stretch to four times']].map(([f,l])=>({label:l,sub:'later points on this lane move with it',act:()=>{if(ftf4Stretch(id,r,f))toast(l+'. Undo brings the old line back.')}})),
  {label:'Cut out and close the gap',sub:'this lane only; later points move back',act:()=>{if(ftf4Cut(id,r))toast('Cut out '+bars+' from this lane.')}},
  {label:'Copy the piece',act:()=>{if(ftf4Copy(id,r))toast('Piece copied. Right-click a lane and pick Paste at the playhead.')}},
  {label:'Paste at the playhead',sub:FTF4.clip?'a copied piece of '+ftTvBars(FTF4.clip.len):'copy a piece first',dis:!FTF4.clip,act:()=>{if(ftf4Paste(id,curDisp()))toast('Piece pasted at the playhead.')}}]}
function ftf4Cmd(){const r=fts4Range();if(!r){toast('Draw a time range first (Alt + right-drag over the clips), then open a parameter lane on a track.');return false}return fts4Cmd()}
try{SCA.push({id:'auto.piece',g:'edit',l:'Repeat, stretch, cut or copy the automation piece of the range',d:'',ic:'M3 12h4l2-6 3 12 2-6h5',run:ftf4Cmd});SCM.set('auto.piece',SCA[SCA.length-1])}catch(e){}
FT_HOOKS.autoPiece={repeat:ftf4Repeat,stretch:ftf4Stretch,cut:ftf4Cut,copy:ftf4Copy,paste:ftf4Paste};
