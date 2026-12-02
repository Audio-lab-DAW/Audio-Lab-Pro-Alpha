# task SC H31 f: the loader in the software, "the outer orbit fills". Edit script with asserted anchors.
import re,sys
p='index.html';s=open(p,encoding='utf8').read()
# --- CSS: replace the old .mdorb rules (from '.mdorb{display' to the reduced-motion media rule)
a=s.index('.mdorb{display:inline-block;flex:none;');b=s.index('.ldb .mdorb{width:var(--s);height:var(--s)}')
assert a<b and b-a<2500
css=""".mdorb{display:inline-block;flex:none;vertical-align:middle;width:16px;height:16px;overflow:visible}
.mdorb.mdo24{width:24px;height:24px}.mdorb.mdo40{width:40px;height:40px}.mdorb.mdoE{height:auto;aspect-ratio:36/19}
/* task SC H31 f: the outer orbit fills. Track in the quiet colour, an arc in the unit colour grows counter-clockwise from the right end, a small selection dot rides its head; colours only from the theme (--tm-*) */
.mdorb path{fill:none;stroke-linecap:round}
.mdorb .o0{stroke:var(--tm-dis,#7B7D88);stroke-width:1.6;opacity:.55}
.mdorb .o1{stroke:var(--tm-unit,#ffb547);stroke-width:2.4;stroke-dasharray:0 100}
.mdorb .nu{fill:var(--tm-sel,#f5c84c);r:3}
.mdorb.mdo16 .o0{stroke-width:2.2}.mdorb.mdo16 .o1{stroke-width:3.2}.mdorb.mdo16 .nu{r:4}
.mdorb.mdp .o1{transition:stroke-dasharray .2s linear}
.mdorb:not(.mdp) .nu{offset-rotate:0deg;offset-path:path('M15,0A15,15 0 1,0 -15,0A15,15 0 1,0 15,0');animation:mdoD 2s linear infinite}
.mdorb.mdoE:not(.mdp) .nu{offset-path:path('M16,0A16,6.72 0 1,0 -16,0A16,6.72 0 1,0 16,0')}
@keyframes mdoD{from{offset-distance:0%}to{offset-distance:100%}}
@media (prefers-reduced-motion:reduce){.mdorb:not(.mdp) .nu{animation:none}}
"""
s=s[:a]+css+s[b:]
# --- JS: replace mdOrb, mdOrbSet, mdOrbDraw
a=s.index("const MD1_ORB={e:");b=s.index("/* a small pill for a job without a window of its own")
js=r"""const MD1_ORB={r:'M15,0A15,15 0 1,0 -15,0A15,15 0 1,0 15,0',e:'M16,0A16,6.72 0 1,0 -16,0A16,6.72 0 1,0 16,0'};
/* H31 f: from 60 px wide the loader is the tilted ellipse of the mark (tilt 0.42, turned 18 degrees, about 60 x 26 px); below that a plain ring (16, 24 or 40 px) */
function mdOrbPx(px){return px>=32?40:px>=20?24:16}
function mdOrbHead(el,q){const e=el.classList.contains('mdoE'),a=q*6.2831853,nu=el.querySelector('.nu');if(!nu)return;nu.setAttribute('cx',(e?16:15)*Math.cos(a));nu.setAttribute('cy',-(e?6.72:15)*Math.sin(a))}
function mdOrb(px,p,lab){const E=(px||16)>=60,s=E?'E':mdOrbPx(px||16),k=p!=null,q=k?Math.max(0,Math.min(1,+p||0)):0,d=E?MD1_ORB.e:MD1_ORB.r,l=String(lab||'Working').replace(/[&<>"]/g,''),a=q*6.2831853,hx=k?((E?16:15)*Math.cos(a)).toFixed(2):0,hy=k?(-(E?6.72:15)*Math.sin(a)).toFixed(2):0;
  return `<svg class="mdorb ${E?'mdoE':'mdo'+s}${k?' mdp':''}"${E?` style="width:${Math.round(px)}px"`:''} viewBox="${E?'-18 -9.5 36 19':'-20 -20 40 40'}" role="${k?'progressbar':'img'}" aria-label="${l}"${k?` aria-valuemin="0" aria-valuemax="100" aria-valuenow="${Math.round(q*100)}"`:''}><title>${l}</title><g${E?' transform="rotate(-18)"':''}><path class="o0" d="${d}" pathLength="100"/><path class="o1" d="${d}" pathLength="100"${k?` style="stroke-dasharray:${(q*100).toFixed(1)} 100"`:''}/><circle class="nu" cx="${hx}" cy="${hy}"/></g></svg>`}
/* set the progress of the loader inside root (or root itself); a circling dot becomes a filling arc */
function mdOrbSet(root,p){if(!root)return;const el=root.classList&&root.classList.contains('mdorb')?root:root.querySelector&&root.querySelector('.mdorb');if(!el)return;
  const q=Math.max(0,Math.min(1,+p||0)),v=(q*100).toFixed(1);if(el.__p===v)return;el.__p=v;
  if(!el.classList.contains('mdp')){el.classList.add('mdp');el.setAttribute('role','progressbar');el.setAttribute('aria-valuemin','0');el.setAttribute('aria-valuemax','100')}
  const o1=el.querySelector('.o1');if(o1)o1.style.strokeDasharray=v+' 100';mdOrbHead(el,q);el.setAttribute('aria-valuenow',String(Math.round(q*100)))}
/* the same on a canvas (the bounce of a MIDI clip): plain ring, filled arc, dot at the head (p null: the dot circles, one lap per 2 s); colours from the theme, read again once per theme change */
const MDC={on:0,dis:'',unit:'',sel:''};
function mdOrbCols(){const cs=getComputedStyle(document.documentElement),g=k=>(cs.getPropertyValue('--tm-'+k)||'').trim();MDC.dis=g('dis');MDC.unit=g('unit');MDC.sel=g('sel');if(!MDC.on&&window.TM_HOOKS&&TM_HOOKS.applied){MDC.on=1;TM_HOOKS.applied(()=>{MDC.dis=''})}}
function mdOrbDraw(g,cx,cy,px,p,t){if(!MDC.dis)mdOrbCols();const r=mdOrbPx(px)*.375,k=p!=null,q=k?Math.max(0,Math.min(1,p)):0,lw=Math.max(1.4,r/5);g.save();g.lineCap='round';g.lineWidth=lw;
  g.globalAlpha=.55;g.strokeStyle=MDC.dis||'#7B7D88';g.beginPath();g.arc(cx,cy,r,0,6.2832);g.stroke();g.globalAlpha=1;
  const a=k?q*6.2832:(((t||performance.now())/2000)%1)*6.2832;
  if(k&&q>0){g.strokeStyle=MDC.unit||'#ffb547';g.beginPath();g.arc(cx,cy,r,0,-a,true);g.stroke()}
  g.fillStyle=MDC.sel||'#f5c84c';g.beginPath();g.arc(cx+r*Math.cos(a),cy-r*Math.sin(a),Math.max(1.4,r*.24),0,6.2832);g.fill();g.restore()}
"""
s=s[:a]+js+s[b:]
# header comment of M2
old="M2 the orbit loader: mdOrb(px,p,label) gives an SVG (16, 24 or 40 px): an electron orbiting the nucleus when the progress is not\n      known, an orbit that fills when it is (mdOrbSet(root,p));"
assert old in s
s=s.replace(old,"M2 the loader (H31 f, the outer orbit fills): mdOrb(px,p,label) gives an SVG, a tilted ellipse from 60 px wide, a plain ring below: a dot circling\n      alone (2 s a lap) when the progress is not known, an amber arc growing counter-clockwise with a dot at its head when it is (mdOrbSet(root,p));")
# bigger render loader in the export sheet gets the ellipse
old="['#exFz .fzr',40,'Render progress']"
assert old in s;s=s.replace(old,"['#exFz .fzr',64,'Render progress']")
m=re.search(r"const VERSION='(\d+\.\d+)'",s);v=m.group(1)
open(p,'w',encoding='utf8').write(s);print('ok',v)
