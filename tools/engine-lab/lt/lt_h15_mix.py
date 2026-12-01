"""task LT H15 A: the mixer's cost while the song plays (idle view, no scroll). Runs the song with the mixer closed, then open,
6 s each, and prints the performance report's parts (ms a frame) plus the top self-time functions with the mixer open.
Measured in the cloud (software GPU): the shape, not the Mac's numbers.
  python3 tools/engine-lab/lt/lt_h15_mix.py [index.html] [--w 1920 --h 1080] [--js '...']"""
import sys, os, json, time, collections, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'test-songs'))
from alsong import alsong
from playwright.sync_api import sync_playwright
ap = argparse.ArgumentParser(); ap.add_argument('index', nargs='?', default='index.html'); ap.add_argument('--w', type=int, default=1920); ap.add_argument('--h', type=int, default=1080)
ap.add_argument('--js', default=''); ap.add_argument('--secs', type=float, default=6); ap.add_argument('--wait', type=float, default=2.5)
a = ap.parse_args(); src = open(a.index, encoding='utf-8').read()
def handle(route):
    u = route.request.url
    if u.endswith('/') or u.endswith('index.html'): route.fulfill(body=src, content_type='text/html')
    else: route.fulfill(status=404, body='')
PARTS = "(()=>{const s=new Float64Array(9);let n=0,js=0,rn=0;const t0=performance.now()-%d;for(let k=0;k<LTP_N;k++){if(!LTP.T[k]||LTP.T[k]<t0)continue;n++;js+=LTP.J[k];rn+=LTP.R[k];for(let c=0;c<9;c++)s[c]+=LTP.P[k*9+c]}const o={frames:n,scripts:+(js/n).toFixed(3),style_paint:+(rn/n).toFixed(3)};LTP_C.forEach((c,i)=>o[c]=+(s[i]/n).toFixed(3));o.elements=document.getElementsByTagName('*').length;o.canvases=document.getElementsByTagName('canvas').length;return JSON.stringify(o)})()"
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    ctx = br.new_context(viewport={'width': a.w, 'height': a.h})
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.route('https://app.test/**', alsong(handle)); pg.goto('https://app.test/')
    pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(3000)
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c)
    print(R("(()=>{for(const m of document.querySelectorAll('.modal,#ws,#wsStart'))if(!m.hidden&&m.id!=='set')m.hidden=true;return VERSION+' '+S.tracks.length+' tracks'})()"))
    if a.js: print('js', R(a.js))
    R("try{ensureCtx();ctx.resume();if(!play.on)start()}catch(e){};0"); pg.wait_for_timeout(2500)

    pg.wait_for_timeout(int(a.secs * 1000)); print('closed', R(PARTS % (a.secs * 1000)))
    R("openMixer();0"); pg.wait_for_timeout(int(a.wait * 1000))
    cdp = ctx.new_cdp_session(pg); cdp.send('Profiler.enable'); cdp.send('Profiler.setSamplingInterval', {'interval': 100}); cdp.send('Profiler.start')
    trace = []; done = {'v': False}
    cdp.on('Tracing.dataCollected', lambda e: trace.extend(e['value'])); cdp.on('Tracing.tracingComplete', lambda e: done.__setitem__('v', True))
    cdp.send('Tracing.start', {'traceConfig': {'includedCategories': ['devtools.timeline', 'disabled-by-default-devtools.timeline', 'disabled-by-default-devtools.timeline.stack', 'disabled-by-default-devtools.timeline.invalidationTracking', 'blink']}, 'transferMode': 'ReportEvents'})
    pg.wait_for_timeout(int(a.secs * 1000)); prof = cdp.send('Profiler.stop')['profile']; cdp.send('Tracing.end')
    for _ in range(300):
        if done['v']: break
        time.sleep(.1)
    print('open  ', R(PARTS % (a.secs * 1000))); print('ltmx', R("typeof LTMX==='object'?JSON.stringify(LTMX)+' strips '+MXV.length+' view '+(UI.mxView||'wave')+' vis '+MXV.filter(c=>CVIS.get(c)!==false).length:'-'"))
    R("try{stop()}catch(e){};0"); br.close()
print('errors', errs[:3])
mt = None
for e in trace:
    if e.get('name') == 'thread_name' and e.get('args', {}).get('name') == 'CrRendererMain': mt = (e['pid'], e['tid'])
agg = collections.Counter(); fr = 0; fc = collections.Counter(); ft = collections.Counter(); ic = collections.Counter()
for e in trace:
    if mt and (e.get('pid'), e.get('tid')) != mt: continue
    n = e.get('name')
    if n == 'FireAnimationFrame': fr += 1
    if e.get('ph') == 'X' and n in ('UpdateLayoutTree', 'Layout', 'Paint', 'PrePaint', 'Layerize', 'Commit', 'PaintArtifactCompositor::Update', 'FireAnimationFrame', 'HitTest'): agg[n] += e.get('dur', 0) / 1000
    if n in ('Layout', 'UpdateLayoutTree') and e.get('ph') == 'X':
        ar = e.get('args', {}); st = (ar.get('beginData') or {}).get('stackTrace') or ar.get('stackTrace') or (ar.get('data') or {}).get('stackTrace')
        if st: k = n + ' ' + ' < '.join('%s:%s' % (f.get('functionName') or '?', f.get('lineNumber')) for f in st[:3]); fc[k] += 1; ft[k] += e.get('dur', 0) / 1000
    if n in ('StyleRecalcInvalidationTracking', 'LayoutInvalidationTracking'):
        d = e.get('args', {}).get('data') or {}; st = d.get('stackTrace') or []
        ic[str(d.get('nodeName') or '')[:30] + ' ' + str(d.get('reason') or '')[:24] + ' @ ' + ' < '.join('%s:%s' % (f.get('functionName') or '?', f.get('lineNumber')) for f in st[:2])] += 1
print('main thread per frame (mixer open, %d frames):' % fr, ', '.join('%s %.2f' % (k, v / max(1, fr)) for k, v in agg.most_common()))
print('forced style/layout (count, ms):')
for k, v in ft.most_common(12): print('  %4d %7.1f  %s' % (fc[k], v, k[:140]))
print('style/layout dirtied (count):')
for k, v in ic.most_common(14): print('  %5d  %s' % (v, k[:150]))
nodes = {n['id']: n for n in prof['nodes']}; self_t = collections.Counter()
dt = prof['timeDeltas']; smp = prof['samples']
for i, s in enumerate(smp):
    n = nodes[s]; cf = n['callFrame']; self_t['%s:%d' % (cf['functionName'] or '(anon)', cf['lineNumber'] + 1)] += dt[i] / 1000
par = {}
for n in prof['nodes']:
    for c in n.get('children', []): par[c] = n['id']
nm = lambda i: '%s:%d' % (nodes[i]['callFrame']['functionName'] or '(anon)', nodes[i]['callFrame']['lineNumber'] + 1)
via = collections.Counter()
for i, s in enumerate(smp):
    k = nm(s)
    if k.split(':')[0] in ('querySelectorAll', 'getClientRects', 'querySelector', 'getBoundingClientRect', 'ltOP', 'ingComp', 'getAttribute', 'getComputedStyle'):
        ch = []; x = par.get(s)
        while x is not None and len(ch) < 3: ch.append(nm(x)); x = par.get(x)
        via[k.split(':')[0] + ' < ' + ' < '.join(ch)] += dt[i] / 1000
print('who calls the DOM reads (ms):')
for k, v in via.most_common(16): print('  %7.1f  %s' % (v, k))
tot = sum(self_t.values()); print('top self (ms over %.0f ms):' % tot)
for k, v in self_t.most_common(32):
    if k.startswith('(program)') or k.startswith('(idle)'): continue
    print('  %-40s %7.1f' % (k, v))
