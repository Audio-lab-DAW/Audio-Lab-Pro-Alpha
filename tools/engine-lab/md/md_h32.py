#!/usr/bin/env python3
"""Task MD H32 (lane O, prefix md): the tempo-locked volume shaper.
The app already has it: lane C's Volume Shaper (fx 'ftvs', FT-F16a/b, v0.293/v0.294: drawn curve with bends, snap, song-locked
worklet with the tempo map, Depth, Smooth, Offset, up to three bands, note or audio trigger, presets). H32 builds on it instead
of a second device: lengths 1/16 to 4 bars, a 6 ms glide when a setting changes on sounding audio, snap inside short cycles,
preset groups without product names, six presets for psytrance and EDM.
Re-runnable on a fresh index.html:  python3 tools/engine-lab/md/md_h32.py [index.html]"""
import sys
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(F, encoding='utf-8').read()
MARK = '/* ==MDH32== */'
if MARK in s:
    print('md_h32: already applied'); sys.exit(0)
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, ('anchor count', n, old[:90])
    s = s.replace(old, new)
# 1. lengths 1/16 to 4 bars
rep("CYC:[['1/4','1/4 note',1],['1/2','1/2 note',2],['1','1 bar',4],['2','2 bars',8]],",
    "CYC:[['1/16','1/16 note',.25],['1/8','1/8 note',.5],['1/4','1/4 note',1],['1/2','1/2 note',2],['1','1 bar',4],['2','2 bars',8],['4','4 bars',16]],/* task MD H32: 1/16 to 4 bars */")
# 2. the worklet: a changed setting glides over 6 ms (time constant 1.5 ms); unchanged settings keep every bit
rep("this.C=null;this.st=new Float64Array(36);", "this.C=null;this.st=new Float64Array(36);this.gl=0;")
rep("if(d.p){const o=this.p;this.p=d.p;", "if(d.p){const o=this.p;this.p=d.p;if(o&&JSON.stringify(o)!==JSON.stringify(d.p))this.gl=Math.round(.006*sampleRate);/* task MD H32: glide */")
rep("let g=this.g,lb=this.lb,loud=0,x=0;", "let g=this.g,lb=this.lb,loud=0,x=0,gl=this.gl;const kg=1-Math.exp(-1/(.0015*sr));")
rep("if(g<0||k>=1)g=tg2;else g+=(tg2-g)*k;", "if(gl>0){gl--;g=g<0?tg2:g+(tg2-g)*(k<kg?k:kg)}else if(g<0||k>=1)g=tg2;else g+=(tg2-g)*k;")
rep("this.g=g;this.lb=lb;this.ti=ti;", "this.g=g;this.gl=gl;this.lb=lb;this.ti=ti;")
# 3. grid inside short cycles
rep("const n16=Math.round(cb*4);for(let k=0;k<=n16;k++)", "const n16=cb<1?8:Math.round(cb*4);for(let k=0;k<=n16;k++)")
# 4. no product names in the app
rep("PRS('Sidechain (Kickstart style)',", "PRS('Sidechain',")
rep("PRS('Gates (LFOTool style)',", "PRS('Gates',")
# 5. presets and snap inside short cycles (after ND('ftvs'))
BLOCK = MARK + r"""
/* task MD H32 (lane O): presets for psytrance and EDM, snap inside cycles shorter than a beat (an eighth of the cycle at most) */
Object.assign(FXPRE.ftvs,PRS('Psytrance and EDM',[
  ['mdkick','Kick room, rolling bass',ftVsPre('1/4',[0,0,-.4,.22,1,0,1,1,0],{soft:.5})],
  ['mdroll','Rolling bass, soft edge',ftVsPre('1/4',[0,0,0,.2,0,0,.3,1,-.5,1,1,0],{soft:1})],
  ['mdlead','Lead pump, 6 dB',ftVsPre('1/4',[0,0,-.35,.5,1,0,1,1,0],{depth:50,soft:2})],
  ['mdmast','Master breathe, 2 dB',ftVsPre('1/4',[0,0,-.35,.6,1,0,1,1,0],{depth:20,soft:3})],
  ['md16','Chop 1/16',ftVsPre('1/16',[0,1,0,.45,1,0,.55,0,0,.9,0,0,1,1,0],{soft:1})],
  ['mdrise','Riser swell 4 bars',ftVsPre('4',[0,0,.4,.97,1,0,1,0,0],{soft:3})]]));
function mdShStep(p){const cb=ftVsBeats(p),sn=+p.snap||0;if(!sn)return 0;let st=(4/sn)/cb;while(st>.125+1e-9)st/=2;return st}
{const _h=HND.ftvs;HND.ftvs=function(p,w,h){const o=_h.apply(this,arguments);if(ftVsBeats(p)>=1||!mdShStep(p))return o;const x0=8,W=w-16,P=p.pts||[];
  for(const H of o){const m=/^Point (\d+)$/.exec(H.l||'');if(!m)continue;const i=+m[1]-1;if(i<=0||i>=P.length-1)continue;const d0=H.drag;
   H.drag=function(x){d0.apply(this,arguments);const st=mdShStep(p),q=P[i];if(st)q.x=+clamp(Math.round(((x-x0)/W)/st)*st,P[i-1].x,P[i+1].x).toFixed(6)}}return o}}
"""
rep("\nFT_HOOKS.volumeShaper={type:'ftvs',beats:ftVsBeats,gainAt:", '\n' + BLOCK + "FT_HOOKS.volumeShaper={type:'ftvs',beats:ftVsBeats,gainAt:")
open(F, 'w', encoding='utf-8').write(s)
print('md_h32: applied')
