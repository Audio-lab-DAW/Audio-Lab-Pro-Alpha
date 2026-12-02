/* ===== task SC-K1 (lane G, science look): X11 scale bars on waveforms.
   Like the bar on a microscope picture: on the selected or hovered audio clip (tall enough, wide enough) a time bar of a round length ("100 ms", "2 s", 1-2-5 steps, 40 to 110 px)
   and a level bar of 6 dB (the span from the clip's peak to half of it, so it follows the clip gain). Both change with the zoom and the track height. Nothing at rest, nothing on note clips.
   Time is the song's tempo map at the clip start (a warped clip shows the song's time, not the source's). Setting UI.scBars (Appearance, Density and motion). Colours: LOOK.unit, TH.ruler. */
function scbOn(){return typeof UI!=='object'||UI.scBars!==false}
function scbBar(g,t,c,G,w){if(!scbOn()||c.notes||G.bh<44||G.w<150||!(V.ppb>0)||!srcView(c)||!(c.id===selC||SELCS.has(c.id)||c.id===hovC))return;
  const b0=c.start,sps=secOf(b0+1)-secOf(b0);if(!(sps>0))return;const pps=V.ppb/sps,L=[.001,.002,.005,.01,.02,.05,.1,.2,.5,1,2,5,10,20,30,60,120,300,600];let s=L[L.length-1];for(const e of L)if(e*pps>=40){s=e;break}
  const px=s*pps;if(px>110)return;const txt=s<1?Math.round(s*1000)+' ms':s<60?s+' s':(s/60)+' min';
  const P=srcView(c).peaks,st=P.ch&&P.ch.length===2&&G.bh>=30,hch=st?(G.bh-4)/2:G.bh-4,ga=Math.pow(10,(c.gain||0)/20),vl=ga*hch/4,showV=vl>=7&&vl<=G.bh*.45;
  const x1=Math.min(G.x+G.w,w)-8,hp=1/DPX,y=G.y+G.h-8;g.save();g.beginPath();g.rect(G.x,G.y,G.w,G.h);g.clip();g.font='9px ui-monospace,Menlo,Consolas,monospace';g.textBaseline='alphabetic';
  const tw=g.measureText(txt).width,bw=Math.round(px),x0=x1-bw,lw=showV?g.measureText('6 dB').width+8:0,bx=x0-tw-8-(showV?lw+8:0);if(bx<Math.max(G.x,X0)+6){g.restore();return}
  g.fillStyle=TH.ruler;g.globalAlpha=.78;g.fillRect(bx-4,y-Math.max(10,showV?vl+4:10),x1-bx+8,Math.max(10,showV?vl+4:10)+5);g.fillStyle=LOOK.unit;g.globalAlpha=.92;
  g.fillText(txt,x0-tw-5,y+2);const rx=Math.round(x0*DPX)/DPX,fx=Math.round(x1*DPX)/DPX;g.fillRect(rx,y,bw,hp);g.fillRect(rx,y-3,hp,6);g.fillRect(fx,y-3,hp,6);
  if(showV){const vx=Math.round((bx+2)*DPX)/DPX;g.fillRect(vx,y-vl,hp,vl);g.fillRect(vx-2,y-vl,5,hp);g.fillRect(vx-2,y,5,hp);g.fillText('6 dB',vx+5,y-vl/2+3)}
  g.restore()}
{const _c=drawClip;drawClip=function(g,t,c,G,w){const r=_c.apply(this,arguments);try{scbBar(g,t,c,G,w)}catch(e){}return r}}
const SCB_ROWS=[{"id":"scbars","l":"Scale bars on waveforms","pg":"layout","ap":"appearance","b":"Density and motion","sc":"app","k":"UI.scBars","c":"#scBarsChk","t":"check","d":true,"h":"On the selected or hovered audio clip, a short bar says how long it is on screen (100 ms, 2 s) and another how big 6 dB is, like the bar on a microscope picture. They change with the zoom. Nothing is drawn at rest.","w":"scale bar waveform clip time ms seconds 6 db microscope zoom measure interface"}];
{const m=document.getElementById('scGridChk'),row=m&&m.closest('.row');if(row&&!document.getElementById('scBarsChk')){const r=document.createElement('div');r.className='row';r.title=SCB_ROWS[0].h;r.innerHTML='<label class="chk" style="margin:0"><input type="checkbox" id="scBarsChk"> Scale bars on waveforms</label>';row.after(r);
  const c=r.querySelector('input');c.checked=UI.scBars!==false;c.onchange=()=>{UI.scBars=c.checked;saveUI();dirty=true}}}
try{for(const r of SCB_ROWS)if(!STX.has(r.id)){STT.push(r);STX.set(r.id,r)}}catch(e){}
