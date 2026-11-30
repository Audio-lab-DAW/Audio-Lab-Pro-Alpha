"""task LT H15: the arrangement scroll/zoom bench at the user's window (3840x2160 CSS px at 1x).
Runs task GV's gvMeasure() in Chromium with a CPU profile and a trace, prints GV's report, the top self-time functions
inside the frame loop and the main thread's own work per frame (style, layout, paint, commit, raster on the main thread).
Measured in the cloud (software GPU): the shape, not the Mac's numbers.
  python3 tools/engine-lab/lt/lt_h15_bench.py [index.html] [--play] [--mixer] [--w 3840 --h 2160]"""
import sys, os, json, time, collections, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'test-songs'))
from alsong import alsong
from playwright.sync_api import sync_playwright
ap = argparse.ArgumentParser(); ap.add_argument('index', nargs='?', default='index.html'); ap.add_argument('--play', action='store_true'); ap.add_argument('--mixer', action='store_true')
ap.add_argument('--w', type=int, default=3840); ap.add_argument('--h', type=int, default=2160); ap.add_argument('--dpr', type=float, default=1); ap.add_argument('--secs', default='4,3,3'); ap.add_argument('--gpu', action='store_true')
ap.add_argument('--js', default='', help='JS run before measuring (switches)'); ap.add_argument('--prof', action='store_true')
a = ap.parse_args()
src = open(a.index, encoding='utf-8').read()
def handle(route):
    u = route.request.url
    if u.endswith('/') or u.endswith('index.html'): route.fulfill(body=src, content_type='text/html')
    else: route.fulfill(status=404, body='')
with sync_playwright() as pw:
    args = ['--autoplay-policy=no-user-gesture-required', '--disable-gpu-vsync', '--disable-frame-rate-limit']
    if a.gpu: args += ['--enable-gpu-rasterization', '--ignore-gpu-blocklist']
    br = pw.chromium.launch(args=args)
    ctx = br.new_context(viewport={'width': a.w, 'height': a.h}, device_scale_factor=a.dpr)
    pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.route('https://app.test/**', alsong(handle)); pg.goto('https://app.test/')
    pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(3000)
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c)
    info = R("""(()=>{try{for(const m of document.querySelectorAll('.modal,#ws,#wsStart'))if(!m.hidden&&m.id!=='set')m.hidden=true}catch(e){}
      if(!S.tracks.some(t=>t.clips.length)&&typeof loadDemo==='function')try{loadDemo()}catch(e){}
      return {v:VERSION,tracks:S.tracks.length,clips:S.tracks.reduce((a,t)=>a+t.clips.length,0),notes:S.tracks.reduce((a,t)=>a+t.clips.reduce((b,c)=>b+(c.notes?c.notes.length:0),0),0),arr:arr.width+'x'+arr.height,gpu:typeof uvGpu==='function'?uvGpu():null,uvOn:UVT.on,glass:GLE.on?GLE.lv:'off'}})()""")
    print('setup', json.dumps(info))
    if a.js: print('js', R(a.js))
    if a.mixer: print('mixer', R("(()=>{try{if(typeof toggleMixer==='function')toggleMixer(true);else document.querySelector('#mixBtn,[data-act=mixer]')?.click()}catch(e){return String(e)}return !!document.querySelector('#mixer:not([hidden]),#mx:not([hidden])')})()"))
    if a.play: R("try{if(!play.on)start()}catch(e){};0"); pg.wait_for_timeout(800)
    cdp = ctx.new_cdp_session(pg)
    if a.prof:
        cdp.send('Profiler.enable'); cdp.send('Profiler.setSamplingInterval', {'interval': 200}); cdp.send('Profiler.start')
    trace = []
    cdp.on('Tracing.dataCollected', lambda e: trace.extend(e['value']))
    done = {'v': False}; cdp.on('Tracing.tracingComplete', lambda e: done.__setitem__('v', True))
    cdp.send('Tracing.start', {'traceConfig': {'includedCategories': ['devtools.timeline', 'disabled-by-default-devtools.timeline', 'disabled-by-default-devtools.timeline.stack', 'disabled-by-default-devtools.timeline.invalidationTracking', 'blink', 'cc', 'gpu', 'viz', 'v8']}, 'transferMode': 'ReportEvents'})
    secs = [float(x) for x in a.secs.split(',')]
    t0 = time.time()
    R("window.__gvt=null;gvMeasure({secs:%s}).then(t=>window.__gvt=t);0" % json.dumps(secs)); pg.wait_for_function('()=>window.__gvt', timeout=120000, polling=500); rep = pg.evaluate('()=>window.__gvt')
    cdp.send('Tracing.end')
    for _ in range(200):
        if done['v']: break
        time.sleep(.1)
    prof = cdp.send('Profiler.stop')['profile'] if a.prof else None
    if a.play: R("try{stop()}catch(e){};0")
    extra = R("({uv:UVT.n,why:UVT.why,px:UVT.px,gle:GLE.g&&GLE.g.stats?JSON.stringify(GLE.g.stats).slice(0,300):null})")
    br.close()
print(rep); print('uv', json.dumps(extra)); print('errors', errs[:5])
# main-thread breakdown from the trace, by event name (renderer main thread only)
mt = None
for e in trace:
    if e.get('name') == 'thread_name' and e.get('args', {}).get('name') == 'CrRendererMain': mt = (e['pid'], e['tid'])
agg = collections.Counter(); cnt = collections.Counter(); frames = 0
for e in trace:
    if mt and (e.get('pid'), e.get('tid')) != mt: continue
    if e.get('ph') == 'X' and e.get('dur') is not None:
        n = e['name']
        if n in ('UpdateLayoutTree', 'Layout', 'Paint', 'PrePaint', 'Layerize', 'UpdateLayer', 'Commit', 'CompositeLayers', 'ScheduleStyleRecalculation', 'RecalculateStyles', 'FireAnimationFrame', 'HitTest', 'ParseHTML', 'MajorGC', 'MinorGC', 'V8.GC_SCAVENGER', 'GPUTask', 'RasterTask', 'ProxyMain::BeginMainFrame', 'ThreadProxy::BeginMainFrame', 'PaintArtifactCompositor::Update', 'LocalFrameView::RunPaintLifecyclePhase', 'LocalFrameView::RunPrePaintLifecyclePhase', 'Document::UpdateStyleAndLayout', 'LocalFrameView::UpdateLifecyclePhasesInternal', 'Canvas2DLayerBridge::FlushRecording', 'CanvasResourceProvider::FlushCanvas', 'BlinkGC.AtomicPhase'):
            agg[n] += e['dur'] / 1000; cnt[n] += 1
        if n == 'FireAnimationFrame': frames += 1
print('main thread (ms total over the run; frames %d):' % frames)
for n, v in agg.most_common(25): print('  %-55s %8.1f ms  n=%d  %.3f ms/frame' % (n, v, cnt[n], v / max(1, frames)))
if prof:
    nodes = {n['id']: n for n in prof['nodes']}; self_t = collections.Counter()
    ts = prof['timeDeltas']; samples = prof['samples']
    for i, s in enumerate(samples):
        dt = ts[i + 1] if i + 1 < len(ts) else 0
        n = nodes[s]; cf = n['callFrame']; self_t[(cf['functionName'] or '(anon)') + ':' + str(cf['lineNumber'] + 1)] += dt / 1000
    tot = sum(self_t.values())
    print('top self time (ms, of %.0f):' % tot)
    for k, v in self_t.most_common(30): print('  %-50s %8.1f' % (k, v))
if prof:
    par = {}
    for n in prof['nodes']:
        for c in n.get('children', []): par[c] = n['id']
    inc = collections.Counter()
    for i, s in enumerate(samples):
        dt = ts[i + 1] if i + 1 < len(ts) else 0; seen = set(); k = s
        while k is not None:
            cf = nodes[k]['callFrame']; nm = (cf['functionName'] or '(anon)') + ':' + str(cf['lineNumber'] + 1)
            if nm not in seen: seen.add(nm); inc[nm] += dt / 1000
            k = par.get(k)
    print('top inclusive (ms):')
    for k, v in inc.most_common(45): print('  %-50s %8.1f' % (k, v))
if prof:
    def under(target, depth=1, top=30):
        cc = collections.Counter()
        for i, s in enumerate(samples):
            dt = ts[i + 1] if i + 1 < len(ts) else 0; chain = []; k = s
            while k is not None:
                cf = nodes[k]['callFrame']; chain.append((cf['functionName'] or '(anon)') + ':' + str(cf['lineNumber'] + 1)); k = par.get(k)
            chain.reverse(); chain = [c for c in chain if not c.startswith('g:27173') and not c.startswith('w:')]
            if target in chain:
                j = len(chain) - 1 - chain[::-1].index(target)
                cc[' > '.join(chain[j + 1:j + 1 + depth]) or '(self)'] += dt / 1000
        print('under', target)
        for k, v in cc.most_common(top): print('  %-90s %8.1f' % (k[:90], v))
    for t in os.environ.get('UNDER', 'frame0:33761').split(','): under(t)
# forced style and layout inside scripts: who asks (the first frame of the JS stack the trace records)
fc = collections.Counter(); ft = collections.Counter()
for e in trace:
    if mt and (e.get('pid'), e.get('tid')) != mt: continue
    if e.get('name') in ('Layout', 'UpdateLayoutTree') and e.get('ph') == 'X':
        a = e.get('args', {}); st = (a.get('beginData') or {}).get('stackTrace') or a.get('stackTrace') or (a.get('data') or {}).get('stackTrace')
        if st:
            k = e['name'] + ' ' + ' < '.join('%s:%s' % (f.get('functionName') or '?', f.get('lineNumber')) for f in st[:3])
            fc[k] += 1; ft[k] += e.get('dur', 0) / 1000
ic = collections.Counter()
for e in trace:
    if mt and (e.get('pid'), e.get('tid')) != mt: continue
    if e.get('name') in ('ScheduleStyleRecalculation', 'InvalidateLayout', 'StyleRecalcInvalidationTracking', 'LayoutInvalidationTracking', 'StyleInvalidatorInvalidationTracking'):
        a = e.get('args', {}).get('data') or {}; st = a.get('stackTrace') or []
        ic[e['name'][:22] + ' ' + str(a.get('nodeName') or '')[:40] + ' ' + str(a.get('reason') or '')[:30] + ' @ ' + ' < '.join('%s:%s' % (f.get('functionName') or '?', f.get('lineNumber')) for f in st[:3])] += 1
print('who dirties style/layout (count over the run):')
for k, v in ic.most_common(40): print('  %6d  %s' % (v, k[:200]))
print('forced style/layout from scripts (count, ms):')
for k, v in ft.most_common(25): print('  %5d %8.1f  %s' % (fc[k], v, k[:150]))
