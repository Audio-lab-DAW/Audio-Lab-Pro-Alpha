# task OV N1+N2 (lane F): windows stay reachable; the bell sits in the top bar next to Help
import re,sys
p='index.html';s=open(p,encoding='utf8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:60],s.count(a));s=s.replace(a,b)
# N2 css
i=s.index('#ovNtBell{position:fixed;right:12px;bottom:118px');j=s.index('\n',i)
s=s[:i]+"#ovNtBell{position:fixed;right:210px;top:6px;z-index:2147480400;display:flex;align-items:center;justify-content:center;gap:3px;height:24px;box-sizing:border-box;background:rgba(36,36,46,.9);color:var(--ov-mut);border:1px solid var(--ov-ln);border-radius:10px;padding:0 9px;cursor:pointer;font:var(--ov-lab)}#ptabs>#ovNtBell{position:static;order:2;flex:none;margin:0 6px 0 0}"+s[j:]
# N2 placement
rep("b.addEventListener('click',()=>ovnLog());document.body.appendChild(b);OVN.el=e;OVN.bell=b;return e}",
"b.addEventListener('click',()=>ovnLog());document.body.appendChild(b);OVN.el=e;OVN.bell=b;ovnPlace();return e}\n/* N2: the bell lives in the top bar, right after the Help button, so it can never sit on the Performance button; before the bar exists it is a fixed chip at the top right */\nfunction ovnPlace(){const b=OVN.bell,tg=document.getElementById('tutgrp');if(b&&tg&&tg.parentElement&&b.previousElementSibling!==tg)tg.after(b)}")
rep("function ovnBell(){if(!OVN.bell)return;","function ovnBell(){if(!OVN.bell)return;ovnPlace();")
# N1 reach
blk='''/* N1: every draggable window keeps its grab strip reachable inside the app window; a window stuck outside comes back (checked after each drag, on resize and once a second) */
const OV_GRAB='.fwin>.fwh,#prHead,.tph,.tmh,.kbh,#capPop>h4,#lmPop>h4';
function ovReach(){if(document.querySelector('.fwin.mv,#prHead.grab'))return;const vw=innerWidth,vh=innerHeight;
  for(const h of document.querySelectorAll(OV_GRAB)){const hr=h.getBoundingClientRect();if(!hr.width||!hr.height)continue;
    let dx=0,dy=0;if(hr.right<64)dx=64-hr.right;else if(hr.left>vw-64)dx=vw-64-hr.left;if(hr.top<0)dy=-hr.top;else if(hr.top>vh-30)dy=vh-30-hr.top;
    if(!dx&&!dy)continue;let w=h.parentElement;while(w&&w!==document.body){const c=getComputedStyle(w).position;if(c==='fixed'||c==='absolute')break;w=w.parentElement}
    if(!w||w===document.body)continue;const r=w.getBoundingClientRect(),sc=w.offsetWidth?(r.width/w.offsetWidth)||1:1;
    w.style.left=(parseFloat(w.style.left)||w.offsetLeft)+dx/sc+'px';w.style.top=(parseFloat(w.style.top)||w.offsetTop)+dy/sc+'px'}}
addEventListener('pointerup',()=>setTimeout(ovReach,60),true);addEventListener('resize',()=>setTimeout(ovReach,60));setInterval(ovReach,1000);
'''
rep("function ovnTime(t){",blk+"function ovnTime(t){")
open(p,'w',encoding='utf8').write(s)
