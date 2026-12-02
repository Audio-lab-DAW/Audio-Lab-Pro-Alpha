#!/usr/bin/env python3
"""Task MD H35 step 1 (lane O, prefix md): the master headroom guard's engine.
A plain gain on the master, after the master effects and before the limiter (the user: "a semi-automatic master volume controller ...
it turns down the volume automatically, but it doesn't raise it"). Off by default: a project without S.hg.on has exactly the chain it
had before (no node, no export gain). The worklet 'al-mdhg' reads the true peak (4x) of what reaches it and only ever lowers its target
gain so that peak stays at the threshold (default -1 dBTP); the gain follows the target smoothly in dB (time constant 1 s by default).
It goes up only on Reset or when a project is opened, then over about 100 ms. Export and bounce use ONE fixed gain: the guard's value
at export start. The native engine has no guard yet (task MD native): an export with the guard lowering renders in the web engine.
Re-runnable on a fresh index.html:  python3 tools/engine-lab/md/md_h35.py [index.html]"""
import sys
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(F, encoding='utf-8').read()
MARK = '/* ==MDH35== */'
if MARK in s:
    print('md_h35: already applied'); sys.exit(0)
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, ('anchor count', n, old[:90])
    s = s.replace(old, new)

WL = r"""/* ---------- master headroom guard (task MD H35, lane O) ----------
   A plain gain on the master, after the master effects and before the limiter. It reads the true peak of its input (the sample and
   the 4x estimate tpk between samples) and, when that peak times its gain would pass the threshold, sets its target to the gain that
   puts the peak exactly at the threshold. By itself the target only goes down. The gain follows the target in dB with time constant
   tau (default 1 s): a slow, clean volume change, no compression. Up only by a command (Reset, an opened project): 30 ms time constant.
   It reports {t: target dB, g: gain now dB, id: last command} every 2400 samples when something moved. */
class MdHg extends B{constructor(o){super(o);const g=Math.min(0,+this.p.g||0);this.t=g;this.c=g;this.a=new Float64Array(6);this.n=0;this.id=+this.p.id||0;this.rt=g;this.rc=g}
 cmd(c,d){if(c==='g'){this.t=Math.min(0,+d.g||0);this.id=+d.id||0;this.rt=1}}
 process(I,O){const x=io(I,O);if(!x)return true;const[L,R,oL,oR,n]=x,p=this.p,sr=sampleRate,th=Math.max(-12,Math.min(0,p.thr==null?-1:+p.thr)),
   kd=1-Math.exp(-1/(Math.max(.05,p.tau==null?1:+p.tau)*sr)),ku=1-Math.exp(-1/(.03*sr)),a=this.a;let t=this.t,c=this.c;
  for(let i=0;i<n;i++){const l=L[i],r=R[i],al=l<0?-l:l,ar=r<0?-r:r,ql=tpk(a[0],a[1],a[2],l),qr=tpk(a[3],a[4],a[5],r);
   a[0]=a[1];a[1]=a[2];a[2]=l;a[3]=a[4];a[4]=a[5];a[5]=r;
   let pk=al>ar?al:ar;if(ql>pk)pk=ql;if(qr>pk)pk=qr;
   if(pk>1e-9){const need=th-20*Math.log10(pk);if(need<t)t=need}
   c+=(t-c)*(t<c?kd:ku);const g=Math.exp(c*.11512925464970229);oL[i]=l*g;oR[i]=r*g}
  this.t=t;this.c=c;this.n+=n;if(this.n>=2400){this.n=0;if(t!==this.rt||Math.abs(c-this.rc)>.005){this.rt=t;this.rc=c;this.port.postMessage({t,g:c,id:this.id})}}return true}}
registerProcessor('al-mdhg',MdHg);
"""
assert '`' not in WL and '${' not in WL

# 1. the processor joins the worklet bundle after the clipper's (task MD H34)
rep('"+MDTR_WL+MDCL_WL+"', '"+MDTR_WL+MDCL_WL+MDHG_WL+"')
rep('\nconst WLSRC="', '\n' + MARK + '\n/* task MD H35 (lane O): the master headroom guard worklet, joined into WLSRC after the clipper */\nconst MDHG_WL=String.raw`' + WL + '`;\nconst WLSRC="')

# 2. live: routeMaster (lane K, the user's permission for H35) taps the guard just before the limiter; off = returns its input unchanged
rep("  if(UI.limiter!==false&&!UI.bitPerfect){prev.connect(limiter);limiter.connect(outBus)}else prev.connect(outBus)}",
    "  prev=mdHgTap(prev);/* task MD H35: the headroom guard, off = prev unchanged */\n  if(UI.limiter!==false&&!UI.bitPerfect){prev.connect(limiter);limiter.connect(outBus)}else prev.connect(outBus)}")

# 3. export and bounce: one fixed gain at the same place (after the master effects, before the export limiter)
rep("  if(lim){const l=oc.createDynamicsCompressor();l.threshold.value=-1;",
    "  out=mdHgOff(oc,out,fast);/* task MD H35: the guard's value at export start, one fixed gain; off = out unchanged */\n  if(lim){const l=oc.createDynamicsCompressor();l.threshold.value=-1;")

# 4. the main-thread side, next to the Clipper's (task MD H34)
BLOCK = r"""/* task MD H35 (lane O): the master headroom guard, main-thread side. S.hg = {on, thr (dB, default -1), tau (s, default 1), g (dB)}: absent or
   on:false = off, the master chain and every export exactly as before. g is the guard's target, written back by the worklet as it lowers
   and saved with the project. A higher g from outside (an undo of an unrelated edit, an old value) is not taken: only Reset, switching it
   on and opening a project raise it (MDHG.up). */
let MDHGN=null;const MDHG={up:0,exp:null};
function mdHgOn(){return !!(S&&S.hg&&S.hg.on)}
function mdHgP(){const h=S.hg||{};return{thr:h.thr==null?-1:Math.max(-12,Math.min(0,+h.thr)),tau:h.tau==null?1:Math.max(.05,+h.tau),g:Math.min(0,+h.g||0)}}
function mdHgTap(src){if(MDHGN){try{MDHGN.w.out.disconnect()}catch(e){}}
  if(!mdHgOn()||!ctx){if(MDHGN){try{MDHGN.w.node&&MDHGN.w.node.disconnect()}catch(e){}MDHGN=null}return src}
  if(!MDHGN||MDHGN.c!==ctx){const P=mdHgP(),w=wk(ctx,'al-mdhg',Object.assign({id:0},P));MDHGN={w,c:ctx,sent:P.g,cur:P.g,id:0,pj:typeof PJ!=='undefined'&&PJ?PJ.cur:null};w.onmsg=mdHgMsg}
  src.connect(MDHGN.w.in);return MDHGN.w.out}
function mdHgMsg(m){const N=MDHGN;if(!N||!m||m.id!==N.id||!S.hg)return;N.sent=m.t;N.cur=m.g;S.hg.g=m.t;if(N.w.p)N.w.p.g=m.t;try{if(typeof mdHgPaint==='function')mdHgPaint()}catch(e){}}
function mdHgSync(){if(!ctx)return;const on=mdHgOn();if(on!==!!MDHGN||(MDHGN&&MDHGN.c!==ctx))routeMaster();const N=MDHGN;if(!N){MDHG.up=0;return}
  const P=mdHgP(),pj=typeof PJ!=='undefined'&&PJ?PJ.cur:null;let g=P.g;
  if(g>N.sent+1e-9&&!MDHG.up&&pj===N.pj){g=N.sent;S.hg.g=g}MDHG.up=0;N.pj=pj;P.g=g;P.id=N.id;
  if(Math.abs(g-N.sent)>1e-9){N.sent=g;N.id++;P.id=N.id;if(N.w.node)N.w.node.port.postMessage({c:'g',g,id:N.id})}N.w.set(P)}
{const _sg=syncGraph;syncGraph=function(){const r=_sg.apply(this,arguments);try{mdHgSync()}catch(e){console.error('AudioLab headroom guard',e)}return r}}
/* the switch and Reset (each one undo step); the master strip's controls (step 2) call these */
function mdHgSet(on){pushUndo();S.hg=Object.assign({thr:-1,tau:1},S.hg||{},{on:!!on,g:0});MDHG.up=1;changed(true)}
function mdHgReset(){if(!S.hg)return;pushUndo();S.hg.g=0;MDHG.up=1;changed(true)}
/* export and bounce: one fixed gain, the guard's target at export start (MDHG.exp keeps it for the export dialog's line) */
function mdHgOff(oc,out,fast){MDHG.exp=null;if(fast||!mdHgOn())return out;const g=mdHgP().g;if(!(g<0))return out;MDHG.exp=g;const n=oc.createGain();n.gain.value=Math.pow(10,g/20);out.connect(n);return n}
/* the native engine has no guard yet (task MD native): while the guard is lowering, exports render in the web engine */
{const _nb=nbBounceOk;nbBounceOk=function(){if(mdHgOn()&&mdHgP().g<0)return false;return _nb.apply(this,arguments)}}
"""
rep("/* task MD H34 (lane O): the Clipper's main-thread side", BLOCK + "/* task MD H34 (lane O): the Clipper's main-thread side")
open(F, 'w', encoding='utf-8').write(s)
print('md_h35: applied')
