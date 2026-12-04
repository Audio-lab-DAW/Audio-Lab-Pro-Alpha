#!/usr/bin/env python3
# for: task UF2
"""Task UF2 (lane U): one sizing rule for the track header controls and the mixer strips.
   Sweeps every track height (34 to 200 px) at the user's size (2194x1139 at 1.75x) and three interface sizes: the pan is the same control
   at every height, controls keep their width, a control once shown stays shown at every larger height, nothing is half cut; the mixer's
   pan and buttons stay inside the strips at its opening size. Screenshots dark and Light.
   python3 tools/ui-tests/taskUF_2.py [index.html] [out dir]"""
import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'
os.makedirs(OUT, exist_ok=True)
SRC = open(F, encoding='utf-8').read()
ARGS = ["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
FAIL = []; N = [0]
def ok(c, m, d=''):
    N[0] += 1; print(('ok   ' if c else 'FAIL ') + m + (('   ' + str(d)[:300]) if d != '' else ''), flush=True)
    if not c: FAIL.append(m)
INIT = "if(!sessionStorage.getItem('c1i')){sessionStorage.setItem('c1i','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
# per control of the first track header: 'in' (whole, inside the control area), 'out' (not shown), 'cut' (partly shown) and its width
MEAS = r"""()=>{const h=[...hdrin.querySelectorAll('.hdr')].find(h=>h.offsetParent&&h.querySelector('[data-a="arm"]'));if(!h)return null;const zw=h.querySelector('.zw'),hr=h.getBoundingClientRect(),zr=zw.getBoundingClientRect(),o={};
 const sel={vol:'[data-c^="hd:"]',pan:'.zw>.lfpw:not(.lfpf),.zw>.lfpf,.zw>.lfps',arm:'button[data-a="arm"]',edit:'button[data-a="edit"]',read:'button[data-a="read"]',write:'button[data-a="aar"]',lanes:'button[data-a="lanes"]'};
 for(const[k,s] of Object.entries(sel)){const all=[...h.querySelectorAll(s)].filter(e=>e.offsetParent&&e.getBoundingClientRect().width>1);if(!all.length){o[k]=['out',0,''];continue}
  const e=all[0],r=e.getBoundingClientRect(),B=Math.min(hr.bottom,zr.bottom)+.5,T=Math.max(hr.top,zr.top)-.5;
  const st=r.top>=T&&r.bottom<=B?'in':(r.top>=B||r.bottom<=T)?'out':'cut';o[k]=[st,Math.round(r.width),e.className.split(' ')[0]+(all.length>1?'+'+all.length:'')]}
 return o}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS)
    ctx = b.new_context(viewport={'width': 2194, 'height': 1139}, device_scale_factor=1.75); pg = ctx.new_page(); logs = []
    pg.on('console', lambda m: logs.append(m.type + ': ' + m.text[:200]) if m.type == 'error' and 'fetching the script' not in m.text else None)
    pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT)
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3500)
    pg.evaluate("()=>{for(const i of['splash','liteNote','wsScr','ws']){const s=document.getElementById(i);if(s)s.remove()}}")
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    ok(R("typeof UF_HOOKS.sizing")=='function', 'hook UF_HOOKS.sizing')
    ok(R("hczGet().pan")=='half', 'default pan style: half dial')
    def sweep(scale):
        R("UI.scale=%d;applyScale()" % scale); pg.wait_for_timeout(400); rows = []
        for th in list(range(34, 100, 1)) + [110, 130, 150, 170, 200]:
            R("V.th=%d;layoutRows();renderHeaders();dirty=true" % th); pg.wait_for_timeout(60)
            pg.evaluate("()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))")
            rows.append((R("V.th"), pg.evaluate(MEAS)))
        return rows
    for sc in (100, 75, 125):
        rows = [(t, m) for t, m in sweep(sc) if m]
        kinds = sorted({m['pan'][2] for t, m in rows if m['pan'][0] != 'out'})
        ok(kinds == ['lfpw'], '%d%%: the pan is the same half dial at every height (no slider, no large dial)' % sc, kinds)
        cut = [(t, k) for t, m in rows for k, v in m.items() if v[0] == 'cut']
        ok(not cut, '%d%%: no control is ever half cut' % sc, cut[:6])
        bad = []
        for k in ('vol', 'pan', 'arm', 'edit', 'read', 'write', 'lanes'):
            seen = False
            for t, m in rows:
                if m[k][0] == 'in': seen = True
                elif seen: bad.append((k, t))
        ok(not bad, '%d%%: a control once shown stays shown at every larger height' % sc, bad[:6])
        st = [(t, m) for t, m in rows if t >= 46]
        ws = {k: sorted({m[k][1] for t, m in st if m[k][0] == 'in'}) for k in ('vol', 'pan')}
        ok(all(len(v) == 1 for v in ws.values()), '%d%%: volume and pan keep one width from 46 px up' % sc, ws)
        first = {k: next((t for t, m in rows if m[k][0] == 'in'), None) for k in ('vol', 'pan', 'arm', 'edit', 'read', 'lanes')}
        ok(first['vol'] == 34 and first['pan'] == 34 and first['edit'] == 34, '%d%%: volume, pan and edit at the smallest height' % sc, first)
        ok(first['read'] is not None and first['read'] <= 70, '%d%%: the second row (R, write, lanes) by 70 px' % sc, first)
    R("UI.scale=100;applyScale()"); pg.wait_for_timeout(300)
    # the pan's value no longer runs over the next button; it shows while hovered
    R("V.th=80;layoutRows();renderHeaders();dirty=true"); pg.wait_for_timeout(300)
    ov = R("(()=>{const h=[...hdrin.querySelectorAll('.hdr')].find(h=>h.offsetParent&&h.querySelector('[data-a=\"arm\"]'));const o=h.querySelector('.lfpw .hpd output'),a=h.querySelector('[data-a=\"arm\"]');const r=o.getBoundingClientRect(),q=a.getBoundingClientRect();return getComputedStyle(o).display==='none'||r.right<=q.left+.5||r.width===0})()")
    ok(ov, 'the pan value does not overlap the record button')
    hb = R("(()=>{const e=[...document.querySelectorAll('#hdrin .hdr .zw>.lfpw:not(.lfpf)')].find(e=>e.offsetParent&&e.getBoundingClientRect().width>1);const r=e.getBoundingClientRect(),z=ZOOM||1;return [(r.x+r.width/2)*z,(r.y+r.height/2)*z]})()")
    pg.mouse.move(hb[0], hb[1]); pg.wait_for_timeout(250)
    ok(R("getComputedStyle(document.querySelector('#hdrin .hdr .lfpw:hover .hpd output')||document.body).display")!='none', 'hovering the pan shows its value')
    pg.mouse.move(1500, 900)
    for th, nm in ((34, 'min'), (60, 'one_row'), (88, 'two_rows'), (160, 'tall')):
        R("V.th=%d;layoutRows();renderHeaders();dirty=true" % th); pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(OUT, 'uf2_dark_%s.png' % nm), clip={'x': 0, 'y': 0, 'width': 700, 'height': 640})
    # the mixer at its opening size: pan, M, S and record inside every strip
    R("openMixer()"); pg.wait_for_timeout(1500)
    MX = r"""()=>{const w=document.getElementById('mixWin');let bad=[];for(const mx of w.querySelectorAll('.mx[data-id]:not(.master)')){const r=mx.getBoundingClientRect();if(!r.width)continue;
      for(const s of ['.mxp','.mxb']){const e=mx.querySelector(s);if(!e)continue;const q=e.getBoundingClientRect();if(q.bottom>r.bottom+1)bad.push(mx.dataset.id+s+':'+Math.round(q.bottom-r.bottom))}}return bad}"""
    bad = pg.evaluate(MX); ok(not bad, 'mixer at its opening size: pan and buttons inside every strip', bad[:5])
    bb = R("(()=>{const r=document.getElementById('mixWin').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
    pg.screenshot(path=os.path.join(OUT, 'uf2_dark_mixer.png'), clip={'x': bb[0], 'y': bb[1], 'width': min(900, bb[2]), 'height': bb[3]})
    R("(()=>{const w=document.getElementById('mixWin');w.style.height='780px';mxFit()})()"); pg.wait_for_timeout(900)
    ok(not pg.evaluate(MX) and R("!document.getElementById('mixWin').classList.contains('ufmxt')"), 'a taller mixer gets its picture and full fader back')
    R("(()=>{const w=document.getElementById('mixWin');w.style.height='';mxFit()})()"); pg.wait_for_timeout(600)
    try:
        R("(()=>{const L=TM_HOOKS.list().find(x=>x.modes.includes('light'));lfTmPick(L.id,'light')})()"); pg.wait_for_timeout(900)
    except Exception as e: ok(False, 'light theme', e)
    ok(R("TM_HOOKS.mode()") == 'light', 'light theme on')
    bb = R("(()=>{const r=document.getElementById('mixWin').getBoundingClientRect();return [r.x,r.y,r.width,r.height]})()")
    pg.screenshot(path=os.path.join(OUT, 'uf2_light_mixer.png'), clip={'x': bb[0], 'y': bb[1], 'width': min(900, bb[2]), 'height': bb[3]})
    R("document.getElementById('mixWin').hidden=true")
    for th, nm in ((34, 'min'), (60, 'one_row'), (88, 'two_rows'), (160, 'tall')):
        R("V.th=%d;layoutRows();renderHeaders();dirty=true" % th); pg.wait_for_timeout(400)
        pg.screenshot(path=os.path.join(OUT, 'uf2_light_%s.png' % nm), clip={'x': 0, 'y': 0, 'width': 700, 'height': 640})
    ok(not [l for l in logs if 'pageerror' in l], 'no page errors', logs[:3])
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL))); sys.exit(1 if FAIL else 0)
