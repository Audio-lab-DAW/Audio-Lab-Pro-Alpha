"""Task XT-EX3: device file format, checker, builder (docs/extensions-plan.md stage 2).
Fails when a device file is run instead of read, a runaway loop is accepted, limits are not held, formulas use eval, a newer format is accepted,
the builder does not make sound offline, or two offline builds differ.
  python3 tools/ui-tests/taskXT_EX3.py [index.html]"""
# for: task XT-EX3 (lane H)
import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
SRC = open(sys.argv[1] if len(sys.argv) > 1 else 'index.html', encoding='utf-8').read()
EX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../extension-lab/examples')
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info if info != '' else '')
    else: FAIL.append(m); print('FAIL ', m, info)
INIT = "if(!sessionStorage.getItem('ex3')){sessionStorage.setItem('ex3','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1,xtWsSeen:1,wsShow:false}))}"
load = lambda n: json.load(open(os.path.join(EX, n + '.audiolabdevice')))
RUNAWAY = {"format":"audiolab.device","formatVersion":1,"id":"user.runaway","name":"Runaway","params":[{"id":"boost","min":0,"max":400,"default":300}],
  "blocks":[{"id":"d","type":"delay","time":.12},{"id":"g","type":"gain","gain":"$boost / 100"}],"wires":[["in","d"],["d","g"],["g","d"],["g","out"]]}
NODELAY = {"format":"audiolab.device","formatVersion":1,"id":"user.nd","params":[],"blocks":[{"id":"a","type":"gain","gain":1},{"id":"b","type":"gain","gain":1}],"wires":[["in","a"],["a","b"],["b","a"],["b","out"]]}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1600, 'height': 1000}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.add_init_script(INIT)
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.split('?')[0].endswith('/') else r.fulfill(status=404, body='')))
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c); J = lambda c: json.loads(R('JSON.stringify(' + c + ')'))
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2500)
    ok(tuple(map(int, R('VERSION').split('.'))) >= (0, 670), 'version 0.670 or later', R('VERSION'))
    chk = lambda o: J('(()=>{const r=XT_HOOKS.devices.check(%s);return{e:r.errs,w:r.warns,np:r.d&&r.d.params.length,nb:r.d&&r.d.blocks.length}})()' % json.dumps(o))
    for n in ('echo', 'phone', 'chorus', 'sweep'):
        r = chk(load(n)); ok(not r['e'] and (not r['w'] or (n == 'echo' and len(r['w']) == 1 and '95%' in r['w'][0])), 'example %s reads clean (echo only notes its feedback cap)' % n, r['e'] or r['w'])
    r = chk(RUNAWAY); ok(not r['e'] and any('95%' in w for w in r['w']), 'a gain in a loop with a delay is capped at 95%', r['w'])
    r = chk(NODELAY); ok(any('no delay' in e for e in r['e']), 'a loop without a delay is refused', r['e'])
    r = chk(dict(load('echo'), formatVersion=2)); ok(any('newer' in e for e in r['e']), 'a newer format is refused')
    r = chk(dict(load('echo'), onLoad='window.__pwned=1', minApp='9.9')); ok(any('onLoad' in w for w in r['w']) and any('9.9' in e for e in r['e']) and J("typeof window.__pwned") == 'undefined', 'unknown keys ignored, minApp checked, nothing run')
    big = load('echo'); big['params'] = [{"id": "k%d" % i, "min": 0, "max": 1, "default": .5} for i in range(20)]
    r = chk(big); ok(r['np'] == 16 and any('16' in w for w in r['w']), 'at most 16 knobs', r['np'])
    big = load('echo'); big['blocks'] = [{"id": "b%d" % i, "type": "gain"} for i in range(30)]; r = chk(big); ok(any('24 blocks' in e for e in r['e']), 'at most 24 blocks')
    big = load('echo'); big['wires'] = [["in", "d"]] * 70; r = chk(big); ok(any('64 wires' in e for e in r['e']), 'at most 64 wires')
    dup = load('echo'); dup['params'].append(dict(dup['params'][0])); r = chk(dup); ok(any('Two knobs' in e for e in r['e']), 'a repeated knob id is refused')
    for bad in ('window.__pwned=1', 'alert(1)', 'constructor.constructor("1")()', '$nope * 2', 'sin(1,2)', '1 +', '(' * 60 + '1' + ')' * 60, 'a;b'):
        o = load('echo'); o['blocks'][0]['time'] = bad; r = chk(o)
        ok(r['e'] and J("typeof window.__pwned") == 'undefined', 'formula refused: %s' % bad[:24], r['e'][:1])
    ok(J("XT_HOOKS.devices.expr('db($a) + max($a, 2) * 3 % 4', ['a'])({a:-6})") > 0.4, 'a formula evaluates (db, max, operators)')
    ok(J("XT_HOOKS.devices.read('{nope').errs.length") == 1, 'broken JSON is explained, not thrown')
    code = R("xtDvLex.toString()+xtDvParse.toString()+xtDvExpr.toString()")
    ok('eval(' not in code and 'Function(' not in code, 'the formula code never calls eval or Function')
    # offline build: sound out, deterministic, bypass
    RENDER = """(async o=>{const r=XT_HOOKS.devices.check(o);if(r.errs.length)return {err:r.errs};const c=new OfflineAudioContext(2,44100,44100);
      const src=c.createBufferSource(),b=c.createBuffer(2,44100,44100);for(let ch=0;ch<2;ch++){const d=b.getChannelData(ch);for(let i=0;i<4410;i++)d[i]=Math.sin(i*.2)*.5*(1-i/4410)}src.buffer=b;
      const dv=XT_HOOKS.devices.build(c,r.d,XT_HOOKS.devices.vals(r.d));if(BYP)dv.bypass(true);src.connect(dv.in);dv.out.connect(c.destination);src.start();const out=await c.startRendering();
      const L=out.getChannelData(0);let pk=0,tail=0,sum=0;for(let i=0;i<L.length;i++){const a=Math.abs(L[i]);if(a>pk)pk=a;if(i>22050)tail=Math.max(tail,a);sum+=L[i]*(i%97+1)}return {pk,tail,sum,nan:L.some(x=>x!==x)}})(JSONX)"""
    rend = lambda o: RENDER.replace('BYP', 'false').replace('JSONX', json.dumps(o))
    for n in ('echo', 'chorus', 'sweep', 'phone'):
        o = load(n); a = pg.evaluate('c => AudioLab.run(c)', rend(o))
        a = a if isinstance(a, dict) else json.loads(a) if isinstance(a, str) else a
        c2 = pg.evaluate('c => AudioLab.run(c)', rend(o))
        ok(isinstance(a, dict) and a.get('pk', 0) > .01 and not a.get('nan'), 'offline build of %s makes sound' % n, a)
        ok(a == c2, 'two offline builds of %s are identical' % n)
    o = load('echo'); a = pg.evaluate('c => AudioLab.run(c)', rend(o))
    ok(a.get('tail', 0) > 0.001, 'the echo has a tail (feedback works)', a.get('tail'))
    rv = {"format":"audiolab.device","formatVersion":1,"id":"user.rv","params":[{"id":"s","min":.2,"max":3,"default":1}],"blocks":[{"id":"r","type":"reverb","size":"$s"}],"wires":[["in","r"],["r","out"]]}
    a = pg.evaluate('c => AudioLab.run(c)', rend(rv)); c2 = pg.evaluate('c => AudioLab.run(c)', rend(rv))
    ok(a.get('pk', 0) > .001 and a == c2, 'the reverb tail is seeded: two builds are identical', a)
    ok(not errs, 'no page errors', errs[:2])
    b.close()
print(N[1], '/', N[0]); sys.exit(0 if not FAIL else 1)
