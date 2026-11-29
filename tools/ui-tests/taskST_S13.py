"""Task ST-S13 (settings rebuild, step S13): the Safe volume card on Audio, the unplug behaviour (stop and ask, keep playing, stop and wait),
the soft start of a new or returning device, the helper's Device volume box. python3 tools/ui-tests/taskST_S13.py [repo dir] [out dir]"""
# for: task ST-S13 (lane B)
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
SPY="(()=>{const lr=AudioParam.prototype.linearRampToValueAtTime;AudioParam.prototype.linearRampToValueAtTime=function(v,t){try{if(MON&&MON.out&&this===MON.out.gain)window.__ramps.push([+v.toFixed(3),+(t-MON.out.context.currentTime).toFixed(3)])}catch(e){}return lr.apply(this,arguments)}})();"
DEV=[('audiooutput','default','Default - Speakers (Realtek(R) Audio)','w1'),('audiooutput','rtk','Speakers (Realtek(R) Audio)','w1'),('audiooutput','zout','Speakers (Zoom AMS-24)','w2'),('audioinput','default','Default - Microphone (Realtek(R) Audio)','w1')]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--autoplay-policy=no-user-gesture-required'])
    c=b.new_context(viewport={'width':1600,'height':1000});pg=c.new_page();errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)[:300]))
    pg.route('https://app.test/**',serve)
    pg.add_init_script("if(!sessionStorage.getItem('t13')){sessionStorage.setItem('t13','1');localStorage.setItem('audiolab-ui',JSON.stringify(%s))}"%json.dumps(dict(order=['arr','fx','tr','map'],splash=False,lat3=1,st10Seen=['zout'],sink='zout')))
    pg.add_init_script(fake(DEV))
    pg.goto('https://app.test/index.html');pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version",timeout=90000);pg.wait_for_timeout(2500)
    R(pg,SPY);R(pg,"(ensureCtx(),openSettings('audio'))");pg.wait_for_timeout(1500)
    ck('the card follows the Signal path',R(pg,"(()=>{const a=document.getElementById('st12Path'),b=document.getElementById('st13Safe');return !!b&&a.nextElementSibling===b})()"))
    ck('defaults: both ticked, stop and ask',R(pg,"st13Fade.checked&&st13Low.checked&&st13Un.value==='ask'"))
    ck('found by search',len(search(pg,'unplug'))>0)
    ck('device volume not visible without the helper',R(pg,"ST12.state().B.find(x=>x.k==='dvol').v")=='not visible')
    R(pg,"(ST_HOOKS.deviceVolume=()=>0.4,0)");ck('device volume visible with helper data',R(pg,"ST12.state().B.find(x=>x.k==='dvol').v")=='40 %')
    R(pg,"(delete ST_HOOKS.deviceVolume,0)")
    def unplug(on):
        pg.evaluate("on=>{const D=%s;navigator.mediaDevices.enumerateDevices=async()=>D.filter(d=>on||d[1]!=='zout').map(([kind,deviceId,label,groupId])=>({kind,deviceId,label,groupId}));navigator.mediaDevices.dispatchEvent(new Event('devicechange'))}"%json.dumps(DEV),on)
    R(pg,"(UI.sink='zout',window.__sinks.length=0,play.on=true,0)");unplug(False);pg.wait_for_timeout(1200)
    ck('ask: no fall back to another output',J(pg,"window.__sinks").count('')==0,J(pg,"window.__sinks"))
    ck('ask: a notice with the next output at 20 %',R(pg,"OVN.log.some(o=>/was unplugged/.test(o.text))") and 'at 20 %' in R(pg,"[...document.querySelectorAll('#ovNt .ovn button')].map(x=>x.textContent).join('|')"))
    ck('ask: playback stopped',R(pg,"play.on")==False)
    R(pg,"(window.__ramps.length=0,0)");unplug(True);pg.wait_for_timeout(1500)
    ck('back: stays stopped, comes in over 1.5 s',R(pg,"play.on")==False and any(r[0]>=0.9 and 1.3<r[1]<1.6 for r in J(pg,"window.__ramps")),J(pg,"window.__ramps"))
    R(pg,"(UI.st13un='fall',UI.sink='zout',window.__sinks.length=0,0)");unplug(False);pg.wait_for_timeout(1200)
    ck('keep playing: the old fall back to the default output',J(pg,"window.__sinks").count('')>=1,J(pg,"window.__sinks"))
    unplug(True);R(pg,"(UI.st13un='wait',UI.sink='zout',window.__sinks.length=0,play.on=true,0)");pg.wait_for_timeout(500);unplug(False);pg.wait_for_timeout(1200)
    ck('wait: stopped, no fall back, no button',R(pg,"play.on")==False and J(pg,"window.__sinks").count('')==0)
    R(pg,"(window.__ramps.length=0,ST_HOOKS.outChanged('zout','brandnew'),0)");pg.wait_for_timeout(300)
    ck('a new device starts at 20 % over 1.5 s',any(0.15<r[0]<0.25 and 1.3<r[1]<1.6 for r in J(pg,"window.__ramps")),J(pg,"window.__ramps"))
    R(pg,"(window.__ramps.length=0,ST_HOOKS.outChanged('brandnew','zout'),0)");pg.wait_for_timeout(300)
    ck('a known device is left alone',J(pg,"window.__ramps")==[],J(pg,"window.__ramps"))
    ck('no page errors',errs==[],errs)
    b.close()
print(f'taskST_S13 {N[1]}/{N[0]}');sys.exit(0 if N[0]==N[1] else 1)
