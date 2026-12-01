#!/usr/bin/env python3
"""Task DS-T1 (lane A, design round 2, picks TT3 TB3 TL1): mission clock, tempo with the beat orbit and beat length, bays.
   python3 tools/design-lab/ds/ds_t1.py index.html
Only the AudioLab look (dsAC3), not in the compact transport (.tmc). Nothing runs per frame: the orbit is drawn from the
clock update that already happens (changed phase only); in Light mode it stands still."""
import sys
F = sys.argv[1]; s = open(F, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)

# 1. clock text: two-digit hours under the mission clock, and the tick
rep("ltTx($('#posTime'),`${Math.floor(sec/3600)}:${String(Math.floor(sec/60)%60).padStart(2,'0')}:${(Math.floor(sec%60*1000)/1000).toFixed(3).padStart(6,'0')}`)}}",
    "ltTx($('#posTime'),`${DST1.on?String(Math.floor(sec/3600)).padStart(2,'0'):Math.floor(sec/3600)}:${String(Math.floor(sec/60)%60).padStart(2,'0')}:${(Math.floor(sec%60*1000)/1000).toFixed(3).padStart(6,'0')}`);dsT1Tick(b)}}")

# 2. CSS after the mdtk rules
anchor = "#tr .tmc.lcd.mdtk::after{display:none}\n"
css = """/* task DS-T1 (TT3 TB3 TL1): mission clock, tempo with the beat orbit, bays. body.dst1 = AudioLab look; compact transport (.tmc) keeps today's */
#dsOrb,.dst1sub,#dsBeat{display:none}
body.dst1 #tr .lcd:has(>#posBars):not(.tmc){display:none}
body.dst1 #tr .lcd.mdclk:not(.tmc){display:grid;grid-template-columns:auto 1fr;grid-template-rows:14px 10px;align-content:center;column-gap:6px;row-gap:0;padding-top:0;padding-bottom:0;cursor:pointer}
body.dst1 #tr .lcd.mdclk:not(.tmc)>.mdu{grid-row:1;grid-column:1;align-self:center;margin:0}
body.dst1 #tr .lcd.mdclk:not(.tmc)>#posTime{grid-row:1;grid-column:2;min-width:12ch;line-height:14px}
body.dst1 #tr .lcd.mdclk:not(.tmc)>.dst1sub{display:block;grid-row:2;grid-column:1/-1;font:var(--fw6) var(--fs1)/10px var(--ffu);color:#6c7a8c;overflow:hidden;text-overflow:ellipsis;letter-spacing:0}
html body.dst1 #tr .lcd.mdtk:not(.tmc)::after{display:none!important}
body.dst1 #tr .lcd.tempo:not(.tmc){position:relative}
body.dst1 #tr .lcd.tempo:not(.tmc)>svg.c-tmp{display:none}
body.dst1 #tr .lcd.tempo:not(.tmc)>#dsOrb{display:block;flex:none;width:26px;height:26px;margin:0 -3px 0 -5px}
body.dst1 #tr .lcd.tempo:not(.tmc)>#bpm{transform:translateY(-3px)}
body.dst1 #tr .lcd.tempo:not(.tmc)>.mdu{transform:translateY(-3px)}
body.dst1 #tr .lcd.tempo:not(.tmc)>#dsBeat{display:block;position:absolute;left:36px;bottom:1px;font:var(--fw6) 9px/9px var(--ffu);color:#6c7a8c;pointer-events:none}
body.dst1 #tr .lcd.tempo:not(.tmc)::before,body.dst1 #tr .mgrp::before{content:'';position:absolute;left:-4px;top:4px;bottom:4px;width:1px;background:rgba(255,255,255,.16);pointer-events:none}
body.dst1 #tr .mgrp{position:relative}
"""
rep(anchor, anchor + css)

# 3. JS after mdTrLabels() call
anchor = "mdTrLabels();\n"
js = r"""/* task DS-T1 (lane A, design round 2, TT3 TB3 TL1): T+ mission clock with the bar line under it, tempo with the beat orbit
   (MD1's orbit drawing plus one tick per beat, once round per bar) and the beat length, hairlines between the bays.
   Only the AudioLab look and not the compact transport. Drawn from the clock update that already runs; text and orbit only when they change. */
const DST1={on:false,cv:null,sub:null,beat:null,key:'',tx:'',bt:''};
function dsT1Init(){const tm=document.querySelector('#tr .lcd.tempo'),pt=document.getElementById('posTime'),ck=pt&&pt.closest('.lcd');if(!tm||!ck||DST1.cv)return;
  const cv=document.createElement('canvas');cv.id='dsOrb';cv.setAttribute('aria-hidden','true');cv.title='Beat orbit: once round per bar, one tick per beat';tm.insertBefore(cv,tm.firstChild);
  const be=document.createElement('span');be.id='dsBeat';be.setAttribute('aria-hidden','true');tm.appendChild(be);
  const sb=document.createElement('span');sb.className='dst1sub';sb.id='dsClkSub';ck.appendChild(sb);
  DST1.cv=cv;DST1.sub=sb;DST1.beat=be;
  ck.addEventListener('click',e=>{if(!DST1.on||ck.classList.contains('tmc'))return;const pb=document.getElementById('posBars'),h=pb&&pb.parentElement;if(h)h.click()});
  dirty=true}/* the first tick comes with the next clock update (barsStr is defined further down) */
function dsT1Tick(b){if(!DST1.cv)return;const on=dsAC3();if(on!==DST1.on){DST1.on=on;document.body.classList.toggle('dst1',on);DST1.key='';DST1.tx=''}
  if(!on)return;
  const ck=DST1.sub.parentElement,tm=DST1.beat.parentElement;if(ck.classList.contains('tmc')||tm.classList.contains('tmc'))return;
  const m=String(barsStr(b)).match(/\d+/g)||['1','1','1'],bpm=bpmAt(b),bs=Math.abs(bpm-Math.round(bpm))<.005?String(Math.round(bpm)):bpm.toFixed(2),sg=document.querySelector('#tr .lcd.tempo .sig'),sig=sg?sg.textContent.trim():'4/4';
  const tx='bar '+m[0]+'.'+m[1]+'.'+m[2]+' · '+bs+' BPM · '+sig;if(tx!==DST1.tx){DST1.tx=tx;DST1.sub.textContent=tx}
  const bt='beat '+(60000/bpm).toFixed(1)+' ms';if(bt!==DST1.bt){DST1.bt=bt;DST1.beat.textContent=bt}
  const P=barPos(Math.max(0,b)),len=Math.max(1,Math.min(12,Math.round(P.len*(P.sig&&P.sig.d?P.sig.d/4:1)))),lite=!!UI.lite,q=lite?0:Math.max(0,Math.min(.999,P.inBar/P.len)),k=Math.round(q*96)+'|'+len+'|'+lite;
  if(k===DST1.key)return;DST1.key=k;const{g,w,h}=fit(DST1.cv);g.clearRect(0,0,w,h);const cx=w/2,cy=h/2,cur=Math.floor(q*len+1e-6);
  mdOrbDraw(g,cx,cy,24,q);g.lineCap='round';g.lineWidth=1.2;
  for(let i=0;i<len;i++){const a=-Math.PI/2+i/len*Math.PI*2,c=Math.cos(a),s=Math.sin(a),hit=i<=cur&&!lite||lite&&i===0;g.strokeStyle=hit?(i===cur&&!lite?'#ffd23a':'rgba(159,194,255,.9)'):'rgba(159,194,255,.35)';g.beginPath();g.moveTo(cx+c*10.8,cy+s*10.8);g.lineTo(cx+c*12.6,cy+s*12.6);g.stroke()}}
dsT1Init();
"""
rep(anchor, anchor + js)
open(F, 'w', encoding='utf-8').write(s); print('ok')
