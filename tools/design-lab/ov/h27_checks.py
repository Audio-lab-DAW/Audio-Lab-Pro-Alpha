# task OV (2 Dec): live-session checks: mixer button wide layout, strips' black layer, tooltip bar.  python3 h27_checks.py index.html outdir
import sys,os,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h27_lib import *
f=sys.argv[1];out=sys.argv[2]
with sync_playwright() as p:
    b,pg,errs=boot(p,f,w=2194,h=1139,scale=1.75);R=lambda c:pg.evaluate("c=>window.AudioLab.run(c)",c)
    R("(()=>{const c=document.getElementById('liteNote');if(c)c.remove()})()")
    for mode,tid in (('dark','orbit'),('light','chart')):
        R(f"TM_HOOKS.apply('{tid}')");pg.wait_for_timeout(1200)
        # 1 mixer button, wide layout
        box=json.loads(R("JSON.stringify((()=>{const r=document.getElementById('mBtn').getBoundingClientRect();return{x:r.left,y:r.top,w:r.width,h:r.height,tr:document.getElementById('tr').className,cmp:document.querySelector('#tr .tmc')!=null}})())"));print(mode,'mBtn',box)
        clip=lambda bx,pad=14:{'x':max(0,bx['x']-pad),'y':max(0,bx['y']-pad),'width':bx['w']+2*pad,'height':bx['h']+2*pad}
        grp=json.loads(R("JSON.stringify((()=>{const r=document.querySelector('#tr .mgrp').getBoundingClientRect();return{x:r.left,y:r.top,w:r.width,h:r.height}})())"))
        pg.screenshot(path=f'{out}/c1_{mode}_idle.png',clip=clip(grp,10))
        pg.mouse.move(box['x']+box['w']/2,box['y']+box['h']/2);pg.wait_for_timeout(500);pg.screenshot(path=f'{out}/c1_{mode}_hover.png',clip=clip(grp,10))
        pg.mouse.move(50,500);R("openMixer()");pg.wait_for_timeout(1800)
        pg.screenshot(path=f'{out}/c1_{mode}_open.png',clip=clip(grp,10))
        # 2 mixer strips: master + several selected
        R("(()=>{const ms=[...document.querySelectorAll('#mixWin .mx:not(.master)')];window._k=0})()")
        names=pg.locator('#mixWin .mx:not(.master) .mxn')
        for i in (1,2,3,5):
            try:names.nth(i).click(modifiers=['Meta'],timeout=2000)
            except Exception as e:print('sel',i,str(e)[:80])
        pg.wait_for_timeout(600)
        wb=json.loads(R("JSON.stringify((()=>{const r=document.getElementById('mixWin').getBoundingClientRect();return{x:r.left,y:r.top,w:r.width,h:r.height,sel:document.querySelectorAll('#mixWin .mx.sel,#mixWin .mx.msel').length,bg:getComputedStyle(document.querySelector('#mixWin .mx.master')).boxShadow.slice(0,60)}})())"));print(mode,'mixwin',wb)
        pg.screenshot(path=f'{out}/c2_{mode}_mixer.png',clip=clip(wb,6))
        R("document.getElementById('mixWin').querySelector('.fwx button[title*=Close],.fwx .fwc')&&0");R("(()=>{const w=document.getElementById('mixWin');w.hidden=true})()") if False else None
        # 3 tooltips: measure many, shoot the interesting ones
        res=json.loads(R("""JSON.stringify((()=>{const out=[],seen=new Set(),els=[...document.querySelectorAll('[title],[data-tip],button,[id]')].filter(e=>{const r=e.getBoundingClientRect();return r.width>8&&r.height>8&&r.top>0&&r.bottom<innerHeight&&!e.closest('#tip')});
          for(const e of els){if(out.length>260)break;let t='';try{t=tipText(e)}catch(x){}if(!t||seen.has(t))continue;seen.add(t);try{tipShow(e)}catch(x){continue}const T=document.getElementById('tip');if(!T)continue;const r=T.getBoundingClientRect();out.push({id:e.id||e.className.toString().slice(0,30),h:Math.round(r.height),w:Math.round(r.width),k:T.querySelectorAll('kbd').length,tv:!!T.querySelector('.tv svg'),len:T.textContent.length,fade:getComputedStyle(T).maskImage!=='none'||getComputedStyle(T).webkitMaskImage!=='none'})}
          try{tipHide()}catch(x){}return out})())"""))
        print(mode,'tips measured',len(res))
        pick={}
        if res:
            pick['tall']=max(res,key=lambda r:r['h']);pick['keys']=max(res,key=lambda r:r['k']);pick['ill']=[r for r in res if r['tv']][:3];pick['short']=min(res,key=lambda r:r['len']);pick['wide']=max(res,key=lambda r:r['w'])
        print(mode,json.dumps({k:v for k,v in pick.items()})[:900])
        def shoot(label,r):
            sel=r['id']
            ok=R("""(sel=>{const q=[...document.querySelectorAll('[title],[data-tip],button,[id]')].find(e=>{const i=e.id||e.className.toString().slice(0,30);return i===sel});if(!q)return 0;tipShow(q);return 1})("%s")"""%sel)
            pg.wait_for_timeout(500);hh=json.loads(R("JSON.stringify((()=>{const T=document.getElementById('tip'),r=T.getBoundingClientRect(),cs=getComputedStyle(T);return{x:r.left,y:r.top,w:r.width,h:r.height,op:cs.opacity,vis:cs.visibility}})())"))
            pg.screenshot(path=f'{out}/c3_{mode}_{label}.png',clip={'x':0,'y':max(0,hh['y']-30),'width':min(2194,hh['w']+260),'height':hh['h']+34});print(mode,label,sel,hh)
        for lab in ('tall','keys','short','wide'):
            if lab in pick:shoot(lab,pick[lab])
        for i,r in enumerate(pick.get('ill',[])):shoot(f'ill{i}',r)
        pg.mouse.move(10,10);R("tipHide()")
        # real hover: 1 s delay, fade, click keeps the tip
        pb=json.loads(R("JSON.stringify((()=>{const r=document.getElementById('bUndo')?document.getElementById('bUndo').getBoundingClientRect():document.getElementById('bPlay').getBoundingClientRect();return{x:r.left+r.width/2,y:r.top+r.height/2,id:document.getElementById('bUndo')?'bUndo':'bPlay'}})())"))
        pg.mouse.move(pb['x'],pb['y']);pg.wait_for_timeout(600);o1=R("getComputedStyle(document.getElementById('tip')||document.body).opacity");pg.wait_for_timeout(900);o2=R("getComputedStyle(document.getElementById('tip')).opacity")
        pg.mouse.down();pg.mouse.up();pg.wait_for_timeout(400);o3=R("getComputedStyle(document.getElementById('tip')).opacity");print(mode,'hover',pb['id'],'0.6s',o1,'1.5s',o2,'after click',o3)
    print('errors',errs);b.close()
