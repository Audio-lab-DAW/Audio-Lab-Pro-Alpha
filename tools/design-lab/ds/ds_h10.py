#!/usr/bin/env python3
"""task DS H10: MIDI notes zoomed out stay separate: a note narrower than 3 points is a crisp one-device-pixel tick at its start; wider notes leave a one-device-pixel gap before the next."""
import sys
P='index.html';s=open(P,encoding='utf-8').read()
if 'task DS H10' in s: print('already applied');sys.exit(0)
old="    g.globalAlpha=n.m?.3:1;g.fillRect(x+(s-c.off)/c.len*w,y+(span===1?(h-nh)/2:(hi-n.p)/(span-1||1)*(h-nh)),Math.max(1,(e-s)/c.len*w-.5),nh)}"
assert s.count(old)==1
new="    /* task DS H10: zoomed out, each note stays its own mark */const px=1/((window.devicePixelRatio||1)*ZOOM),nw=(e-s)/c.len*w,nx=Math.round((x+(s-c.off)/c.len*w)/px)*px,ny=y+(span===1?(h-nh)/2:(hi-n.p)/(span-1||1)*(h-nh));\n    g.globalAlpha=n.m?.3:1;g.fillRect(nx,ny,nw<3?px:Math.max(px,nw-px),nh)}"
s=s.replace(old,new);open(P,'w',encoding='utf-8').write(s);print('ok')
