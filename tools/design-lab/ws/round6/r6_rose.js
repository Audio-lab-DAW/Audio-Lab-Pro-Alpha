 /* N7 rose curves, blue. r = cos(k theta) with k = n/d drawn as a point that goes round while its distance from the centre is cos(k theta); on the right the same
    cos(k theta) against theta, which is the distance read off as the point turns. The curve closes after theta = d pi when n d is odd (n petals) and after 2 d pi when
    n d is even (2 n petals): 5/2 gives ten petals after 4 pi, 7/3 seven petals after 3 pi. Seven values of k, 11 s each, traced at an even rate in theta. */
 var RK=[[5,2],[3,1],[2,1],[7,3],[4,3],[7,2],[5,4]];
 R4.PAL.rose={g:'#0c1a3e',bg:'#050810',e:'#030409',ink:'#eaf1ff',a:'#4a86ff',b:'#9cc2ff',d:'#ffc43c',p:'#c3d8ff',m:'#8695b8',n:'#7583a6',L:'74,134,255',T:'156,194,255',O:'255,196,60'};
 R4.FN.rose=function(c,w,h,t,P,d){var cx=w/2,cy=h*.345,k=K(w),E=d.ext||w*.5,wide=E>w*.6,Rr=Math.min(w*.17,h*.235),T=11,TR=7,q=Math.floor(t/T),u=t-q*T,
  S=RK[((q%RK.length)+RK.length)%RK.length],n=S[0],dn=S[1],kk=n/dn,odd=(n*dn)%2===1,per=PI*dn*(odd?1:2),pet=odd?n:2*n,
  fa=Math.max(0,Math.min(1,u/.6,(T-u)/.6)),th=per*Math.min(1,u/TR),i,N,x,y,r,gx0=cx+Rr*1.5,gw=Math.max(60,Math.min(E*.8,Rr*4.2)),gy=cy,ga=Rr*.9;
  if(d.q!==q||d.Rr!==Rr){var pp=new Path2D();N=Math.ceil(per/.012);for(i=0;i<=N;i++){var a=per*i/N;r=Math.cos(kk*a);x=cx+Rr*r*Math.cos(a);y=cy-Rr*r*Math.sin(a);i?pp.lineTo(x,y):pp.moveTo(x,y)}d.q=q;d.Rr=Rr;d.path=pp}
  c.save();c.globalAlpha=fa;c.lineJoin='round';c.lineCap='round';
  c.strokeStyle=rgba(P.L,.2);c.lineWidth=.9*k;c.beginPath();c.arc(cx,cy,Rr,0,TAU);c.stroke();
  c.beginPath();c.moveTo(cx-Rr*1.12,cy);c.lineTo(cx+Rr*1.12,cy);c.moveTo(cx,cy-Rr*1.12);c.lineTo(cx,cy+Rr*1.12);c.stroke();
  c.strokeStyle=rgba(P.L,.26);c.lineWidth=1*k;c.stroke(d.path);
  N=Math.max(2,Math.ceil(th/.012));c.strokeStyle=rgba(P.T,.9);c.lineWidth=1.7*k;c.beginPath();
  for(i=0;i<=N;i++){var b=th*i/N;r=Math.cos(kk*b);x=cx+Rr*r*Math.cos(b);y=cy-Rr*r*Math.sin(b);i?c.lineTo(x,y):c.moveTo(x,y)}c.stroke();
  r=Math.cos(kk*th);x=cx+Rr*r*Math.cos(th);y=cy-Rr*r*Math.sin(th);
  c.strokeStyle=rgba(P.O,.55);c.lineWidth=1*k;c.setLineDash([3*k,3*k]);c.beginPath();c.moveTo(cx,cy);c.lineTo(x,y);c.stroke();c.setLineDash([]);
  dot(c,x,y,3.2*k,rgba(P.O,.95));
  if(wide){c.strokeStyle=rgba(P.L,.22);c.lineWidth=.9*k;c.beginPath();c.moveTo(gx0,gy);c.lineTo(gx0+gw,gy);c.moveTo(gx0,gy-ga*1.1);c.lineTo(gx0,gy+ga*1.1);c.stroke();
   c.strokeStyle=rgba(P.T,.85);c.lineWidth=1.5*k;c.beginPath();N=Math.max(2,Math.ceil(gw/2));var nn=Math.max(2,Math.ceil(N*th/per));
   for(i=0;i<=nn;i++){var g=th*i/nn;x=gx0+gw*g/per;y=gy-ga*Math.cos(kk*g);i?c.lineTo(x,y):c.moveTo(x,y)}c.stroke();
   x=gx0+gw*th/per;y=gy-ga*Math.cos(kk*th);dot(c,x,y,3*k,rgba(P.O,.95));
   lab(c,w,'COS(Kθ)',gx0,gy+ga*1.22,'left',rgba(P.L,.7));lab(c,w,'θ = '+(per/PI)+'π',gx0+gw,gy+ga*.35,'right',rgba(P.L,.6))}
  lab(c,w,'ROSE  R = COS(Kθ)',cx-Rr*1.25,cy-Rr*.55,'right',rgba(P.O,.9));
  lab(c,w,'K '+n+(dn>1?' / '+dn:'')+'   PETALS '+pet,cx-Rr*1.25,cy-Rr*.55+14*k,'right',rgba(P.L,.75));
  lab(c,w,'θ = '+(th/PI).toFixed(2)+'π',cx-Rr*1.25,cy-Rr*.55+28*k,'right',rgba(P.L,.6));
  c.restore();U.fadeName(c,w,h)};
 R4.BAND.rose=.9;R4.STILL.rose=8.6;
