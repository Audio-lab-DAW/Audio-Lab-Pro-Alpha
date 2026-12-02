"""task LT H15 K: the long frames after a click on the arrangement: selectTrack > renderFx (device panel rebuild).
Switches the selected track between the two tracks with the most devices N times (not playing and playing),
prints the synchronous time of selectTrack, forced layouts/style recalcs per switch (CDP metrics), and the top
self-time functions of a CPU profile. Measured in the cloud (software GPU): the shape, not the Mac's numbers.
  python3 tools/engine-lab/lt/lt_h15k_bench.py [index.html] [--n 12] [--prof]"""
import sys, os, json, argparse, collections, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'test-songs'))
from alsong import alsong
from playwright.sync_api import sync_playwright
ap = argparse.ArgumentParser(); ap.add_argument('index', nargs='?', default='index.html'); ap.add_argument('--n', type=int, default=12)
ap.add_argument('--prof', action='store_true'); ap.add_argument('--trace', action='store_true'); ap.add_argument('--js', default='')
a = ap.parse_args(); src = open(a.index, encoding='utf-8').read()
def handle(route):
    u = route.request.url
    if u.endswith('/') or u.endswith('index.html'): route.fulfill(body=src, content_type='text/html')
    else: route.fulfill(status=404, body='')
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    ctx = br.new_context(viewport={'width': 1920, 'height': 1080}); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.route('https://app.test/**', alsong(handle)); pg.goto('https://app.test/')
    pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(3000)
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c)
    ids = R("(()=>{for(const m of document.querySelectorAll('.modal,#ws,#wsStart'))if(!m.hidden&&m.id!=='set')m.hidden=true;const t=S.tracks.filter(t=>t.fx).slice().sort((a,b)=>(b.fx.length+(b.inst?1:0))-(a.fx.length+(a.inst?1:0)));return t.slice(0,3).map(t=>[t.id,t.name,t.fx.length,t.inst?t.inst.type:''])})()")
    print(R("VERSION"), 'tracks', json.dumps(ids))
    if a.js: print('js', R(a.js))
    cdp = ctx.new_cdp_session(pg); cdp.send('Performance.enable')
    M = lambda: {m['name']: m['value'] for m in cdp.send('Performance.getMetrics')['metrics']}
    def run(label):
        ts = []; m0 = M()
        for i in range(a.n):
            tid = ids[i % 2][0]
            ts.append(R("(()=>{const t0=performance.now();selectTrack(%s);return +(performance.now()-t0).toFixed(2)})()" % json.dumps(tid)))
            pg.wait_for_timeout(120)
        m1 = M(); ts2 = sorted(ts)
        print(label, json.dumps({'median_ms': ts2[len(ts2)//2], 'worst_ms': ts2[-1], 'layouts_per': round((m1['LayoutCount']-m0['LayoutCount'])/a.n, 1),
              'styles_per': round((m1['RecalcStyleCount']-m0['RecalcStyleCount'])/a.n, 1), 'layout_ms_per': round((m1['LayoutDuration']-m0['LayoutDuration'])*1000/a.n, 2),
              'style_ms_per': round((m1['RecalcStyleDuration']-m0['RecalcStyleDuration'])*1000/a.n, 2)}))
    run('stopped')
    R("try{ensureCtx();ctx.resume();if(!play.on)start()}catch(e){};0"); pg.wait_for_timeout(1500)
    run('playing')
    if a.prof:
        cdp.send('Profiler.enable'); cdp.send('Profiler.setSamplingInterval', {'interval': 100}); cdp.send('Profiler.start')
        for i in range(a.n): R("selectTrack(%s);0" % json.dumps(ids[i % 2][0])); pg.wait_for_timeout(60)
        p = cdp.send('Profiler.stop')['profile']; nodes = {n['id']: n for n in p['nodes']}; cnt = collections.Counter()
        dt = collections.Counter()
        for s, d in zip(p['samples'], p['timeDeltas']): dt[s] += d
        for nid, us in dt.items():
            cf = nodes[nid]['callFrame']; cnt[(cf['functionName'] or '(anon)') + ':' + str(cf['lineNumber'] + 1)] += us
        tot = sum(cnt.values())
        for k, v in cnt.most_common(28): print('  %6.1f ms  %4.1f%%  %s' % (v / 1000 / a.n, 100 * v / tot, k))
    if a.trace:
        trace = []; done = {'v': False}
        cdp.on('Tracing.dataCollected', lambda e: trace.extend(e['value'])); cdp.on('Tracing.tracingComplete', lambda e: done.__setitem__('v', True))
        cdp.send('Tracing.start', {'traceConfig': {'includedCategories': ['devtools.timeline', 'disabled-by-default-devtools.timeline', 'disabled-by-default-devtools.timeline.stack', 'blink', 'v8']}, 'transferMode': 'ReportEvents'})
        for i in range(a.n): R("selectTrack(%s);0" % json.dumps(ids[i % 2][0])); pg.wait_for_timeout(80)
        cdp.send('Tracing.end')
        for _ in range(300):
            if done['v']: break
            pg.wait_for_timeout(100)
        mt = None
        for e in trace:
            if e.get('name') == 'thread_name' and e.get('args', {}).get('name') == 'CrRendererMain': mt = (e['pid'], e['tid'])
        fc = collections.Counter(); ft = collections.Counter()
        for e in trace:
            if mt and (e.get('pid'), e.get('tid')) != mt: continue
            if e.get('name') in ('Layout', 'UpdateLayoutTree') and e.get('ph') == 'X':
                aa = e.get('args', {}); st = (aa.get('beginData') or {}).get('stackTrace') or aa.get('stackTrace') or (aa.get('data') or {}).get('stackTrace')
                k = e['name'] + ' ' + (' < '.join('%s:%s' % (f.get('functionName') or '?', f.get('lineNumber', 0) + 1) for f in st[:3]) if st else '(frame)')
                fc[k] += 1; ft[k] += e.get('dur', 0) / 1000
        print('trace events', len(trace), collections.Counter(e.get('name') for e in trace if 'ayout' in str(e.get('name'))).most_common(5), mt)
        print('style/layout per switch (count, ms), by who asks:')
        for k, v in ft.most_common(30): print('  %5.1f %6.2f  %s' % (fc[k] / a.n, v / a.n, k[:170]))
    print("ltdu", R("typeof LTDU!=\"undefined\"?JSON.stringify({hit:LTDU.hit,miss:LTDU.miss,chk:LTDU.chk,diff:LTDU.diff,size:LTDU.m.size}):\"-\""))
    R("try{stop()}catch(e){};0"); br.close()
print('errors', errs[:3])
