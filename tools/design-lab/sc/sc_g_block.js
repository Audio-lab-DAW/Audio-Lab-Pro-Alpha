/* ===== v0.478 (task SC-G, lane G, science look): W10 orbit chart behind the start screen's project list (docs/science-look-round-2.md, step SC-G) =====
   W10 (faint): the start screen's list of recent projects gets an orbit chart behind it, one ring per recent project (up to five), each body turning at that
   project's tempo (inner body once per 4 bars). The user's change: the circle sits further left, behind the list, and is cut by the window's left edge. Slow motion
   only while the start screen is open (SCI view: still unless Motion is Ambient, nothing in Light mode, frozen in the background); the view is removed on close.
   wsOpen and wsClose are wrapped, their code is not changed. The canvas is the first child of the card, under every other layer. */
let scPjV=null;
function scPjOff(){try{if(scPjV){scPjV.stop();scPjV=null}const c=document.querySelector('#wsS .scPjCv');if(c)c.remove()}catch(e){}}
function scPjOn(){try{const el=document.getElementById('wsS'),card=el&&el.querySelector('.wsCard');if(!card||(scPjV&&scPjV.cv.isConnected))return;if(scPjV)scPjOff();
  const cv=document.createElement('canvas');cv.className='sciv scPjCv';card.prepend(cv);
  scPjV=SCI.view({cv,place:'W10',move:true,paint:(g,w,h,t,k)=>{const F=WS.F,top=(F?F.B:Math.round(h*.28))+6,H=h-top;if(H<90)return;
    const L=(WS.recent||[]).slice(0,5),n=Math.max(2,L.length),rates=[];for(let i=0;i<n;i++)rates.push((+(L[i]&&L[i].S&&L[i].S.bpm)||120)*Math.PI*2/960);
    const R=Math.min(H*.62,w*.3);g.save();g.beginPath();g.rect(0,top,w,H);g.clip();SCI.D.orbits(g,w*.15,top+H*.5,R,t,k,{n,rate:1,rates,ticks:true,cross:true});g.restore()}})}catch(e){}}
{const _o=wsOpen;wsOpen=function(){const r=_o.apply(this,arguments);try{scPjOn()}catch(e){}return r};
 const _c=wsClose;wsClose=function(){const r=_c.apply(this,arguments);try{setTimeout(()=>{if(!WS.on)scPjOff()},200)}catch(e){}return r}}
