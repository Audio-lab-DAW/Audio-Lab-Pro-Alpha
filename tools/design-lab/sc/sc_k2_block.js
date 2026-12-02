/* ===== task SC-K2 (lane G, science look): X7 orbit for the LFO phase, X5 phase dot on the stereo field.
   X7: each LFO card in the modulator column gets a tiny orbit in the corner of its scope: one lap per cycle, quarter marks, an amber dot at the phase (counter-clockwise from the right,
   as the mark's orbits), and beside it the real rate in Hz (1/4 at 145 BPM = 2.417 Hz) and the phase in degrees. Drawn on top of the scope the card already repaints; nothing extra runs.
   X5: the stereo field gets one bright dot at its newest point (added mark only); the correlation bar's numbers gain the phase angle in degrees and a real minus.
   Setting UI.scLfo switches X7 and X5's dot off (Appearance, Density and motion). Colours: LOOK.unit, LOOK.tick, LOOK.mut. */
function sclOn(){return typeof UI!=='object'||UI.scLfo!==false}
function sclHz(m){const P=m.p,bps=(S.bpm||120)/60;return P.syn?bps/MODSY[P.sync][1]:P.hz}
function sclPaint(){if(!sclOn())return;const col=document.querySelector('#fxin .modcol');if(!col)return;const L=LOOK,ms=new Map();for(const t of S.tracks)for(const m of t.mods||[])if(m.type==='lfo')ms.set(m.id,m);
  for(const cv of col.querySelectorAll('.mcard canvas.mscope')){const m=ms.get(cv.closest('.mcard').dataset.mid);if(!m)continue;const st=MOD.st.get(m.id);if(!st||st.ph==null)continue;
    const {g,w,h}=fit(cv);if(w<70||h<26)continue;const r=Math.min(9,h/2-4),cx=w-r-5,cy=r+4,hp=L.hair(window.devicePixelRatio||1);
    g.save();g.lineWidth=hp;g.strokeStyle=L.tick;g.beginPath();g.arc(cx,cy,r,0,6.2832);g.stroke();g.beginPath();for(let q=0;q<4;q++){const a=q*1.5708,c=Math.cos(a),s=-Math.sin(a);g.moveTo(cx+c*(r-2.5),cy+s*(r-2.5));g.lineTo(cx+c*(r+2),cy+s*(r+2))}g.stroke();
    const a=st.ph*6.2832;g.fillStyle=L.unit;g.beginPath();g.arc(cx+Math.cos(a)*r,cy-Math.sin(a)*r,2,0,6.2832);g.fill();
    if(w>=110){const f=sclHz(m),t=(f<10?f.toFixed(3)+' Hz':INS.hz(f))+'  '+Math.round(st.ph*360)+'°';g.font='8px '+L.mono;g.textAlign='right';g.textBaseline='alphabetic';g.fillStyle=L.unit;g.fillText(t,cx-r-6,cy+3)}
    g.restore()}}
{const o=modPaint;modPaint=function(){const r=o.apply(this,arguments);try{sclPaint()}catch(e){}return r}}
/* X5: the newest point of the stereo field (left and right turned 45 degrees, as the dots above it) */
function scpDot(g,L,R,len,cx,cy,r,k){if(!sclOn()||len<1)return;const l=L[len-1],rr=R[len-1],s=(rr-l)*.7071,m=(l+rr)*.7071;if(Math.abs(s)+Math.abs(m)<1e-4)return;
  g.save();g.fillStyle=LOOK.unit;g.beginPath();g.arc(cx+clamp(s*k,-r,r),cy-clamp(m*k,-r,r),2.2,0,6.2832);g.fill();g.restore()}
function scpTxt(v,w){const d=Math.round(Math.acos(Math.max(-1,Math.min(1,Math.round(v*100)/100)))*180/Math.PI);return INS.num(v,2,true)+(w>=190?'  '+d+'°':'')}
const SCL_ROWS=[{"id":"sclfo","l":"LFO orbit and stereo phase dot","pg":"layout","ap":"appearance","b":"Density and motion","sc":"app","k":"UI.scLfo","c":"#scLfoChk","t":"check","d":true,"h":"Each LFO card shows a tiny orbit with its phase, its real rate in Hz and the phase in degrees. The stereo field gets a bright dot at its newest point, and the correlation bar shows the phase angle. Nothing extra is drawn at rest.","w":"lfo orbit phase hz rate stereo field dot correlation angle degrees measure interface"}];
{const m=document.getElementById('scBarsChk'),row=m&&m.closest('.row');if(row&&!document.getElementById('scLfoChk')){const r=document.createElement('div');r.className='row';r.title=SCL_ROWS[0].h;r.innerHTML='<label class="chk" style="margin:0"><input type="checkbox" id="scLfoChk"> LFO orbit and stereo phase dot</label>';row.after(r);
  const c=r.querySelector('input');c.checked=UI.scLfo!==false;c.onchange=()=>{UI.scLfo=c.checked;saveUI();dirty=true}}}
try{for(const r of SCL_ROWS)if(!STX.has(r.id)){STT.push(r);STX.set(r.id,r)}}catch(e){}
