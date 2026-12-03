"""Task AK, 4 Dec (the user, 3 Dec 23:32): no countdown that switches the output back. A change of output and buffer stays after 20 s;
Undo goes back only when clicked; with a fake 421Brain (NBE.on) the open message carries the chosen device, at start and after a change.
(tools/ui-tests/taskAK.py is an older, different task AK from v0.214 and stays.)
  python3 tools/ui-tests/taskAK_audio.py [repo dir] [out dir]"""
# for: task AK
import sys, os, mimetypes, json
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.'); OUT = sys.argv[2] if len(sys.argv) > 2 else '.'; os.makedirs(OUT, exist_ok=True)
if ROOT.endswith('.html'): ROOT = os.path.dirname(ROOT)
N = [0, 0]; FAIL = []
def ck(name, ok, info=''):
    N[0] += 1
    if ok: N[1] += 1; print('  ok', name)
    else: FAIL.append(name); print('  FAIL', name, str(info)[:600])
def serve(route):
    p = route.request.url.split('https://app.test/', 1)[1].split('?')[0] or 'index.html'; f = os.path.join(ROOT, p)
    if p.endswith('coi-serviceworker.js') or not os.path.isfile(f): return route.fulfill(status=404, body=b'')
    route.fulfill(status=200, body=open(f, 'rb').read(), content_type='text/html' if f.endswith('.html') else (mimetypes.guess_type(f)[0] or 'application/octet-stream'))
R = lambda pg, c: pg.evaluate("c=>window.AudioLab.run(c)", c)
J = lambda pg, c: json.loads(R(pg, "JSON.stringify(" + c + ")"))
BAR = lambda pg: pg.evaluate("()=>{const k=document.getElementById('st10Keep');return k?{on:!k.hidden&&k.offsetParent!==null,t:k.textContent,mode:k.dataset.mode||''}:null}")
FAKE = """(()=>{window.__nb=[];const zoom={id:2,name:'ZOOM AMS-24',uid:'AppleUSBAudioEngine:ZOOM:AMS-24:1',outChannels:2,inChannels:2},mac={id:1,name:'MacBook Pro Speakers',uid:'BuiltInSpeakerDevice',outChannels:2,inChannels:0};
 const A={start:async()=>({ok:true}),stop:async()=>({ok:true}),on:()=>()=>{},project:async()=>({ok:true}),
  cmd:async(n,o)=>{window.__nb.push(Object.assign({cmd:n},o||{}));if(n==='devices')return{ok:true,defaultOutput:1,devices:[mac,zoom]};if(n==='status')return{ok:true,uid:'',rate:48000,buffer:256};return{ok:true}}};
 window.audiolabDesktop=Object.assign(window.audiolabDesktop||{},{nativeEngine:A});
 const o=document.getElementById('outSel');for(const[v,t]of[['zoomId','Zoom AMS-24 (1686:0428)'],['macId','MacBook Pro Speakers (Built-in)']]){if(![...o.options].some(x=>x.value===v)){const e=document.createElement('option');e.value=v;e.textContent=t;o.appendChild(e)}}
 listOuts=async()=>{};if(AudioContext.prototype.setSinkId)AudioContext.prototype.setSinkId=async function(){};return 1})()"""
SET = lambda pg, prev, now: R(pg, "UI.sink=%s;document.getElementById('outSel').value=%s;ST_HOOKS.outChanged(%s,%s);0" % (json.dumps(now), json.dumps(now), json.dumps(prev), json.dumps(now)))
OPENS = lambda pg: J(pg, "window.__nb.filter(m=>m.cmd==='open')")
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    c = b.new_context(viewport={'width': 1500, 'height': 950}); pg = c.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.route('https://app.test/**', serve)
    u = dict(order=['arr', 'fx', 'tr', 'map'], splash=False, lat3=1, hq=False)
    pg.add_init_script("if(!sessionStorage.getItem('tak')){sessionStorage.setItem('tak','1');localStorage.setItem('audiolab-ui',JSON.stringify(%s))}" % json.dumps(u))
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=90000); pg.wait_for_timeout(2000)
    R(pg, "ensureCtx();0"); R(pg, FAKE)
    R(pg, "openSettings('audio')"); pg.wait_for_timeout(600); R(pg, "ST5.show('audio')"); pg.wait_for_timeout(300)
    # 1. output and buffer stay after 20 s
    R(pg, "UI.sink='';UI.st10Seen=[];0"); SET(pg, '', 'zoomId'); pg.wait_for_timeout(300)
    pg.select_option('#bufSel', '512'); pg.wait_for_timeout(500)
    k = BAR(pg)
    ck('the change shows a quiet line with Undo and no countdown', k and k['on'] and 'Output: Zoom AMS-24' in k['t'] and 'Buffer' in k['t'] and 'Undo' in k['t'] and 'Going back' not in k['t'] and 'Keep' not in k['t'], k)
    pg.locator('#set .setw').screenshot(path=f'{OUT}/ak_line.png')
    pg.wait_for_timeout(20000)
    st = J(pg, "[UI.sink,UI.buf,document.getElementById('bufSel').value]")
    ck('after 20 s the output and the buffer are still the new ones', st == ['zoomId', 512, '512'], st)
    ck('the line hid itself after about 8 s without going back', not BAR(pg)['on'], BAR(pg))
    # 2. Undo goes back only when clicked
    SET(pg, 'zoomId', 'macId'); pg.wait_for_timeout(300)
    ck('another change shows Undo', BAR(pg)['on'] and 'MacBook' in BAR(pg)['t'], BAR(pg))
    pg.wait_for_timeout(3000)
    ck('nothing goes back while Undo is not clicked', R(pg, "UI.sink") == 'macId')
    pg.click('#st10Keep [data-st10k="back"]'); pg.wait_for_timeout(1200)
    ck('Undo goes back to the device before', R(pg, "UI.sink") == 'zoomId', R(pg, "UI.sink"))
    ck('the line says it was undone', 'Undone' in BAR(pg)['t'], BAR(pg))
    R(pg, "ST10.back(true);0"); pg.wait_for_timeout(300)
    ck('the old countdown end (back(true)) never goes back', R(pg, "UI.sink") == 'zoomId' and R(pg, "UI.buf") == 512)
    # 3. fake 421Brain: the open message carries the chosen device
    R(pg, "window.__nb=[];nbSet(true);0"); pg.wait_for_timeout(2500)
    o = OPENS(pg)
    ck('421Brain starts with the chosen device (Zoom AMS-24), not the system default', o and o[0].get('uid') == 'AppleUSBAudioEngine:ZOOM:AMS-24:1', o)
    ck('421Brain is on', R(pg, "NBE.on&&NBE.ready"))
    R(pg, "window.__nb=[];0"); SET(pg, 'zoomId', 'macId'); pg.wait_for_timeout(800)
    o = OPENS(pg)
    ck('a change in Settings sends the new device to 421Brain', len(o) == 1 and o[0].get('uid') == 'BuiltInSpeakerDevice', o)
    R(pg, "window.__nb=[];UI.sink='zoomId';0"); pg.wait_for_timeout(2300)
    o = OPENS(pg)
    ck('a change made elsewhere reaches 421Brain too (the 1 s watch)', len(o) == 1 and o[0].get('uid') == 'AppleUSBAudioEngine:ZOOM:AMS-24:1', o)
    R(pg, "window.__nb=[];0"); SET(pg, 'zoomId', ''); pg.wait_for_timeout(800)
    o = OPENS(pg)
    ck('System default opens without a device (the engine takes the default)', len(o) == 1 and 'uid' not in o[0], o)
    # a device that does not open: one sentence and the device before as a button, no switch
    R(pg, "window.__nb=[];{const A=nbApi(),f=A.cmd;A.cmd=async(n,o)=>n==='open'&&o&&o.uid==='AppleUSBAudioEngine:ZOOM:AMS-24:1'?(window.__nb.push({cmd:'open',fail:1}),{ok:false,error:'device busy'}):f(n,o)}0")
    SET(pg, '', 'zoomId'); pg.wait_for_timeout(1000)
    k = BAR(pg)
    ck('a device that does not open is said in one sentence with the device before as a button', k and k['mode'] == 'fail' and 'could not open' in k['t'] and 'Play through System default' in k['t'], k)
    pg.locator('#set .setw').screenshot(path=f'{OUT}/ak_fail.png')
    pg.wait_for_timeout(2500)
    ck('it never switches by itself', R(pg, "UI.sink") == 'zoomId' and len(OPENS(pg)) == 1, J(pg, "window.__nb"))
    R(pg, "nbSet(false);0"); pg.wait_for_timeout(500)
    ck('no page errors', not errs, errs)
    c.close(); b.close()
print(f'{N[1]}/{N[0]} passed'); sys.exit(1 if FAIL else 0)
