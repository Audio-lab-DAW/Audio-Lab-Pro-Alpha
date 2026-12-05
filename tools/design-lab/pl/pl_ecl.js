/* ===== task PL (the user, 4 Dec 2026): the planets cast shadows on each other. One helper for the Settings mark (SM), the splash drawings (SPLBG) and About (FB, through
   the splash's W1). The sun sits at the origin and is an extended light source (radius Rs); bodies are spheres {c:[x,y,z],r}. From a point p the sun's disc has the angular
   radius asin(Rs/|p|); a body between p and the sun covers a disc of angular radius asin(r/|w|) (w = body centre - p) at the angle between the two directions. The share
   of the sun's disc left visible is the light at p: 1 lit, 0 in the umbra, in between the penumbra (overlap of the two discs, the lens formula). Shading a body: its
   visible disc is sampled on a small grid (each sample a point of the sphere facing the viewer: c + r (a E1 + b E2 + k V), E1 and E2 the 3D directions of screen x and y,
   V toward the viewer), and the shadow is laid on with alpha 1 - light in the body's own night colour. Source: tools/design-lab/pl/pl_ecl.js ===== */
function plEclLens(a,b,d){if(d>=a+b)return 0;if(d<=Math.abs(a-b)){var m=Math.min(a,b);return Math.PI*m*m}
 var x=Math.max(-1,Math.min(1,(d*d+a*a-b*b)/(2*d*a))),y=Math.max(-1,Math.min(1,(d*d+b*b-a*a)/(2*d*b)));
 return a*a*Math.acos(x)+b*b*Math.acos(y)-.5*Math.sqrt(Math.max(0,(-d+a+b)*(d+a-b)*(d-a+b)*(d+a+b)))}
/* the share of the sun's disc seen from p that no body hides */
function plEclLit(p,occ,Rs){var dp=Math.sqrt(p[0]*p[0]+p[1]*p[1]+p[2]*p[2]);if(dp<=Rs)return 1;var aS=Math.asin(Rs/dp),sx=-p[0]/dp,sy=-p[1]/dp,sz=-p[2]/dp,hid=0,i;
 for(i=0;i<occ.length;i++){var o=occ[i],wx=o.c[0]-p[0],wy=o.c[1]-p[1],wz=o.c[2]-p[2],dw=Math.sqrt(wx*wx+wy*wy+wz*wz);if(dw<=o.r||dw>=dp)continue;
  var cs=(wx*sx+wy*sy+wz*sz)/dw;if(cs<=0)continue;var aM=Math.asin(o.r/dw),sep=Math.acos(Math.min(1,cs));if(sep>=aS+aM)continue;hid+=plEclLens(aS,aM,sep)}
 return Math.max(0,1-hid/(Math.PI*aS*aS))}
/* can any body shade the sphere (c, r) at all? a quick test on the angles seen from its centre, widened by what the sphere's own size can shift them */
function plEclNear(c,r,occ,Rs){var dc=Math.sqrt(c[0]*c[0]+c[1]*c[1]+c[2]*c[2]),i;if(dc<=Rs+r)return false;var aS=Math.asin(Math.min(1,Rs/(dc-r)));
 for(i=0;i<occ.length;i++){var o=occ[i],wx=o.c[0]-c[0],wy=o.c[1]-c[1],wz=o.c[2]-c[2],dw=Math.sqrt(wx*wx+wy*wy+wz*wz),dO=Math.sqrt(o.c[0]*o.c[0]+o.c[1]*o.c[1]+o.c[2]*o.c[2]);if(dO>=dc+r||dw<=o.r+r)continue;
  var cs=-(wx*c[0]+wy*c[1]+wz*c[2])/(dw*dc);if(cs<=0)continue;var sep=Math.acos(Math.min(1,cs)),aM=Math.asin(Math.min(1,o.r/(dw-r)));if(sep<aS+aM+Math.asin(Math.min(1,r/(dw-r)))+r/dc)return true}
 return false}
/* the sub-solar point of the sphere (the middle of its side facing the sun) and its light */
function plEclSub(c,r,occ,Rs){var dc=Math.sqrt(c[0]*c[0]+c[1]*c[1]+c[2]*c[2])||1,k=1-r/dc;return plEclLit([c[0]*k,c[1]*k,c[2]*k],occ,Rs)}
/* shade a body's disc on the canvas g: screen centre (sx, sy), screen radius sr, sphere (c, r), screen axes E1 E2 and V (3D unit vectors), occluders, sun radius, night colour
   [r,g,b], strength (0..1), device pixels per unit of g. Returns the light at the sub-solar point (1: nothing hides the sun from it). */
function plEclDraw(g,sx,sy,sr,c,r,E1,E2,V,occ,Rs,rgb,k,px){if(!occ.length||!(sr>0)||!plEclNear(c,r,occ,Rs))return 1;
 var N=Math.max(6,Math.min(40,Math.ceil(sr*(px||1)))),cv=plEclDraw.cv||(plEclDraw.cv=document.createElement('canvas')),i,j,any=false;
 if(cv.width!==N||cv.height!==N){cv.width=N;cv.height=N}var x=cv.getContext('2d'),im=x.createImageData(N,N),o=im.data;
 for(j=0;j<N;j++)for(i=0;i<N;i++){var a=(i+.5)/N*2-1,b=(j+.5)/N*2-1,q=a*a+b*b;if(q>.998){var n=Math.sqrt(q/.998);a/=n;b/=n;q=.998}var h=Math.sqrt(1-q),
   p=[c[0]+r*(a*E1[0]+b*E2[0]+h*V[0]),c[1]+r*(a*E1[1]+b*E2[1]+h*V[1]),c[2]+r*(a*E1[2]+b*E2[2]+h*V[2])],L=plEclLit(p,occ,Rs),t=(j*N+i)*4;
   o[t]=rgb[0];o[t+1]=rgb[1];o[t+2]=rgb[2];o[t+3]=Math.round(255*Math.max(0,Math.min(1,(1-L)*(k==null?1:k))));if(o[t+3])any=true}
 var sub=plEclSub(c,r,occ,Rs);if(!any)return sub;x.putImageData(im,0,0);
 g.save();g.beginPath();g.arc(sx,sy,sr,0,Math.PI*2);g.clip();g.imageSmoothingEnabled=true;g.drawImage(cv,sx-sr,sy-sr,2*sr,2*sr);g.restore();return sub}
