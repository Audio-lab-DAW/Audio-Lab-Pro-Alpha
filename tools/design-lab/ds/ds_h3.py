#!/usr/bin/env python3
"""task DS H3: device tabs placement. Free-floating tabs only when the devices panel sits directly against the arrangement (nothing between);
otherwise (map, transport or anything else between, or the devices outside the docks) the tabs get their own bar. Re-run on a fresh file."""
import re,sys
P='index.html';s=open(P,encoding='utf-8').read()
if 'dsTabMode' in s: print('already applied');sys.exit(0)
anchor="/* live fix: the arrows between devices are drawn again whenever a device changes width"
assert s.count(anchor)==1
blk=r'''/* task DS H3: the device tabs float free only against the arrangement; with anything between (transport, map, other panel) or the devices outside the docks they get their own bar */
{const st=document.createElement('style');st.textContent='body.dstabbar #fx:not(.collapsed):not(.popped){margin-top:25px!important}body.dstabbar.fx-top #fx:not(.collapsed):not(.popped){margin-top:0!important;margin-bottom:25px!important}'+
 'body.dstabbar #fx:not(.collapsed):not(.popped)>#fxTitle,body.dstabbar #fx.dsh:not(.collapsed):not(.popped)>#fxTitle{translate:none!important;left:0!important;right:0!important;background:rgba(var(--gtr2),.94)!important;border-radius:10px 10px 0 0!important;box-shadow:inset 0 1px 0 rgba(255,255,255,.08)!important}'+
 'body.dstabbar.fx-top #fx:not(.collapsed):not(.popped)>#fxTitle,body.dstabbar.fx-top #fx.dsh:not(.collapsed):not(.popped)>#fxTitle{border-radius:0 0 10px 10px!important;box-shadow:inset 0 -1px 0 rgba(255,255,255,.08)!important}'+
 'body.dstabbar #fx:not(.collapsed):not(.popped)>#fxTitle .fxsw.fxall button,body.dstabbar #fx:not(.collapsed):not(.popped)>#fxTitle .fxmst{margin-bottom:0!important}body.dstabbar #fx>#fxTitle{align-items:center!important}';document.head.appendChild(st)}
function dsTabMode(){const fx=document.getElementById('fx');if(!fx)return;const B=document.body,top=B.classList.contains('fx-top'),dock=document.getElementById(top?'dockT':'dockB');let bar=!fx.parentElement||fx.parentElement!==dock;
  if(!bar){const k=top?'nextElementSibling':'previousElementSibling';for(let e=fx[k];e;e=e[k]){if(e.id==='pr'||e.id==='fxglass'||e.id==='fxband')continue;if(!e.hidden&&e.offsetHeight>0){bar=true;break}}}
  if(B.classList.contains('dstabbar')!==bar){B.classList.toggle('dstabbar',bar);dirty=true;try{dispatchEvent(new Event('resize'))}catch(e){}}}
try{const mo=new MutationObserver(()=>{try{dsTabMode()}catch(e){}});for(const id of['dockT','dockB','topOut','botOut']){const e=document.getElementById(id);if(e)mo.observe(e,{childList:true,attributes:true,attributeFilter:['hidden','class','style']})}for(const id of['tr','mapw']){const e=document.getElementById(id);if(e)mo.observe(e,{attributes:true,attributeFilter:['hidden','class']})}mo.observe(document.body,{attributes:true,attributeFilter:['class']});setTimeout(dsTabMode,200);setTimeout(dsTabMode,1500)}catch(e){console.error('AudioLab tab bar',e)}
'''
s=s.replace(anchor,blk+anchor)
a="document.body.classList.toggle('fx-top',fi>=0&&fi<ai)}dirty=true;\n}"
assert s.count(a)==1
s=s.replace(a,"document.body.classList.toggle('fx-top',fi>=0&&fi<ai)}dirty=true;try{dsTabMode()}catch(e){}\n}")
open(P,'w',encoding='utf-8').write(s);print('ok')
