#!/usr/bin/env python3
"""task SND H21a: the Sampler's grain engine (al-grain) follows knobs live: sounding notes and waiting notes (a few ms).
Re-runnable on a fresh index.html: python3 tools/engine-lab/snd/snd_h21a_edit.py index.html"""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
if '==SNDH21A-js==' in s: print('already in'); sys.exit(0)
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)

# ---- worklet (al-grain)
rep("this.bufs=new Map();this.pp=new Map();this.pend=[];this.seed=0x1f123bb5;this.dead=0;this.cnt=0;this.bn=0;",
    "this.bufs=new Map();this.pp=new Map();this.pend=[];this.seed=0x1f123bb5;this.dead=0;this.cnt=0;this.bn=0;this.ks=1-Math.exp(-1/(.004*sampleRate));this.k16=1-Math.exp(-16/(.004*sampleRate));/* H21: live changes follow in about 4 ms */")
rep("  if(d.n)for(const q of d.n)this.pend.push(q);\n  if(d.off){const tg=d.off[0],fast=d.off[1];",
    "  if(d.live){/* H21: a knob moved: waiting notes start with the new settings, sounding notes follow them */const P=d.live,B=this.bufs.get(P.buf);if(B){const S=new Set(d.ids);for(const id of d.ids){const o=this.pp.get(id);if(o){const k=Math.pow(2,((P.tn||0)-(o.tn||0))/12);if(k!==1)for(const q of this.pend)if(q[4]===id)q[2]*=k;this.pp.set(id,P)}}for(const v of this.vo)if(v.on&&S.has(v.pid))this.upd(v,P,B)}}\n  if(d.n)for(const q of d.n)this.pend.push(q);\n  if(d.off){const tg=d.off[0],fast=d.off[1];")
rep(" /* q = [start seconds, length seconds, playback rate, velocity, parameter-set id, tag] */\n start(q,off,f0){",
""" /* H21: move a sounding note to new settings. New grains read the grain values (position, size, density, spray, random pitch, level) straight from the new set;
    level, cutoff, resonance and LFO depth glide (about 4 ms); envelope times and the filter type apply at once (the envelope itself glides on its own). */
 upd(v,P,B){const sr=sampleRate,o=v.P,k=Math.pow(2,((P.tn||0)-(o.tn||0))/12)*(B.sr/v.B.sr);v.rate*=k;if(k!==1)for(const g of this.gr)if(g.on&&g.v===v)g.inc*=k;/* grains in flight change pitch at once */v.B=B;v.P=P;
  v.t=Math.min(v.t,(currentFrame-v.f0)/sr+P.step);/* the next grain comes within one new step (a denser setting starts at once) */
  v.tvg=v.g0>1e-9?P.gain/v.g0:1;v.sus=v.pk*P.s;v.kd=1-Math.exp(-1/(P.dtc*sr));v.kr=1-Math.exp(-1/(P.rtc*sr));v.fEnd=v.fOff+Math.round(P.rend*sr);if(v.st===0)v.ai=v.pk/Math.max(1,P.a*sr);
  v.ft=P.ft;v.kc=1-Math.exp(-16/(P.ftc*sr));v.tcm=P.fc>0&&v.fc0>0?P.fc/v.fc0:1;v.tq=P.q;v.tl=P.lfoa;v.linc=P.lfor/sr;v.sm=1;v.smc=0}
 /* q = [start seconds, length seconds, playback rate, velocity, parameter-set id, tag] */
 start(q,off,f0){""")
rep("v.ft=P.ft;v.c=P.fe;v.fc=P.fc;v.kc=1-Math.exp(-16/(P.ftc*sr));v.q=P.q;v.lph=0;",
    "v.ft=P.ft;v.c=P.fe;v.fc=P.fc;v.kc=1-Math.exp(-16/(P.ftc*sr));v.q=P.q;v.lph=0;v.pid=q[4];v.g0=P.gain;v.fc0=P.fc;v.vg=1;v.tvg=1;v.cm=1;v.tcm=1;v.tq=P.q;v.tl=P.lfoa;v.sm=0;v.smc=0;")
rep("const kd=v.kd,kr=v.kr,ai=v.ai,pk=v.pk,sus=v.sus,kc=v.kc,fc=v.fc,lamt=v.lamt,linc=v.linc,kill=v.kill;\n  while(i<N){\n   if(ft){let cu=c;",
    "const kd=v.kd,kr=v.kr,ai=v.ai,pk=v.pk,sus=v.sus,kc=v.kc,fc=v.fc,linc=v.linc,kill=v.kill;let lamt=v.lamt,vg=v.vg,cm=v.cm,qq=v.q,smo=v.sm,smc=v.smc;const KS=this.ks,K16=this.k16;\n  while(i<N){\n   if(smo){cm+=(v.tcm-cm)*K16;qq+=(v.tq-qq)*K16;lamt+=(v.tl-lamt)*K16;if(++smc>120){cm=v.tcm;qq=v.tq;lamt=v.tl;vg=v.tvg;smo=0;smc=0}}\n   if(ft){let cu=c*cm;")
rep("const al=sn/(2*Math.pow(10,v.q/20)),ia=1/(1+al);if(ft===1)", "const al=sn/(2*Math.pow(10,qq/20)),ia=1/(1+al);if(ft===1)")
rep("const al=sn/(2*Math.max(.0001,v.q)),ia=1/(1+al);if(ft===3)", "const al=sn/(2*Math.max(.0001,qq)),ia=1/(1+al);if(ft===3)")
rep("    let g=e;if(kill){kg-=.007;if(kg<=0){kg=0;v.on=0}g*=kg}\n    L[i]+=xl*g;R[i]+=xr*g;",
    "    if(smo)vg+=(v.tvg-vg)*KS;let g=e*vg;if(kill){kg-=.007;if(kg<=0){kg=0;v.on=0}g*=kg}\n    L[i]+=xl*g;R[i]+=xr*g;")
rep("v.e=e;v.st=st;v.c=c;v.z1l=z1l;v.z2l=z2l;v.z1r=z1r;v.z2r=z2r;v.lph=lph;v.kg=kg}}\nregisterProcessor('al-grain',Grain)",
    "v.e=e;v.st=st;v.c=c;v.z1l=z1l;v.z2l=z2l;v.z1r=z1r;v.z2r=z2r;v.lph=lph;v.kg=kg;v.vg=vg;v.cm=cm;v.q=qq;v.lamt=lamt;v.sm=smo;v.smc=smc}}\nregisterProcessor('al-grain',Grain)")

# ---- app: gvPlay builds its parameter set with gvPar (same numbers), registers it for the live pass
old = """    pvSend(st,{id,P:{buf:bid,rv:rv?1:0,gain:I.gain*og,a:A,dtc:DD/3+.001,s:I.s??1,rtc:I.r/3+.001,rend:I.r*3+.05,tail:I.r*2,ft:GVF[ft]||0,fc:cut,fe:fe>0&&!off0?Math.min(18000,cut*Math.pow(2,fe/100*5)):cut,ftc:DD/3+.001,q:I.res??.7,lfor:I.lfor||4,lfoa:off0?0:(I.lfoa||0)/100*2400,
      pos:I.pos,scan:I.scan/100,spray:I.spray/100,size:I.size,step:1/(lite?I.dens*.5:I.dens),prand:I.prand,gn:1/Math.sqrt(Math.max(1,I.dens*I.size))}})}"""
assert s.count(old) == 1
s = s.replace(old, "    pvSend(st,{id,P:gvPar(I,bid,rv,og)});sndLvGNote(st,id,I)}")
rep("function gvPlay(c,I,ch,p,w,dur,v,tag){", """/* the grain engine's parameter set (H21: also built for the live pass; `tn` = the Tune the set was made with, so a waiting or sounding note can be re-pitched) */
function gvPar(I,bid,rv,og){const ft=I.ftype||'lowpass',A=I.a,DD=I.d??.3,fe=I.fenv||0;og=og??(I.og?Math.pow(10,I.og/20):1);const off0=ft==='off',cut=off0?20000:I.cut;
  return{buf:bid,rv:rv?1:0,gain:I.gain*og,a:A,dtc:DD/3+.001,s:I.s??1,rtc:I.r/3+.001,rend:I.r*3+.05,tail:I.r*2,ft:GVF[ft]||0,fc:cut,fe:fe>0&&!off0?Math.min(18000,cut*Math.pow(2,fe/100*5)):cut,ftc:DD/3+.001,q:I.res??.7,lfor:I.lfor||4,lfoa:off0?0:(I.lfoa||0)/100*2400,
   pos:I.pos,scan:I.scan/100,spray:I.spray/100,size:I.size,step:1/I.dens,prand:I.prand,gn:1/Math.sqrt(Math.max(1,I.dens*I.size)),tn:I.tune||0}}
function gvPlay(c,I,ch,p,w,dur,v,tag){""")

# ---- app: the live pass for the grain engine (own block, after the H20 block)
rep("/* ==SNDH20-end== */", """/* ==SNDH20-end== */
/* ==SNDH21A-js== (task SND H21a): the Sampler's grain engine follows knobs live. Each engine remembers which instrument every parameter set belongs to; a change sends the new set to the
   worklet, which re-pitches waiting notes and glides sounding ones (about 4 ms). */
function sndLvGP(I){let B=sampleBuf(I.buf);if(!B)return null;const rv=!!I.rev;if(rv)B=sampRev(B);const bid=I.buf+(rv?'~r':''),P=gvPar(I,bid,rv);P.sq=typeof sqOf==='function'&&sqOf(I)==='clean'?1:0;return{P,B,bid,rv}}
function sndLvGNote(st,id,I){const m=st.gI||(st.gI=new Map());if(m.size>80)m.clear();m.set(id,I);const q=sndLvGP(I);if(q)(st.gj||(st.gj=new Map())).set(I,JSON.stringify(q.P))}
function sndLvG(c){c=c||ctx;if(!c)return 0;const m=GVS.get(c);if(!m)return 0;let n=0;
  for(const st of m.values()){if(!st.gI||!st.gI.size||!st.node)continue;const G=new Map();for(const[id,I] of st.gI){let a=G.get(I);if(!a)G.set(I,a=[]);a.push(id)}
    for(const[I,ids] of G){if(!gvOK(I))continue;const q=sndLvGP(I);if(!q)continue;const{P,B,bid}=q,js=JSON.stringify(P),L=st.gj||(st.gj=new Map());
      if(L.get(I)===js)continue;L.set(I,js);
      if(!st.bufs)st.bufs=new Set();if(!st.bufs.has(bid)){st.bufs.add(bid);const chs=[];for(let k=0;k<Math.min(2,B.numberOfChannels);k++)chs.push(B.getChannelData(k));pvSend(st,{buf:bid,ch:chs,sr:B.sampleRate})}
      pvSend(st,{live:P,ids});n++}}
  return n}
{const _l=sndLvAll;sndLvAll=function(c){return _l.apply(this,arguments)+sndLvG(c)}}
/* ==SNDH21A-end== */""")
open(p, 'w', encoding='utf-8').write(s); print('ok')
