#!/usr/bin/env python3
"""task SND-7 (lane L): Acid v2. B8 diode-style ladder (4 one-pole TPT stages, tap after the third = 18 dB/oct, feedback from the fourth) run at 2x with the drive
INSIDE the loop (tanh on the summed input and feedback), an accent that charges a capacitor (consecutive accents open the filter further, per-note field q[9] = extra octaves),
B9 squelch knobs: Accent decay (% of Decay), Tracking (key follow), Soft attack (ms), Sub (%). Only Acid voices use it (P.dl); every other voice is untouched.
Re-runnable on a fresh index.html: python3 tools/engine-lab/snd/snd7_edit.py index.html"""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
if 'SND7' in s: print('already in'); sys.exit(0)
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a)); s = s.replace(a, b)
# --- worklet: voice start
rep("v.f2=P.q2!=null?1:0;v.G2=v.f2?Math.pow(10,P.q2/20):1;",
    "v.f2=P.q2!=null?1:0;v.G2=v.f2?Math.pow(10,P.q2/20):1;/*SND7*/v.dl=P.dl?1:0;v.s1=v.s2=v.s3=v.s4=v.dy=v.dxp=0;if(v.dl){if(P.trk){const m=Math.pow(f/110,P.trk);v.c*=m;v.fc*=m}if(q[9]>0)v.c*=Math.pow(2,q[9]);v.c=Math.min(18000,v.c)}")
# --- worklet: run locals
rep("const gk=v.gk,f2=v.f2,G2=v.G2,dg=v.dg,dn=v.dn,rl=v.rl;",
    "const gk=v.gk,f2=v.f2,G2=v.G2,dg=v.dg,dn=v.dn,rl=v.rl;const dl=v.dl;let s1=v.s1,s2=v.s2,s3=v.s3,s4=v.s4,dy=v.dy,dxp=v.dxp,dG=0,dk=0,dd=1;")
# --- control rate: ladder coefficient, feedback and drive from the (gliding) resonance and drive
rep("if(f2){const a3=sn/(2*G2)", "if(dl){const gg=Math.tan(Math.PI*cu/(2*sr));dG=gg/(1+gg);dk=3.9*(1-Math.exp(-20*Math.log10(G)/12));dd=1+(dg-1)*.25}if(f2){const a3=sn/(2*G2)")
# --- per sample
rep("    let yl=b0*xl+z1l;z1l=b1*xl-a1*yl+z2l;z2l=bb2*xl-a2*yl;let yr=b0*xr+z1r;z1r=b1*xr-a1*yr+z2r;z2r=bb2*xr-a2*yr;\n    if(f2){",
    "    let yl,yr;if(dl){/*SND7*/const xi=xl;let o=0;for(let h=0;h<2;h++){const xin=h?xi:(dxp+xi)*.5,u=Math.tanh(dd*(xin-dk*dy));let w=(u-s1)*dG,y=w+s1;s1=y+w;w=(y-s2)*dG;y=w+s2;s2=y+w;w=(y-s3)*dG;const y3=w+s3;s3=y3+w;w=(y3-s4)*dG;dy=w+s4;s4=dy+w;o+=y3}dxp=xi;yl=yr=Math.tanh(o*.5*(1+dk*.3)*1.7)}else{yl=b0*xl+z1l;z1l=b1*xl-a1*yl+z2l;z2l=bb2*xl-a2*yl;yr=b0*xr+z1r;z1r=b1*xr-a1*yr+z2r;z2r=bb2*xr-a2*yr;\n    if(f2){")
rep("    if(dg){yl=Math.tanh((yl>1?1:yl<-1?-1:yl)*dg)*dn;yr=Math.tanh((yr>1?1:yr<-1?-1:yr)*dg)*dn}\n",
    "    if(dg){yl=Math.tanh((yl>1?1:yl<-1?-1:yl)*dg)*dn;yr=Math.tanh((yr>1?1:yr<-1?-1:yr)*dg)*dn}}\n")
# --- state save
rep("v.bb2=bb2;v.gm=gm;v.gn=gn;", "if(dl){if(s1<1e-30&&s1>-1e-30)s1=0;if(s2<1e-30&&s2>-1e-30)s2=0;if(s3<1e-30&&s3>-1e-30)s3=0;if(s4<1e-30&&s4>-1e-30)s4=0;if(dy<1e-30&&dy>-1e-30)dy=0;v.s1=s1;v.s2=s2;v.s3=s3;v.s4=s4;v.dy=dy;v.dxp=dxp}v.bb2=bb2;v.gm=gm;v.gn=gn;")
# --- live: drive and resonance already glide (G, dg); nothing else needed. dg is read live in upd (P.dg).
# --- params of the device
rep("const ACP={cut:[60,8000,380,'Hz',1],res:[0,30,18,''],env:[0,100,70,'%'],dec:[.03,1.5,.18,'s',1],acc:[0,100,60,'%'],slide:[.01,.3,.06,'s',1],dist:[0,100,30,'%'],gain:[0,1,.35,'x%']};",
    "const ACP={cut:[60,8000,380,'Hz',1],res:[0,30,18,''],env:[0,100,70,'%'],dec:[.03,1.5,.18,'s',1],acc:[0,100,60,'%'],ad:[10,150,62,'%'],slide:[.01,.3,.06,'s',1],dist:[0,100,30,'%'],trk:[0,100,0,'%'],sa:[0,30,0,'ms'],sub:[0,100,0,'%'],gain:[0,1,.35,'x%']};")
rep("const ACL={cut:'Cutoff',res:'Reso',env:'Env mod',dec:'Decay',acc:'Accent',slide:'Slide',dist:'Drive',gain:'Level'};",
    "const ACL={cut:'Cutoff',res:'Reso',env:'Env mod',dec:'Decay',acc:'Accent',ad:'Accent decay',slide:'Slide',dist:'Drive',trk:'Tracking',sa:'Soft attack',sub:'Sub',gain:'Level'};")
# --- engine params
rep("return{osc,gain:I.gain*(acc?1.35:.85)*.7*PVMONO*og,a:.003,dtc:1,s:1,rtc:.01,rlin:.018,rend:.03,fc:I.cut,fe:Math.min(16000,I.cut*Math.pow(2,I.env/100*5*ea)),ftc:I.dec/(acc?1.6:3),q:I.res*(acc?1.15:1),q2:.7,dg:1+k*12,lfo:0,lamt:0,fm:0,ratio:1,fm0:0,fm1:0,sub:0,noise:0}}",
    "return{osc,gain:I.gain*(acc?1.35:.85)*.7*PVMONO*og,a:.003+(I.sa||0)/1000,dtc:1,s:1,rtc:.01,rlin:.018,rend:.03,fc:I.cut,fe:Math.min(16000,I.cut*Math.pow(2,I.env/100*5*ea)),ftc:acc?Math.max(.01,I.dec*(I.ad??62)/100):I.dec/3,q:I.res*(acc?1.15:1),q2:.7,dl:1,trk:(I.trk||0)/100,dg:1+k*12,lfo:0,lamt:0,fm:0,ratio:1,fm0:0,fm1:0,sub:(I.sub||0)>0?I.sub/100*.8:0,noise:0}}")
# --- the key of a parameter set carries the new knobs
rep("'acid|'+I.wave+'|'+I.cut+'|'+I.res+'|'+I.env+'|'+I.dec+'|'+I.acc+'|'+I.dist+'|'+I.gain+'|'+I.og+'|'+(acc?1:0)",
    "'acid|'+I.wave+'|'+I.cut+'|'+I.res+'|'+I.env+'|'+I.dec+'|'+I.acc+'|'+I.dist+'|'+I.gain+'|'+I.og+'|'+(acc?1:0)+'|'+(I.ad??62)+'|'+(I.trk||0)+'|'+(I.sa||0)+'|'+(I.sub||0)")
# --- accent capacitor: each accented note charges it, it leaks away; the filter of the next accent opens further (extra octaves, per note)
rep("let gr=0,gt=0;if(acid){/* overlapping notes slide */",
    "let acv=0;if(acid){/*SND7*/const A=st.acap||(st.acap={t:-9,c:0});if(w<A.t||w-A.t>3)A.c=0;else A.c*=Math.exp(-(w-A.t)/.35);A.t=w;if(acc){A.c+=1;acv=Math.min(1.5,(A.c-1)*.55)}}\n  let gr=0,gt=0;if(acid){/* overlapping notes slide */")
rep("st.nb.push([w,Math.max(.005,dur),p,Math.max(0,Math.min(1.5,v)),id,tag||0,gr,gt,PVN.age||0]);",
    "st.nb.push([w,Math.max(.005,dur),p,Math.max(0,Math.min(1.5,v)),id,tag||0,gr,gt,PVN.age||0,acv]);")
open(p, 'w', encoding='utf-8').write(s); print('done')
