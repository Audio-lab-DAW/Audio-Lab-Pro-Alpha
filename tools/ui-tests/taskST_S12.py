"""Task ST-S12 (settings rebuild, step S12): the Signal path card on Settings > Audio: the light and its sentence (clean as far as the browser can see,
processed, converted), the boxes, the marks for what the browser cannot see, the click for the reason, bit-perfect, a fixed rate the engine does not get,
dark and Light level, the Audio page's other cards unchanged, no console errors.
  python3 tools/ui-tests/taskST_S12.py [repo dir] [out dir]"""
# for: task ST-S12 (lane B)
import sys,os,mimetypes,json
from playwright.sync_api import sync_playwright
ROOT=os.path.abspath(sys.argv[1] if len(sys.argv)>1 else '.');OUT=sys.argv[2] if len(sys.argv)>2 else '.';os.makedirs(OUT,exist_ok=True)
N=[0,0];FAIL=[]
def ck(name,ok,info=''):
    N[0]+=1
    if ok:N[1]+=1
    else:FAIL.append(name);print('  FAIL',name,str(info)[:700])
def serve(route):
    p=route.request.url.split('https://app.test/',1)[1].split('?')[0] or 'index.html';f=os.path.join(ROOT,p)
    if p.endswith('coi-serviceworker.js') or not os.path.isfile(f): return route.fulfill(status=404,body=b'')
    route.fulfill(status=200,body=open(f,'rb').read(),content_type='text/html' if f.endswith('.html') else (mimetypes.guess_type(f)[0] or 'application/octet-stream'))
R=lambda pg,c:pg.evaluate("c=>window.AudioLab.run(c)",c)
J=lambda pg,c:json.loads(R(pg,"JSON.stringify("+c+")"))
def search(pg,q):
    r=pg.evaluate("q=>{const e=document.getElementById('setQ');e.focus();e.value=q;e.dispatchEvent(new Event('input'));return[...document.querySelectorAll('#setQR button')].map(b=>(b.querySelector('b')||b).textContent)}",q)
    pg.evaluate("()=>{const e=document.getElementById('setQ');e.value='';e.dispatchEvent(new Event('input'))}");return r
WIN=[('audiooutput','default','Default - Speakers (Realtek(R) Audio)','w1'),('audiooutput','communications','Communications - Speakers (Realtek(R) Audio)','w1'),('audiooutput','rtk','Speakers (Realtek(R) Audio)','w1'),
     ('audiooutput','zout','Speakers (Zoom AMS-24)',''),('audiooutput','ifi','Speakers (iFi (by AMR) HD USB Audio)','w3'),
     ('audioinput','default','Default - Microphone (Realtek(R) Audio)','w1'),('audioinput','communications','Communications - Microphone (Realtek(R) Audio)','w1'),('audioinput','rtkm','Microphone (Realtek(R) Audio)','w1'),('audioinput','zin','Microphone (Zoom AMS-24)','')]
def fake(devs):
    return """(()=>{const D=%s;window.__sinks=[];window.__ramps=[];
 const md=navigator.mediaDevices;md.enumerateDevices=async()=>D.map(([kind,deviceId,label,groupId])=>({kind,deviceId,label,groupId,toJSON(){return this}}));
 AudioContext.prototype.setSinkId=async function(id){window.__sinks.push(id);Object.defineProperty(this,'sinkId',{value:id,configurable:true})};
 })();"""%json.dumps(devs)
SPY="(()=>{const lr=AudioParam.prototype.linearRampToValueAtTime;AudioParam.prototype.linearRampToValueAtTime=function(v,t){try{if(MON&&MON.out&&this===MON.out.gain)window.__ramps.push([+v.toFixed(3),+(t-MON.out.context.currentTime).toFixed(3)])}catch(e){}return lr.apply(this,arguments)};return 1})()"
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--autoplay-policy=no-user-gesture-required'])
    for lite in (False,True):
        L='light' if lite else 'dark'
        c=b.new_context(viewport={'width':1600,'height':1000});pg=c.new_page();errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)[:300]));pg.on('console',lambda m:m.type=='error' and 'fetching the script' not in m.text and 'net::' not in m.text and 'icons.json' not in m.text and errs.append('console '+m.text[:200]))
        pg.route('https://app.test/**',serve)
        u=dict(order=['arr','fx','tr','map'],splash=False,lat3=1,lite=lite,liteMan=lite,st10Seen=['gry'])
        pg.add_init_script("if(!sessionStorage.getItem('t12')){sessionStorage.setItem('t12','1');localStorage.setItem('audiolab-ui',JSON.stringify(%s))}"%json.dumps(u))
        pg.goto('https://app.test/index.html');pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version",timeout=90000);pg.wait_for_timeout(2500)
        pg.evaluate("()=>{const n=document.getElementById('liteNote');n&&n.remove()}")
        R(pg,"(ensureCtx(),openSettings('audio'))");pg.wait_for_timeout(1500)
        T=lambda:R(pg,"document.querySelector('#st12Path .st12l span').textContent")
        LT=lambda:R(pg,"document.querySelector('#st12Path .st12l').dataset.l")
        ck(f'{L}: the card is on Audio after Running now',R(pg,"(()=>{const a=document.getElementById('st10Now'),b=document.getElementById('st12Path');return !!b&&a.nextElementSibling===b})()"))
        ck(f'{L}: clean as far as the browser can see',LT()=='ok' and T().startswith('Clean as far as the browser can see'),T())
        bx=J(pg,"[...document.querySelectorAll('#st12Path .st12x')].map(b=>[b.dataset.st12,b.dataset.m,b.querySelector('b').textContent])")
        ck(f'{L}: eight boxes, three marked not visible',len(bx)==8 and [x[0] for x in bx if x[1]=='unseen']==['sys','dfmt','dvol'] and all(x[2]=='not visible' for x in bx if x[1]=='unseen'),bx)
        ck(f'{L}: the engine box reads the real rate',bx[0][2].startswith(str(R(pg,"ctx.sampleRate/1000"))+' kHz, 32-bit float'),bx[0])
        pg.click('#st12Path [data-st12="sys"]');pg.wait_for_timeout(200)
        ck(f'{L}: a click shows the reason',R(pg,"document.getElementById('st12Why').hidden")==False and 'cannot see' in R(pg,"document.getElementById('st12Why').textContent"))
        R(pg,"(UI.monoChk=true,UI.bal=-20,UI.swapChk=false,0)");pg.wait_for_timeout(1300)
        ck(f'{L}: processed names what was asked for',LT()=='proc' and 'mono sum' in T() and 'balance left 20' in T(),T())
        R(pg,"(UI.bitPerfect=true,0)");pg.wait_for_timeout(1300)
        ck(f'{L}: bit-perfect is clean again',LT()=='ok' and 'bit-perfect' in T(),T())
        R(pg,"(UI.bitPerfect=false,UI.monoChk=false,UI.bal=0,UI.sr=ctx.sampleRate===48000?44100:48000,0)");pg.wait_for_timeout(1300)
        ck(f'{L}: a rate the engine does not have is converted',LT()=='conv' and 'Converted' in T(),T())
        R(pg,"(UI.sr=0,0)");pg.wait_for_timeout(1300)
        ck(f'{L}: and clean again',LT()=='ok',T())
        ck(f'{L}: search finds it',any('Output' in x or 'output' in x.lower() for x in search(pg,'signal path')),search(pg,'signal path'))
        ck(f'{L}: Running now and Advanced still there',R(pg,"!!document.getElementById('st10Now')&&!!document.getElementById('st10Adv')"))
        ck(f'{L}: no em dash','\u2014' not in R(pg,"document.getElementById('st12Path').textContent"))
        if not lite:pg.locator('#set .setw').screenshot(path=f'{OUT}/s12_audio.png')
        ck(f'{L}: no console errors',errs==[],errs)
        c.close()
    b.close()
print(f'taskST_S12: {N[1]} of {N[0]} passed')
if FAIL:print('failed:',FAIL);sys.exit(1)
