"""task LT H15 P: the piano roll's share while playing, and the frames after a click on the arrangement.
Opens the piano roll on the clip with the most notes, plays, and counts drawPR's own time a second (CDP metrics alongside);
then clicks an empty spot and a clip on the arrangement (playing) and prints the longest frame gaps in the 600 ms after each click.
Measured in the cloud (software GPU): the shape, not the Mac's numbers.
  python3 tools/engine-lab/lt/lt_h15p_bench.py [index.html] [--secs 5] [--w 1920 --h 1080] [--js '...']"""
import sys, os, json, argparse
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'test-songs'))
from alsong import alsong
from playwright.sync_api import sync_playwright
ap = argparse.ArgumentParser(); ap.add_argument('index', nargs='?', default='index.html'); ap.add_argument('--secs', type=float, default=5)
ap.add_argument('--w', type=int, default=1920); ap.add_argument('--h', type=int, default=1080); ap.add_argument('--js', default='')
a = ap.parse_args(); src = open(a.index, encoding='utf-8').read()
def handle(route):
    u = route.request.url
    if u.endswith('/') or u.endswith('index.html'): route.fulfill(body=src, content_type='text/html')
    else: route.fulfill(status=404, body='')
K = ('RecalcStyleCount', 'LayoutCount', 'RecalcStyleDuration', 'LayoutDuration', 'ScriptDuration')
with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required', '--disable-gpu-vsync', '--disable-frame-rate-limit'])
    ctx = br.new_context(viewport={'width': a.w, 'height': a.h}); pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.route('https://app.test/**', alsong(handle)); pg.goto('https://app.test/')
    pg.wait_for_function('() => window.AudioLab && window.AudioLab.version', timeout=90000); pg.wait_for_timeout(3000)
    R = lambda c: pg.evaluate('c => AudioLab.run(c)', c)
    print(R("(()=>{for(const m of document.querySelectorAll('.modal,#ws,#wsStart'))if(!m.hidden&&m.id!=='set')m.hidden=true;let b=null;for(const t of S.tracks)for(const c of t.clips)if(c.notes&&(!b||c.notes.length>b.c.notes.length))b={t,c};if(b)openPR(b.t,b.c);return VERSION+' '+S.tracks.length+' tracks, piano roll '+(b?b.c.notes.length+' notes':'none')})()"))
    if a.js: print('js', R(a.js))
    R("window.__pr={t:0,n:0,mx:0};{const o=drawPR;drawPR=function(){const t0=performance.now();try{return o.apply(this,arguments)}finally{const d=performance.now()-t0;__pr.t+=d;__pr.n++;if(d>__pr.mx)__pr.mx=d}}};"
      "window.__fr=[];(function f(t){__fr.push(t);if(__fr.length>4000)__fr.splice(0,2000);requestAnimationFrame(f)})(performance.now());0")
    pg.wait_for_timeout(1500)
    cdp = ctx.new_cdp_session(pg); cdp.send('Performance.enable')
    M = lambda: {m['name']: m['value'] for m in cdp.send('Performance.getMetrics')['metrics']}
    R("try{ensureCtx();ctx.resume();if(!play.on)start()}catch(e){};0"); pg.wait_for_timeout(2000)
    R("__pr.t=0;__pr.n=0;__pr.mx=0;window.__f0=__fr.length;0"); m0 = M(); pg.wait_for_timeout(int(a.secs * 1000)); m1 = M()
    o = R("({frames_s:+((__fr.length-__f0)/%g).toFixed(1),drawPR_ms_s:+(__pr.t/%g).toFixed(2),drawPR_calls_s:+(__pr.n/%g).toFixed(1),drawPR_ms_call:+(__pr.t/Math.max(1,__pr.n)).toFixed(3),drawPR_worst:+__pr.mx.toFixed(2)})" % (a.secs, a.secs, a.secs))
    for k in K: o[k + ('_ms_s' if 'Duration' in k else '_s')] = round((m1[k] - m0[k]) * (1000 if 'Duration' in k else 1) / a.secs, 1)
    print('playing, piano roll open', json.dumps(o))
    # clicks on the arrangement while playing
    box = pg.evaluate("()=>{const r=document.querySelector('#arr').getBoundingClientRect();return [r.left,r.top,r.width,r.height]}")
    spots = R("(()=>{const out=[];for(const t of S.tracks)for(const c of t.clips){out.push([c.start+c.len/2,t.id]);if(out.length>2)return out}return out})()")
    res = []
    for i, lab in enumerate(['clip A', 'empty', 'clip B', 'empty', 'clip A']):
        if lab == 'empty': x, y = box[0] + box[2] * .93, box[1] + box[3] * .9
        else:
            p = R("(()=>{const b=%s,ti=S.tracks.findIndex(t=>t.id===%s);const x=(b-V.x)*V.ppb;let y=0;try{y=trackY(S.tracks[ti])+10}catch(e){y=30+ti*40};return [x,y]})()" % (spots[0 if lab == 'clip A' else 1][0], json.dumps(spots[0 if lab == 'clip A' else 1][1])))
            x, y = box[0] + max(5, min(box[2] - 5, p[0])), box[1] + max(5, min(box[3] - 5, p[1]))
        R("window.__c0=performance.now();0"); pg.mouse.click(x, y); pg.wait_for_timeout(700)
        g = R("(()=>{const f=__fr.filter(t=>t>=__c0-20);let w=[];for(let i=1;i<f.length;i++)if(f[i]-__c0<600)w.push(+(f[i]-f[i-1]).toFixed(1));w.sort((a,b)=>b-a);return w.slice(0,3)})()")
        res.append((lab, g))
    print('after a click (worst frame gaps ms, first 600 ms):', json.dumps(res))
    R("try{stop()}catch(e){};0"); br.close()
print('errors', errs[:3])
