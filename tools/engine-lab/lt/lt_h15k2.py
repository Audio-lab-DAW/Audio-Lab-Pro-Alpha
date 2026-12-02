"""Task LT H15 K2 (lane J): the device panel's measurements after a click on another track read in one pass (dsDev, dvPre, dvFrame, the device bar's fade).
Edits lines in lane A's dsDev, lane I's dvPre and dvFrame, fxswWire (permission: the user's H15 yes), and guards AB2's card against drawings without a fit
(the release gate's v0.494 failure, cause SC H31 c's new SPLBG.KINDS). Inserts lt_h15k2.js after lane J's H15 K block.
Run from the repository root: python3 tools/engine-lab/lt/lt_h15k2.py"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '../../..'))
p = os.path.join(ROOT, 'index.html'); s = open(p, encoding='utf-8').read()
if 'task LT H15 K2 (lane J)' in s: print('H15 K2 already in index.html'); sys.exit(0)
def rep(a, b):
    global s
    assert s.count(a) == 1, 'anchor moved: ' + a[:90]
    s = s.replace(a, b)
rep("let need=0;for(const c of R.children)need=Math.max(need,c.offsetWidth);if(S.clientWidth<need)S.style.minWidth=need+'px'}}",
    "/* task LT H15 K2: dsAll measures every device first */const Q=window.LTDS&&LTDS.q,rd=()=>{let need=0;for(const c of R.children)need=Math.max(need,c.offsetWidth);return S.clientWidth<need?need:0};if(Q)Q.push({S,rd});else{const n=rd();if(n)S.style.minWidth=n+'px'}}}")
rep("  if(SA){SA.style.setProperty('--duw',SA.offsetWidth+'px');void SA.offsetWidth;SA.classList.add('duin');setTimeout(()=>SA.classList.remove('duin'),220)}}",
    "  if(SA){if(window.LTDS&&LTDS.q)LTDS.q.push({SA});else{SA.style.setProperty('--duw',SA.offsetWidth+'px');void SA.offsetWidth;SA.classList.add('duin');setTimeout(()=>SA.classList.remove('duin'),220)}}}")
rep("for(const el of D.querySelectorAll(':scope>.devb>.dfv>canvas,:scope>.devb>.dfv>.pzc'))if(el.offsetWidth)el.style.minWidth=el.offsetWidth+'px';\n  D._dvw0=D.offsetWidth;",
    "/* task LT H15 K2: widths read by dvFrameAll before any device was written */const lp=D._ltPre;D._ltPre=null;for(const el of D.querySelectorAll(':scope>.devb>.dfv>canvas,:scope>.devb>.dfv>.pzc')){const w=lp&&lp.cv.has(el)?lp.cv.get(el):el.offsetWidth;if(w)el.style.minWidth=w+'px'}\n  D._dvw0=lp?lp.w:D.offsetWidth;")
rep("dsrW=Rs?Rs.offsetWidth:0;", "dsrW=Rs?(D._ltDsr>=0?D._ltDsr:Rs.offsetWidth):0;D._ltDsr=-1;")
rep("upd();sc.addEventListener('scroll',upd,{passive:true});", "try{ltBarUpd(upd)}catch(e){upd()}sc.addEventListener('scroll',upd,{passive:true});")
rep("const{g,w,h,sc,ax,ay,ty}=G,k=S.k,f=FIT[k],", "const{g,w,h,sc,ax,ay,ty}=G,k=S.k,f=FIT[k]||FIT.chart,")
rep("return SPLBG.KINDS.indexOf(k)>=0?k:'chart'}", "/* task LT H15 K2: the card draws only the drawings it has a fit for (SC H31 c made SPLBG.KINDS the Fortuan eight) */return SPLBG.KINDS.indexOf(k)>=0&&FIT[k]?k:'chart'}")
rep("function dvRail(D){const B=D.querySelector(':scope>.devb'),R=B&&B.querySelector(':scope>.dvrail');if(!R)return;const els=[...B.querySelectorAll(':scope>.dfs,:scope>.eqside,:scope>.dug')].filter(e=>e.offsetWidth);if(!els.length){R.hidden=true;return}R.hidden=false;\n  let l=1e9",
    "function dvRail(D){/* task LT H15 K2: inside dvFrameAll the rails are placed once at the end, all measured before any is written */const q=window.LTDS&&LTDS.rq;if(q){q.add(D);return}const m=dvRailM(D);if(m)dvRailW(m)}\nfunction dvRailM(D){const B=D.querySelector(':scope>.devb'),R=B&&B.querySelector(':scope>.dvrail');if(!R)return null;const els=[...B.querySelectorAll(':scope>.dfs,:scope>.eqside,:scope>.dug')].filter(e=>e.offsetWidth);if(!els.length)return{R,hide:1};\n  let l=1e9")
rep("const k=l+','+t+','+(r-l)+','+(b-t);if(R._k===k)return;R._k=k;\n  R.style.left=l+'px';",
    "const k=l+','+t+','+(r-l)+','+(b-t);return{R,k,l,t,r,b}}\nfunction dvRailW(m){const{R,k,l,t,r,b}=m;if(m.hide){R.hidden=true;return}R.hidden=false;if(R._k===k)return;R._k=k;\n  R.style.left=l+'px';")
A = "/* ===== end of lane J H15 K ===== */\n"
assert s.count(A) == 1, 'H15 K block missing'
s = s.replace(A, A + open(os.path.join(H, 'lt_h15k2.js'), encoding='utf-8').read())
open(p, 'w', encoding='utf-8').write(s); print('H15 K2 inserted')
