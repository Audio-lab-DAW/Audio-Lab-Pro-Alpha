#!/usr/bin/env python3
"""Task DS-A2 (lane A, pick AP2): the flag on the playhead shows the bar position and the time, '18.2.3 · 0:28.759'
(was mm:ss only). The playhead line and its cap belong to DS-A1 (GL1, P1). Nothing new per frame: tmFlag already runs on every playhead redraw.
   python3 tools/design-lab/ds/ds_a2.py index.html"""
import sys
F = sys.argv[1]; s = open(F, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)
rep('<span class="phl"><i></i><b>00</b></span><s>:</s><u>00</u></button>', '<span class="phl"><i></i><b>1.1.1</b></span><s>·</s><u>0:00.000</u></button>')
rep('#ptabs>#phFlag{position:absolute;z-index:0;top:6px;height:18px;min-height:18px;width:112px;', '#ptabs>#phFlag{position:absolute;z-index:0;top:6px;height:18px;min-height:18px;width:176px;')
rep('#phFlag s{text-decoration:none;width:.62em;text-align:center}', '#phFlag s{text-decoration:none;width:1.2em;text-align:center}#phFlag b{color:#a9afbe}/* task DS-A2 */')
old = "const t=tmTime(curDisp());if(t!==TMFT){TMFT=t;const k=t.lastIndexOf(':');f.querySelector('b').textContent=t.slice(0,k);f.querySelector('u').textContent=t.slice(k+1)}"
new = "const t=dsA2Txt(curDisp());if(t!==TMFT){TMFT=t;const k=t.indexOf(' ');f.querySelector('b').textContent=t.slice(0,k);f.querySelector('u').textContent=t.slice(k+1)}"
rep(old, new)
rep("let TMF=null,TMFT='',TMFX=-1;", """let TMF=null,TMFT='',TMFX=-1;
/* task DS-A2 (AP2): the playhead flag, bar.beat.sixteenth and the time with milliseconds ('18.2.3 0:28.759'; the space splits the two halves) */
function dsA2Txt(b){let bar,bt,six;if(!sigFlat()){const P=barPos(b),u=4/P.sig.d,x=P.inBar/u,fr=x%1;bar=P.bar+1;bt=Math.floor(x)+1;six=Math.floor(fr*4)+1}else{bar=Math.floor(b/4)+1;bt=Math.floor(b%4)+1;six=Math.floor((b%1)*4)+1}
  const ms=Math.max(0,Math.floor(secOf(b)*1000)),h=Math.floor(ms/3600000),m=Math.floor(ms/60000)%60,sc=Math.floor(ms/1000)%60,r=ms%1000;
  return bar+'.'+bt+'.'+six+' '+(h?h+':'+String(m).padStart(2,'0'):m)+':'+String(sc).padStart(2,'0')+'.'+String(r).padStart(3,'0')}""")
rep("const half=56,cl=", "const half=88,cl=")
rep("'#phFlag':'Playhead time|Shows where the playhead is in the song, right above it.", "'#phFlag':'Playhead position|Shows where the playhead is, right above it: bar, beat and sixteenth, then the time with milliseconds.")
open(F, 'w', encoding='utf-8').write(s)
