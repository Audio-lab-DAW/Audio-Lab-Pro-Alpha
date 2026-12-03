#!/usr/bin/env python3
"""task SND-5b (lane L): linear-phase mode of the Pro EQ (B25). Re-runnable on a fresh index.html."""
import sys
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(F, encoding='utf-8').read()
if '==SND5B-js==' in s: print('already applied'); sys.exit(0)
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
# 1. core: FFT, the linear-phase engine, Chain.setLin and the linear branch of block()
LIN = r"""  /* ==SND5B-js== task SND-5b: linear-phase mode. The zero-phase magnitude of all stages (dynamic offsets included) becomes a symmetric 4096-tap FIR (Hann window), run by uniform partitioned FFT convolution (128-sample partitions): latency 2048 samples at any rate, reported through fxLat */
  class FFT{constructor(n){this.n=n;let l=0;while((1<<l)<n)l++;const rv=this.rv=new Uint32Array(n);for(let i=0;i<n;i++){let r=0;for(let b=0;b<l;b++)if(i&(1<<b))r|=1<<(l-1-b);rv[i]=r}this.cs=new Float64Array(n/2);this.sn=new Float64Array(n/2);for(let i=0;i<n/2;i++){this.cs[i]=Math.cos(2*PI*i/n);this.sn[i]=-Math.sin(2*PI*i/n)}}
    run(re,im,inv){const n=this.n,rv=this.rv,cs=this.cs,sn=this.sn;for(let i=0;i<n;i++){const j=rv[i];if(j>i){let t=re[i];re[i]=re[j];re[j]=t;t=im[i];im[i]=im[j];im[j]=t}}
      for(let h=1,st=n>>1;h<n;h<<=1,st>>=1)for(let i=0;i<n;i+=h<<1)for(let k=0,w=0;k<h;k++,w+=st){const wr=cs[w],wi=inv?-sn[w]:sn[w],a=i+k,b=a+h,xr=re[b]*wr-im[b]*wi,xi=re[b]*wi+im[b]*wr;re[b]=re[a]-xr;im[b]=im[a]-xi;re[a]+=xr;im[a]+=xi}}}
  const LB=128,LN=4096,LP=LN/LB,LM=LN/2+1;
  class Lin{constructor(sr,n){this.sr=sr;this.n=n;this.fb=new FFT(2*LB);this.fn=new FFT(LN);this.fr=new Float64Array(LM);for(let j=0;j<LM;j++)this.fr[j]=j*sr/LN;this.mg=new Float64Array(LM);this.nt=new Float64Array(5);
      this.lm=new Float64Array(n*LM);this.lk=new Float64Array(n*4).fill(NaN);this.hr=new Float64Array(LP*2*LB);this.hi=new Float64Array(LP*2*LB);this.pr=new Float64Array(LP*2*LB);this.pi=new Float64Array(LP*2*LB);
      this.xr=[new Float64Array(LP*2*LB),new Float64Array(LP*2*LB)];this.xi=[new Float64Array(LP*2*LB),new Float64Array(LP*2*LB)];this.pv=[new Float64Array(LB),new Float64Array(LB)];this.pos=0;
      this.re=new Float64Array(2*LB);this.im=new Float64Array(2*LB);this.re2=new Float64Array(2*LB);this.im2=new Float64Array(2*LB);this.sr_=new Float64Array(LN);this.si_=new Float64Array(LN);this.has=false;this.dirty=false;this.since=9;this.xf=false}
    clear(){for(let c=0;c<2;c++){this.xr[c].fill(0);this.xi[c].fill(0);this.pv[c].fill(0)}this.pos=0}
    stage(i,t,f,g,q){const L=this.lk,o=i*4;if(L[o]===t&&L[o+1]===f&&L[o+2]===g&&L[o+3]===q)return;L[o]=t;L[o+1]=f;L[o+2]=g;L[o+3]=q;coef(t,this.sr,f,q,g,this.nt,0);resp(this.nt,0,this.sr,this.fr,this.mg,null);const m=this.lm,b=i*LM,mg=this.mg;for(let j=0;j<LM;j++)m[b+j]=Math.log(mg[j]+1e-12);this.dirty=true}
    // sum of the log magnitudes -> zero-phase spectrum -> symmetric FIR -> partition spectra
    design(){const n=this.n,m=this.lm,re=this.sr_,im=this.si_;if(this.has){this.pr.set(this.hr);this.pi.set(this.hi);this.xf=true}
      for(let j=0;j<LM;j++){let a=0;for(let i=0;i<n;i++)a+=m[i*LM+j];const v=Math.exp(a);re[j]=v;if(j>0&&j<LN/2)re[LN-j]=v}im.fill(0);this.fn.run(re,im,true);
      const h=this.re,hm=this.im;for(let p=0;p<LP;p++){const R=this.re,I=this.im;R.fill(0);I.fill(0);for(let k=0;k<LB;k++){const nn=p*LB+k,w=.5*(1+Math.cos(2*PI*(nn-LN/2)/LN));R[k]=re[(nn-LN/2+LN)%LN]/LN*w}this.fb.run(R,I,false);this.hr.set(R,p*2*LB);this.hi.set(I,p*2*LB)}
      this.has=true;this.dirty=false;this.since=0}
    // one block of one channel: x in, y out (128 samples)
    conv(c,x,y){const re=this.re,im=this.im,B2=2*LB,pv=this.pv[c],xr=this.xr[c],xi=this.xi[c],pos=this.pos;for(let k=0;k<LB;k++){re[k]=pv[k];re[LB+k]=x[k];pv[k]=x[k]}im.fill(0);this.fb.run(re,im,false);xr.set(re,pos*B2);xi.set(im,pos*B2);
      const one=(HR,HI,R,I)=>{R.fill(0);I.fill(0);for(let p=0;p<LP;p++){const sl=((pos-p+LP)%LP)*B2,hb=p*B2;for(let k=0;k<B2;k++){const a=xr[sl+k],b=xi[sl+k],cr=HR[hb+k],ci=HI[hb+k];R[k]+=a*cr-b*ci;I[k]+=a*ci+b*cr}}this.fb.run(R,I,true)};
      one(this.hr,this.hi,re,im);if(this.xf){one(this.pr,this.pi,this.re2,this.im2);for(let k=0;k<LB;k++){const u=(k+.5)/LB;y[k]=(re[LB+k]*u+this.re2[LB+k]*(1-u))/B2}}else for(let k=0;k<LB;k++)y[k]=re[LB+k]/B2}}
"""
rep("  // the processor's engine: n stages, per-stage parameters read each block",
    LIN + "  // the processor's engine: n stages, per-stage parameters read each block")
rep("this.dy=[];this.dv=new Float64Array(n);this.dch=false}\n    // dynamic bands (task SND-5a)",
    "this.dy=[];this.dv=new Float64Array(n);this.dch=false;this.lin=0;this.le=null;this.fi=0}\n"
    "    // task SND-5b: linear phase on or off (the engine is made on first use; a one-block fade hides the switch)\n"
    "    setLin(v){v=v?1:0;if(v===this.lin)return;this.lin=v;this.z.fill(0);this.fi=1;if(v){if(!this.le)this.le=new Lin(this.sr,this.n);this.le.clear();this.le.has=false;this.le.lk.fill(NaN);this.le.xf=false}}\n"
    "    // dynamic bands (task SND-5a)")
rep("      if(this.dy.length)this.detect(inp,key,len);\n",
    "      if(this.dy.length)this.detect(inp,key,len);\n"
    "      if(this.lin&&len===LB){const le=this.le;for(let i=0;i<n;i++){const t=P[0][i];le.stage(i,t,P[1][i],P[2][i]+(t<=2?this.dv[i]:0),P[3][i])}\n"
    "        if(!le.has||(le.dirty&&le.since>=3))le.design();else le.since++;const xf=le.xf;for(let c=0;c<nc;c++){const y=out[c],x=Float64Array.from(y);le.conv(c,x,y)}le.pos=(le.pos+1)%LP;le.xf=false;void xf;\n"
    "        if(this.fi){this.fi=0;for(let c=0;c<nc;c++)for(let j=0;j<len;j++)out[c][j]*=(j+1)/len}return}\n"
    "      if(this.fi){this.fi=0}\n")
# NB: conv() must see xf for both channels of a block: it is cleared only after the loop (above)
# 2. worklet: option and message
rep("if(q.dyn)this.e.setDyn(q.dyn);this.rc=0;this.port.onmessage=m=>{if(m.data&&m.data.dyn)this.e.setDyn(m.data.dyn)};",
    "if(q.dyn)this.e.setDyn(q.dyn);if(q.lin)this.e.setLin(1);this.rc=0;this.port.onmessage=m=>{if(m.data&&m.data.dyn)this.e.setDyn(m.data.dyn);if(m.data&&m.data.lin!=null)this.e.setLin(m.data.lin)};")
# 3. main thread: option at creation, push on change
rep("processorOptions:{n:sts.length,dyn:sndEqDyn(X,H)}});H.dl=JSON.stringify(sndEqDyn(X,H));",
    "processorOptions:{n:sts.length,dyn:sndEqDyn(X,H),lin:X.p&&X.p.lin?1:0}});H.dl=JSON.stringify(sndEqDyn(X,H));H.ln=X.p&&X.p.lin?1:0;")
rep("const dj=JSON.stringify(sndEqDyn(X,H));if(dj!==H.dl){",
    "const lv=X.p&&X.p.lin?1:0;if(lv!==H.ln){H.ln=lv;try{H.node.port.postMessage({lin:lv})}catch(e){}}const dj=JSON.stringify(sndEqDyn(X,H));if(dj!==H.dl){")
# 4. latency for lane K
rep("function fxLat(f,sr){if(!f||!f.on)return 0;const p=f.p||{};switch(f.type){case'comp':",
    "function fxLat(f,sr){if(!f||!f.on)return 0;const p=f.p||{};switch(f.type){case'eq':return p.lin?2048:0;/* task SND-5b: linear-phase Pro EQ, 4096 taps */case'comp':")
# 5. UI: the toggle and its handler; default off
rep("""<label class="tgl" title="Auto gain keeps the loudness the same"><input type="checkbox" data-eq="auto"${p.auto?' checked':''}><i></i>Auto</label>""",
    """<label class="tgl" title="Auto gain keeps the loudness the same"><input type="checkbox" data-eq="auto"${p.auto?' checked':''}><i></i>Auto</label><label class="tgl" title="Linear phase: the bands change the level of each frequency without bending its timing. The sound is delayed by 2048 samples (the mixer makes up for it) and a quick dynamic band moves a little more softly."><input type="checkbox" data-eq="lin"${p.lin?' checked':''}><i></i>Linear</label>""")
rep("else if(e.target.dataset.eq==='auto')p.auto=e.target.checked;", "else if(e.target.dataset.eq==='auto')p.auto=e.target.checked;else if(e.target.dataset.eq==='lin')p.lin=e.target.checked;")
rep("p.gs=100;p.an='post';p.auto=false;", "p.gs=100;p.an='post';p.auto=false;p.lin=false;")
rep("if(this.idle<2*this.sr+len)this.z.fill(0);","if(this.idle<2*this.sr+len){this.z.fill(0);if(this.le)this.le.clear()}")
open(F, 'w', encoding='utf-8').write(s); print('applied')
