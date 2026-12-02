#!/usr/bin/env python3
"""task SND-9 (lane L): Venom 16-voice unison with a JP-8000 style detune curve (B10) and 2x oversampled distortion and filter drive (B12).
The worklet source VWL is one JS string: no double quotes, no raw newlines in what is inserted. Re-runnable: python3 tools/engine-lab/snd/snd9_edit.py index.html"""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
if 'SND9' in s: print('already in'); sys.exit(0)
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:90], s.count(a)); s = s.replace(a, b)
HB = "0.024632766055914156,0.0939079931803703,0.19572860180114765,0.3147561373767702,0.43678913138537423,0.5515004677868941,0.6531485656966076,0.7399029427099999,0.8126528761623639,0.873903643889726,0.9270206247169374,0.9758592958305158"
CLS = ("/*SND9*/const HB9=[" + HB + "];class AP9{constructor(c){this.c=c;this.x=new Float64Array(c.length);this.y=new Float64Array(c.length)}"
 "tick(v){const c=this.c,X=this.x,Y=this.y;for(let i=0;i<c.length;i++){const y=c[i]*(v-Y[i])+X[i];X[i]=v;Y[i]=y;v=y}return v}"
 "fl(){const X=this.x,Y=this.y;for(let i=0;i<X.length;i++){if(X[i]<1e-30&&X[i]>-1e-30)X[i]=0;if(Y[i]<1e-30&&Y[i]>-1e-30)Y[i]=0}}}"
 "class Os{constructor(){const e=[],o=[];for(let i=0;i<12;i++)(i&1?o:e).push(HB9[i]);this.ua=new AP9(e);this.ub=new AP9(o);this.da=new AP9(e);this.db=new AP9(o);this.o0=0;this.o1=0}"
 "up(x){this.o0=this.ua.tick(x);this.o1=this.ub.tick(x)}down(a,b){return .5*(this.da.tick(b)+this.db.tick(a))}fl(){this.ua.fl();this.ub.fl();this.da.fl();this.db.fl()}}"
 "const UNC=x=>{const a=x<0?-x:x,y=a<.3333?a*.5326:a<.6667?.1775+(a-.3333)*1.1823:.5716+(a-.6667)*1.2852;return x<0?-y:y};\\n")
rep("class Venom extends AudioWorkletProcessor{", CLS + "class Venom extends AudioWorkletProcessor{")
rep("this.seed=12345;", "this.seed=12345;this.ol=new Os();this.or=new Os();")
# B10: 16 voices, JP-8000 detune curve
rep("pa:new Float64Array(7),pb:new Float64Array(7),ps:0,ia:new Float64Array(7),ib:new Float64Array(7),ga:new Float64Array(14),gb:new Float64Array(14)",
    "pa:new Float64Array(16),pb:new Float64Array(16),ps:0,ia:new Float64Array(16),ib:new Float64Array(16),ga:new Float64Array(32),gb:new Float64Array(32),os:[new Os(),new Os()]")
rep("for(let k=0;k<7;k++){v.pa[k]=", "for(let k=0;k<16;k++){v.pa[k]=")
rep("const aun=Math.max(1,Math.min(7,P.aun|0)),bun=Math.max(1,Math.min(7,P.bun|0));", "const aun=Math.max(1,Math.min(16,P.aun|0)),bun=Math.max(1,Math.min(16,P.bun|0));")
rep("v.ia[k]=fA*Math.pow(2,sp*dA/1200)/sr", "v.ia[k]=fA*Math.pow(2,UNC(sp)*dA/1200)/sr")
rep("v.ib[k]=fB*Math.pow(2,sp*dB/1200)/sr", "v.ib[k]=fB*Math.pow(2,UNC(sp)*dB/1200)/sr")
# B12: filter drive at 2x
rep("if(ft===0){const G=v.g/(1+v.g);v.G=G;v.k4=res*3.95;v.G4=G*G*G*G}",
    "if(ft===0){const G=v.g/(1+v.g);v.G=G;v.k4=res*3.95;v.G4=G*G*G*G;const h2=Math.tan(PI*fc/(2*sr));v.H=h2/(1+h2);v.H4=v.H*v.H*v.H*v.H}")
rep("if(ft===0){const G=v.G;for(let c=0;c<2;c++){const x=c?xr:xl,o=c*4,S=(G*G*G*s[o]+G*G*s[o+1]+G*s[o+2]+s[o+3])/(1+G);let u=Math.tanh((x*d-v.k4*S)/(1+v.k4*v.G4));let y=u;for(let st=0;st<4;st++){const vv=(y-s[o+st])*G;y=vv+s[o+st];s[o+st]=y+vv}if(c)xr=y*(1+v.k4*.25);else xl=y*(1+v.k4*.25)}}",
    "if(ft===0){const G=v.H,G4=v.H4,k4=v.k4;for(let c=0;c<2;c++){const o=c*4,q=v.os[c];q.up(c?xr:xl);const ya=this.lad(s,o,q.o0,G,G4,k4,d),yb=this.lad(s,o,q.o1,G,G4,k4,d),y=q.down(ya,yb);if(c)xr=y*(1+k4*.25);else xl=y*(1+k4*.25)}}")
rep("const x=Math.tanh((c?xr:xl)*d)/dn,o=c*2,", "const x=this.sd(v,c,c?xr:xl,d)/dn,o=c*2,")
rep("x=Math.tanh((c?xr:xl)*d);b[w]=", "x=this.sd(v,c,c?xr:xl,d);b[w]=")
rep("const x=Math.tanh((c?xr:xl)*d),o=c*4;", "const x=this.sd(v,c,c?xr:xl,d),o=c*4;")
rep(" mip(f,sr){", " lad(s,o,x,G,G4,k4,d){const S=(G*G*G*s[o]+G*G*s[o+1]+G*s[o+2]+s[o+3])/(1+G);let y=Math.tanh((x*d-k4*S)/(1+k4*G4));for(let st=0;st<4;st++){const vv=(y-s[o+st])*G;y=vv+s[o+st];s[o+st]=y+vv}return y}\\n sd(v,c,x,d){const q=v.os[c];q.up(x);return q.down(Math.tanh(q.o0*d),Math.tanh(q.o1*d))}\\n mip(f,sr){")
# B12: distortion at 2x
rep("l=this.dist(dt,l*dk,dd);r=this.dist(dt,r*dk,dd);",
    "this.ol.up(l*dk);l=this.ol.down(this.dist(dt,this.ol.o0,dd),this.dist(dt,this.ol.o1,dd));this.or.up(r*dk);r=this.or.down(this.dist(dt,this.or.o0,dd),this.dist(dt,this.or.o1,dd));")
rep("if(this.dl<1e-30&&this.dl>-1e-30)this.dl=0;", "this.ol.fl();this.or.fl();if(this.dl<1e-30&&this.dl>-1e-30)this.dl=0;")
open(p, 'w', encoding='utf-8').write(s); print('ok')
