/* ===== task GV (heavy list H2, H4, H7): Settings > General > Developer, "Measure scrolling and zooming", and the switches =====
   gvMeasure() takes the open song, puts the view at its busiest 16 bars (gvBusy) and drives the arrangement for about 10 s from inside the
   frame loop, so every step is drawn in the frame it was made: 4 s sideways scrolling (the trackpad's wheel path, 1500 px/s, turning every
   second), 3 s time zoom (zoomAround with time only, what Shift+scroll or a time-only zoom does; 2.5x in, out, in) and 3 s pinch (ctrl wheel
   events: time and track height, same speed). Per frame: the frame interval (the browser's frame times), the app's own work in the frame and how many frames the glass
   shows an older view than the arrangement canvas (the view the engine last drew its backdrop with, against the views the canvas was drawn
   with in the last 64 frames; half a pixel counts as the same). The view is put back afterwards.
   Switches: UI.gvSw = {h2, h7, h4}; every one is on (the new way) unless unticked. */
const GVX={run:null,txt:'',last:null};
function gvSw(k){const o=UI.gvSw;return!(o&&o[k]===false)}
function gvSetSw(k,v){UI.gvSw={...(UI.gvSw||{}),[k]:!!v};saveUI();try{if(typeof GVX_APPLY==='object'&&GVX_APPLY[k])GVX_APPLY[k](!!v)}catch(e){console.warn('GV switch',e)}dirty=true}
const GVX_APPLY={};
function gvQ(a,p){if(!a.length)return 0;const s=Float64Array.from(a).sort();return s[Math.min(s.length-1,Math.floor((s.length-1)*p+.5))]}
function gvSame(a,b){if(!a||!b)return false;const z=a[2]||1;return Math.abs(a[0]-b[0])*z<.5&&Math.abs(a[1]-b[1])<.5&&Math.abs(a[2]-b[2])/z*Math.max(1,arrW)<.5}
function gvPhase(M,now){const P=M.plan[M.pi];if(!P)return null;if(M.t0==null)M.t0=now;if(now-M.t0>=P.ms){M.pi++;M.t0=now;M.lastT=now;const Q=M.plan[M.pi];if(Q&&Q.start)Q.start();return M.plan[M.pi]||null}return P}
function gvStep(M,now){const P=gvPhase(M,now);if(!P)return;const dt=Math.min(.05,Math.max(0,(now-(M.lastT??now))/1000));M.lastT=now;const k=(now-M.t0)/1000,dir=Math.floor(k)%2?-1:1;
  const r=arr.getBoundingClientRect(),cx=r.left+r.width*.55,cy=r.top+r.height*.45;
  if(P.k==='scroll'){const px=dir*1500*dt;if(px)arr.dispatchEvent(new WheelEvent('wheel',{deltaX:px,deltaY:0,clientX:cx,clientY:cy,bubbles:true,cancelable:true}))}
  else if(P.k==='zoom'){/* time only, anchored at the middle of the view: in by 2.5x in a second, then out again */const f=Math.exp(dir*.916*dt),bt=V.x+arrW*.5/V.ppb;if(f!==1)zoomAround(f,1,bt,0)}
  else if(P.k==='pinch'){/* the same speed through the pinch path (a ctrl wheel event, as a trackpad sends it) */const d=-dir*107.8*dt;if(d)arr.dispatchEvent(new WheelEvent('wheel',{deltaY:d,ctrlKey:true,clientX:cx,clientY:cy,bubbles:true,cancelable:true}))}}
function gvRec(M,now,work){const P=M.plan[M.pi];if(!P)return;const R=M.r[P.k]||(M.r[P.k]={iv:[],wk:[],lag:[],n:0,ms:0});
  if(M.prev!=null&&M.prevK===P.k)R.iv.push(now-M.prev);M.prev=now;M.prevK=P.k;R.wk.push(work);R.n++;
  M.hist.push(M.av);if(M.hist.length>64)M.hist.shift();
  const g=GLE.g;if(g&&GLE.on&&g.drawnView){const dv=g.drawnView;let k=M.hist.length-1;while(k>=0&&!gvSame(M.hist[k],dv))k--;R.lag.push(k<0?M.hist.length:M.hist.length-1-k)}}
function gvSum(k,R){if(!R||!R.iv.length)return k+': no frames';const iv=R.iv,sec=iv.reduce((a,b)=>a+b,0)/1000,med=gvQ(iv,.5),f=x=>x.toFixed(2);
  const lagT=R.lag.length?(()=>{const n=R.lag.filter(x=>x>0).length;return 'glass behind the arrangement: median '+gvQ(R.lag,.5)+' frames, worst 1 % '+gvQ(R.lag,.99)+', worst '+Math.max(...R.lag)+', in '+(100*n/R.lag.length).toFixed(1)+' % of frames'})():'glass: not measured (the glass engine is off)';
  return k+' ('+sec.toFixed(1)+' s, '+iv.length+' frames, '+(iv.length/sec).toFixed(1)+' fps): frame time median '+f(med)+' ms, worst 1 % '+f(gvQ(iv,.99))+' ms, worst '+f(Math.max(...iv))+' ms; frames over 1.5x the median '+iv.filter(x=>x>med*1.5).length+'; app work median '+f(gvQ(R.wk,.5))+' ms, worst 1 % '+f(gvQ(R.wk,.99))+' ms; '+lagT}
/* the busiest 64 beats of the song (most clips in view), where the measurement starts */
function gvBusy(){let best=0,bx=0;const end=Math.max(64,songEnd());for(let x=0;x<end;x+=8){let n=0;for(const t of S.tracks){if(HIDT.has(t))continue;for(const c of t.clips)if(c.start<x+64&&c.start+c.len>x)n++}if(n>best){best=n;bx=x}}return bx}
function gvMeasure(o){o=o||{};if(GVX.run)return Promise.resolve('A measurement is already running.');
  if(!S.tracks.some(t=>t.clips.length))return Promise.resolve('Open a song with clips first: the measurement scrolls and zooms the song that is open.');
  return new Promise(res=>{const sv={x:V.x,ppb:V.ppb,th:V.th,y:V.y,follow:UI.follow},setO=!$('#set').hidden;if(setO)$('#set').hidden=true;if(play.on&&UI.follow)UI.follow=false;
    const X=gvBusy();V.x=X;V.y=0;V.ppb=Math.max(1,arrW/64);clampV();dirty=true;
    const sc=o.secs||[4,3,3];
    const M={pi:0,t0:null,lastT:null,prev:null,prevK:'',hist:[],av:[V.x,V.y,V.ppb],r:{},plan:[{k:'warm',ms:600},{k:'scroll',ms:sc[0]*1000},{k:'zoom',ms:sc[1]*1000,start:()=>{V.x=X;V.ppb=Math.max(1,arrW/64);clampV();dirty=true}},{k:'pinch',ms:sc[2]*1000,start:()=>{V.x=X;V.ppb=Math.max(1,arrW/64);clampV();dirty=true}}],
      done:()=>{GVX.run=null;frame0=M.f0;drawArr=M.da;Object.assign(V,{x:sv.x,ppb:sv.ppb,th:sv.th,y:sv.y});UI.follow=sv.follow;clampV();dirty=true;
        const g=GLE.g,i=g&&g.info,T=S.tracks,sw=['h2','h7','h4'].map(k=>k.toUpperCase()+' '+(gvSw(k)?'new':'old')).join(', ');
        const head='AudioLab '+VERSION+', Measure scrolling and zooming, '+new Date().toISOString().slice(0,16).replace('T',' ')+' UTC\n'+
          'Song: '+(S.name||'untitled')+', '+T.length+' tracks, '+T.reduce((a,t)=>a+t.clips.length,0)+' clips. Window '+innerWidth+'x'+innerHeight+' CSS px at '+devicePixelRatio+'x, arrangement canvas '+arr.width+'x'+arr.height+'. Screen updates cap: '+(+UI.fpsCap||'none')+'.\n'+
          'Glass: '+(GLE.on?GLE.lv+(i?', lens '+i.lens+', blur '+i.blur+', backdrop refreshes '+(i.rate?'at most '+i.rate+' a second':'on every change'):''):'off ('+(GLE.fail||GLE.lv)+')')+'. Switches: '+sw+'.\n';
        const body=['scroll','zoom','pinch'].map(k=>gvSum({scroll:'Scrolling sideways',zoom:'Time zoom',pinch:'Pinch zoom (time and track height)'}[k],M.r[k])).join('\n');
        GVX.last=M.r;GVX.txt=head+body;if(setO){$('#set').hidden=false}try{gvShow()}catch(e){}res(GVX.txt)}};
    M.f0=frame0;M.da=drawArr;GVX.run=M;
    drawArr=function(ph){const r=M.da.apply(this,arguments);if(!ph)M.av=[V.x,V.y,V.ppb];return r};
    frame0=function(now){if(M.pi>=M.plan.length){M.done();return M.f0.apply(this,arguments)}gvStep(M,now);const t=performance.now();let r;try{r=M.f0.apply(this,arguments)}finally{const w=performance.now()-t;if(M.plan[M.pi]&&M.plan[M.pi].k!=='warm')gvRec(M,now,w)}return r}})}
/* the row in Settings > General > Developer */
function gvShow(){const o=document.getElementById('gvOut');if(o){o.textContent=GVX.txt||'';o.hidden=!GVX.txt}const c=document.getElementById('gvCopy');if(c)c.hidden=!GVX.txt}
function gvInit(){const host=document.getElementById('gvDev');if(!host)return;
  const S2=[['h2','Glass follows the arrangement in the same frame (H2)'],['h7','Clips and grid drawn live while zooming (H7)'],['h4','Smoother glass blur, stronger edge (H4)']];
  host.querySelector('#gvSws').innerHTML=S2.map(([k,t])=>'<label class="chk"><input type="checkbox" data-gv="'+k+'"> '+t+'</label>').join('');
  for(const b of host.querySelectorAll('input[data-gv]')){b.checked=gvSw(b.dataset.gv);b.onchange=e=>gvSetSw(e.target.dataset.gv,e.target.checked)}
  document.getElementById('gvGo').onclick=async e=>{const b=e.currentTarget;b.disabled=true;const o=document.getElementById('gvOut');o.hidden=false;o.textContent='Measuring for about 10 seconds: scrolling, then zooming. Please do not touch the mouse or keyboard.';
    try{await new Promise(r=>setTimeout(r,400));const t=await gvMeasure();GVX.txt=t;gvShow()}finally{b.disabled=false}};
  document.getElementById('gvCopy').onclick=()=>{const t=GVX.txt||'';(navigator.clipboard&&navigator.clipboard.writeText?navigator.clipboard.writeText(t):Promise.reject()).then(()=>toast('Measurement copied.'),()=>{const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();try{document.execCommand('copy');toast('Measurement copied.')}catch(e){}a.remove()})};
  gvShow()}
try{gvInit()}catch(e){console.warn('GV',e)}
