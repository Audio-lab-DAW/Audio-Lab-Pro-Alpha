"""Task AB2 (v0.229), updated by task FB (v0.610): the About card in the Settings menu (under Output and Export audio).
Since task FB the card shows the moving 4:2:1 mark from above (canvas.fbmC, drawn by the FB loop) with "Fortuan" and "4 : 2 : 1" and the version; the random
splash drawing AB2 put behind the old wordmark is no longer shown (the user, 4 Dec: the logos left down in Settings become Fortuan), so its picks are not checked here.
At device pixel ratio 1 and 2, moving and at the Light level: the old drawing hidden, the mark at the device pixel ratio, the name, the version and the tooltip in order;
the click to About. Frames: at most 31 a second while open, nothing while closed (also after 30 openings), nothing with the frame gate of task AO shut or the card out
of view, one still picture at the Light level and with reduce motion. Screenshots of the card go to the out dir.
  python3 tools/ui-tests/taskAB2.py [repo dir] [out dir]"""
import sys,os,mimetypes,json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong  # task WS-F: the test songs
from playwright.sync_api import sync_playwright
ROOT=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else '.');OUT=sys.argv[2] if len(sys.argv)>2 else '.';os.makedirs(OUT,exist_ok=True)
N=[0,0];FAIL=[]
def ck(name,ok,info=''):
    N[0]+=1
    if ok:N[1]+=1
    else:FAIL.append(name);print('  FAIL',name,info)
def serve(route):
    p=route.request.url.split('https://app.test/',1)[1].split('?')[0] or 'index.html';f=os.path.join(ROOT,p)
    if p.endswith('coi-serviceworker.js') or not os.path.isfile(f): return route.fulfill(status=404,body=b'')
    route.fulfill(status=200,body=open(f,'rb').read(),content_type=mimetypes.guess_type(f)[0] or 'application/octet-stream')
R=lambda pg,c:pg.evaluate("c=>window.AudioLab.run(c)",c)
def page(b,w,h,dpr=1,lite=False,**kw):
    c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,**kw);pg=c.new_page();errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)[:300]));pg.on('console',lambda m:m.type=='error' and 'fetching the script' not in m.text and errs.append('console '+m.text[:200]));pg.route('https://app.test/**',alsong(serve))
    pg.add_init_script("localStorage.setItem('audiolab-ui',JSON.stringify(%s))"%json.dumps({'splash':False,'lat3':1,'lite':lite,'liteMan':lite}))
    pg.goto('https://app.test/index.html');pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version",timeout=90000);pg.wait_for_timeout(2500)
    R(pg,'UI.lite=%s;UI.liteMan=%s;applyLite()'%(('true','true') if lite else ('false','false')));pg.wait_for_timeout(300)
    pg.evaluate("()=>{const n=document.getElementById('liteNote');n&&n.remove()}")
    R(pg,"window.__old=0;{const o=paintAtom;paintAtom=function(c){if(c&&c.id==='navAtomC')__old++;return o.apply(this,arguments)}}")
    return c,pg,errs
GEO="""()=>{const el=document.querySelector('#setNav .navAtom'),r=e=>{const b=e.getBoundingClientRect();return[b.left,b.top,b.right,b.bottom]},m=el.querySelector('canvas.fbmC'),nab=el.querySelector('canvas.nab'),b=el.querySelector('b');
  return{kind:el.dataset.sp,cls:el.className,title:el.title,nab:nab?getComputedStyle(nab).display:'none',bub:el.querySelectorAll('.bubc').length,mk:m?[m.width,m.height,m.clientWidth,m.clientHeight]:[0,0,0,0],
    name:b.innerText.replace(/\\s+/g,' ').trim(),verText:el.querySelector('small').textContent,card:r(el),nameR:r(b),verR:r(el.querySelector('small'))}}"""
def cnt(pg):return R(pg,'FBMK.n')
SHOW="()=>{const n=document.getElementById('setNav');n.scrollTop=n.scrollHeight}"
def opn(pg,wait=900):R(pg,'openSettings("general")');pg.wait_for_timeout(300);pg.evaluate(SHOW);pg.wait_for_timeout(wait)
with sync_playwright() as p:
    b=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    # 1. the card at pixel ratio 1 and 2, moving and Light
    for dpr in (1,2):
        for lite in (False,True):
            cx,pg,errs=page(b,1440,900,dpr,lite);tag=f'@{dpr}'+('_light' if lite else '');ver=pg.evaluate("()=>AudioLab.version")
            opn(pg);g=pg.evaluate(GEO)
            ck(f'{tag}: no blurred balls, the old drawing hidden',g['bub']==0 and g['nab']=='none',[g['bub'],g['nab']])
            ck(f'{tag}: the 4:2:1 mark at the device pixel ratio',g['mk'][2]>=60 and abs(g['mk'][0]-g['mk'][2]*dpr)<=1 and abs(g['mk'][1]-g['mk'][3]*dpr)<=1,g['mk'])
            ck(f'{tag}: the name reads Fortuan 4 : 2 : 1',g['name']=='Fortuan 4 : 2 : 1',g['name'])
            ck(f'{tag}: name and version in order inside the card',g['card'][1]<=g['nameR'][1] and g['nameR'][3]<=g['verR'][1]+2 and g['verR'][3]<=g['card'][3],[g['nameR'],g['verR'],g['card']])
            ck(f'{tag}: version shown, tooltip kept',g['verText']=='v'+ver and g['title']=='Fortuan 4:2:1',[g['verText'],g['title']])
            pg.locator('.navAtom').screenshot(path=f'{OUT}/card_dpr{dpr}{"_light" if lite else ""}.png')
            ck(f'{tag}: the old nucleus is never painted on the card',R(pg,'__old')==0,R(pg,'__old'))
            if lite:
                n0=cnt(pg);pg.wait_for_timeout(1200);n1=cnt(pg);ck(f'{tag}: Light level: the mark is one still picture',n0==n1 and n0>=1,[n0,n1])
            R(pg,'closeSet()');pg.wait_for_timeout(150)
            if dpr==1 and not lite:
                opn(pg,400);pg.click('.navAtom');pg.wait_for_timeout(700)
                ck('a click on the card opens About',pg.evaluate("()=>!!document.querySelector('#splash.ab2')"));pg.keyboard.press('Escape');pg.wait_for_timeout(400);R(pg,'closeSet()')
            ck(f'{tag}: no console errors',not errs,errs);cx.close()
    # 2. frames
    cx,pg,errs=page(b,1440,900,1)
    opn(pg,600);n0=cnt(pg);pg.wait_for_timeout(3000);n1=cnt(pg);fps=(n1-n0)/3
    ck('open and moving: 3 to 31 pictures a second',3<=fps<=31,fps);print('  open: %.1f pictures a second'%fps)
    R(pg,'closeSet()');pg.wait_for_timeout(300);n0=cnt(pg);pg.wait_for_timeout(2000);n1=cnt(pg);ck('closed: nothing drawn',n0==n1,[n0,n1])
    for i in range(30):
        R(pg,'openSettings("general")');pg.wait_for_timeout(120);R(pg,'closeSet()');pg.wait_for_timeout(60)
    pg.wait_for_timeout(300);n0=cnt(pg);pg.wait_for_timeout(1500);n1=cnt(pg);ck('after 30 openings: nothing drawn while closed',n0==n1,[n0,n1])
    opn(pg,600);R(pg,'AO.gate=true');pg.evaluate("()=>dispatchEvent(new Event('blur'))");pg.wait_for_timeout(300);n0=cnt(pg);pg.wait_for_timeout(900);n1=cnt(pg)
    ck('app in the background (frame gate shut, window not focused): nothing drawn',n0==n1,[n0,n1])
    R(pg,'AO.open()');pg.evaluate("()=>dispatchEvent(new Event('focus'))");pg.wait_for_timeout(900);n2=cnt(pg);st=R(pg,'fbmStill()')
    ck('back in front: it runs again (or stands still because the program chose a lighter look meanwhile)',n2>n1 or st,[n1,n2,st,R(pg,'UI.lite'),R(pg,'document.body.className')[:200]])
    out=pg.evaluate("()=>{const n=document.getElementById('setNav'),c=n.querySelector('.navAtom'),sp=document.createElement('div');sp.id='ab2sp';sp.style.cssText='height:1600px;flex:none';n.insertBefore(sp,c);n.scrollTop=0;const a=n.getBoundingClientRect(),b=c.getBoundingClientRect();return b.top>=a.bottom||b.bottom<=a.top||c.clientHeight<2}")
    if out:
        pg.wait_for_timeout(400);n0=cnt(pg);pg.wait_for_timeout(1000);n1=cnt(pg);ck('card out of view: nothing drawn',n0==n1,[n0,n1])
        pg.evaluate(SHOW);pg.wait_for_timeout(600);n2=cnt(pg);ck('card scrolled into view again: it runs',n2>n1,[n1,n2])
    else:ck('the card can be pushed out of view for the check',False)
    pg.evaluate("()=>{const s=document.getElementById('ab2sp');s&&s.remove()}");R(pg,'closeSet()')
    ck('frames: no console errors',not errs,errs);cx.close()
    # 3. reduce motion
    cx,pg,errs=page(b,1440,900,1,reduced_motion='reduce');opn(pg,700);n0=cnt(pg);pg.wait_for_timeout(1000);n1=cnt(pg)
    ck('reduce motion: one still picture, no frames',n0==n1 and n0>=1,[n0,n1]);ck('reduce motion: no errors',not errs,errs);cx.close()
    b.close()
print(f'{N[1]} of {N[0]} checks pass');sys.exit(1 if FAIL else 0)
