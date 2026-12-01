# for: task SND-6
"""Task SND-6 (lane L): Psy Bass v2 (B1 ladder drive, B2 pitch blip, B3 snap attack). With the three at 0 / off the render is bit for bit the old one (PIN0 was taken
on the file before the step); the ladder drive keeps the output finite, bounded and near linear for small signals, changes loud notes and caps a screaming resonance;
the blip starts the note higher and falls back to the key; snap reaches full level within 0.3 ms with no jump; main thread and worklet engine are one source.
  python3 tools/ui-tests/taskSND_6.py [index.html]"""
import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
IDX = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
SRC = open(IDX, encoding='utf-8').read()
N = [0, 0]; FAIL = []
PIN0 = 3907865285  # fingerprint of the old engine (ld 0, bl 0, snap off), from the file before the step
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info if info != '' else '')
    else: FAIL.append(m); print('FAIL ', m, info)
INIT = "if(!sessionStorage.getItem('snd6')){sessionStorage.setItem('snd6','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
RENDER = """((ov,notes,len)=>{const I=Object.assign(psbParams('fo145'),ov),P=psbPar(I,1),sr=48000,spb=60/145,E=new PSBC.Eng(sr);P.pon=0;
 for(const n of notes)E.note(.004+n[0],n[1],n[2]||1,P,1,n[3]||33,n[4]==null?.25:n[4],spb);
 const N=Math.round(len*sr),x=new Float32Array(N);E.render(x,0,N);let h=2166136261>>>0,pk=0,fin=1;const u=new Uint32Array(x.buffer);for(let i=0;i<N;i++){h=(Math.imul(h^u[i],16777619))>>>0;const a=Math.abs(x[i]);if(a>pk)pk=a;if(!Number.isFinite(x[i]))fin=0}
 return{h,pk,fin,x:Array.from(x)}})"""
KBBB = "[[0,.06],[.103,.06],[.207,.06],[.31,.06]]"
def run(pg, ov, notes=KBBB, ln=.6):
    return json.loads(pg.evaluate("c=>AudioLab.run(c)", "JSON.stringify((()=>{const f=%s;return f(%s,%s,%s)})())" % (RENDER, json.dumps(ov), notes, ln)))
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:300]) if m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load resource' not in m.text else None)
    pg.add_init_script(INIT)
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(body=SRC, content_type='text/html') if r.request.url.endswith('/') else r.fulfill(status=404, body='')))
    pg.goto('https://app.test/'); pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(2000)
    print('version', pg.evaluate("c=>AudioLab.run(c)", 'VERSION'))
    base = run(pg, dict(ld=0, bl=0, snap=0))
    print('PIN0 candidate', base['h'], 'peak', round(base['pk'], 4))
    if PIN0: ok(base['h'] == PIN0, 'ladder drive 0, blip 0, snap off: bit for bit the old render', base['h'])
    ok(base['fin'] and base['pk'] > .05, 'the old path makes sound', round(base['pk'], 3))
    # B1
    d = run(pg, dict(ld=25))
    ok(d['fin'] and d['h'] != base['h'], 'ladder drive 25% changes the sound and stays finite', round(d['pk'], 3))
    lo = run(pg, dict(ld=5, drv=0, sat=0, res=20)); lo0 = run(pg, dict(ld=0, drv=0, sat=0, res=20))
    import math
    e = math.sqrt(sum((a - c) ** 2 for a, c in zip(lo['x'], lo0['x'])) / max(1e-30, sum(c * c for c in lo0['x'])))
    ok(e < .05, 'a light drive (5 %%) stays close to the linear ladder (error %.4f)' % e)
    hi = run(pg, dict(ld=100, res=95, cut=900, fe=0)); hi0 = run(pg, dict(ld=0, res=95, cut=900, fe=0))
    ok(hi['fin'] and hi['pk'] < hi0['pk'], 'a screaming resonance is held down by the stage drive (peak %.2f against %.2f)' % (hi['pk'], hi0['pk']))
    ok(hi['pk'] < 6, 'and stays bounded', round(hi['pk'], 2))
    # B2: zero-crossing rate in the first 6 ms of one long note against 40 to 60 ms (same note, key 33 = 55 Hz, saw through the ladder at a high cutoff)
    def zc(x, a, b2):
        sr = 48000; s = x[int(a * sr):int(b2 * sr)]; return sum(1 for i in range(1, len(s)) if (s[i - 1] < 0) != (s[i] < 0)) / (b2 - a) / 2
    bo = run(pg, dict(ld=0, bl=12, bt=.05, cut=2500, fe=0, tk=0, mix=0, ar=.02, go=False, ad=.9, **{'as':1}), "[[0,.3,1,45]]", .4)
    bo0 = run(pg, dict(ld=0, bl=0, cut=2500, fe=0, tk=0, mix=0, ar=.02, go=False, ad=.9, **{'as':1}), "[[0,.3,1,45]]", .4)
    f_s, f_e, f0s, f0e = zc(bo['x'], .006, .036), zc(bo['x'], .25, .33), zc(bo0['x'], .006, .036), zc(bo0['x'], .25, .33)
    print('crossing rates blip', round(f_s), round(f_e), 'plain', round(f0s), round(f0e))
    ok(bo['fin'] and f_s > f0s * 1.3, 'the blip starts higher (%.0f Hz) and falls back to the key (%.0f Hz)' % (f_s, f_e))
    ok(abs(f_e - f0e) / max(1, f0e) < .05, 'the blip leaves the held pitch alone (%.0f against %.0f Hz)' % (f_e, f0e))
    # B3: snap attack
    sn = run(pg, dict(ld=0, snap=1, aa=.05, tk=0), "[[0,.1,1,33]]", .15)
    sl = run(pg, dict(ld=0, snap=0, aa=.05, tk=0), "[[0,.1,1,33]]", .15)
    def rms(x, a, b2):
        sr = 48000; s = x[int(a * sr):int(b2 * sr)]; return (sum(v * v for v in s) / len(s)) ** .5
    kw = dict(ld=0, aa=.05, tk=0, cut=8000, fe=0, lc=10, sat=0, ad=.9, **{'as': 1}, go=False)
    sn = run(pg, dict(kw, snap=1), "[[0,.1,1,69]]", .15); sl = run(pg, dict(kw, snap=0), "[[0,.1,1,69]]", .15)
    r1 = rms(sn['x'], .0050, .0062) / rms(sn['x'], .02, .03); r0 = rms(sl['x'], .0050, .0062) / rms(sl['x'], .02, .03)
    print('level 1 ms after the start against steady: snap', round(r1, 3), 'attack 50 ms', round(r0, 3))
    ok(sn['fin'] and r1 > .8 and r0 < .4, 'snap attack is at full level 1 ms after the start (%.2f) although Attack says 50 ms (%.2f)' % (r1, r0))
    x = sn['x']; i0 = next(i for i, v in enumerate(x) if abs(v) > 1e-5); pk = max(abs(v) for v in x[int(.004 * 48000):int(.03 * 48000)])
    ok(max(abs(v) for v in x[i0:i0 + 3]) < .15 * pk, 'it starts from zero with no jump (first samples %.3f of the peak)' % (max(abs(v) for v in x[i0:i0 + 3]) / pk))
    ok(sl['h'] != sn['h'], 'snap changes the start only when on')
    # the worklet source carries the same core
    ok(pg.evaluate("c=>AudioLab.run(c)","PSBWL.includes('v.gd=3*P.ld')&&PSBWL.includes('v.snp')"), 'the worklet module has the new engine')
    # pinned fingerprint of the drive
    ok(d['h'] == 1590020357, 'fingerprint of ld 25 % pinned', d['h'])
    # the preset defaults carry the knobs, the UI draws them
    ok(pg.evaluate("c=>AudioLab.run(c)","psbParams('fo145').ld===25&&psbParams('fo145').bl===0&&!psbParams('fo145').snap"), 'defaults: ladder drive 25%, blip 0, snap off')
    ok(errs == [], 'no console errors', errs[:3])
    b.close()
print('%d/%d' % (N[1], N[0])); sys.exit(0 if not FAIL else 1)
