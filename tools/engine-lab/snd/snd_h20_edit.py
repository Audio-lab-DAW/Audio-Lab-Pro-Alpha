#!/usr/bin/env python3
"""task SND H20: knob changes reach the sounding voices of the pooled voice engine (Plant, Acid, Wavetable, basic synths) within a few ms.
Re-runnable on a fresh index.html: python3 tools/engine-lab/snd/snd_h20_edit.py index.html"""
import sys, re
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
if '==SNDH20-js==' in s: print('already in'); sys.exit(0)
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)

# ---- worklet: voice fields
rep("gl:new Float32Array(NOSC),gr:new Float32Array(NOSC),n:0,born:0});",
    "gl:new Float32Array(NOSC),gr:new Float32Array(NOSC),n:0,born:0,oid:new Float64Array(NOSC),jit:new Float64Array(NOSC),tgl:new Float32Array(NOSC),tgr:new Float32Array(NOSC),tdf:new Float64Array(NOSC),sm:0,smc:0,vg:1,cm:1,pid:0});")
rep("this.pend=[];this.pp=new Map();this.wts=new Map();",
    "this.ks=1-Math.exp(-16/(.004*sampleRate));/* H20: live changes follow in about 4 ms */this.pend=[];this.pp=new Map();this.wts=new Map();")
rep("this.pp.size>96){const k=this.pp.keys().next().value;this.pp.delete(k)}}\n  if(d.n)for(const q of d.n)this.pend.push(q);",
    "this.pp.size>96){const k=this.pp.keys().next().value;this.pp.delete(k)}}\n  if(d.live){/* H20: a knob moved: pending notes start with the new settings and the sounding voices follow them */for(const id of d.ids)if(this.pp.has(id))this.pp.set(id,d.live);const S=new Set(d.ids);for(const v of this.vo)if(v.on&&!v.kill&&S.has(v.pid))this.upd(v,d.live)}\n  if(d.n)for(const q of d.n)this.pend.push(q);")
# upd method before rnd()
rep(" /* q = [start seconds, length seconds, midi note, velocity, parameter-set id, tag, glide-from ratio, glide seconds] */",
""" /* H20: move a sounding voice to new settings. Oscillators are matched by their key (group, wave, count, index): a match glides to its new level and detune,
    a missing one fades out, a new one fades in. Sub, noise, level, cutoff, resonance and LFO depth glide too (about 4 ms). Envelope times and the filter bloom apply from the next note. */
 upd(v,P){const sr=sampleRate,f=v.f,want=new Map();for(const o of P.osc)want.set(o[4],o);const seen=new Set();
  for(let i=0;i<v.n;i++){const o=want.get(v.oid[i]);if(o){v.tgl[i]=o[2];v.tgr[i]=o[3];v.tdf[i]=f*Math.pow(2,(o[1]+v.jit[i])/1200)/sr;seen.add(v.oid[i])}else{v.tgl[i]=0;v.tgr[i]=0}}
  for(const[k,o] of want){if(seen.has(k)||v.n>=NOSC)continue;const i=v.n++;v.oid[i]=k;v.ph[i]=this.rnd();v.jit[i]=(this.rnd()-.5)*2;v.tdf[i]=v.df[i]=f*Math.pow(2,(o[1]+v.jit[i])/1200)/sr;v.ty[i]=o[0]===4&&!v.wt?0:o[0];v.gl[i]=0;v.gr[i]=0;v.tgl[i]=o[2];v.tgr[i]=o[3]}
  v.tsg=P.sub||0;v.tng=P.noise||0;v.tvg=v.pg0>1e-9?P.gain/v.pg0:1;v.tcm=P.fc>0&&v.fc0>0?P.fc/v.fc0:1;v.tG=Math.pow(10,P.q/20);v.q0=P.q;v.tlamt=P.lamt||0;v.linc=(P.lfo||0)/sr;
  v.sus=v.pk*P.s;v.kd=1-Math.exp(-1/(P.dtc*sr));v.kr=1-Math.exp(-1/(P.rtc*sr));
  if(P.fm>0||v.fm){v.fm=1;v.fdT=P.fm>0?f*P.fm1/sr:0;v.finc=f*(P.ratio||1)/sr;v.kfm=this.ks/16*1.2}
  if(P.dg!=null){v.dg=P.dg||0;v.dn=v.dg?1/Math.tanh(v.dg):1}
  if(v.wt){v.wp0=P.pos;v.wla=P.lA;v.wlinc=P.lfoRate/sr}
  v.sm=1;v.smc=0}
 /* q = [start seconds, length seconds, midi note, velocity, parameter-set id, tag, glide-from ratio, glide seconds] */""")
# start(): remember what upd needs
rep("dur=Math.max(q[1],P.a+.005);\n  v.on=1;v.kill=0;v.kg=1;v.off=off;v.tag=q[5]||0;",
    "dur=Math.max(q[1],P.a+.005);\n  v.on=1;v.kill=0;v.kg=1;v.off=off;v.tag=q[5]||0;v.pid=q[4];v.f=f;v.pg0=P.gain;v.fc0=P.fc;v.vg=1;v.tvg=1;v.cm=1;v.tcm=1;v.sm=0;v.smc=0;")
rep("v.sph=0;v.sinc=f*.5/sr;v.sg=P.sub;v.ng=P.noise;",
    "v.sph=0;v.sinc=f*.5/sr;v.sg=P.sub;v.ng=P.noise;v.tsg=P.sub;v.tng=P.noise;v.tlamt=P.lamt;v.tG=v.G;")
rep("v.ph[n]=o[0]===1?.5:0;v.df[n]=f*Math.pow(2,(o[1]+(this.rnd()-.5)*2)/1200)/sr;",
    "v.ph[n]=o[0]===1?.5:0;v.jit[n]=(this.rnd()-.5)*2;v.oid[n]=o[4];v.df[n]=f*Math.pow(2,(o[1]+v.jit[n])/1200)/sr;v.tdf[n]=v.df[n];v.tgl[n]=o[2];v.tgr[n]=o[3];")
# run(): smoothed locals
rep("sinc=v.sinc,sg=v.sg,ng=v.ng,kd=v.kd,","sinc=v.sinc,kd=v.kd,")
rep("sus=v.sus,linc=v.linc,lamt=v.lamt,kc=v.kc,fc=v.fc,G=v.G,kill=v.kill;",
    "sus=v.sus,linc=v.linc,kc=v.kc,fc=v.fc,kill=v.kill;let sg=v.sg,ng=v.ng,lamt=v.lamt,G=v.G,vgm=v.vg,cm=v.cm,smo=v.sm,smc=v.smc;const KS=this.ks,tgl=v.tgl,tgr=v.tgr,tdf=v.tdf;")
rep("{let cu=c;if(lamt>0){cu+=lamt*SIN[(lph*SN)|0];lph+=linc*16;lph-=Math.floor(lph)}",
    "{if(smo){for(let o=0;o<n;o++){gl[o]+=(tgl[o]-gl[o])*KS;gr[o]+=(tgr[o]-gr[o])*KS;df[o]+=(tdf[o]-df[o])*KS}sg+=(v.tsg-sg)*KS;ng+=(v.tng-ng)*KS;vgm+=(v.tvg-vgm)*KS;cm+=(v.tcm-cm)*KS;G+=(v.tG-G)*KS;lamt+=(v.tlamt-lamt)*KS;\n    if(++smc>200){for(let o=0;o<n;o++){gl[o]=tgl[o];gr[o]=tgr[o];df[o]=tdf[o]}sg=v.tsg;ng=v.tng;vgm=v.tvg;cm=v.tcm;G=v.tG;lamt=v.tlamt;smo=0;smc=0}}\n   let cu=c*cm;if(lamt>0){cu+=lamt*SIN[(lph*SN)|0];lph+=linc*16;lph-=Math.floor(lph)}")
rep("let g=e;if(kill){kg-=.007;if(kg<=0){kg=0;v.on=0}g*=kg}\n    L[i]+=(yl+sb)*g;","let g=e*vgm;if(kill){kg-=.007;if(kg<=0){kg=0;v.on=0}g*=kg}\n    L[i]+=(yl+sb)*g;")
rep("v.kg=kg;this.seed=seed}}","v.kg=kg;v.sg=sg;v.ng=ng;v.lamt=lamt;v.G=G;v.vg=vgm;v.cm=cm;v.sm=smo;v.smc=smc;this.seed=seed}}")

# ---- app: every oscillator entry gets a key (group, wave, count, index)
rep("for(const[wv,lv] of mix){if(lv<.02)continue;const NV=mix.length>1&&lv<.5?Math.max(1,Math.ceil(NV0/2)):NV0,g=lv/Math.sqrt(NV)*.7;",
    "let gi=-1;for(const[wv,lv] of mix){gi++;if(lv<.02)continue;const NV=mix.length>1&&lv<.5?Math.max(1,Math.ceil(NV0/2)):NV0,g=lv/Math.sqrt(NV)*.7;")
rep("osc.push([ty,sp*I.det,+(gl*PVA[ty]).toFixed(5),+(gr*PVA[ty]).toFixed(5)])}}",
    "osc.push([ty,sp*I.det,+(gl*PVA[ty]).toFixed(5),+(gr*PVA[ty]).toFixed(5),((gi*8+ty)*8+NV)*16+k])}}")
rep("osc.push([4,sp*det,+(Math.cos((pan+1)*Math.PI/4)/Math.sqrt(nu)*1.1).toFixed(5),+(Math.sin((pan+1)*Math.PI/4)/Math.sqrt(nu)*1.1).toFixed(5)])}",
    "osc.push([4,sp*det,+(Math.cos((pan+1)*Math.PI/4)/Math.sqrt(nu)*1.1).toFixed(5),+(Math.sin((pan+1)*Math.PI/4)/Math.sqrt(nu)*1.1).toFixed(5),((4)*8+nu)*16+u])}")
rep("osc.push([ty,0,PVA[ty],PVA[ty]]);\n    return{osc,gain:I.gain*(acc?1.35:.85)",
    "osc.push([ty,0,PVA[ty],PVA[ty],(ty*8+1)*16]);\n    return{osc,gain:I.gain*(acc?1.35:.85)")
rep("for(const dt of multi?[-det,det]:[0])osc.push([ty,dt,PVA[ty],PVA[ty]])}",
    "for(const dt of multi?[-det,det]:[0])osc.push([ty,dt,PVA[ty],PVA[ty],(ty*8+(multi?2:1))*16+osc.length])}")
# pvPlay: remember the instrument of every parameter set
rep("if(!id){if(st.ids.size>80)st.ids.clear();id=st.nid++;st.ids.set(sig,id);pvSend(st,{P:pvParams(I,c,acc),id})}",
    "if(!id){if(st.ids.size>80){st.ids.clear();if(st.idI)st.idI.clear()}id=st.nid++;st.ids.set(sig,id);const P0=pvParams(I,c,acc);pvSend(st,{P:P0,id});sndLvNote(st,id,I,acc,P0)}")

# ---- app: the live pass (own block after the liveRevoice wrapper)
anchor = "/* ===== device gain: every device has a Gain control in its title bar"
rep(anchor, """/* ==SNDH20-js== (task SND H20): a knob moved, so the voices already sounding and the notes waiting to start follow it right away.
   Each engine remembers which instrument every parameter set belongs to; a change sends the new set to all of them and the worklet glides the voices (about 4 ms, no click). Space is the engine's send level. */
function sndLvNote(st,id,I,acc,P){(st.idI||(st.idI=new Map())).set(id,{I,acc:!!acc});(st.lj||(st.lj=new Map())).set(I,{...(st.lj.get(I)||{}),[acc?1:0]:JSON.stringify(P)})}
function sndLvAll(c){c=c||ctx;if(!c)return 0;const m=PVS.get(c);if(!m)return 0;let n=0;
  for(const st of m.values()){if(!st.idI||!st.idI.size||!st.node)continue;const G=new Map();
    for(const[id,e] of st.idI){let g=G.get(e.I);if(!g)G.set(e.I,g=[[],[]]);g[e.acc?1:0].push(id)}
    for(const[I,g] of G){for(let a=0;a<2;a++){if(!g[a].length)continue;const P=pvParams(I,c,!!a),js=JSON.stringify(P),L=st.lj.get(I)||{};if(L[a]===js)continue;L[a]=js;st.lj.set(I,L);pvSend(st,{live:P,ids:g[a]});n++}
      const lv=I.space>0?I.space/100*.8:0;if(st.spg&&st.spv!==lv){st.spg.gain.setTargetAtTime(lv,c.currentTime,.004);st.spv=lv}else if(!st.spg&&lv>0){const _nr=NREC;NREC=null;try{st.spg=c.createGain();st.spg.gain.value=lv;st.out.connect(st.spg);st.spg.connect(plantBus(c,st.key,I).i);st.spv=lv}catch(e){}finally{NREC=_nr}}}}
  return n}
{const _ch=changed;changed=function(){const r=_ch.apply(this,arguments);try{sndLvAll()}catch(e){}return r}}
/* ==SNDH20-end== */
"""+anchor)
open(p, 'w', encoding='utf-8').write(s); print('ok')
