#!/usr/bin/env python3
"""task SND-10a (lane L): B14 Wavetable full-band tables (256 harmonics, 9 band-limited levels, 1024 points) read with a 4-point cubic;
B11 Venom reads its tables with the same cubic. Re-runnable: python3 tools/engine-lab/snd/snd10_edit.py index.html"""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
if 'SND10' in s: print('already in'); sys.exit(0)
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:90], s.count(a)); s = s.replace(a, b)
# --- Wavetable: tables
rep("const WTH=64,WTF=8;", "const WTH=256,WTF=8;/*SND10: full band: 256 harmonics (was 64); the picture and the browser fallback keep what they had*/")
rep("for(let n=1;n<WTH;n++)v+=a[n]*Math.sin(2*Math.PI*n*k/P);w[k]=v;mx=Math.max(mx,Math.abs(v))}",
    "for(let n=1;n<64;n++)v+=a[n]*Math.sin(2*Math.PI*n*k/P);w[k]=v;mx=Math.max(mx,Math.abs(v))}")
i0 = s.index("const WTM=new Map();function wtMips(name){"); i1 = s.index("function pvParams(I,c,acc){")
NEW = ("const WTM=new Map();/*SND10*/function wtMips(name){let M=WTM.get(name);if(M)return M;const T=wtTab(name),NL=9,NP=1024,M0=[];for(let l=0;l<NL;l++)M0.push([]);\n"
 "  /* every point of a frame by the sine recurrence (no Math.sin per harmonic); the partial sums at 256, 128 ... 1 harmonics are the nine levels */\n"
 "  for(let f=0;f<WTF;f++){const a=T.A[f],lv=[];for(let l=0;l<NL;l++)lv.push(new Float32Array(NP+3));const raw=[];for(let l=0;l<NL;l++)raw.push(new Float64Array(NP));\n"
 "   for(let k=0;k<NP;k++){const c2=2*Math.cos(2*Math.PI*k/NP);let s1=Math.sin(2*Math.PI*k/NP),s0=0,v=0;for(let n=1;n<WTH;n++){v+=a[n]*s1;const t=c2*s1-s0;s0=s1;s1=t;if((n&(n-1))===0)raw[8-Math.log2(n)][k]=v}raw[0][k]=v}\n   let mx=1e-9;for(let k=0;k<NP;k++)mx=Math.max(mx,Math.abs(raw[0][k]));const g=1/mx;\n"
 "   for(let l=0;l<NL;l++){const o=lv[l],r=raw[l];for(let k=-1;k<=NP+1;k++)o[k+1]=r[(k+NP)%NP]*g;M0[l].push(o)}}\n"
 "  WTM.set(name,M0);return M0}\n")
s = s[:i0] + NEW + s[i1:]
# --- al-poly worklet (template literal: no backticks, no ${)
rep("let lv=0;while(lv<6&&(64>>lv)>mh)lv++;v.wt=W[lv];", "let lv=0;while(lv<8&&(256>>lv)>mh)lv++;v.wt=W[lv];")
rep("else if(T===4){const q=t*1024,qi=q|0,fq=q-qi,a=tA[qi]+(tA[qi+1]-tA[qi])*fq,b=tB[qi]+(tB[qi+1]-tB[qi])*fq;s=a+(b-a)*wfr}",
    "else if(T===4){/*SND10: 4-point cubic, tables carry one point before and two after*/const q=t*1024,qi=q|0,x=q-qi,w0=tA[qi],w1=tA[qi+1],w2=tA[qi+2],w3=tA[qi+3],u0=tB[qi],u1=tB[qi+1],u2=tB[qi+2],u3=tB[qi+3],a=w1+.5*x*(w2-w0+x*(2*w0-5*w1+4*w2-w3+x*(3*(w1-w2)+w3-w0))),b=u1+.5*x*(u2-u0+x*(2*u0-5*u1+4*u2-u3+x*(3*(u1-u2)+u3-u0)));s=a+(b-a)*wfr}")
# --- Venom worklet (JS string: backslash-n stays two characters)
rep("const a0=tB[o0+ix],a1=tB[o1+ix],s=((a0+(tB[o0+ix+1]-a0)*fx)*(1-ff)+(a1+(tB[o1+ix+1]-a1)*fx)*ff)*fl;",
    "const s=(ff>0?this.cu(tB,o0,ix,fx)*(1-ff)+this.cu(tB,o1,ix,fx)*ff:this.cu(tB,o0,ix,fx))*fl;")
rep("const a0=tA[o0+ix],a1=tA[o1+ix],s=((a0+(tA[o0+ix+1]-a0)*fx)*(1-ff)+(a1+(tA[o1+ix+1]-a1)*fx)*ff)*fl;",
    "const s=(ff>0?this.cu(tA,o0,ix,fx)*(1-ff)+this.cu(tA,o1,ix,fx)*ff:this.cu(tA,o0,ix,fx))*fl;")
rep(" mip(f,sr){", " cu(t,o,i,x){/*SND10 cubic*/const a=t[o+((i+2047)&2047)],b=t[o+i],c=t[o+i+1],d=t[o+((i+2)&2047)];return b+.5*x*(c-a+x*(2*a-5*b+4*c-d+x*(3*(b-c)+d-a)))}\\n mip(f,sr){")
open(p, 'w', encoding='utf-8').write(s); print('ok')
