#!/usr/bin/env python3
"""task SND-6 (lane L): Psy Bass v2. B1 ladder drive (tanh in front of every stage of the 24 dB ladder, knob 'Ladder drive', 0 = the old linear ladder),
B2 pitch blip per note (Blip st, Blip time), B3 snap attack (0.3 ms, smoothstep, no click). All plain arithmetic (tanh, exp). Off settings stay bit-identical.
Re-runnable on a fresh index.html: python3 tools/engine-lab/snd/snd6_edit.py index.html"""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
if 'PSB6' in s: print('already in'); sys.exit(0)
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:70], s.count(a)); s = s.replace(a, b)
# core: voice fields and start
rep("fe:0,tk6:0,ft:0,kr:0,sat:0,", "fe:0,tk6:0,ft:0,kr:0,gd:0,bl:0,be:1,rb:0,snp:0,sat:0,")
rep("v.fe=P.fe;v.tk6=P.tk*6;", "v.fe=P.fe;v.tk6=P.tk*6;/*PSB6*/v.gd=3*P.ld;v.bl=P.bl;v.be=1;v.rb=P.bl>0?Math.exp(-1/(P.bt*fs)):0;v.snp=P.snap;")
rep("eStart(v.A,P.aa*fs,P.ad*fs,P.as,P.ac*8);", "eStart(v.A,(P.snap?.0003:P.aa)*fs,P.ad*fs,P.as,P.ac*8);")
# oscillator step: the blip raises the pitch at the start of a note and lets it fall back (exponential, time constant Blip time)
rep("let ph=v.ph+v.inc,c0=v.c1,c1=v.c2,c2=v.c3,c3=0;const inc=v.inc,ws=v.ws,wq=v.wq;",
    "let inc=v.inc;if(v.bl>0){inc*=Math.exp(.05776226504666211*v.bl*v.be);v.be*=v.rb;if(v.be<.001)v.bl=0}\n  let ph=v.ph+inc,c0=v.c1,c1=v.c2,c2=v.c3,c3=0;const ws=v.ws,wq=v.wq;")
# snap attack: smoothstep over the 0.3 ms
rep("const a=eStep(v.A),fe=eStep(v.F),tk=eStep(v.T);", "let a=eStep(v.A);const fe=eStep(v.F),tk=eStep(v.T);if(v.snp&&v.A.st===0)a=a*a*(3-2*a);")
# ladder with tanh before every stage
rep("let w=(u-v.s1)*G,y=w+v.s1;v.s1=y+w;w=(y-v.s2)*G;y=w+v.s2;v.s2=y+w;w=(y-v.s3)*G;y=w+v.s3;v.s3=y+w;w=(y-v.s4)*G;y=w+v.s4;v.s4=y+w;x=y*(1+k)}",
    "const gd=v.gd;if(gd>0){const ig=1/gd;let w=(Math.tanh(gd*u)*ig-v.s1)*G,y=w+v.s1;v.s1=y+w;w=(Math.tanh(gd*y)*ig-v.s2)*G;y=w+v.s2;v.s2=y+w;w=(Math.tanh(gd*y)*ig-v.s3)*G;y=w+v.s3;v.s3=y+w;w=(Math.tanh(gd*y)*ig-v.s4)*G;y=w+v.s4;v.s4=y+w;x=y*(1+k)}\n   else{let w=(u-v.s1)*G,y=w+v.s1;v.s1=y+w;w=(y-v.s2)*G;y=w+v.s2;v.s2=y+w;w=(y-v.s3)*G;y=w+v.s3;v.s3=y+w;w=(y-v.s4)*G;y=w+v.s4;v.s4=y+w;x=y*(1+k)}}")
# params
rep("vc:[0,3,.5,'ov'],vl:[0,100,40,'%'],acc:[0,12,4,'dB']};", "vc:[0,3,.5,'ov'],vl:[0,100,40,'%'],acc:[0,12,4,'dB'],ld:[0,100,25,'%'],bl:[0,24,0,'st'],bt:[.002,.15,.02,'tms',1]};")
rep("vc:'Vel bright',vl:'Velocity',acc:'Accent'};", "vc:'Vel bright',vl:'Velocity',acc:'Accent',ld:'Ladder drive',bl:'Blip',bt:'Blip time'};")
rep("acc:'How much louder (and a little brighter) the accented steps of the roll are, in dB.'};",
    "acc:'How much louder (and a little brighter) the accented steps of the roll are, in dB.',\n  ld:'Pushes the signal into a soft ceiling inside every stage of the 24 dB filter, like a transistor ladder: warmer, the resonance stays round instead of ringing, and loud notes get thicker. 0% is the clean linear filter. Does nothing in the 12 dB filter.',\n  bl:'Every note starts this many semitones too high and falls back to its key: a short blip that makes the roll speak. 0 is off. 5 to 12 semitones in a few milliseconds is a click with a pitch.',\n  bt:'How fast the blip falls back to the key. 5 to 20 ms is a click, longer is a drop.'};")
rep("vc:g('vc'),vl:g('vl')/100,", "vc:g('vc'),vl:g('vl')/100,ld:clamp(g('ld'),0,100)/100,bl:clamp(g('bl'),0,24),bt:clamp(g('bt'),.002,.15),snap:I.snap?1:0,")
# UI: a row with the three knobs and the snap switch on the Sound tab
rep("<div class=\"emk vgk\">${['mix','sub','drv','sat','kt','lc','ph'].map(K).join('')}</div>`;",
    "<div class=\"emk vgk\">${['mix','sub','drv','sat','kt','lc','ph'].map(K).join('')}</div>\n<div class=\"emk vgk\">${['ld','bl','bt'].map(K).join('')}<span class=\"emr\">${B('snap','Snap attack',!!I.snap,'On: every note fades in over 0.3 ms with a smooth start instead of the Attack time: the sharpest start that still has no click.')}</span></div>`;")
rep("else if(k==='rt')I.rt=I.rt===false;else if(k==='go')", "else if(k==='rt')I.rt=I.rt===false;else if(k==='snap')I.snap=!I.snap;else if(k==='go')")
# picture: the note as the engine draws it uses the same attack
rep("C.eStart(A,P.aa*sr,P.ad*sr,P.as,P.ac*8);C.eStart(F,", "C.eStart(A,(P.snap?.0003:P.aa)*sr,P.ad*sr,P.as,P.ac*8);C.eStart(F,")
open(p, 'w', encoding='utf-8').write(s); print('done')
