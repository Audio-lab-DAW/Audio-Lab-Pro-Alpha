/* ===== task SC-J (lane G, science look): X4 the scale bar on the ruler, X12 grid coordinates on demand.
   X4: the ruler already shows bars, beats and sixteenths as you zoom (lane A, dsA1Fade). Added here: a scale bar at its right end, "1 bar = 2.00 s" or "16 bars = 32.0 s", the shortest of 1 beat, 1, 2, 4 ... bars that is
   at least 48 px wide; the time is the real tempo map's (secOf), drawn with the amber unit colour. Drawn with the ruler, nothing extra at rest.
   X12: hold the ` key (Backquote, not while typing, not with the computer keyboard piano on): every crossing of a bar line and a track line gets a tiny cross, and a bar . track coordinate where there is room.
   Released: gone. Only the held key makes a picture. Setting UI.scGrid (Appearance, Density and motion: "Grid coordinates on a key"). Colours: LOOK.unit and the ruler tokens. */
const SCJ={on:false};
function scjOn(){return typeof UI!=='object'||UI.scGrid!==false}
function scjBar(g,w){if(!scjOn()||!(V.ppb>0)||w<X0+200)return;const fl=sigFlat(),b0=Math.max(0,V.x),i0=fl?Math.floor(b0/4):barPos(b0+1e-6).bar,s0=fl?i0*4:barStart(i0);
  const c=[[1,'1 beat'],[4,'1 bar'],[8,'2 bars'],[16,'4 bars'],[32,'8 bars'],[64,'16 bars'],[128,'32 bars'],[256,'64 bars'],[512,'128 bars'],[1024,'256 bars'],[4096,'1024 bars']];
  let bl=1,lab='1 beat';for(const e of c){const len=e[0]===1?1:(fl?e[0]:barStart(i0+e[0]/4)-s0);if(len*V.ppb>=48||e===c[c.length-1]){bl=len;lab=e[1];break}}
  const px=bl*V.ppb,sec=secOf(s0+bl)-secOf(s0),t=sec>=10?sec.toFixed(1)+' s':sec>=1?sec.toFixed(2)+' s':(sec*1000).toFixed(0)+' ms',txt=lab+' = '+t;
  g.save();g.font='9px ui-monospace,Menlo,Consolas,monospace';const tw=g.measureText(txt).width,bw=Math.round(px),x1=w-10,x0=x1-bw,tx=x0-6-tw,y=TY+RUL-9.5;if(tx<X0+120){g.restore();return}
  g.fillStyle=TH.ruler;g.fillRect(tx-5,TY+1,w-tx+5,RUL-2);g.fillStyle=LOOK.unit;g.globalAlpha=.9;g.textBaseline='alphabetic';g.fillText(txt,tx,y+3);
  const hp=1/DPX;g.globalAlpha=.8;g.fillRect(Math.round(x0*DPX)/DPX,y-1,bw,hp);g.fillRect(Math.round(x0*DPX)/DPX,y-4,hp,7);g.fillRect(Math.round(x1*DPX)/DPX,y-4,hp,7);g.restore()}
{const _r=dsA1Ruler;dsA1Ruler=function(g,w,b0,b1){const r=_r.apply(this,arguments);try{scjBar(g,w)}catch(e){}return r}}
function scjCross(g,w,h){if(!SCJ.on||!scjOn()||!(V.ppb>0))return;const fl=sigFlat(),b0=Math.max(0,V.x),b1=V.x+(w-X0)/V.ppb;let n=1;while(n<4096&&4*n*V.ppb<26)n*=2;
  const i0=Math.max(0,Math.floor((fl?b0/4:barPos(b0+1e-6).bar)/n)*n),hp=1/DPX,ys=[];
  for(let k=0;k<S.tracks.length;k++){const t=S.tracks[k];if(HIDT.has(t))continue;const y=AY+TRY[k]-V.y;if(y>h+2)break;if(y>=AY)ys.push([k,y])}
  g.save();g.beginPath();g.rect(X0,AY,w-X0,h-AY);g.clip();g.fillStyle=LOOK.unit;g.font='9px ui-monospace,Menlo,Consolas,monospace';g.textBaseline='alphabetic';
  let lastTx=-1e9;
  for(let i=i0,c=0;c<400;i+=n,c++){const b=fl?i*4:barStart(i);if(b>b1)break;const x=Math.round((X0+(b-V.x)*V.ppb)*DPX)/DPX;if(x<X0-4)continue;const lab=x-lastTx>=44&&V.th>=26;if(lab)lastTx=x;
    for(const[k,y] of ys){const yy=Math.round(y*DPX)/DPX;g.globalAlpha=.85;g.fillRect(x-3,yy,7,hp);g.fillRect(x,yy-3,hp,7);if(lab){g.globalAlpha=.9;g.fillText((i+1)+' · '+(k+1),x+4,yy+10)}}}
  g.restore()}
function scjKey(e,down){if(e.code!=='Backquote'||e.metaKey||e.ctrlKey||e.altKey)return;if(down){if(e.repeat)return;if(e.target&&e.target.closest&&e.target.closest('input,select,textarea,[contenteditable]'))return;if(typeof kbOn==='function'&&kbOn())return;if(!scjOn())return;SCJ.on=true;dirty=true}else if(SCJ.on){SCJ.on=false;dirty=true}}
document.addEventListener('keydown',e=>scjKey(e,true));document.addEventListener('keyup',e=>scjKey(e,false));addEventListener('blur',()=>{if(SCJ.on){SCJ.on=false;dirty=true}});
{const _t=thUnder;thUnder=function(g,w,h){try{scjCross(g,w,h)}catch(e){}return _t.apply(this,arguments)}}
const SCJ_ROWS=[{"id":"scgrid","l":"Grid coordinates on a key","pg":"layout","ap":"appearance","b":"Density and motion","sc":"app","k":"UI.scGrid","c":"#scGridChk","t":"check","d":true,"h":"Hold the ` key over the arrangement: a tiny cross at every crossing of a bar line and a track line, with its bar and track number. Let go and it is gone. The ruler also shows a scale bar: how long a bar, or four, is on screen and in seconds.","w":"grid coordinates cross bar track key hold scale bar ruler measure interface"}];
{const m=document.getElementById('scRingsChk'),row=m&&m.closest('.row');if(row&&!document.getElementById('scGridChk')){const r=document.createElement('div');r.className='row';r.title=SCJ_ROWS[0].h;r.innerHTML='<label class="chk" style="margin:0"><input type="checkbox" id="scGridChk"> Grid coordinates on a key</label>';row.after(r);
  const c=r.querySelector('input');c.checked=UI.scGrid!==false;c.onchange=()=>{UI.scGrid=c.checked;saveUI();dirty=true}}}
try{for(const r of SCJ_ROWS)if(!STX.has(r.id)){STT.push(r);STX.set(r.id,r)}}catch(e){}
