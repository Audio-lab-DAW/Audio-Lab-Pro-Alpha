#!/usr/bin/env python3
"""Task FT-X8 (bounce tap points, freeze up to a device). Anchored, re-runnable. python3 tools/feature-lab/ft/ftX8.py [index.html] [version]"""
import sys, os, re
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
s = open(F, encoding='utf-8').read()
if 'task FT-X8)' in s: sys.exit('already applied')
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, b)
# trackRender / freezeTrack: freeze up to a device
rep("else t.fx=t.fx.slice(0,frzCut(t));", "else t.fx=t.fx.slice(0,frzCutTo(t,mode));")
rep("const cut=pre?0:frzCut(t),live=", "const cut=pre?0:frzCutTo(t,mode),live=")
rep("${pre?', effects stay live':t.fx.length?', sidechain stays live':''}", "${pre?', effects stay live':t.fx.length?(mode&&mode.upTo?', the effects after it stay live':', sidechain stays live'):''}")
# bounceRender: tap
rep("async function bounceRender(t,c,prog,rq,seed,tail0){", "async function bounceRender(t,c,prog,rq,seed,tail0,tap){")
rep("const tin=oc.createGain();let prev=tin;for(const f of t.fx){if(!f.on)continue;const x=mkFxNode(oc,f.type);x.set(f.p);prev.connect(x.in);prev=x.out}prev.connect(oc.destination);\n  const ch=clipChain(",
    "const tin=oc.createGain();let prev=tin;if(!tap||tap==='fx'){for(const f of t.fx){if(!f.on)continue;const x=mkFxNode(oc,f.type);x.set(f.p);prev.connect(x.in);prev=x.out}}else prev=ftx8Chain(oc,t,tin,tap);prev.connect(oc.destination);\n  const ch=clipChain(")
# bounce window
i = s.index("async function bounce(t,c){const z=ZOOM,W=640,")
j = s.index("function bouncePlace(B,dst,start,muteSrc)")
new = r'''async function bounce(t,c){const z=ZOOM,W=640,w=fwin('bncWin','Bounce · '+esc(c.name),{x:Math.round(innerWidth/z/2-W/2),y:Math.round(innerHeight/z/2-170),w:W,h:326},()=>{});
  w.querySelector('.fwt').textContent='Bounce · '+c.name;
  const devs=t.fx.filter(f=>f.on).map(f=>`<option value="d:${f.id}">After ${esc((FXDEF[f.type]||{}).name||f.type)}</option>`).join('');
  w.querySelector('.fwb').innerHTML=`<div class="bnw" style="--c:${t.color}"><div class="bnclip"><canvas></canvas><b class="bnl">${esc(c.name)} bounce</b></div><div class="bnst">${ldBadge(22,'Rendering…')}</div><div class="bnop" style="display:flex;gap:12px;align-items:center;flex-wrap:wrap;font-size:var(--fs2);color:var(--tm-ink2,#cfd3db)"><label>Record from <select data-bo="tap"><option value="fx">After effects</option><option value="in">Before effects</option>${devs}<option value="fader">After fader and pan</option></select></label><label>Tail <select data-bo="tail">${FTX8.tails.map(n=>`<option value="${n}"${n===3?' selected':''}>${n} s</option>`).join('')}</select></label><label><input type="checkbox" data-bo="keep"> Keep the original clip playing</label></div><div class="bnbt"><button data-bn="new" class="pri" disabled>New track below</button><button data-bn="pick" disabled>Choose a track…</button><span class="bnsp"></span><button data-bn="x">Cancel</button></div></div>`;
  const cv=w.querySelector('canvas'),st=w.querySelector('.bnst'),box=w.querySelector('.bnclip'),sel=k=>w.querySelector('[data-bo="'+k+'"]');let P=null,prog=0,reveal=0,done=false,cancel=false,raf=0,B=null,gen=0;
  const draw=()=>{const{g,w:cw,h:ch}=fit(cv);g.clearRect(0,0,cw,ch);const mid=ch/2;
    if(P){const N=P.length/2,upto=Math.floor(N*reveal);g.fillStyle='rgba(255,255,255,.9)';for(let i=0;i<upto;i++){const x=i/N*cw,a=Math.max(.5,P[2*i+1]*mid*.95),b2=Math.max(.5,-P[2*i]*mid*.95);g.fillRect(x,mid-a,Math.max(1,cw/N+.5),a+b2)}if(reveal<1){g.fillStyle='#fff';g.fillRect(reveal*cw,0,2,ch)}}
    else{g.fillStyle='rgba(255,255,255,.08)';g.fillRect(0,mid,cw,1);const x=prog*cw;g.fillStyle='rgba(255,255,255,.14)';g.fillRect(0,0,x,ch);g.fillStyle='#fff';g.fillRect(x,0,2,ch);for(let i=0;i<x;i+=3){const a=(Math.sin(i*.37)*.5+.5)*mid*.5*(.6+.4*Math.sin(i*.051));g.fillStyle='rgba(255,255,255,.25)';g.fillRect(i,mid-a,2,a*2)}}};
  const loop=()=>{if(cancel||!w.isConnected||w.hidden)return;draw();if(!done||reveal<1)raf=requestAnimationFrame(loop)};
  const close=()=>{cancel=true;w.hidden=true};
  const go=async()=>{const my=++gen,idle=done&&reveal>=1,tap=sel('tap').value,tail=+sel('tail').value;done=false;P=null;prog=0;reveal=0;B=null;box.classList.remove('ready');box.title='';
    for(const b of w.querySelectorAll('[data-bn="new"],[data-bn="pick"]'))b.disabled=true;for(const k of['tap','tail'])sel(k).disabled=true;
    st.innerHTML=ldBadge(22,'Rendering…');if(!raf||idle)raf=requestAnimationFrame(loop);
    let buf;try{buf=await bounceRender(t,c,f=>{if(my!==gen)return;prog=f;const sp=st.querySelector('.ldb span');if(sp)sp.textContent='Rendering… '+Math.round(f*100)+'%';mdOrbSet(st,f)},undefined,undefined,tail,tap)}catch(e){st.textContent='The bounce failed: '+(e&&e.message||e);for(const k of['tap','tail'])sel(k).disabled=false;return}if(cancel||my!==gen)return;ensureCtx();
    const lb=ftx8Label(t,tap);B={buf,id:addBuf(buf),len:buf.duration/(60/S.bpm),name:c.name+' bounce'+(lb?', '+lb:''),color:t.color,src:t,c};P=peaks(buf);const T0=performance.now();done=true;
    const rv=()=>{reveal=Math.min(1,(performance.now()-T0)/900);if(reveal<1&&!cancel)requestAnimationFrame(rv)};rv();if(!raf)loop();
    st.innerHTML=`<b>${buf.duration.toFixed(1)} s of audio${lb?' ('+esc(lb)+')':''}.</b> Drag the clip onto any track, or pick below.`;box.classList.add('ready');box.title='Drag me onto a track';for(const b of w.querySelectorAll('[data-bn]'))b.disabled=false;for(const k of['tap','tail'])sel(k).disabled=false};
  raf=requestAnimationFrame(loop);
  for(const k of['tap','tail'])sel(k).onchange=go;
  w.querySelector('.bnbt').onclick=e=>{const b=e.target.closest('[data-bn]');if(!b)return;const k=b.dataset.bn;if(k==='x'){close();return}if(!B)return;const keep=sel('keep').checked;if(k==='new'){close();bouncePlace(B,null,c.start,!keep);return}
    if(k==='pick'){const r=b.getBoundingClientRect(),aud=S.tracks.filter(x=>x.kind==='audio');openMenu(r.left,r.bottom+4,[{head:'Put the bounce on…'},...aud.map(x=>({label:x.name,dot:x.color,act:()=>{close();bouncePlace(B,x,c.start,false)}})),'-',{label:'A new audio track below '+t.name,act:()=>{close();bouncePlace(B,null,c.start,!keep)}}])}};
  box.onpointerdown=e=>{if(!done||!B)return;e.preventDefault();e.stopPropagation();close();bounceCarry(B,e)};
  go()}
'''
s = s[:i] + new + s[j:]
A = "/* v0.346 (task FT-F18b): Kick and bass lab, part 2"
assert s.count(A) == 1
s = s.replace(A, open(os.path.join(H, 'ftX8_block.js'), encoding='utf-8').read() + A)
if VER:
    s, n = re.subn(r"const VERSION='[0-9.]+'", "const VERSION='%s'" % VER, s, count=1); assert n == 1
open(F, 'w', encoding='utf-8').write(s); print('X8 applied')
