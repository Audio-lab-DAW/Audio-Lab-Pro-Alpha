/* v0.448 (task SC-D2, lane G, science look): W7 the Split sheet and W8 Audio to MIDI.
   W7 (normal): the Split sheet's title gets MD1's orbit loader (an electron orbiting while the model loads, the orbit filling with the real progress
   once it runs); gone when the split ends and in Light mode. The lanes below it (lane R) are already the spectrogram, one band per stem.
   W8 (normal): while Audio to MIDI analyses (window just opened, before the first notes appear) a picture stands over the note area: string harmonics,
   the harmonic comb with an amber bracket (the spacing is the pitch) and a note dropping into a strip. It is removed with the first result (a2mDetect),
   so the editor itself is never covered; nothing in Light mode or with Science drawings off. No audio code is touched. */
function scSgOrb(m,j){if(!(SCI.level('W7')>0)||!j||!j.ui)return;const sh=m.querySelector('.sgSh .sh');if(!sh||sh.querySelector('.scSgO'))return;
  const o=document.createElement('span');o.className='scSgO';o.setAttribute('aria-hidden','true');sh.insertBefore(o,sh.firstChild);let ok='';
  const f=()=>{if(!m.isConnected){j.ui.delete(f);return}const ph=j.phase,end=ph==='done'||ph==='fin'||ph==='stop'||ph==='err';o.hidden=end;if(end)return;
    const p=ph==='dl'?(j.dl&&j.dl.p)||0:ph==='init'||ph==='wait'?null:j.fin/j.total,k=p==null?'o':'p';if(ok!==k){ok=k;o.innerHTML=mdOrb(16,p,'Stem split progress')}else if(p!=null)mdOrbSet(o,p)};
  j.ui.add(f);f()}
{const _ss=sgSheet;sgSheet=function(m,j){const r=_ss.apply(this,arguments);try{scSgOrb(m,j)}catch(e){console.error('AudioLab science W7',e)}return r}}
function scA2mPic(g,w,h,t,k){const x0=w*.16,ww=w*.68,fmax=1,f0=.115*(1+.1*Math.sin(t*.7));
  SCI.D.harm(g,x0,h*.16,ww,h*.16,t,k,{n:3});
  SCI.D.comb(g,x0,h*.4,ww,h*.22,f0,fmax,k,{label:'F0 = SPACING',px:9});
  const sy=Math.round(h*.78)+.5;g.save();g.strokeStyle=SCI.A(SCI.C.LB,.34*k);g.lineWidth=1;g.beginPath();g.moveTo(x0,sy);g.lineTo(x0+ww,sy);g.stroke();
  const u=(t*.45)%1,nx=x0+ww*(.18+.5*Math.floor(t*.45)%3*.18+.1),ny=h*.62+(sy-h*.62-6)*Math.min(1,u*1.6);
  g.fillStyle=SCI.A(SCI.C.OR,(u<.65?u/.65:1)*.9*k);g.fillRect(Math.round(nx),Math.round(ny),22,5);g.restore();
  SCI.D.lab(g,'LISTENING',x0,h*.9,k,'left',9)}
function scA2mOff(){if(SCD.a){SCD.a.stop();SCD.a=null}const o=document.getElementById('scA2C');if(o)o.remove()}
function scA2mOn(){const m=document.getElementById('a2m');if(!m||m.hidden||!SCI.on()||!(SCI.level('W8')>0))return;const b=m.querySelector('.a2body');if(!b)return;
  const cv=document.createElement('canvas');cv.id='scA2C';cv.setAttribute('aria-hidden','true');b.appendChild(cv);
  SCD.a=SCI.view({cv,place:'W8',move:true,paint:(g,w,h,tm,k)=>scA2mPic(g,w,h,tm,k)})}
{const _oa=openA2M;openA2M=function(){scA2mOff();const r=_oa.apply(this,arguments);try{scA2mOn()}catch(e){console.error('AudioLab science W8',e)}return r}}
{const _ad=a2mDetect;a2mDetect=function(){scA2mOff();return _ad.apply(this,arguments)}}
