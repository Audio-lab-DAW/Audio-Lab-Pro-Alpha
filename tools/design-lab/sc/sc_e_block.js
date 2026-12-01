/* ===== v0.459 (task SC-E, lane G): the science look's idle visualizer W12 and the drag field W13 (docs/science-look-round-2.md, step SC-E) =====
   W12 (faint): while nothing plays, the open Visualizer shows its axes as measurements: a Lissajous fifth (3:2) drifting slowly in the
   spectrogram pane, the harmonics of A (55 Hz x n) marked on the spectrum's frequency axis, a dashed zero line with +1 / -1 ticks in the
   waveform. All of it is gone on the next picture after play starts. It is drawn inside the Visualizer's own pictures (the panes are wrapped
   here; lane E's code is not changed), so no timer, nothing extra when the Visualizer is closed, and nothing in Light mode.
   W13 (faint): while files are dragged over the arrangement, dipole field lines run between the pointer and the start of the track row that lane F's
   drop target (OV7) marks (the landing x is under the pointer, so the row's start is the other pole); a canvas that exists only for the seconds of the drag. */
function scVzIdle(g,kind,w,h){try{if(typeof play==='object'&&play&&play.on)return;const k=SCI.level('W12');if(!(k>0))return;const t=SCI.still()?40:performance.now()/1000;
  if(kind==='spec'){if(w<60||h<60)return;SCI.D.lissa(g,w/2,h/2,Math.min(w*.3,h*.42),h*.36,3,2,t*.22,k,{dot:(t*.7)%(Math.PI*2)});/* in the 'all' view the spectrum is merged into this pane (INV.merge): the harmonics stand on its left edge, on the same log axis */g.save();g.lineWidth=1;g.strokeStyle='rgba('+SCI.C.AM+','+(.7*k).toFixed(3)+')';g.beginPath();for(let n=1;n<=12;n++){const hz=55*n;const y=Math.round(h-Math.log(hz/20)/Math.log(1000)*h)+.5;g.moveTo(0,y);g.lineTo(n===1||n===8?14:9,y)}g.stroke();g.restore();SCI.D.lab(g,'A 55 Hz × n',18,h-Math.log(55/20)/Math.log(1000)*h-1,k,'left',9)}
  else if(kind==='fft'){if(h<60)return;g.save();g.lineWidth=1;g.strokeStyle='rgba('+SCI.C.AM+','+(.7*k).toFixed(3)+')';g.beginPath();
    for(let n=1;n<=12;n++){const hz=55*n;const y=Math.round(h-Math.log(hz/20)/Math.log(1000)*h)+.5,L=n===1||n===8?w*.25:w*.15;g.moveTo(w-1,y);g.lineTo(w-1-L,y)}g.stroke();g.restore();
    SCI.D.lab(g,'A 55 Hz × n',w-6,h-Math.log(55/20)/Math.log(1000)*h-10,k,'right',9)}
  else if(kind==='wave'){if(h<40)return;const m=Math.round(h/2)+.5,a=h/2*.95;g.save();g.lineWidth=1;g.strokeStyle='rgba(255,255,255,'+(.3*k).toFixed(3)+')';g.setLineDash([3,4]);g.beginPath();g.moveTo(14,m);g.lineTo(w-4,m);g.stroke();g.setLineDash([]);
    g.beginPath();for(const s of[-1,0,1]){const yy=Math.round(h/2-s*a)+.5;g.moveTo(4,yy);g.lineTo(10,yy)}g.stroke();g.restore()}}catch(e){}}
/* later lanes replace the panes further down this file: wrap them once the whole script has run */
setTimeout(()=>{for(const k of['spec','fft','wave']){const f=VZD[k];VZD[k]=function(g,w,h){const r=f.apply(this,arguments);scVzIdle(g,k,w,h);return r}}},0)
/* W13 */
const scDg={v:null,cv:null,ev:null,raf:0};
function scDgOff(){scDg.ev=null;if(scDg.v){scDg.v.stop();scDg.v=null}if(scDg.cv){scDg.cv.remove();scDg.cv=null}}
function scDgOn(){if(scDg.v||!SCI.on()||!(SCI.level('W13')>0)||!document.body)return;const cv=document.createElement('canvas');cv.id='scDgC';document.body.appendChild(cv);scDg.cv=cv;
  scDg.v=SCI.view({cv,place:'W13',move:true,paint:(g,w,h,tm,k)=>{const e=scDg.ev,o=typeof OV7==='object'&&OV7&&OV7.el;if(!e||!o||!o.classList.contains('on'))return;const z=ZOOM||1,px=e.clientX/z,py=e.clientY/z,
    lx=parseFloat(o.children[1].style.left),ry=parseFloat(o.children[0].style.top),rh=parseFloat(o.children[0].style.height);if(isNaN(lx)||isNaN(ry))return;const rl=parseFloat(o.children[0].style.left),tx=isNaN(rl)?lx:rl,ly=ry+rh/2,dx=tx-px,dy=ly-py,d=Math.hypot(dx,dy);if(d<30)return;
    SCI.D.field(g,(px+tx)/2,(py+ly)/2,d/2.2,Math.atan2(dy,dx),tm,k,{L:[.3,.5,.8,1.2],a:.36})}})}
{const isF=e=>e.dataTransfer&&[...e.dataTransfer.types].includes('Files');
 arr.addEventListener('dragover',e=>{if(!isF(e))return;scDgOn();if(!scDg.v)return;scDg.ev={clientX:e.clientX,clientY:e.clientY};if(SCI.still()&&!scDg.raf)scDg.raf=requestAnimationFrame(()=>{scDg.raf=0;if(scDg.v)scDg.v.redraw()})},true);
 for(const t of['dragleave','drop','dragend'])window.addEventListener(t,e=>{if(t==='dragleave'&&e.relatedTarget&&arr.contains(e.relatedTarget))return;scDgOff()},true);
 document.addEventListener('keydown',e=>{if(e.key==='Escape')scDgOff()},true)}
