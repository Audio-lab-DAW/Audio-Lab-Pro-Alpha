"""Task SND-18b part 2 (lane L, B18): the live Growl voice (worklet al-grw, one voice class shared with the offline render).
Re-runnable on a fresh index.html:  python3 tools/engine-lab/snd/snd18c_edit.py [index.html] [version]"""
import sys, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
P = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', '..', 'index.html')
ver = sys.argv[2] if len(sys.argv) > 2 else None
s = open(P, encoding='utf-8').read()
SRC = open(os.path.join(HERE, 'snd18c_src.js'), encoding='utf-8').read()
def sub(a, b, cnt=1):
    global s
    if b in s and a not in s: return
    assert s.count(a) == cnt, (s.count(a), a[:90]); s = s.replace(a, b)
if '==SND18c-js==' in s:
    a = s.index('/* ==SND18c-js=='); b = s.index('/* ==/SND18c-js== */') + len('/* ==/SND18c-js== */\n'); s = s[:a] + SRC + s[b:]
else:
    A = "{const _w=sndWL;sndWL=function(){return _w()+sndSatWL()}}\n"
    assert s.count(A) == 1; s = s.replace(A, A + SRC)
# grwRender becomes a thin loop over the voice class
NEW = ("function grwRender(P,f0,dur,sr0,bpm,hq){dur=clamp(dur,.02,10);const rel=P.r,N0=Math.min(Math.ceil((dur+rel*3+.03)*sr0),Math.floor(sr0*12)),nch=P.wide>0?2:1,out=[new Float32Array(N0)];if(nch===2)out.push(new Float32Array(N0));\n"
       "  const K=GWK||(GWK=sndKitCore()),V=sndGrwV||(sndGrwV=sndGrwMake(K,GWRT,GWVW)),v=new V(Object.assign({bpm},P),f0,dur,sr0,hq,dur),o=new Float64Array(2);v.f32=1;\n"
       "  for(let i=0;i<N0;i++){v.next(o);out[0][i]=o[0];if(nch===2)out[1][i]=o[1]}\n"
       "  const fd=Math.min(N0,Math.floor(sr0*.004));for(let c=0;c<nch;c++)for(let i=0;i<fd;i++)out[c][N0-1-i]*=i/fd;return out}\n")
if 'function sndGrwMake' in s and 'const K=GWK||(GWK=sndKitCore()),V=GWV' not in s:
    a = s.index('function grwRender('); b = s.index('const GWC=new Map()')
    s = s[:a] + NEW + s[b:]
sub("{const _s=synth0;synth0=function(c,I,dest,p,w,dur,v){return I.preset==='growl'?grwPlay(c,I,dest,p,w,dur,v):_s(c,I,dest,p,w,dur,v)}}",
    "{const _s=synth0;synth0=function(c,I,dest,p,w,dur,v){return I.preset==='growl'?grwSynth(c,I,dest,p,w,dur,v):_s(c,I,dest,p,w,dur,v)}}\n"
    "  {const _v=voiceOn;voiceOn=function(t,p,v){if(t&&grwOK(t.inst)){ensureCtx();if(ctx.state!=='running')ctx.resume();let N=NODES.get(t.id);if(!N){syncGraph();N=NODES.get(t.id)}if(!N)return null;\n"
    "   const tag=PVTAG++,st=grwPlay2(ctx,t.inst,{triv:true,dest:N.in,in:N.in,end:0},p,ctx.currentTime+.002,3600,v||.85,tag);if(!st)return null;pvFlush(st);return{off(fast){pvSend(st,{off:[tag,fast?1:0]})}}}return _v.apply(this,arguments)}}\n"
    "  {const _ch=changed;changed=function(){const r=_ch.apply(this,arguments);try{if(ctx){const m=GRWS.get(ctx);if(m)for(const st of m.values())if(st.I)grwSendP(st,st.I,ctx,st.noOg)}}catch(e){}return r}}\n"
    "  if(typeof OfflineAudioContext!=='undefined'&&!OfflineAudioContext.prototype._grw){const sr0=OfflineAudioContext.prototype.startRendering;OfflineAudioContext.prototype.startRendering=function(){const m=GRWS.get(this);if(m)for(const st of m.values())st.fin&&st.fin();return sr0.apply(this,arguments)};OfflineAudioContext.prototype._grw=1}")
sub("||vfmOK(I)||fm6OK(I)||orbOK(I)||(typeof sbsOK", "||vfmOK(I)||fm6OK(I)||(typeof grwOK==='function'&&grwOK(I))||orbOK(I)||(typeof sbsOK")
sub("['al-fm6',()=>FM6S,I=>fm6OK(I)],['al-orb',()=>ORBS,I=>orbOK(I)]", "['al-fm6',()=>FM6S,I=>fm6OK(I)],['al-grw',()=>GRWS,I=>grwOK(I)],['al-orb',()=>ORBS,I=>orbOK(I)]")
sub("'al-vfm','al-fm6','al-orb','al-sbs','al-psb','al-crki']);", "'al-vfm','al-fm6','al-grw','al-orb','al-sbs','al-psb','al-crki']);")
sub("const LTRA_OK=new Set(['plant','acid','wtab','sbass','kick','vfm','fm6',", "const LTRA_OK=new Set(['plant','acid','wtab','sbass','kick','vfm','fm6','growl',")
sub("[I=>fm6OK(I),'al-fm6',()=>FM6S,(...a)=>fm6Play(...a)],[I=>fm6OK(I),'al-fm6',()=>FM6S,(...a)=>fm6Play(...a)],", "[I=>fm6OK(I),'al-fm6',()=>FM6S,(...a)=>fm6Play(...a)],[I=>fm6OK(I),'al-fm6',()=>FM6S,(...a)=>fm6Play(...a)],[I=>grwOK(I),'al-grw',()=>GRWS,(...a)=>grwPlay2(...a)],")
sub("typeof FM6S!=='undefined'?FM6S:null].filter(W=>W&&W.get)", "typeof FM6S!=='undefined'?FM6S:null,typeof GRWS!=='undefined'?GRWS:null].filter(W=>W&&W.get)")
if ver:
    assert len(re.findall(r"const VERSION='[0-9.]+'", s)) == 1
    s = re.sub(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % ver, s)
open(P, 'w', encoding='utf-8').write(s)
print('SND-18c edit done', P)
