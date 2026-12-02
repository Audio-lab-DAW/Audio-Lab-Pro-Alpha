/* ===== v0.470 (task SC-F, lane G): the science look's W9 freeze stamp and W4 Settings header (docs/science-look-round-2.md, steps SC-E2 and SC-F) =====
   W9 (faint, still): when the app freezes in the background (task AO level 2, nothing plays) one still picture is drawn over the window: amber calibration
   corners and a small stamp "HOLD · IN BACKGROUND" with a dashed orbit whose body stands still. It is drawn once on freezing, removed on return; nothing is
   drawn while frozen. aoLevel and aoFront are wrapped, their code is not changed.
   W4 (faint, still): the Settings window gets an orbit corner from its top right behind the header and between the cards (the sheet's own background,
   under the content). One still picture (SCI.view move:false), made when Settings first opens. W3 (mixer master) is off by the user's pick. */
let scFzC=null;
function scFzOff(){if(scFzC){scFzC.remove();scFzC=null}}
function scFzOn(){try{if(scFzC||!SCI.on()||!document.body)return;const k=SCI.level('W9');if(!(k>0))return;const cv=document.createElement('canvas');cv.id='scFzC';document.body.appendChild(cv);scFzC=cv;
  const w=cv.clientWidth,h=cv.clientHeight;if(!w||!h){scFzOff();return}const r=cv.getBoundingClientRect(),z=r.width/w,sc=Math.min((window.devicePixelRatio||1)*(z>.3&&z<4?z:1),2);cv.width=Math.round(w*sc);cv.height=Math.round(h*sc);
  const g=cv.getContext('2d');g.setTransform(sc,0,0,sc,0,0);const AM=a=>SCI.A(SCI.C.AM,a*k),L=22,m=12;g.lineWidth=1;g.strokeStyle=AM(.8);g.beginPath();
  for(const[x,y,sx,sy]of[[m,m,1,1],[w-m,m,-1,1],[m,h-m,1,-1],[w-m,h-m,-1,-1]]){g.moveTo(x+sx*L+.5,y+.5);g.lineTo(x+.5,y+.5);g.lineTo(x+.5,y+sy*L+.5)}
  for(const[x,y]of[[w/2,m],[w/2,h-m],[m,h/2],[w-m,h/2]]){g.moveTo(x-3+.5,y+.5);g.lineTo(x+4+.5,y+.5);g.moveTo(x+.5,y-3+.5);g.lineTo(x+.5,y+4+.5)}g.stroke();
  const cx=w/2,cy=h-m-24,R=7;g.setLineDash([2,2]);g.strokeStyle=SCI.A(SCI.C.LB,.7*k);g.beginPath();g.arc(cx-62,cy,R,0,Math.PI*2);g.stroke();g.setLineDash([]);
  SCI.D.dot(g,cx-62+Math.cos(-.9)*R,cy+Math.sin(-.9)*R,1.8,SCI.A(SCI.C.OR,.9));g.font='500 9px "JetBrains Mono",ui-monospace,Menlo,monospace';g.textAlign='left';g.textBaseline='middle';
  if('letterSpacing' in g)g.letterSpacing='0.12em';g.fillStyle=AM(.95);g.fillText('HOLD · IN BACKGROUND',cx-48,cy)}catch(e){scFzOff()}}
{const _l=aoLevel;aoLevel=function(lv){const r=_l.apply(this,arguments);try{if(lv===2)scFzOn();else scFzOff()}catch(e){}return r};
 const _f=aoFront;aoFront=function(){const r=_f.apply(this,arguments);try{scFzOff()}catch(e){}return r}}
let scStV=null;
function scStHead(){try{const sh=document.querySelector('#set .sheet');if(!sh||(scStV&&scStV.cv.isConnected))return;const cv=document.createElement('canvas');cv.className='sciv scStCv';sh.prepend(cv);
  scStV=SCI.view({cv,place:'W4',move:false,paint:(g,w,h,t,k)=>{const W=Math.min(340,w*.42);SCI.D.corner(g,w+14,-14,W,Math.min(1,k*1.6),3)}})}catch(e){}}
{const _o=openSettings;openSettings=function(){const r=_o.apply(this,arguments);scStHead();return r}}
