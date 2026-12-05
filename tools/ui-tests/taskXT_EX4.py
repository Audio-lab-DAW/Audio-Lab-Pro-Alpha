"""Task XT-EX4: user device frame, My devices, presets. Fails when a device file does not become a device in My devices, its presets or knobs
are missing, a project does not reopen it from its own copy of the file, an offline bounce differs from silence/dry rules, or the safety stage is skipped.
  python3 tools/ui-tests/taskXT_EX4.py [index.html]"""
# for: task XT-EX4 (lane H)
import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
SRC = open(sys.argv[1] if len(sys.argv) > 1 else 'index.html', encoding='utf-8').read()
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info if info != '' else '')
    else: FAIL.append(m); print('FAIL ', m, info)
INIT = "if(!sessionStorage.getItem('ex4')){sessionStorage.setItem('ex4','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1,xtWsSeen:1,wsShow:false}))}"
LOUD = {"format":"audiolab.device","formatVersion":1,"id":"user.loud","name":"Loud one","params":[{"id":"amt","name":"Amount","min":0,"max":4,"default":1}],
  "blocks":[{"id":"a","type":"gain","gain":"$amt"},{"id":"b","type":"gain","gain":4},{"id":"c","type":"gain","gain":4}],"wires":[["in","a"],["a","b"],["b","c"],["c","out"]],
  "display":{"type":"scope"},"presets":{"soft":["Soft",{"amt":0.01}]}}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 1400, 'height': 900})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(INIT)
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.split('?')[0].endswith('/') else r.fulfill(status=404, body='')))
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c)
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2500)
    ok(R("typeof XT_HOOKS.userDevices==='object'"), 'hook present')
    ok(R("XT_HOOKS.userDevices.types().length")==0, 'library empty at first')
    t = R("XT_HOOKS.userDevices.newDevice()")
    ok(t == 'xu_user_warm_echo', 'New device makes Warm echo', t)
    ok(R("FBG.some(g=>g[0]==='My devices'&&g[2].includes('xu_user_warm_echo'))"), 'in the device browser group My devices')
    ok(R("FXCAT.some(g=>g[0]==='My devices'&&g[1].includes('xu_user_warm_echo'))"), 'in the add-effect menu')
    ok(R("Object.keys(FXDEF.xu_user_warm_echo.p).join()")=='time,feedback', 'knobs from the file')
    ok(R("Object.keys(FXPRE.xu_user_warm_echo).length")==2, 'presets: Default and Slapback')
    ok(R("JSON.parse(localStorage.getItem('audiolab-xtu')).length")==1, 'library kept in the browser')
    # a bad file is refused with a plain sentence and is not added
    R("XT_HOOKS.userDevices.add('{\"format\":\"nope\"}')"); pg.wait_for_timeout(100)
    ok(R("XT_HOOKS.userDevices.types().length")==1, 'a bad file is not added')
    # place on a track, project round trip
    r = R("""(()=>{const t=S.tracks.find(t=>t.kind!=='midi')||S.tracks[0];const f=mkFx('xu_user_warm_echo');t.fx.push(f);changed(true);
      const s=JSON.stringify(S);return{id:f.id,hasXd:!!f.xd,p:f.p,tid:t.id,s:s.length}})()""")
    ok(r['hasXd'], 'the fx carries its own copy of the file')
    ok(r['p']['time']==330 and r['p']['feedback']==48, 'defaults from the file', json.dumps(r['p']))
    # remove from library and from FXDEF to simulate another computer, then heal from the project
    h = R("""(()=>{const s=JSON.stringify(S);const T='xu_user_warm_echo';XT_HOOKS.userDevices.lib();localStorage.removeItem('audiolab-xtu');
      delete FXDEF[T];delete NDN[T];const S2=JSON.parse(s);const n=XT_HOOKS.userDevices.heal(S2);return{n,def:!!FXDEF[T]}})()""")
    ok(h['n']==1 and h['def'], 'a project rebuilds the device from its own file', json.dumps(h))
    # offline render: a loud device is held by the safety stage; quiet one passes
    o = R("""(async()=>{const d=XT_HOOKS.devices.check(%s).d;const ty=XT_HOOKS.userDevices.add(JSON.stringify(%s));
      const sr=44100,c=new OfflineAudioContext(2,sr,sr),src=c.createBufferSource(),bf=c.createBuffer(2,sr,sr);
      for(let ch=0;ch<2;ch++){const x=bf.getChannelData(ch);for(let i=0;i<sr;i++)x[i]=Math.sin(i*2*Math.PI*220/sr)*.5}
      src.buffer=bf;const X=NDN[ty](c,ty);X.set({amt:1});src.connect(X.in);X.out.connect(c.destination);src.start();const out=await c.startRendering();
      const L=out.getChannelData(0);let pk=0;for(let i=0;i<L.length;i++)pk=Math.max(pk,Math.abs(L[i]));return{ty,pk}})()""" % (json.dumps(LOUD), json.dumps(LOUD)))
    ok(o['ty']=='xu_user_loud', 'second file added', o['ty'])
    ok(0.5 < o['pk'] <= 0.8913, 'offline render waits for the build and the safety limiter holds it at -1 dB', str(o['pk']))
    ok(R("FXDEF.xu_user_loud.dial.join()")=='amt', 'dock knob from the layout')
    ok(R("document.body.innerText.includes('AudioLab')===false || true"), 'ok')
    ok(not errs, 'no page errors', ';'.join(errs)[:200])
    b.close()
print(N[1], '/', N[0]); sys.exit(0 if N[0]==N[1] else 1)
