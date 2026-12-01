/* ===== v0.426 (task SC-C2, lane G): W1, the tempo orbit (docs/science-look-round-2.md, step SC-C; the user changed W1: a switch, never fading) =====
   A small borderless pin the user switches on (Interface > Science drawings > Tempo orbit, or its own right-click menu): two rings, the inner body goes
   once round per 4 bars, the outer once per 16 bars, locked to the song position (SCI.D.orbits o.ang), and one small read-out: bar.beat and tempo.
   It never fades by itself. Drag it: it lands on the nearest corner of the work area and keeps clear of a visualizer docked left or right.
   Moves only while the song plays (and Motion is Ambient); stopped it is one picture, redrawn when the position or the tempo changes (a 4 per second compare,
   only while the pin exists; the same compare notices play and stop). Nothing in Light mode (W14 off), nothing with Science drawings off, nothing in the background freeze. Audio is not touched. */
let scOrbV=null,scOrbEl=null,scOrbKey='';
const SC_ORB_R=40,SC_ORB_W=132,SC_ORB_H=136;
function scOrbBeat(){try{return play.on?curDisp():pos}catch(e){return 0}}
function scOrbPlace(){const el=scOrbEl;if(!el)return;const c=UI.scOrbC||'tr',st=document.getElementById('stage');if(!st)return;const r=st.getBoundingClientRect(),z=ZOOM||1,vz=UI.viz&&(UI.vizDock==='left'||UI.vizDock==='right')?(UI.vizW||300)+12:0;
  const L=r.left/z+10+(UI.vizDock==='left'?vz:0),R=r.right/z-10-(UI.vizDock==='right'?vz:0),T=r.top/z+74,B=r.bottom/z-10;
  el.style.left=((c[1]==='l'?L:R-SC_ORB_W)|0)+'px';el.style.top=((c[0]==='t'?T:B-SC_ORB_H)|0)+'px'}
function scOrbOff(){if(scOrbV){scOrbV.stop();scOrbV=null}if(scOrbEl){scOrbEl.remove();scOrbEl=null}clearInterval(scOrbOff.iv)}
function scOrbSync(){try{if(!UI.scOrb||!SCI.on()){scOrbOff();return}if(scOrbEl&&scOrbEl.isConnected){scOrbPlace();return}
  const el=document.createElement('div');el.id='scOrb';el.title='Tempo orbit: the inner body goes round once per 4 bars, the outer once per 16. Drag to move it, right-click for more.';el.innerHTML='<canvas class="sciv"></canvas>';document.body.appendChild(el);scOrbEl=el;
  scOrbV=SCI.view({cv:el.firstChild,place:'W1',move:!!play.on,paint:(g,w,h,tm,k)=>{const b=scOrbBeat(),bp=S.bpm||120,cx=w/2,cy=SC_ORB_R+10;
    SCI.D.orbits(g,cx,cy,SC_ORB_R,tm,k,{n:2,ticks:true,cross:true,core:true,ang:[b/16*Math.PI*2-Math.PI/2,b/64*Math.PI*2-Math.PI/2]});
    const bar=Math.floor(b/4)+1,bt=Math.floor(b%4)+1;const tx='BAR '+bar+'.'+bt+'  '+(Math.round(bp*10)/10)+' BPM';g.font='500 9px monospace';const tw=g.measureText(tx).width*1.12+14;g.fillStyle='rgba(5,7,13,.78)';g.beginPath();if(g.roundRect)g.roundRect(w/2-tw/2,h-18,tw,17,8);else g.rect(w/2-tw/2,h-18,tw,17);g.fill();SCI.D.lab(g,tx,w/2,h-9,k,'center',9)}});
  scOrbKey='';clearInterval(scOrbOff.iv);scOrbOff.iv=setInterval(()=>{if(!scOrbV)return;if(!!play.on!==scOrbOff.pm){scOrbOff.pm=!!play.on;scOrbV.setMove(!!play.on)}if(play.on)return;const k=scOrbBeat().toFixed(3)+'|'+S.bpm;if(k!==scOrbKey){scOrbKey=k;scOrbV.redraw()}},250);scOrbOff.pm=null;
  /* drag: free while held, lands on the nearest corner of the work area */
  let d=null;el.addEventListener('pointerdown',e=>{if(e.button!==0)return;d={x:e.clientX,y:e.clientY,l:el.offsetLeft,t:el.offsetTop,pid:e.pointerId,mv:0};try{el.setPointerCapture(e.pointerId)}catch(x){}});
  el.addEventListener('pointermove',e=>{if(!d)return;const z=ZOOM||1,dx=(e.clientX-d.x)/z,dy=(e.clientY-d.y)/z;if(Math.abs(dx)+Math.abs(dy)>3)d.mv=1;if(d.mv){el.style.left=d.l+dx+'px';el.style.top=d.t+dy+'px'}});
  const up=()=>{if(!d)return;const mv=d.mv;d=null;if(!mv)return;const st=document.getElementById('stage').getBoundingClientRect(),z=ZOOM||1,mx=(el.offsetLeft+SC_ORB_W/2)*z,my=(el.offsetTop+SC_ORB_H/2)*z;UI.scOrbC=(my<(st.top+st.bottom)/2?'t':'b')+(mx<(st.left+st.right)/2?'l':'r');saveUI();scOrbPlace()};
  el.addEventListener('pointerup',up);el.addEventListener('pointercancel',up);
  el.addEventListener('contextmenu',e=>{e.preventDefault();e.stopPropagation();openMenu(e.clientX,e.clientY,[{head:'Tempo orbit'},...[['tl','Top left'],['tr','Top right'],['bl','Bottom left'],['br','Bottom right']].map(([k,l])=>({label:l,check:(UI.scOrbC||'tr')===k,dot:'#4cc9f0',act:()=>{UI.scOrbC=k;saveUI();scOrbPlace()}})),'-',{label:'Hide the tempo orbit',act:()=>scOrbSet(false)}])});
  scOrbPlace()}catch(e){console.error('AudioLab science W1',e)}}
function scOrbSet(on){UI.scOrb=!!on;saveUI();const c=document.getElementById('scOrbChk');if(c)c.checked=!!on;scOrbSync()}
{
 const _va=vizApply;vizApply=function(){const r=_va.apply(this,arguments);if(scOrbEl)setTimeout(scOrbPlace,60);return r};
 addEventListener('resize',()=>{if(scOrbEl)scOrbPlace()});
 {const r=document.getElementById('scOnChk');if(r&&!document.getElementById('scOrbChk')){const row=r.closest('.row'),n=document.createElement('div');n.className='row';n.title='A small floating orbit: the inner body goes round once per 4 bars, the outer once per 16, locked to the song position, with the bar and the tempo. It moves only while the song plays. Drag it to a corner; right-click for more.';n.innerHTML='<label class="chk" style="margin:0"><input type="checkbox" id="scOrbChk"> Tempo orbit</label>';row.after(n);const c=n.querySelector('input');c.checked=!!UI.scOrb;c.onchange=()=>scOrbSet(c.checked)}}
 const SC_ORB_ROW={"id":"scOrb","l":"Tempo orbit","pg":"layout","ap":"appearance","b":"Density and motion","sc":"app","k":"UI.scOrb","c":"#scOrbChk","t":"check","d":false,"h":"A small floating orbit: the inner body goes round once per 4 bars, the outer once per 16, locked to the song position, with the bar and the tempo. Moves only while the song plays.","w":"tempo orbit orbit pin floating bar beat tempo bpm science"};
 try{if(!STX.has(SC_ORB_ROW.id)){STT.push(SC_ORB_ROW);STX.set(SC_ORB_ROW.id,SC_ORB_ROW)}}catch(e){}
 SCI_HOOKS.orbit=scOrbSet;
 setTimeout(()=>{if(UI.scOrb)scOrbSync()},400)}
