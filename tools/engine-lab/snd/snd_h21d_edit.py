#!/usr/bin/env python3
"""task SND H21d: the filter type of Vector FM and Orbit follows the knob on a held note without a step. Switching 'No filter' to a filter started it from empty (the sound
dropped to nothing for up to 64 samples, then rose); switching it off cut it at once. Now each carrier has a weight (`fwk`) that moves 0 to 1 (or back) in about 3.6 ms, per sample,
and the filter runs only while the weight is above 0. While the filter type does not change the weight equals its target, so the output is the same as before.
Re-runnable on a fresh index.html: python3 tools/engine-lab/snd/snd_h21d_edit.py index.html"""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
if 'fwk:A()' in s: print('already in'); sys.exit(0)
def rep(a, b, n=2):
    global s
    assert s.count(a) == n, (a[:60], s.count(a)); s = s.replace(a, b)
rep("fa:A(),fb:A(),fc:A(),fk:A()}", "fa:A(),fb:A(),fc:A(),fk:A(),fwk:A(),ft0:0,fcv:0,wT:0}")
rep("if(P.ft){let fc=o[5];", "if(P.ft){if(!v.on)v.fwk[k]=1;v.ft0=P.ft;v.fcv=1;let fc=o[5];/* H21d: a filter that comes in on a held note fades in */")
rep("alg=v.pair?0:P.alg,ft=P.ft,e0=v.e,de=v.de;", "alg=v.pair?0:P.alg,wT=P.ft&&v.fcv?1:0,ft=(wT?P.ft:0)||v.ft0,e0=v.e,de=v.de,RW=1/160;v.wT=wT;")
rep("l=v.l[b],r=v.r[b],s1=v.s1[b],s2=v.s2[b];", "l=v.l[b],r=v.r[b],s1=v.s1[b],s2=v.s2[b];let fw=v.fwk[b];")
rep("if(ft){const v3=y-s2,v1=a1*s1+a2*v3,v2=s2+a2*v1+a3*v3;s1=2*v1-s1;s2=2*v2-s2;y=ft===1?v2:ft===2?kq*v1:ft===3?y-kq*v1-v2:y-kq*v1}",
    "if(ft&&(wT||fw>0)){const v3=y-s2,v1=a1*s1+a2*v3,v2=s2+a2*v1+a3*v3;s1=2*v1-s1;s2=2*v2-s2;const yf=ft===1?v2:ft===2?kq*v1:ft===3?y-kq*v1-v2:y-kq*v1;if(fw===wT)y=yf;else{fw+=wT>fw?RW:-RW;if(fw>1)fw=1;else if(fw<0)fw=0;y+=(yf-y)*fw}}")
rep("v.l[b]=l;v.r[b]=r;v.s1[b]=s1;v.s2[b]=s2}", "v.l[b]=l;v.r[b]=r;v.s1[b]=s1;v.s2[b]=s2;v.fwk[b]=fw}")
rep("if(ft){const kq=v.fk[k],v3=y-v.s2[k],v1=v.fa[k]*v.s1[k]+v.fb[k]*v3,v2=v.s2[k]+v.fb[k]*v1+v.fc[k]*v3;v.s1[k]=2*v1-v.s1[k];v.s2[k]=2*v2-v.s2[k];y=ft===1?v2:ft===2?kq*v1:ft===3?y-kq*v1-v2:y-kq*v1}",
    "let fw=v.fwk[k];const wT=v.wT;if(ft&&(wT||fw>0)){const kq=v.fk[k],v3=y-v.s2[k],v1=v.fa[k]*v.s1[k]+v.fb[k]*v3,v2=v.s2[k]+v.fb[k]*v1+v.fc[k]*v3;v.s1[k]=2*v1-v.s1[k];v.s2[k]=2*v2-v.s2[k];const yf=ft===1?v2:ft===2?kq*v1:ft===3?y-kq*v1-v2:y-kq*v1;if(fw===wT)y=yf;else{fw+=wT>fw?1/160:-1/160;if(fw>1)fw=1;else if(fw<0)fw=0;v.fwk[k]=fw;y+=(yf-y)*fw}}")
open(p, 'w', encoding='utf-8').write(s); print('done')
