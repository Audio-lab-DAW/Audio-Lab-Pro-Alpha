#!/usr/bin/env python3
"""task SND-12 (lane L): analog Hi-Fi voice in the pooled al-poly engine (B16, Q1, Q6; B15 live parameters were H20).
With Hi-Fi on (song or device quality 'clean'): saw and square are band-limited with a 16-sample windowed-sinc step residual table (BLEP, 8 samples each side, 128 steps per sample,
linear interpolation), the triangle gets the matching ramp residual (BLAMP), and the voice filter is a zero-delay-feedback state variable filter (TPT, tan prewarp)
instead of the RBJ biquad. Acid keeps its own ladder and oscillators. Hi-Fi off = the lighter polyBLEP and biquad of before.
Re-runnable on a fresh index.html: python3 tools/engine-lab/snd/snd12_edit.py index.html"""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
if 'SND12' in s: print('already in'); sys.exit(0)
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a)); s = s.replace(a, b)
# tables, after the sine table of the worklet
TAB = ("/*SND12*/const BK=8,BO=128,BL1=new Float64Array(2*BK*BO+1),BRL=new Float64Array(BK*BO+2),BRR=new Float64Array(BK*BO+2),B1L=new Float64Array(BK*BO+2),B1R=new Float64Array(BK*BO+2);"
 "{const N=2*BK*BO+1,fc=.45,h=new Float64Array(N);let tot=0;for(let i=0;i<N;i++){const x=i/BO-BK,y=2*fc*x,sc=y===0?1:Math.sin(Math.PI*y)/(Math.PI*y),w=.42-.5*Math.cos(TWO*i/(N-1))+.08*Math.cos(2*TWO*i/(N-1));h[i]=2*fc*sc*w}"
 "for(let i=1;i<N;i++)tot+=(h[i-1]+h[i])*.5;let c=0;BL1[0]=0;for(let i=1;i<N;i++){c+=(h[i-1]+h[i])*.5/tot;BL1[i]=c}"
 "let r=0;const R=new Float64Array(N);for(let i=1;i<N;i++){r+=(BL1[i-1]+BL1[i])*.5/BO;R[i]=r}"
 "const M=BK*BO;for(let i=0;i<=M;i++){BRL[i]=BL1[i];BRR[i]=BL1[M+i]-1;B1L[i]=R[i];B1R[i]=R[M+i]-i/BO}BRL[M+1]=BRL[M];BRR[M+1]=BRR[M];B1L[M+1]=B1L[M];B1R[M+1]=B1R[M]}"
 "function bkR(T,q){const i=q|0;return T[i]+(T[i+1]-T[i])*(q-i)}")
a = "const NVOICE=40,LIVE=32,NOSC=14,TWO=Math.PI*2,SN=4096,SIN=new Float32Array(SN+1);for(let i=0;i<=SN;i++)SIN[i]=Math.sin(TWO*i/SN);"
rep(a, a + TAB)
# voice start
rep("/*SND7*/v.dl=P.dl?1:0;", "/*SND12*/v.hq=P.hq?1:0;v.i1l=v.i2l=v.i1r=v.i2r=0;/*SND7*/v.dl=P.dl?1:0;")
# run locals
rep("const dl=v.dl;let s1=v.s1,", "const dl=v.dl,hq=v.hq;let i1l=v.i1l,i2l=v.i2l,i1r=v.i1r,i2r=v.i2r,sk=0,sa1=0,sa2=0,sa3=0;let s1=v.s1,")
# control rate
rep("if(dl){const gg=Math.tan(Math.PI*cu/(2*sr));", "if(hq&&!dl){const gq=Math.tan(Math.PI*cu/sr);sk=1/(ft===3?(v.q0>.1?v.q0:.1):G);sa1=1/(1+gq*(gq+sk));sa2=gq*sa1;sa3=gq*sa2}if(dl){const gg=Math.tan(Math.PI*cu/(2*sr));")
# oscillators
rep("if(T===1){s=2*t-1;if(t<ad){const x=t/ad;s-=2*x-x*x-1}else if(t>1-ad){const x=(t-1)/ad;s-=x*x+2*x+1}}",
    "if(T===1){s=2*t-1;if(hq){if(ad>1e-9){const kb=ad*BK;if(t<kb)s-=2*bkR(BRR,t/ad*BO);if(t>1-kb)s-=2*bkR(BRL,((t-1)/ad+BK)*BO)}}else if(t<ad){const x=t/ad;s-=2*x-x*x-1}else if(t>1-ad){const x=(t-1)/ad;s-=x*x+2*x+1}}")
rep("else if(T===2){s=t<.5?1:-1;if(t<ad){",
    "else if(T===2&&hq){s=t<.5?1:-1;if(ad>1e-9){const kb=ad*BK;if(t<kb)s+=2*bkR(BRR,t/ad*BO);if(t>1-kb)s+=2*bkR(BRL,((t-1)/ad+BK)*BO);let u=t+.5;if(u>=1)u-=1;if(u<kb)s-=2*bkR(BRR,u/ad*BO);if(u>1-kb)s-=2*bkR(BRL,((u-1)/ad+BK)*BO)}}\n     else if(T===2){s=t<.5?1:-1;if(t<ad){")
rep("else if(T===3){s=t<.25?4*t:t<.75?2-4*t:4*t-4}",
    "else if(T===3){s=t<.25?4*t:t<.75?2-4*t:4*t-4;if(hq&&ad>1e-9){let dl1=t-.25;if(dl1>.5)dl1-=1;else if(dl1<-.5)dl1+=1;let x=dl1/ad;if(x>-BK&&x<BK)s-=8*ad*(x<0?bkR(B1L,(x+BK)*BO):bkR(B1R,x*BO));dl1=t-.75;if(dl1>.5)dl1-=1;else if(dl1<-.5)dl1+=1;x=dl1/ad;if(x>-BK&&x<BK)s+=8*ad*(x<0?bkR(B1L,(x+BK)*BO):bkR(B1R,x*BO))}}")
# filter
rep("else{yl=b0*xl+z1l;z1l=b1*xl-a1*yl+z2l;z2l=bb2*xl-a2*yl;yr=b0*xr+z1r;z1r=b1*xr-a1*yr+z2r;z2r=bb2*xr-a2*yr;\n    if(f2){",
    "else{if(hq){const m3=xl-i2l,m1=sa1*i1l+sa2*m3,m2=i2l+sa2*i1l+sa3*m3;i1l=2*m1-i1l;i2l=2*m2-i2l;yl=ft===2?xl-sk*m1-m2:ft===3?sk*m1:m2;const n3=xr-i2r,n1=sa1*i1r+sa2*n3,n2=i2r+sa2*i1r+sa3*n3;i1r=2*n1-i1r;i2r=2*n2-i2r;yr=ft===2?xr-sk*n1-n2:ft===3?sk*n1:n2}else{yl=b0*xl+z1l;z1l=b1*xl-a1*yl+z2l;z2l=bb2*xl-a2*yl;yr=b0*xr+z1r;z1r=b1*xr-a1*yr+z2r;z2r=bb2*xr-a2*yr}\n    if(f2){")
# state save
rep("if(dl){if(s1<1e-30&&s1>-1e-30)s1=0;", "if(i1l<1e-30&&i1l>-1e-30)i1l=0;if(i2l<1e-30&&i2l>-1e-30)i2l=0;if(i1r<1e-30&&i1r>-1e-30)i1r=0;if(i2r<1e-30&&i2r>-1e-30)i2r=0;v.i1l=i1l;v.i2l=i2l;v.i1r=i1r;v.i2r=i2r;if(dl){if(s1<1e-30&&s1>-1e-30)s1=0;")
# params: Hi-Fi flag
rep("function pvParams(I,c,acc){", "function sqHq(I){try{return typeof sqOf==='function'&&sqOf(I,typeof S==='object'?S:null)==='clean'?1:0}catch(e){return 1}}/*SND12*/\nfunction pvParams(I,c,acc){")
rep("return{osc,wt:I.wt||'basic',", "return{hq:sqHq(I),osc,wt:I.wt||'basic',")
rep("const fc=I.cut,mono=osc.every(o=>o[2]===o[3])?PVMONO:1;return{osc,", "const fc=I.cut,mono=osc.every(o=>o[2]===o[3])?PVMONO:1;return{hq:sqHq(I),osc,")
rep("  return{osc,gain:I.gain*(multi?.6:1)*og*PVMONO,", "  return{hq:sqHq(I),osc,gain:I.gain*(multi?.6:1)*og*PVMONO,")
rep("sig=pvKey(I,c,acc);", "sig=pvKey(I,c,acc)+'|'+sqHq(I);")
open(p, 'w', encoding='utf-8').write(s); print('done')
