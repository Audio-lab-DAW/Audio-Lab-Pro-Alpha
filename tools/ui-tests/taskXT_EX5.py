"""Task XT-EX5: safety stage for user devices. Fails when broken numbers or over-ceiling sound get through, quiet sound is changed,
the start-up fade or the auto-mute / hold is missing, or the test run gives no plain verdict.
  python3 tools/ui-tests/taskXT_EX5.py [index.html]"""
# for: task XT-EX5 (lane H)
import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
SRC = open(sys.argv[1] if len(sys.argv) > 1 else 'index.html', encoding='utf-8').read()
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info if info != '' else '')
    else: FAIL.append(m); print('FAIL ', m, info)
INIT = "if(!sessionStorage.getItem('ex5')){sessionStorage.setItem('ex5','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1,xtWsSeen:1,wsShow:false}))}"
PASS = {"format":"audiolab.device","formatVersion":1,"id":"user.pass","params":[],"blocks":[{"id":"g","type":"gain","gain":1}],"wires":[["in","g"],["g","out"]]}
LOUD = {"format":"audiolab.device","formatVersion":1,"id":"user.loud","params":[],"blocks":[{"id":"a","type":"gain","gain":4},{"id":"b","type":"gain","gain":4},{"id":"c","type":"gain","gain":4}],"wires":[["in","a"],["a","b"],["b","c"],["c","out"]]}
DEAD = {"format":"audiolab.device","formatVersion":1,"id":"user.dead","params":[],"blocks":[{"id":"g","type":"gain","gain":0}],"wires":[["in","g"],["g","out"]]}
# source kinds: dc .5, sine A, nan holes, A sine for 3 s
RUN = """(async (o,kind,amp,secs)=>{const r=XT_HOOKS.devices.check(o);const sr=44100,c=new OfflineAudioContext(2,Math.ceil(sr*secs),sr);
 const src=c.createBufferSource(),b=c.createBuffer(2,Math.ceil(sr*secs),sr);for(let ch=0;ch<2;ch++){const d=b.getChannelData(ch);for(let i=0;i<d.length;i++){d[i]=kind==='dc'?.5:Math.sin(i*2*Math.PI*220/sr)*amp;if(kind==='nan'&&i%500===7)d[i]=NaN;if(kind==='nan'&&i%500===9)d[i]=Infinity}}
 src.buffer=b;const dv=await XT_HOOKS.devices.buildSafe(c,r.d);if(!dv.ok)return {no:dv.why};src.connect(dv.in);dv.out.connect(c.destination);src.start();const out=await c.startRendering();
 const L=out.getChannelData(0),R=out.getChannelData(1);let pk=0,bad=0,sum=0;const seg=[];for(let i=0;i<L.length;i++){const a=L[i];if(!(a>-1e9&&a<1e9)||!isFinite(R[i]))bad++;else{pk=Math.max(pk,Math.abs(a),Math.abs(R[i]))}sum+=a*(i%97+1)}
 for(let s=0;s<secs*10;s++){let m=0;for(let i=s*4410;i<(s+1)*4410&&i<L.length;i++)m=Math.max(m,Math.abs(L[i]));seg.push(Math.round(m*1000)/1000)}
 return {pk,bad,sum,seg,first:L[0],at20:L[Math.round(.02*sr)],L1000:Array.from(L.slice(5000,5010)),inSame:Array.from(b.getChannelData(0).slice(5000,5010))}})(@O,@K,@A,@S)"""
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1600, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.add_init_script(INIT)
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.split('?')[0].endswith('/') else r.fulfill(status=404, body='')))
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c)
    run = lambda o, kind, amp, secs: R(RUN.replace('@O', json.dumps(o)).replace('@K', json.dumps(kind)).replace('@A', str(amp)).replace('@S', str(secs)))
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2500)
    ok(tuple(map(int, R('VERSION').split('.'))) >= (0, 677), 'version 0.677 or later', R('VERSION'))
    ok(R("JSON.stringify(XT_SG)") .count('"CEIL_DB":-1') == 1, 'the safety values are fixed (ceiling -1 dB)')
    ok(R("Object.isFrozen(XT_SG)") in (True, 'true'), 'the safety values are frozen')
    a = run(PASS, 'sine', .3, 1)
    ok(not a.get('no') and a['inSame'] == a['L1000'], 'quiet sound passes bit for bit', a.get('no') or '')
    a = run(PASS, 'dc', 0, 1)
    ok(abs(a['first']) < .01 and abs(a['at20'] - .5) < 1e-6, 'start-up fade: first sample near zero, full level after 20 ms', (a['first'], a['at20']))
    a = run(PASS, 'sine', 2, 1)
    ok(.85 < a['pk'] <= .89126, 'a +6 dB sound is limited to the -1 dB ceiling', a['pk'])
    ok(min(a['seg']) > .5, 'a +6 dB sound is limited, not muted', a['seg'])
    a = run(PASS, 'sine', 8, 4)
    ok(a['pk'] <= .89126 and a['seg'][0] > .5 and a['seg'][3] < .001 and a['seg'][10] < .001, 'a +18 dB sound is muted after the first 100 ms and stays quiet for a while', a['seg'][:20])
    ok(max(a['seg'][25:]) < .001, 'three auto-mutes in 10 s hold the device muted (watchdog)', a['seg'][25:])
    a = run(PASS, 'nan', .3, 1)
    ok(a['bad'] == 0 and 0 < a['pk'] <= .3, 'NaN and infinity become silence, the rest passes', (a['bad'], a['pk']))
    a1 = run(LOUD, 'sine', .3, 2); a2 = run(LOUD, 'sine', .3, 2)
    ok(a1['pk'] <= .89126 and a1['sum'] == a2['sum'], 'a very loud device is held under the ceiling and renders the same twice', a1['pk'])
    T = lambda o: json.loads(R("XT_HOOKS.devices.test(XT_HOOKS.devices.check(%s).d).then(r=>JSON.stringify(r))" % json.dumps(o)))
    t = T(PASS); ok(t['level'] == 'ok' and t['ok'], 'test run: a plain device passes', t['sentence'])
    t = T(LOUD); ok(t['level'] in ('muted', 'loud') and 'safety' in t['sentence'], 'test run: a very loud device is named in plain words', t['sentence'])
    t = T(DEAD); ok(t['level'] == 'silent', 'test run: a silent device is named', t['sentence'])
    t = T(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../extension-lab/examples/echo.audiolabdevice')))); ok(t['ok'], 'test run: the echo example passes', t['sentence'])
    # live: loud sound gets muted and the stat arrives
    live = R("""(async()=>{const c=new AudioContext(),r=XT_HOOKS.devices.check(%s);let st=null;const dv=await XT_HOOKS.devices.buildSafe(c,r.d,null,s=>{st=Object.assign({},s)});
      const o=c.createOscillator(),g=c.createGain();g.gain.value=8;o.frequency.value=220;o.connect(g);g.connect(dv.in);dv.out.connect(c.destination);o.start();await new Promise(r=>setTimeout(r,900));
      const res={ok:dv.ok,st};o.stop();dv.dispose();c.close();return JSON.stringify(res)})()""" % json.dumps(PASS))
    live = json.loads(live); ok(live['ok'] and live['st'] and live['st']['trips'] >= 1 and live['st']['muted'], 'live: a loud sound trips the auto-mute and the stage reports it', live['st'])
    ok(not errs, 'no page errors', errs[:2])
    b.close()
print(N[1], '/', N[0]); sys.exit(0 if not FAIL else 1)
