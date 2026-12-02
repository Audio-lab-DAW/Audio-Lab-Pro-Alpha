 /* ===== task SC H31 c (lane G): the Fortuan splash drawings. Eight pictures of the same moving system, the mark of Fortuan 4:2:1: three moons turning 4 : 2 : 1 round a bright centre, the numbers 4 : 2 : 1 below it (the five signs light up one after another as the loader), one grid behind. All drawn in the mark's projection (x = X, y = 0.42 Y - 0.9075 Z, turned -18 degrees). Reference sizes: 1280 x 720, u = 29, centre (640, 250), numbers at y = 510; scaled to the picture's height. docs/fortuan-brief.md has the formulas. Colours come from the theme (FP, from TM_HOOKS.tokens or the --tm-* variables), none are set here. Nothing is built as a path string: points go straight to the canvas. ===== */
 var FS={fg1:'G1',fg2:'G2',fg3:'G3',fg4:'G4',fg5:'G5',fg6:'G6',fw1:'Splash W1',fw2:'Splash W2'},FP={ver:0},FQ=.42,FSI=Math.sqrt(1-FQ*FQ),FU=29,FR=[3*FU,5*FU,7*FU],FSZ=[.5*FU,.56*FU,.72*FU],FA0=[0,240,120],FSP=[4,2,1],FPER=24,FDC=3*FR[2],FRAD=PI/180,FROT=-18*FRAD,FW0=4,
  FD0={bg:'#101214',ink:'#ececf1',sel:'#f5c84c',accent:'#4c8dff',unit:'#ffb547',dis:'#7B7D88',grid:'255,255,255',gridK:1};/* FD0: only the answer for a start before any theme is written (Orbit night) */
 function fhx(h){h=String(h||'').replace('#','');if(h.length===3)h=h.replace(/./g,function(a){return a+a});return[0,2,4].map(function(i){return parseInt(h.substr(i,2),16)||0})}
 function fmix(a,b,t){var A=fhx(a),B=fhx(b);return A.map(function(v,i){return Math.round(v*t+B[i]*(1-t))})}
 function frgb(a){return'rgb('+a.join(',')+')'}
 function ftok(){var t=null,k,o={},cs=null;try{if(W.TM_HOOKS&&W.TM_HOOKS.tokens)t=W.TM_HOOKS.tokens()}catch(e){}
  if(t&&t.bg&&t.ink)return t;try{cs=getComputedStyle(D.documentElement)}catch(e){}
  for(k in FD0){o[k]=FD0[k];if(cs){var v=(cs.getPropertyValue('--tm-'+k)||'').trim();if(v)o[k]=v}}return o}
 /* the theme's mapping (brief task e): ground bg; grid circles and spokes grid at the theme's gridK; orbits ink; centre and gold moons sel; third moon accent; unlit side = bg at 60 % over the ball; shadow on an orbit between bg and ink, toward bg; numbers lit unit, unlit dis */
 function fpal(){var t=ftok(),P=FP,bg=t.bg,ink=t.ink,sel=t.sel,acc=t.accent;P.ver++;P.bg=bg;P.ink=ink;P.sel=sel;P.acc=acc;P.unit=t.unit;P.dis=t.dis;P.gr=String(t.grid);P.gk=+t.gridK||1;
  P.cShadow=frgb(fmix(bg,ink,.62));P.uSel=frgb(fmix(bg,sel,.6));P.uAcc=frgb(fmix(bg,acc,.6));P.selRGB=fhx(sel).join(',');
  P.g=frgb(fmix(ink,bg,.05));P.e=bg;P.a=acc;P.b=acc;P.d=t.unit;P.p=ink;P.m=t.dis;P.n=t.dis;P.L=P.gr;P.T=fhx(acc).join(',');P.O=P.selRGB;return P}
 function fpf(Y){return FDC/(FDC-Y*FSI)}
 /* the three orbits never change: drawn once per size and theme into two pictures (the back halves, the front halves), laid on with one drawImage each */
 function fstat(c,d,w,h,P,s,cx,cy,key){var cv=c.canvas,M=c.getTransform(),side,i,j,x,a0,a1,X0,Y0,X1,Y1;d.ok=key;
  for(side=0;side<2;side++){var o=d[side?'of':'ob'];if(!o||o.width!==cv.width||o.height!==cv.height){o=D.createElement('canvas');o.width=cv.width;o.height=cv.height;d[side?'of':'ob']=o}
   x=o.getContext('2d');x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,o.width,o.height);x.setTransform(M);x.translate(cx,cy);x.rotate(FROT);x.scale(s,s);x.lineCap='round';x.strokeStyle=P.ink;
   for(i=0;i<3;i++)for(j=0;j<60;j++){a0=(side?180:0)+j*3;a1=a0+3;var ar=a0*FRAD,br=a1*FRAD;X0=FR[i]*Math.cos(ar);Y0=-FR[i]*Math.sin(ar);X1=FR[i]*Math.cos(br);Y1=-FR[i]*Math.sin(br);
    x.lineWidth=FW0*fpf((Y0+Y1)/2);x.beginPath();x.moveTo(X0,FQ*Y0);x.lineTo(X1,FQ*Y1);x.stroke()}}}
 function fmoon(c,m,col,unl){var ex=-Math.cos(m.a),ey=FQ*Math.sin(m.a),kph=Math.sin(m.a)*FSI,n=Math.sqrt(ex*ex+ey*ey),nx,ny,j,p;ex/=n;ey/=n;nx=-ey;ny=ex;
  c.fillStyle=col;c.beginPath();c.arc(m.x,m.y,m.r,0,TAU);c.fill();c.fillStyle=unl;c.beginPath();
  for(j=0;j<=36;j++){p=PI*j/36;var qx=m.x+m.r*(Math.cos(p)*nx-Math.sin(p)*ex),qy=m.y+m.r*(Math.cos(p)*ny-Math.sin(p)*ey);j?c.lineTo(qx,qy):c.moveTo(qx,qy)}
  for(j=36;j>=0;j--){p=PI*j/36;c.lineTo(m.x+m.r*(Math.cos(p)*nx-kph*Math.sin(p)*ex),m.y+m.r*(Math.cos(p)*ny-kph*Math.sin(p)*ey))}c.closePath();c.fill()}
 /* the shadow of each moon on every orbit outside its own: a short piece in a 1 degree ribbon of the orbit's own width */
 function fshad(ang){var pb=new Path2D(),pr=new Path2D(),i,q,b,e,m,pts=[[0,0,0,0],[0,0,0,0]],cc,tx,ty,tn,qx,qy,YY,w,px,py;
  for(i=0;i<3;i++){var hw=Math.asin(FSZ[i]/FR[i])/FRAD;for(q=i+1;q<3;q++)for(b=ang[i]-hw;b<ang[i]+hw-.01;b+=1){e=Math.min(b+1,ang[i]+hw);
   for(m=0;m<2;m++){cc=(m?e:b)*FRAD;tx=-Math.sin(cc);ty=-FQ*Math.cos(cc);tn=Math.sqrt(tx*tx+ty*ty);qx=-ty/tn;qy=tx/tn;YY=-FR[q]*Math.sin(cc);w=FW0*fpf(YY)/2;px=FR[q]*Math.cos(cc);py=FQ*YY;var r=pts[m];r[0]=px+qx*w;r[1]=py+qy*w;r[2]=px-qx*w;r[3]=py-qy*w}
   var pa=Math.sin((b+e)/2*FRAD)>0?pb:pr;pa.moveTo(pts[0][0],pts[0][1]);pa.lineTo(pts[1][0],pts[1][1]);pa.lineTo(pts[1][2],pts[1][3]);pa.lineTo(pts[0][2],pts[0][3]);pa.closePath()}}
  return[pb,pr]}
 /* the grid behind: hairlines (one device pixel) in the theme's grid colour at its gridK levels; only the mark's orbits have weight */
 function fgrid(c,K,P,hw,ang){var U=FU,i,j,r,th,al=Math.min(1,.32*P.gk),as=Math.min(1,.16*P.gk),col=function(a){return'rgba('+P.gr+','+a.toFixed(3)+')'},ci=function(r,dy){c.moveTo(r,dy);c.ellipse(0,dy,r,r*FQ,0,0,TAU)};
  c.lineWidth=hw;
  if(K==='fg1'||K==='fg3'||K==='fg4'||K==='fg6'){var RS=K==='fg4'?[8,16,32]:K==='fg6'?[9,13,17,21]:[9,11,13,15,17,19,21,23];
   for(i=0;i<RS.length;i++){c.strokeStyle=col(K==='fg3'?al*(1-.85*i/7):al);c.beginPath();ci(RS[i]*U,0);c.stroke()}
   if(K!=='fg3'&&K!=='fg6'){var n=K==='fg4'?4:12,r1=(K==='fg4'?32:23)*U,r0=7.7*U;c.strokeStyle=col(as);c.beginPath();for(i=0;i<n;i++){th=i*TAU/n;c.moveTo(r0*Math.cos(th),-FQ*r0*Math.sin(th));c.lineTo(r1*Math.cos(th),-FQ*r1*Math.sin(th))}c.stroke()}
   if(K==='fg6'){var RM=[13,17,21],ha,hr,hx,hy,s2,q2,ta,nn;
    for(i=0;i<3;i++){ha=ang[i]*FRAD;hr=RM[i]*U;hx=hr*Math.cos(ha);hy=-FQ*hr*Math.sin(ha);
     c.strokeStyle=col(as*1.6);c.beginPath();c.moveTo(7.7*U*Math.cos(ha),-FQ*7.7*U*Math.sin(ha));c.lineTo(hx,hy);c.stroke();
     c.lineWidth=hw*2;for(s2=0;s2<3;s2++){c.strokeStyle='rgba('+P.selRGB+','+[.7,.4,.18][s2]+')';c.beginPath();for(q2=0;q2<=8;q2++){ta=ha-(s2*30+q2*3.75)*FRAD;nn=hr*Math.cos(ta);q2?c.lineTo(nn,-FQ*hr*Math.sin(ta)):c.moveTo(nn,-FQ*hr*Math.sin(ta))}c.stroke()}c.lineWidth=hw;
     c.fillStyle='rgb('+P.selRGB+')';c.beginPath();c.arc(hx,hy,2.6,0,TAU);c.fill()}}}
  else if(K==='fg2'||K==='fg5'){var RR=[],DY=[];for(j=0;j<14;j++){r=1.5*U*Math.pow(1.25,j);RR.push(r);DY.push(FSI*6000/r)}
   c.strokeStyle=col(al);c.beginPath();for(j=0;j<14;j++)ci(RR[j],DY[j]);c.stroke();
   if(K==='fg2'){c.strokeStyle=col(as);c.beginPath();for(i=0;i<24;i++){th=i*TAU/24;for(j=0;j<14;j++){var xx=RR[j]*Math.cos(th),yy=-FQ*RR[j]*Math.sin(th)+DY[j];j?c.lineTo(xx,yy):c.moveTo(xx,yy)}}c.stroke()}}
  else{/* splash W1 / splash W2: ten circles of 91 points, the height computed every picture */
   var RC=K==='fw1'?[4,6,8,10,12,14,16,18,21,24]:[8,10,12,14,16,18,20,22,24,26],MM=[1300,1500,1900],e2=.36*U*U,mx=[],my=[];
   if(K==='fw1')for(i=0;i<3;i++){var ma=ang[i]*FRAD;mx[i]=FR[i]*Math.cos(ma);my[i]=-FR[i]*Math.sin(ma)}
   c.strokeStyle=col(al);c.beginPath();
   for(i=0;i<10;i++){var rr=RC[i]*U;for(j=0;j<=90;j++){th=j*4*FRAD;var PX=rr*Math.cos(th),PY=rr*Math.sin(th),Z;
     if(K==='fw1'){Z=-2500/rr;for(var m=0;m<3;m++){var ddx=PX-mx[m],ddy=PY-my[m];Z-=MM[m]/Math.sqrt(ddx*ddx+ddy*ddy+e2)}}
     else Z=18*Math.sin(2*(th+ang[2]*FRAD)-rr*TAU/(8*U));
     j?c.lineTo(PX,FQ*PY-FSI*Z):c.moveTo(PX,FQ*PY-FSI*Z)}}
   c.stroke()}}
 function fdraw(c,w,h,t,P,d,K){var s=h/720,cx=w/2,cy=h*250/720,dpr=d.dpr||1,L=W.LOOK,hr=(L&&!Array.isArray(L)&&typeof L.hair==='function')?L.hair(dpr):1/Math.max(1,dpr),hw=hr/s,i,ang=[],mo=d.mo||(d.mo=[{},{},{}]),still=!!d.still,cv=c.canvas,M=c.getTransform();
  for(i=0;i<3;i++)ang.push(FA0[i]+360*FSP[i]*t/FPER);
  var key=cv.width+'x'+cv.height+'/'+P.ver+'/'+w+'x'+h+'/'+M.a.toFixed(3)+'/'+M.e.toFixed(1)+'/'+M.f.toFixed(1);
  if(d.ok!==key)fstat(c,d,w,h,P,s,cx,cy,key);
  var grp=function(){c.save();c.translate(cx,cy);c.rotate(FROT);c.scale(s,s)},img=function(o){c.save();c.setTransform(1,0,0,1,0,0);c.drawImage(o,0,0);c.restore()};
  for(i=0;i<3;i++){var a=ang[i]*FRAD,X=FR[i]*Math.cos(a),Y=-FR[i]*Math.sin(a),m=mo[i];m.a=a;m.x=X;m.y=FQ*Y;m.r=FSZ[i]*fpf(Y);m.back=Y<-1}
  grp();fgrid(c,K,P,hw,ang);c.restore();
  img(d.ob);var sh=fshad(ang);grp();c.fillStyle=P.cShadow;c.fill(sh[0]);
  for(i=0;i<3;i++)if(mo[i].back)fmoon(c,mo[i],i<2?P.sel:P.acc,i<2?P.uSel:P.uAcc);
  c.fillStyle='rgba('+P.selRGB+',.07)';c.beginPath();c.arc(0,0,2.2*FU,0,TAU);c.fill();c.fillStyle='rgba('+P.selRGB+',.14)';c.beginPath();c.arc(0,0,1.5*FU,0,TAU);c.fill();c.fillStyle=P.sel;c.beginPath();c.arc(0,0,.85*FU,0,TAU);c.fill();c.restore();
  img(d.of);grp();c.fillStyle=P.cShadow;c.fill(sh[1]);for(i=0;i<3;i++)if(!mo[i].back)fmoon(c,mo[i],i<2?P.sel:P.acc,i<2?P.uSel:P.uAcc);c.restore();
  /* the numbers: a measurement, so lit signs are the amber unit colour and unlit ones the quiet colour; the loader lights them one after another */
  var n=still?5:d.prog!=null?Math.min(5,Math.ceil(d.prog*5-1e-4)):Math.min(5,Math.floor(6*((t%FPER)/FPER))),fs=Math.max(10,72*s),ty=h*510/720,tx=['4',':','2',':','1'];
  c.font='500 '+fs.toFixed(1)+'px "JetBrains Mono",ui-monospace,"SF Mono",Menlo,Consolas,monospace';c.textAlign='center';c.textBaseline='middle';
  for(i=0;i<5;i++){c.fillStyle=i<n?P.unit:P.dis;c.fillText(tx[i],cx+(i-2)*fs*.95,ty)}}
 for(var fk in FS)(function(k){FN[k]=function(c,w,h,t,P,d){fdraw(c,w,h,t,P,d,k)};PAL[k]=FP})(fk);
 fpal();
 function fprog(){var e=S&&S.el;if(!e)return null;if(e.classList.contains('rdy'))return 1;var em=S.em||(S.em=e.querySelector('em'));if(!em)return null;var m=/scaleX\(([\d.eE+-]+)\)/.exec(em.style.transform||'');return m?+m[1]:null}
 /* a theme change: the colours are taken again (once, from TM_HOOKS.applied) */
 function retheme(){fpal();if(S&&S.on&&FS[S.k]){var st=S.el.style,n;for(n in{g:1,bg:1,e:1,ink:1,a:1,b:1,d:1,p:1,m:1,n:1})st.setProperty('--sp'+n,FP[n]);if(S.d)S.d.ok=null;if(S.still)draw(performance.now())}}
 /* the frame time of one picture (milliseconds, the picture drawn and flushed), for the log */
 function bench(k,n,pw,ph){var cv=D.createElement('canvas'),dp=W.devicePixelRatio||1,w=pw||577,h=ph||427;cv.width=Math.round(w*dp);cv.height=Math.round(h*dp);var c=cv.getContext('2d'),d={dpr:dp},i,t0,P=PAL[k];n=n||200;
  for(i=0;i<10;i++){c.setTransform(dp,0,0,dp,0,0);c.clearRect(0,0,w,h);FN[k](c,w,h,i*.1,P,d)}c.getImageData(0,0,1,1);t0=performance.now();
  for(i=0;i<n;i++){c.setTransform(dp,0,0,dp,0,0);c.clearRect(0,0,w,h);FN[k](c,w,h,i*.07,P,d)}c.getImageData(0,0,1,1);return(performance.now()-t0)/n}
