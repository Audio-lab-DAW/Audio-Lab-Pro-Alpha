#!/usr/bin/env python3
"""Task UV H23 part 2 (lane O): the boxes inside Settings and the device panels follow Glass transparency; text stays readable at 100 %.
- Settings: the live fix's dark boxes (Keyboard shortcuts style, 0.74 black) now go from 0.74 at 0 % to 0.5 at 100 % (--ga).
- Devices (glass engine on): the glass panel behind a device's controls (.dvrail) and the picture face (.dvface) go from about
  0.9 at 0 % (the look without glass) to 0.36 and 0.42 at 100 % (were fixed 0.5 and 0.55).
- Readability (tools/design-lab/uv/uv_h23_read.py, every theme at 100 %): in light themes the see-through track headers put white
  names on the light lanes (contrast 1.3). `uvInk` picks the name colour per row: the theme's ink where the row behind is light,
  white where it is dark (from the lane colour, the header pane's black tint and Glass transparency), run when the theme or the
  transparency changes; nothing per frame. The two small grey transport labels (max peak, the T- line) are a little lighter.
python3 tools/design-lab/uv/uv_h23b.py [index.html]"""
import sys
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
assert 'task UV H23 part 2' not in s, 'already applied'
R = [
 ("#setBody .aboutrow,#setBody .gcard,#setBody .bpcard{background:rgba(6,7,10,.74)!important}'+",
  "#setBody .aboutrow,#setBody .gcard,#setBody .bpcard{background:rgba(6,7,10,calc(.5 + var(--uvga,1) * .24))!important}'+/* task UV H23 part 2: follows Glass transparency (0.74 at 0 %, 0.5 at 100 %) */"),
 ("body.dvg #fxin:not(.pinb) .dev.dvf>.devb>.dvrail{background:rgba(34,36,46,.5)}",
  "body.dvg #fxin:not(.pinb) .dev.dvf>.devb>.dvrail{background:rgba(34,36,46,calc(.36 + var(--uvga,1) * .54))}"),
 ("body.dvg #fxin:not(.pinb) .dev.dvf.dvpic>.devb>.dvface{background:rgba(34,36,46,.55)}",
  "body.dvg #fxin:not(.pinb) .dev.dvf.dvpic>.devb>.dvface{background:rgba(34,36,46,calc(.42 + var(--uvga,1) * .52))}"),
 ("'.fwin,body.cfmh #mapw{background:rgba(var(--gtr2),max(var(--ga),.14))!important}.sheet{background:rgba(var(--gtr),max(var(--ga),.14))!important}",
  "'.fwin,body.cfmh #mapw{background:rgba(var(--gtr2),max(var(--uvga,var(--ga)),var(--uvwmin,.14)))!important}.sheet{background:rgba(var(--gtr),max(var(--uvga,var(--ga)),var(--uvwmin,.14)))!important}"),
 ("#tr .mgrp #pkMax{font:var(--fw5) var(--fs1) var(--ffu);color:#6d7384}", "#tr .mgrp #pkMax{font:var(--fw5) var(--fs1) var(--ffu);color:#868b9b}"),
 (".dst1sub{display:block;grid-row:2;grid-column:1/-1;font:var(--fw6) var(--fs1)/10px var(--ffu);color:#6c7a8c;",
  ".dst1sub{display:block;grid-row:2;grid-column:1/-1;font:var(--fw6) var(--fs1)/10px var(--ffu);color:#8594a8;"),
]
for a, b in R:
    assert s.count(a) == 1, ('anchor', s.count(a), a[:90])
    s = s.replace(a, b)

BLOCK = r"""/* ====================== task UV H23 part 2 (lane O, the user's H23): readable glass at Glass transparency 100 % ======================
   --uvga: 1 minus Glass transparency while the glass engine runs (1 in Solid). --ga is held at 0.9 or more by the studio look's thGlass,
   so the boxes in Settings, windows, sheets and the device panels never followed the slider; they use --uvga now.
   The track headers are see-through (live fix v0.415: the pane's black tint is 0.15 + 0.75 x (1 - transparency)). In a light theme the
   lanes behind are light, so white names vanish at 100 %. uvInk works out how light the row behind is (the theme's lane colour under
   that tint; the selected row has 0.3 more black) and gives the names the theme's ink where that reads better than white.
   Runs only when the theme or Glass transparency changes. */
const UVI={on:true,n:0,last:'',tl:null,wmin:.7};
function uvLum(c){const m=/^#?([0-9a-f]{6})$/i.exec(String(c||'').trim());if(!m)return null;const v=parseInt(m[1],16),f=x=>{x/=255;return x<=.04045?x/12.92:Math.pow((x+.055)/1.055,2.4)};return .2126*f(v>>16&255)+.7152*f(v>>8&255)+.0722*f(v&255)}
function uvInk(){const H=document.documentElement,B=document.body;if(!H||!B)return;UVI.n++;
  {let g=1;try{if(GLE.on&&fxLevel()!=='zero')g=1-Math.max(0,Math.min(1,(UI.trans??100)/100))}catch(e){}const v=g.toFixed(3);if(H.style.getPropertyValue('--uvga')!==v)H.style.setProperty('--uvga',v);const w=String(H.classList.contains('tm-light')?UVI.wmin:.14);if(H.style.getPropertyValue('--uvwmin')!==w)H.style.setProperty('--uvwmin',w)}
  let ink=false,inkS=false;
  try{if(UVI.on&&!B.classList.contains('thx')){const cs=getComputedStyle(H),L=uvLum(cs.getPropertyValue('--tm-lane0')),I=uvLum(cs.getPropertyValue('--tm-ink'));
    if(L!=null&&I!=null&&L>.2&&I<.2){const ga=+(H.style.getPropertyValue('--gad')||1),a=Math.min(1,.15+ga*.75),bg=L*(1-a),bs=bg*.7,cr=(x,y)=>(Math.max(x,y)+.05)/(Math.min(x,y)+.05),W=uvLum('#eceef2');
      ink=cr(I,bg)>cr(W,bg);inkS=cr(I,bs)>cr(W,bs)}}}catch(e){}
  const k=(ink?1:0)+''+(inkS?1:0);if(k===UVI.last)return;UVI.last=k;H.classList.toggle('uvink',ink);H.classList.toggle('uvinks',inkS)}
try{const st=document.createElement('style');st.textContent='html.uvink body:not(.thx) #hdrin .hdr:not(.sel) .nm,html.uvinks body:not(.thx) #hdrin .hdr.sel .nm{color:var(--tm-ink)!important}';document.head.appendChild(st)}catch(e){}
{const _uvAt=applyTrans;applyTrans=function(){const r=_uvAt.apply(this,arguments);try{uvInk()}catch(e){}return r}}
{const _uvGa=gleApply;gleApply=function(){const r=_uvGa.apply(this,arguments);try{uvInk()}catch(e){}return r}}
setTimeout(()=>{try{uvInk();new MutationObserver(()=>{const l=document.documentElement.classList.contains('tm-light');if(l!==UVI.tl){UVI.tl=l;UVI.last='';uvInk()}}).observe(document.documentElement,{attributes:true,attributeFilter:['class']})}catch(e){}},0);
UV_HOOKS.ink=()=>({ink:document.documentElement.classList.contains('uvink'),sel:document.documentElement.classList.contains('uvinks'),runs:UVI.n});

"""
A = 'function askChoice(title,text,btns,icon){'
assert s.count(A) == 1
s = s.replace(A, BLOCK + A)
open(P, 'w', encoding='utf-8').write(s)
print('uv_h23b applied')
