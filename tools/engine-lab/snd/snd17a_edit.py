"""Task SND-17a (lane L, B17): Vector FM and Orbit get a Feedback knob (the modulator bends itself, averaged over two samples, so it stays stable)
and Hi-Fi runs the modulator and carrier pair at twice the rate with the kit's halfband (less aliasing at high index). Feedback 0 with Hi-Fi off
is bit for bit the old sound. Re-runnable on a fresh index.html:
  python3 tools/engine-lab/snd/snd17a_edit.py [index.html] [version]"""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', '..', 'index.html')
ver = sys.argv[2] if len(sys.argv) > 2 else None
s = open(P, encoding='utf-8').read()
def sub(a, b, cnt=1):
    global s
    if b in s and a not in s: return
    assert s.count(a) == cnt, (s.count(a), a[:90]); s = s.replace(a, b)
OLD = "for(let j=0;j<n;j++){let f=pq*TS,ii=f|0;const md=tm[ii]+(tm[ii+1]-tm[ii])*(f-ii);pq+=im;if(pq>=1)pq-=1;ix+=dx;let p=pc+md*ix;p-=Math.floor(p);f=p*TS;ii=f|0;let y=tc[ii]+(tc[ii+1]-tc[ii])*(f-ii);pc+=ic;if(pc>=1)pc-=1;"
NEW = ("for(let j=0;j<n;j++){let y;/*SND17a*/if(xs){const HS=P.hq?2:1,i2=ic/HS,m2=im/HS,d2=dx/HS;let ya=0,yb=0;for(let h=0;h<HS;h++){let q=pq+fq*(h1+h2)*.5;q-=Math.floor(q);let f=q*TS,ii=f|0;const md=tm[ii]+(tm[ii+1]-tm[ii])*(f-ii);h2=h1;h1=md;pq+=m2;if(pq>=1)pq-=1;ix+=d2;let p=pc+md*ix;p-=Math.floor(p);f=p*TS;ii=f|0;const yy=tc[ii]+(tc[ii+1]-tc[ii])*(f-ii);pc+=i2;if(pc>=1)pc-=1;if(h)yb=yy;else ya=yy}y=HS===2?hd.down(ya,yb):ya}\n"
       "     else{let f=pq*TS,ii=f|0;const md=tm[ii]+(tm[ii+1]-tm[ii])*(f-ii);pq+=im;if(pq>=1)pq-=1;ix+=dx;let p=pc+md*ix;p-=Math.floor(p);f=p*TS;ii=f|0;y=tc[ii]+(tc[ii+1]-tc[ii])*(f-ii);pc+=ic;if(pc>=1)pc-=1}")
sub(OLD, NEW, 2)
# per-pair state: feedback history and the decimator, made when needed
a = "let pc=v.ph[b],pq=v.ph[m],ix=v.ix[m],l=v.l[b],r=v.r[b],s1=v.s1[b],s2=v.s2[b];let fw=v.fwk[b];\n    for(let j=0;j<n;j++){let y;/*SND17a*/"
b = ("let pc=v.ph[b],pq=v.ph[m],ix=v.ix[m],l=v.l[b],r=v.r[b],s1=v.s1[b],s2=v.s2[b];let fw=v.fwk[b];\n    const xs=P.fb>0||P.hq,fq=P.fb*.4;let h1=0,h2=0,hd=null;if(xs){if(!v.fh){v.fh=new Float64Array(nn);v.hd=[]}h1=v.fh[b];h2=v.fh[m];if(P.hq)hd=v.hd[b>>1]||(v.hd[b>>1]=new SNDK.Half(SNDK.HB2))}\n    for(let j=0;j<n;j++){let y;/*SND17a*/")
if a in s: s = s.replace(a, b)
else: assert b in s
# keep the history at the end of the block
a = "v.ph[b]=pc;v.ph[m]=pq;v.ix[m]=ix;v.l[b]=l;v.r[b]=r;v.s1[b]=s1;v.s2[b]=s2;v.fwk[b]=fw}"
sub(a, "v.ph[b]=pc;v.ph[m]=pq;v.ix[m]=ix;v.l[b]=l;v.r[b]=r;v.s1[b]=s1;v.s2[b]=s2;v.fwk[b]=fw;if(xs){v.fh[b]=h1;v.fh[m]=h2}}", 2)
# parameters: fb, hq
sub("   x0:x0*2-1,x1:x1*2-1,y0:y0*2-1,y1:y1*2-1}}\nfunction vfmSendP", "   fb:g('fb')/100,hq:sqHq(I),/*SND17a*/x0:x0*2-1,x1:x1*2-1,y0:y0*2-1,y1:y1*2-1}}\nfunction vfmSendP")
sub("y1:y1*2-1,bl:(I.balls||[])", "y1:y1*2-1,fb:g('fb')/100,hq:sqHq(I),/*SND17a*/bl:(I.balls||[])")
# knob tables
sub("const VFMTG=[['','Nothing']", "VFMP.fb=[0,100,0,'%'];VFML.fb='Feedback';VFMTIP.fb='How strongly the modulator bends itself. Adds a bright, buzzy edge that grows from a soft saw towards noise. 0 is off. With Hi-Fi on the pair also runs at twice the rate, so high Index is cleaner.';/*SND17a*/\nconst VFMTG=[['','Nothing']")
sub("Object.assign(ORBTIP,{num:'How many balls", "ORBP.fb=[0,100,0,'%'];ORBL.fb='Feedback';ORBTIP.fb=VFMTIP.fb;/*SND17a*/\nObject.assign(ORBTIP,{num:'How many balls")
# knob in the Output tab of both
sub("else body=`<div class=\"emr\">${B('kf','Keys change pitch'", "else body=`<div class=\"emk vgk\">${K('fb')}</div><div class=\"emr\">${B('kf','Keys change pitch'", 2)
if ver:
    assert len(re.findall(r"const VERSION='[0-9.]+'", s)) == 1
    s = re.sub(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % ver, s)
open(P, 'w', encoding='utf-8').write(s)
print('SND-17a edit done', P)
