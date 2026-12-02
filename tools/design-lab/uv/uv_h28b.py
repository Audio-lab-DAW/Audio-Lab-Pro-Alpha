#!/usr/bin/env python3
"""Task UV H28 part 2 (lane O, the user's H23 and H28): the ruler, section names, loop range, Master lane and the Map show through floating glass.
- Ruler strip (ruler, section names, tempo lane, loop on the ruler): a small copy of that strip of the arrangement canvas (UVR), made only
  while a floating glass face covers it, again only when the view, loop or song changed (at most every UVR.dt ms), every UVR.dtPlay ms while
  playing; passed to the layer as flat 'p:rul'.
- Scene (gleBuild): the loop range (tint and its two lines) and the Master lane (row, top line, loudness or waveform columns from MAP.d)
  as rectangles in scene units; rebuilt only when the loop, the Master view or the analysis changed (not while playing).
- The Map footer (#mapw: the analyser strip, automation history, controls) is a painted copy like H23 part 1 ('mp', its canvases again every
  250 ms while playing); the Map canvas takes a live display place only after the device displays.
- Flat order: copies of the page (p:) go under the flats of lower windows (w:), so a window under another window hides what is behind it.
python3 tools/design-lab/uv/uv_h28b.py [index.html]"""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
assert 'task UV H28 part 2' not in s, 'already applied'
R = [
 ("T:[{k:'tr',q:'#tr'},{k:'ft',q:'#fxTitle'},{k:'fi',q:'#fxin'},{k:'hd',q:'#hdrcol'}],",
  "T:[{k:'tr',q:'#tr'},{k:'ft',q:'#fxTitle'},{k:'fi',q:'#fxin'},{k:'hd',q:'#hdrcol'},{k:'mp',q:'#mapw',dtCv:500}/* task UV H28 part 2 */],"),
 ("if(play.on&&T.hasCv&&now-(T.tc||0)>=UVP.dtCv)",
  "if(play.on&&T.hasCv&&now-(T.tc||0)>=(T.dtCv||UVP.dtCv))"),
 ("disp.sort((a,b)=>b.a-a.a);if(disp.length>12)disp.length=12;",
  "disp.sort((a,b)=>(a.cv.id==='map')-(b.cv.id==='map')||b.a-a.a);/* task UV H28 part 2: the Map after the device displays */if(disp.length>12)disp.length=12;"),
]
for a, b in R:
    assert s.count(a) == 1, ('anchor', s.count(a), a[:90])
    s = s.replace(a, b)
BLOCK = r"""/* ====================== task UV H28 part 2 (lane O, the user's H23 and H28): ruler, sections, loop, Master lane and Map behind floating glass ======================
   The ruler strip (ruler, section names, tempo lane) is a small copy of the arrangement canvas (UVR, flat 'p:rul'), made only while a floating
   face covers it and only when it changed; the loop range and the Master lane go into gleBuild's scene (scene units, rebuilt only when they change,
   the Master analysis not while playing). Hook UV_HOOKS.glassRuler(). */
const UVR={on:true,s:.5,dt:120,dtPlay:250,keep:10000,R:null,src:null,cv:null,g:null,sig:'',t:0,ver:0,want:false,hit:false,covT:0,n:{paint:0,ms:0}};
const UVXM={cols:1200,id:0};
/* the loop range and the Master lane as scene rectangles (appended last: over the clips and the darker area after the song end, as drawArr does) */
function uvXTop(L){const BIG=1e6,out=[],P=loopShow();
  if(P&&P.b>P.a){const on=P.on,t=on?[110/255,170/255,1,1]:[150/255,155/255,168/255,1],l=on?[130/255,190/255,1,1]:t;out.push({x:P.a,y:-BIG,w:P.b-P.a,h:2*BIG,color:t,alpha:on?.035:.015});
    for(const b of[P.a,P.b])out.push({x:b,y:-BIG,w:1,h:2*BIG,color:l,alpha:on?.55:.2,mode:5})}
  const D=MAP.d,MH=mshOf(),y=TOTH+MSY0,view=UI.mapView||'loud';L.lanes.push({y,h:MH,color:gleCol('#121418')});L.lanes.push({y,h:1,color:[207/255,211/255,219/255,.3]});
  if(D&&D.N){const MG=masterGain(),pad=Math.max(3,Math.round(MH*.08)),mid=y+MH/2,hh=MH/2-pad,base=y+MH-pad,amp=Math.max(6,MH-pad*2-8),cb=Math.max(1,Math.ceil(D.N/UVXM.cols)),mgd=20*Math.log10(Math.max(1e-6,MG)),wc=[205/255,212/255,225/255,1];
    for(let i0=0;i0<D.N;i0+=cb){const x=i0/4,w=Math.min(cb,D.N-i0)/4,i1=Math.min(D.N,i0+cb);
      if(view==='loud'){let lu=-120,meas=false;for(let i=i0;i<i1;i++){if(D.lu[i]>lu)lu=D.lu[i];if(D.st[i]===2)meas=true}const f=clamp((lu+mgd+48)/48,0,1);if(f<=0)continue;
        out.push({x,y:base-f*amp,w,h:f*amp,color:gleCol(heatCol(Math.round(f*32)/32)),alpha:meas?1:.42});continue}
      let mn=0,mx=0,lo=0,md=0,hi=0;for(let i=i0;i<i1;i++){if(D.mn[i]<mn)mn=D.mn[i];if(D.mx[i]>mx)mx=D.mx[i];lo+=D.lo[i];md+=D.mid[i];hi+=D.hi[i]}
      const a1=Math.tanh(mx*MG*1.3)*hh,a2=Math.tanh(-mn*MG*1.3)*hh;if(a1+a2<.4)continue;let col=wc;
      if(view==='color'){const t=lo+md+hi+1e-9,q=v=>Math.round(v*8)/8,fl=q(lo/t),fm=q(md/t),fh=q(hi/t);col=[Math.min(1,(fl*255+fm*70+fh*110)/255),Math.min(1,(fl*80+fm*225+fh*190)/255),Math.min(1,(fl*60+fm*110+fh*255)/255),1]}
      out.push({x,y:mid-a1,w,h:a1+a2+1,color:col,alpha:view==='outline'?.45:.8})}}
  L.clips=L.clips.concat(out);return out.length}
{const _sig=gleSig;gleSig=function(){let h=_sig.apply(this,arguments);if(!UVX.on)return h;const P=loopShow(),D=MAP.d;if(D&&!D._uvx)D._uvx=++UVXM.id;
  return gleStr(h,'uvt'+(P?P.a+','+P.b+','+(P.on?1:0):'-')+'|'+(UI.mapView||'loud')+'|'+mshOf()+'|'+Math.round(masterGain()*1000)+'|'+(D?D._uvx+':'+D.N:'-'))}}
{const _q=uvXQuick;uvXQuick=function(){let h=_q.apply(this,arguments);const D=MAP.d;if(D&&D.st&&!play.on){let m=0;for(let i=0;i<D.N;i+=4)if(D.st[i]===2)m++;h=gleStr(h,'m'+m)}return h}}
{const _b=gleBuild;gleBuild=function(){const L=_b.apply(this,arguments);if(UVX.on&&L&&L.clips)try{uvXTop(L)}catch(e){console.error('AudioLab glass content (top)',e)}return L}}
/* the ruler strip: where it is on the page (with GLF's slow read), its copy after the frame */
function uvRRect(){UVR.R=null;if(!UVR.on||!arr||!arr.isConnected||!arr.width||!arr.height||AY-TY<4)return;const r=arr.getBoundingClientRect();if(r.width<8||r.height<8)return;
  const iw=arr.width/DPX,ih=arr.height/DPX,kx=r.width/iw,ky=r.height/ih,x0=UI.tracksRight?0:HDRW,ww=Math.min(arrW,iw-x0);if(ww<8)return;
  UVR.src=[x0*DPX,TY*DPX,ww*DPX,(AY-TY)*DPX];UVR.R=glfR({left:r.left+x0*kx,top:r.top+TY*ky,width:ww*kx,height:(AY-TY)*ky})}
function uvRSig(){const P=loopShow();return [V.x.toFixed(3),V.ppb.toFixed(3),UVR.R.join(','),TY,AY,P?P.a+','+P.b+','+P.on:'-',UVX.ver,TH.ruler,LPV?1:0,ad&&ad.k||''].join('|')}
function uvRPaint(){UVR.want=false;const R=UVR.R,S0=UVR.src;if(!R||!S0)return;const t0=performance.now(),w=Math.max(2,Math.ceil(R[2]*UVR.s)),h=Math.max(2,Math.ceil(R[3]*UVR.s));
  let cv=UVR.cv;if(!cv){cv=UVR.cv=document.createElement('canvas');UVR.g=cv.getContext('2d')}if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h}
  const g=UVR.g;g.clearRect(0,0,w,h);try{g.drawImage(arr,S0[0],S0[1],S0[2],S0[3],0,0,w,h)}catch(e){}UVR.ver++;UVR.t=t0;UVR.n.paint++;UVR.n.ms=+(UVR.n.ms+performance.now()-t0).toFixed(2)}
{const _s=uvPSlow;uvPSlow=function(n){_s.apply(this,arguments);try{uvRRect()}catch(e){UVR.R=null}}}
{const _f=uvPFlats;uvPFlats=function(L,items,seen){_f.apply(this,arguments);
  const R=UVR.R,now=performance.now();if(R&&UVR.on){const W=items.filter(it=>it.lv===L.i&&!it.opaque);if(W.some(it=>glfOvl(it.R,R))){UVR.hit=true;UVR.covT=now;const sg=uvRSig();
    if(!UVR.want&&(sg!==UVR.sig||!UVR.cv||now-UVR.t>=(play.on?UVR.dtPlay:1000))&&now-UVR.t>=UVR.dt){UVR.sig=sg;UVR.want=true;setTimeout(uvRPaint,0)}
    if(UVR.cv){L.uvpv||(L.uvpv=new Map());const key='p:rul';glfFlat(L,key,{rect:R,radius:0,source:UVR.cv},R.join(',')+'|'+UVR.cv.width+'x'+UVR.cv.height,seen);if(L.uvpv.get(key)!==UVR.ver){if(L.uvpv.has(key))L.g.markFlatDirty(key);L.uvpv.set(key,UVR.ver)}}}}
  /* copies of the page under the flats of lower windows: a 'w:' flat set before a 'p:' flat is set again (it goes last) */
  let w0=false,bad=false;for(const k of L.flats.keys()){if(k[0]==='w'&&k[1]===':')w0=true;else if(w0&&k[0]==='p'&&k[1]===':'){bad=true;break}}
  if(bad)for(const it of items)if(it.lv<L.i){const key='w:'+it.id;if(!L.flats.has(key))continue;L.flats.delete(key);L.g.removeFlat(key);const c=it.bg,a=Math.max(c[3],.85),col=[c[0],c[1],c[2],a];glfFlat(L,key,{rect:it.R,radius:it.rad,color:col},it.R.join(',')+'|'+it.rad+'|'+col.join(','),seen)}}}
{const _a=uvPAfter;uvPAfter=function(now){_a.apply(this,arguments);if(UVR.hit){UVR.hit=false;return}if(UVR.cv&&now-UVR.covT>UVR.keep){UVR.cv=null;UVR.g=null}}}
UV_HOOKS.glassRuler=()=>({...UVR.n,R:UVR.R,has:!!UVR.cv});
/* ===== end of lane O UV H28 part 2 ===== */
"""
A = 'function askChoice(title,text,btns,icon){'
assert s.count(A) == 1
s = s.replace(A, BLOCK + A)
open(P, 'w', encoding='utf-8').write(s)
print('uv_h28b applied')
