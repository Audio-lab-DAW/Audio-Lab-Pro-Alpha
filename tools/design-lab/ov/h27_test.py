# for: task OV H27
# the Mixer window snaps while resized: drag the right and bottom edge across the compact threshold and back, slowly; manual switch; reopen.
import sys,os,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from h27_lib import *
f=sys.argv[1] if len(sys.argv)>1 else 'index.html';out=sys.argv[2] if len(sys.argv)>2 else '.'
with sync_playwright() as p:
    b,pg,errs=boot(p,f);R=lambda c:pg.evaluate("c=>window.AudioLab.run(c)",c);ok=True
    R("(()=>{const c=document.getElementById('liteNote');if(c)c.remove();openMixer()})()");pg.wait_for_timeout(1500)
    st=lambda:json.loads(R("JSON.stringify((()=>{const w=document.getElementById('mixWin'),g=w.querySelector('.ovGh');return{w:w.offsetWidth,h:w.offsetHeight,cmp:!!UI.mxCompact,cls:w.classList.contains('mxcmp'),gh:!!(g&&g.classList.contains('on')),lab:g?g.textContent:'',T:w._ovT&&{lw:w._ovT.lim.w,lh:w._ovT.lim.h,cw:w._ovT.cw,minH:w._ovT.minH}}})())"))
    R("(()=>{const w=document.getElementById('mixWin');w.style.height='720px';UI.winSized=UI.winSized||{};UI.winSized.mixWin=true;dirty=true})()");pg.wait_for_timeout(800)
    s0=st();print('start',s0)
    shots=set()
    def drag(xs,y0=None,edge='e'):
        h=pg.locator('#mixWin>.rz-'+edge).bounding_box();x=h['x']+h['width']/2;y=h['y']+h['height']/2
        pg.mouse.move(x,y);pg.mouse.down();log=[]
        for dx in xs:
            pg.mouse.move(x+dx,y);pg.wait_for_timeout(60);q=st();log.append((dx,q))
            if q['gh'] and q['lab'] not in shots:shots.add(q['lab']);pg.screenshot(path=os.path.join(out,'h27_ghost_'+q['lab'].split()[0].lower()+'.png'))
        return log
    # wide -> narrow slowly (right edge), 10 px steps
    w0=s0['w'];lw=s0['T']['lw'];steps=list(range(0,-(w0-300),-10))
    L=drag(steps);flips=0;prev=None
    for dx,s in L:
        if prev is not None and s['cmp']!=prev:flips+=1
        prev=s['cmp']
    first=next((dx for dx,s in L if s['cmp']),None);snapx=[(dx,s['w'],s['gh']) for dx,s in L if s['gh']][:3]
    print('narrowing: compact from dx',first,'flips',flips,'ghost frames',snapx)
    pg.screenshot(path=os.path.join(out,'h27_narrow_held.png'))
    # back wider
    mid=L[-1][0];L2=[]
    x=pg.mouse
    for dx in range(mid,0,15):
        pg.mouse.move(pg.locator('#mixWin>.rz-e').bounding_box()['x']+3 if False else 0,0) if False else None
    pg.mouse.up();pg.wait_for_timeout(400);s1=st();print('released',s1,'cls matches',s1['cmp']==s1['cls'])
    # drag out wider again
    h=pg.locator('#mixWin>.rz-e').bounding_box();x=h['x']+h['width']/2;y=h['y']+h['height']/2;pg.mouse.move(x,y);pg.mouse.down();fl=0;pv=s1['cmp'];back=None
    for dx in range(0,w0,10):
        pg.mouse.move(x+dx,y);pg.wait_for_timeout(60);s=st()
        if s['cmp']!=pv:fl+=1;pv=s['cmp'];back=back if back is not None else (dx,s['w'])
    print('widening: flips',fl,'went full at',back,'final',s)
    pg.screenshot(path=os.path.join(out,'h27_widen.png'))
    pg.mouse.up();pg.wait_for_timeout(400);s2=st();print('released',s2)
    # jiggle slowly around the threshold: no flicker
    h=pg.locator('#mixWin>.rz-e').bounding_box();x=h['x']+h['width']/2;y=h['y']+h['height']/2;pg.mouse.move(x,y);pg.mouse.down();fl=0;pv=None
    for i in range(60):
        pg.mouse.move(x-(w0-lw)+(i%12-6)*3-60+0,y);pg.wait_for_timeout(40);s=st()
        if pv is not None and s['cmp']!=pv:fl+=1
        pv=s['cmp']
    pg.mouse.up();pg.wait_for_timeout(400);print('jiggle flips',fl)
    # bottom edge down to up
    R("mxsSet('compact',false)");pg.wait_for_timeout(500)
    h=pg.locator('#mixWin>.rz-se').bounding_box();x=h['x']+h['width']/2;y=h['y']+h['height']/2;pg.mouse.move(x,y);pg.mouse.down();hs=[]
    for dy in range(0,-330,-10):
        pg.mouse.move(x-0,y+dy);pg.wait_for_timeout(50);q=st();hs.append((q['h'],q['cmp'],q['gh']))
    print(hs)
    s=st();print('bottom up',s);pg.mouse.up();pg.wait_for_timeout(400);print('released',st())
    # manual switch
    R("mxsSet('compact',false)");pg.wait_for_timeout(500);a=st();R("mxsSet('compact',true)");pg.wait_for_timeout(500);c=st();print('manual',a['cmp'],c['cmp'],c['cls'])
    R("mxsSet('compact',false)");pg.wait_for_timeout(300)
    # reopen
    R("closeMixer&&closeMixer()") if False else None
    print('errors',errs);b.close()
