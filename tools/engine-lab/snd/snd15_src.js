/* ==SND15-js== v0.000 task SND-15 (lane L): Space reverb: Duck and synced pre-delay (B31), early reflections and build-up in the Hi-Fi tail (B32); Convolution Reverb: True stereo (B33). tools/engine-lab/snd/snd15_edit.py */
const SNDRV_SY=['free','1/16','1/8','1/8 dotted','1/4 triplet','1/4','1/4 dotted','1/2'];
/* the Hi-Fi tail: the same dark noise as before, but it builds up over a few ms instead of starting at full level, and 14 early reflections
   (alternating sides and signs, spaced out and fading) sit in front of it; the total energy is the old tail's, so the level does not move */
function sndRvIr(c,dec,damp){const sr=c.sampleRate,len=Math.floor(sr*(dec*1.1+.1)),b=c.createBuffer(2,len,sr),ER=14;
  for(let ch=0;ch<2;ch++){const d=b.getChannelData(ch),R=irRng(ch?5151:4141);let y=0,e0=0;
    for(let i=0;i<len;i++){const t=i/sr,fc=damp+(20000-damp)*Math.exp(-3*t/dec),a=Math.exp(-2*Math.PI*Math.min(fc,sr*.45)/sr);y=(1-a)*R()+a*y;const v=y*Math.exp(-6.9*t/dec)*(1+(1-a)*.5);e0+=v*v;d[i]=v*(1-Math.exp(-t/.018))}
    let e1=0;for(let i=0;i<len;i++)e1+=d[i]*d[i];const nz=Math.sqrt(e0/Math.max(1e-12,e1));for(let i=0;i<len;i++)d[i]*=nz;
    const pk=Math.sqrt(e0/Math.max(1,len))*3;
    for(let k=0;k<ER;k++){const j=Math.floor((.004+.0075*k*(1+R()*.35)+(ch?.0011:0))*sr);if(j<len-4){const g=pk*Math.pow(.87,k)*(((k+ch)&1)?-1:1)*(.8+.2*R());d[j]+=g;d[j+1]+=g*.5;d[j+2]+=g*.2}}
    let e2=0;for(let i=0;i<len;i++)e2+=d[i]*d[i];const q=Math.sqrt(e0/Math.max(1e-12,e2));for(let i=0;i<len;i++)d[i]*=q}
  return b}
/* the pre-delay in seconds: free = the knob, otherwise a note length at the project tempo (the delay line holds 1 s) */
function sndRvPre(p){const s=p.psync,m=SYNCS[s];return(s&&s!=='free'&&m)?Math.min(1,m*60/S.bpm):(+p.predelay||0)/1000}
function sndRvSel(f){const p=f.p;return`<label>Pre-delay sync <select data-x="psync" title="Pre-delay as a note length at the project tempo. Free uses the Pre-delay knob.">${SNDRV_SY.map(k=>`<option value="${k}"${(p.psync||'free')===k?' selected':''}>${k==='free'?'Free (ms)':k}</option>`).join('')}</select></label>`}
/* True stereo: a stereo impulse response becomes four paths (L to L, L to R, R to L, R to R); each side also feeds the other side's tail at half level */
function sndCvTs(c,b,on){if(!on||!b||b.numberOfChannels!==2)return b;const n=b.length,o=c.createBuffer(4,n,b.sampleRate),L=b.getChannelData(0),R=b.getChannelData(1),g=1/Math.sqrt(1.25);
  const a=o.getChannelData(0),x=o.getChannelData(1),y=o.getChannelData(2),d=o.getChannelData(3);for(let i=0;i<n;i++){a[i]=L[i]*g;x[i]=R[i]*g*.5;y[i]=L[i]*g*.5;d[i]=R[i]*g}return o}
function sndRvDefs(){
 if(FXDEF.reverb&&!FXDEF.reverb.p.duck){FXDEF.reverb.p.duck=[0,100,0,'%'];FXDEF.reverb.lab=Object.assign({},FXDEF.reverb.lab,{duck:'Duck'})}
 try{if(window.SQ_HOOKS&&SQ_HOOKS.reg)SQ_HOOKS.reg('reverb','the tail builds up over a few milliseconds and starts with fourteen early reflections, like a real room, at the same level as before.')}catch(e){}}
sndRvDefs();
{const _rf=renderFx;renderFx=function(){const r=_rf.apply(this,arguments);try{const fx=document.getElementById('fxin'),t=typeof curT==='function'&&curT();if(fx&&t&&t.fx)for(const f of t.fx){if(f.type!=='reverb')continue;
   const D=fx.querySelector(`.dev[data-id="${f.id}"]`);if(!D)continue;const e=D.querySelector(`[data-c="fx:${f.id}:duck"]`);if(e&&!e.title&&!e.dataset.tip)e.title='The reverb gets quieter while the dry sound plays and swells back between the notes, so the original stays clear.'}}catch(e){}return r}}
/* ==SND15-js-end== */
