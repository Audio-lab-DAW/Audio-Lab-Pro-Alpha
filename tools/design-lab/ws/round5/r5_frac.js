/* Task WS-2 (lane Q): the new PH4, a zoom into the Mandelbrot set (replaces round 4's road to chaos, the user's answer of 28 Nov, 20:35 Brussels).
   The set of c where z -> z^2 + c, started at 0, stays bounded. On the real axis at c = -1.7549 sits a small copy of the whole set (the period 3 copy;
   its cusp is at -1.75 exactly, the whole set's at 0.25). The map S(c) = c3 + L c (c3 the copy's centre, L = 0.25 / (-1.75 - c3)^-1, about 1/51) takes the
   whole set onto the copy, so zooming in about S's fixed point F = c3 / (1 - L) turns the whole set into the copy: after 51 times the same shape is back,
   and the zoom starts again (a 2.5 s dissolve covers the small differences between the copy and the whole). The zoom runs at one even speed, twice as close
   every 3.5 s (a still picture: the whole set, the copy boxed). Drawn as in a field drawing: the set's edge bright (distance estimate), the lines of equal potential and the field lines (external rays)
   round it faint, the inside a faint fill. Each level (twice as close as the one before) is one picture computed once, a few rows a call (about 2 ms),
   and kept while the start screen is shown (8 pictures of about 730 x 208); after the first pass a picture costs only a few image draws.
   Sources: Douady and Hubbard (1982), the potential and external rays; Milnor, Dynamics in One Complex Variable, the distance estimate. */
(function(R4){var U=R4.U,K=U.K,lab=U.lab,rgba=U.rgba,rgb=U.rgb,PI=Math.PI,TAU=PI*2,
  C3=-1.7548776662466927,LAM=(-1.75-C3)/.25,FR=C3/(1-LAM),ZEND=Math.log(1/LAM)/Math.LN2,RATE=1/3.5,DIS=2.5,LMIN=-1,LMAX=Math.ceil(ZEND)+1,
  C0=-.62,HH0=1.34,SS=1.25,RR=1e6;
 function now(){return typeof performance!=='undefined'?performance.now():Date.now()}
 /* one level: IW x IH pixels, half height HH0 / 2^i, F at the same place in every level */
 function lvNew(i,IW,IH,q){var o={i:i,q:q,W:Math.max(8,Math.round(IW/q)),H:Math.max(4,Math.round(IH/q)),row:0,done:false,cv:null};o.ps=2*HH0/Math.pow(2,i)/o.H;
  o.fx=o.W/2-(C0-FR)/(2*HH0/o.H);o.fy=o.H/2;o.mi=Math.round(160+70*Math.max(0,i));
  o.lg=new Float32Array(o.W*o.H);o.an=new Float32Array(o.W*o.H);o.de=new Float32Array(o.W*o.H);return o}
 /* rows of one level until the time budget runs out (ms; Infinity for all of it) */
 function lvRows(o,ms){var t0=now(),W=o.W,H=o.H,ps=o.ps,mi=o.mi,lg=o.lg,an=o.an,de=o.de,py,px;
  for(py=o.row;py<H;py++){var ci=(o.fy-(py+.5))*ps,b=py*W;
   for(px=0;px<W;px++){var cr=FR+((px+.5)-o.fx)*ps,j=b+px,x=cr-.25,q=x*x+ci*ci;
    if(q*(q+x)<.25*ci*ci||(cr+1)*(cr+1)+ci*ci<.0625){lg[j]=NaN;an[j]=0;de[j]=0;continue}
    var zr=0,zi=0,dr=0,di=0,sr=0,si=0,ck=8,n=0,m2=0,ins=true;
    for(;n<mi;n++){var t=2*(zr*dr-zi*di)+1;di=2*(zr*di+zi*dr);dr=t;var zr2=zr*zr,zi2=zi*zi;zi=2*zr*zi+ci;zr=zr2-zi2+cr;m2=zr*zr+zi*zi;
     if(m2>RR){ins=false;break}
     if(zr===sr&&zi===si)break;if(Math.abs(zr-sr)<1e-10&&Math.abs(zi-si)<1e-10)break;if(n===ck){sr=zr;si=zi;ck*=2}}
    if(ins){lg[j]=NaN;an[j]=0;de[j]=0;continue}
    var lz=.5*Math.log(m2);lg[j]=Math.log(lz)/Math.LN2-n;an[j]=Math.atan2(zi,zr)/TAU;de[j]=Math.sqrt(m2)*lz/Math.sqrt(dr*dr+di*di)/ps}
   if(now()-t0>ms){o.row=py+1;return false}}
  o.row=H;return true}
 /* the lines: the edge from the distance estimate, the potential's levels 2^-m and the rays where arg z_n = 0, each faded where they crowd */
 function lvPaint(o,P,ms){var W=o.W,H=o.H,lg=o.lg,an=o.an,de=o.de,T=rgb(P.T),L=rgb(P.L),cv=o.cv,t0=now();
  if(!cv){cv=o.cv=document.createElement('canvas');cv.width=W;cv.height=H;o.prow=0;o.im=cv.getContext('2d').createImageData(W,H)}var D=o.im.data,px,py;
  for(py=o.prow;py<H;py++){if(py>o.prow&&now()-t0>ms){o.prow=py;return false}for(px=0;px<W;px++){var j=py*W+px,v=lg[j],a1=0,a2=0,a3=0;
   if(v!==v)a3=.07;else{
    var dd=de[j];a1=dd<3?Math.exp(-dd*dd*.8):0;
    var r=px+1<W?lg[j+1]:lg[j-1],u=py+1<H?lg[j+W]:lg[j-W],gx=r===r?Math.abs(r-v):0,gy=u===u?Math.abs(u-v):0,g=Math.max(gx,gy,1e-6);
    var f=v-Math.round(v),e=Math.max(0,1-Math.abs(f)/g*.9)*Math.max(0,Math.min(1,(.42-g)/.22));
    var A=an[j],ar=px+1<W?an[j+1]:an[j-1],au=py+1<H?an[j+W]:an[j-W],h1=Math.abs(ar-A),h2=Math.abs(au-A);h1=Math.min(h1,1-h1);h2=Math.min(h2,1-h2);
    var ga=Math.max(h1,h2,1e-6),ray=Math.abs(A)<.25&&ga<.2?Math.max(0,1-Math.abs(A)/ga*.9)*Math.max(0,Math.min(1,(.16-ga)/.08)):0;
    a2=Math.max(e*.5,ray*.34)}
   var aT=Math.max(a1*.95,a3),a=aT+a2*(1-aT),k=j*4;if(a<=0){D[k+3]=0;continue}
   D[k]=(T[0]*aT+L[0]*a2*(1-aT))/a;D[k+1]=(T[1]*aT+L[1]*a2*(1-aT))/a;D[k+2]=(T[2]*aT+L[2]*a2*(1-aT))/a;D[k+3]=Math.min(255,a*255)}}
  cv.getContext('2d').putImageData(o.im,0,0);o.lg=o.an=o.de=o.im=null;o.done=true;return true}
 /* the work: the levels the picture needs now first, then the ones after; previews (a quarter of the size) only when nothing is there yet */
 function work(d,P,z,ms){var Z=d.Z,i0=Math.floor(z),need=[i0,i0+1,i0+2,LMIN,0,1,2,3,4,5,6],i,o,t0=now();
  for(i=0;i<need.length;i++){var l=need[i];if(l<LMIN||l>LMAX)continue;o=Z.lv[l];if(o&&o.done)continue;
   if(!o)o=Z.lv[l]=lvNew(l,Z.IW,Z.IH,1);var left=ms-(now()-t0);if(left<=0)return;if(o.row<o.H&&!lvRows(o,left))return;left=ms-(now()-t0);if(left<=0||!lvPaint(o,P,left))return}}
 function best(Z,l){var o=Z.lv[l];if(o&&o.done)return o;o=Z.pv[l];return o&&o.done?o:null}
 /* draws the picture at zoom z (levels, 2^z times closer than level 0) into the box, with alpha al */
 function view(c,Z,z,bx,by,bw,bh,al){var i0=Math.floor(z),l,FX=bx+Z.fx/Z.IW*bw,FY=by+.5*bh,drawn=null;c.save();c.beginPath();c.rect(bx,by,bw,bh);c.clip();c.globalAlpha=al;
  var L=[];for(l=Math.min(LMAX,i0+2);l>=LMIN;l--){var o=best(Z,l);if(!o)continue;var s=Math.pow(2,z-l);L.push([o,s]);if(s>=1)break}
  /* finest first; each coarser one only outside what is drawn already */
  for(var n=0;n<L.length;n++){var o2=L[n][0],s2=L[n][1],w2=bw*s2,h2=bh*s2,x2=FX-Z.fx/Z.IW*w2,y2=FY-.5*h2;
   c.save();if(drawn){c.beginPath();c.rect(bx,by,bw,bh);c.rect(drawn[0],drawn[1],drawn[2],drawn[3]);c.clip('evenodd')}
   c.drawImage(o2.cv,x2,y2,w2,h2);c.restore();drawn=[x2,y2,w2,h2];if(x2<=bx&&y2<=by&&x2+w2>=bx+bw&&y2+h2>=by+bh)break}
  c.restore()}
 R4.PAL.phFrac=R4.PAL.ph;
 R4.FN.phFrac=function(c,w,h,t,P,d){var wide=(d.ext||0)>w*.6,cx=w/2+(wide?44:0),cy=h*.345,k=K(w),FH=Math.min(w*.74,h*1.02)*.39,FW=wide?FH*3.5:FH/.39,x0=cx-FW/2,y0=cy-FH/2-2*k,
   IW=Math.round(FW*SS),IH=Math.round(FH*SS),first=!d.Z,T=Math.max(0,t),cyc=ZEND/RATE,u=T%cyc,z=u*RATE,ld=u>cyc-DIS?(u-(cyc-DIS))/DIS:0;
  if(!d.Z||d.Z.IW!==IW||d.Z.IH!==IH||d.Z.pc!==P.T+P.L){d.Z={IW:IW,IH:IH,pc:P.T+P.L,lv:{},pv:{}};d.Z.fx=IW/2-(C0-FR)/(2*HH0/IH)}
  var Z=d.Z,i0=Math.floor(z),l;
  if(first){/* a still picture, or the first of many: what is shown now complete at once (full size when it is quick, else a quarter of the size first) */
   if(z<.5&&!ld){var o=Z.lv[0]=lvNew(0,IW,IH,1);lvRows(o,Infinity);lvPaint(o,P,Infinity)}
   else{for(l=i0;l<=i0+1;l++){var p=Z.pv[l]=lvNew(l,IW,IH,4);lvRows(p,Infinity);lvPaint(p,P,Infinity)}
    if(ld)for(l=LMIN;l<=0;l++){var p2=Z.pv[l]=lvNew(l,IW,IH,4);lvRows(p2,Infinity);lvPaint(p2,P,Infinity)}}}
  else work(d,P,z,2);
  c.imageSmoothingEnabled=true;c.imageSmoothingQuality='high';
  view(c,Z,z,x0,y0,FW,FH,1-U.ease(ld));if(ld>0)view(c,Z,z-ZEND,x0,y0,FW,FH,U.ease(ld));
  /* the copy that comes next: S applied to the box, boxed in amber while it grows */
  var g=Math.pow(2,z)*LAM,FX=x0+Z.fx/IW*FW,FY=y0+FH/2,bw=FW*g,bh=FH*g,ba=Math.min(1,(bw-5*k)/(12*k))*(1-U.ease((z-(ZEND-1.6))/1.1));
  if(ba>0&&bw<FW){c.lineWidth=1;c.strokeStyle=rgba(P.O,.8*ba);c.strokeRect(FX-(FX-x0)*g,FY-(FY-y0)*g,bw,bh);
   lab(c,w,'A SMALL COPY',FX-(FX-x0)*g+bw/2,FY-(FY-y0)*g-8*k,'center',rgba(P.O,.85*ba))}
  /* the frame and its read-outs: the real part at both ends */
  var zz=ld>0&&ld>.5?z-ZEND:z,pw=2*HH0/Math.pow(2,zz)/FH,re0=FR+(x0-FX)*pw,re1=FR+(x0+FW-FX)*pw,dg=Math.max(2,Math.min(7,Math.ceil(-Math.log(pw*FW)/Math.LN10)+2));
  c.lineWidth=1;c.strokeStyle=rgba(P.L,.3);c.beginPath();c.moveTo(Math.round(x0)-.5,y0);c.lineTo(Math.round(x0)-.5,y0+FH+4*k);c.moveTo(x0-4*k,Math.round(y0+FH)+.5);c.lineTo(x0+FW,Math.round(y0+FH)+.5);c.moveTo(Math.round(x0+FW)+.5,y0+FH);c.lineTo(Math.round(x0+FW)+.5,y0+FH+4*k);c.stroke();
  lab(c,w,'RE '+re0.toFixed(dg).replace('-','−'),x0,y0+FH+11*k,'left',rgba(P.L,.7));lab(c,w,'RE '+re1.toFixed(dg).replace('-','−'),x0+FW,y0+FH+11*k,'right',rgba(P.L,.7));
  lab(c,w,'Z → Z² + C   MANDELBROT SET',x0+6*k,y0-9*k,'left',rgba(P.L,.7));
  var mg=Math.pow(2,zz);lab(c,w,ld>.5||z>ZEND-1.2?'THE SAME SHAPE AGAIN, '+Math.round(1/LAM)+' × SMALLER':mg<1.15?'THE WHOLE SET':'MAGNIFIED '+(mg<10?mg.toFixed(1):Math.round(mg))+' ×',x0+FW,y0-9*k,'right',rgba(P.O,.85));};
 R4.BAND.phFrac=.86;R4.STILL.phFrac=.4;R4.NAME.phFrac='Mandelbrot zoom';
 R4.FRAC={F:FR,LAM:LAM,ZEND:ZEND,RATE:RATE,lvNew:lvNew,lvRows:lvRows};
})(R4);
