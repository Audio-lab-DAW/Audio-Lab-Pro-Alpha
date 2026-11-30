#!/usr/bin/env python3
"""Task UV H8 part 5 bench (lane O): drags an automation point back and forth on a parameter lane of the Fractals song in
headless Chromium and reports points moved per second, the frame time while dragging, the work per frame and (with --profile)
where the time goes. Also --env drags a point on a clip envelope lane (volume).
   python3 tools/design-lab/uv/uv_h8e_bench.py index.html [--secs 6] [--profile] [--env]
Numbers from here are measured in the cloud (software renderer, no vsync), not on the Mac: only before/after differences mean something."""
import sys, os, json, argparse, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
ap = argparse.ArgumentParser(); ap.add_argument('index'); ap.add_argument('--secs', type=float, default=6); ap.add_argument('--profile', action='store_true')
ap.add_argument('--env', action='store_true'); ap.add_argument('--w', type=int, default=2194); ap.add_argument('--h', type=int, default=1139); ap.add_argument('--dsf', type=float, default=1.75)
A = ap.parse_args(); SRC = open(A.index, encoding='utf-8').read()
ARGS = ["--autoplay-policy=no-user-gesture-required", "--enable-gpu-rasterization", "--ignore-gpu-blocklist", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--disable-frame-rate-limit", "--disable-gpu-vsync"]
INIT = "if(!localStorage.getItem('audiolab-ui'))localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))"
SETUP = r"""(env)=>{const R=c=>AudioLab.run(c);
  return R(`(()=>{const t=S.tracks.find(t=>!t.kind||t.kind==='audio'||t.kind==='synth'||t.kind==='midi')||S.tracks[0];const i=S.tracks.indexOf(t);selT=i;
    let k;if(${env}){k='vol';}else{const E=paEnum();const e=E.find(q=>q.owner&&S.tracks.includes(q.owner))||E.find(q=>q.id&&!q.id.startsWith('x:'))||E[0];k='p:'+e.id;S.pauto=S.pauto||{};
      S.pauto[e.id]=[{b:0,v:.2},{b:8,v:.8},{b:16,v:.3},{b:24,v:.6}]}
    t.lanes=[k];V.th=90;V.y=Math.max(0,TRY[i]-40);V.x=0;V.ppb=Math.max(V.ppb,24);layoutRows();renderHeaders();dirty=true;
    return JSON.stringify({i,k})})()`)}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS); ctx = b.new_context(viewport={'width': A.w, 'height': A.h}, device_scale_factor=A.dsf); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' and 'fetching the script' not in m.text else None)
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT); pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(4000)
    pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}}")
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    print('version', pg.evaluate("()=>AudioLab.version"))
    R("openDemoFractals()"); pg.wait_for_timeout(7000); pg.evaluate("()=>{const s=document.getElementById('liteNote');if(s)s.remove()}")
    R("pmSetOn(false)"); pg.wait_for_timeout(1000)
    info = json.loads(pg.evaluate(SETUP, 'true' if A.env else 'false')); pg.wait_for_timeout(1500); print('lane', info)
    # the lane's box on screen (CSS px of the page)
    box = json.loads(R("(()=>{const r=arr.getBoundingClientRect(),i=%d,top=AY+TRY[i]+V.th-V.y;return JSON.stringify({x:r.left+X0,y:r.top+top,w:arrW,h:LH})})()" % info['i']))
    print('box', box)
    x0, y0 = box['x'] + 30 * 0 + 4 * 24 + 7, box['y'] + box['h'] / 2
    # in-page driver: one pointer move per frame (Chromium hands pointer moves to the page once per frame), timing the move handlers,
    # drawArr and the whole frame callback; points moved = moves after which the dragged point's time or value changed
    R("""(()=>{const B=window.__B={da:0,dn:0,mv:0,mvt:0,moved:0,f:[],run:0};
      {const o=drawArr;drawArr=function(){const t=performance.now();try{return o.apply(this,arguments)}finally{if(B.run){B.da+=performance.now()-t;B.dn++}}}}
      {const o=frame0;frame0=function(){const t=performance.now();try{return o.apply(this,arguments)}finally{if(B.run)B.f.push(performance.now()-t)}}}
      return 1})()""")
    R("""(()=>{const B=window.__B,r=arr.getBoundingClientRect();const ev=(type,x,y,tg)=>{const e=new PointerEvent(type,{bubbles:true,cancelable:true,clientX:x,clientY:y,button:0,buttons:type==='pointerup'?0:1,pointerId:1,pointerType:'mouse',isPrimary:true});(tg||arr).dispatchEvent(e)};
      B.ev=ev;B.x0=%f;B.y0=%f;B.h=%f;ev('pointerdown',B.x0,B.y0);return 1})()""" % (x0, y0, box['h']))
    pg.wait_for_timeout(300)
    cdp = ctx.new_cdp_session(pg)
    if A.profile: cdp.send('Profiler.enable'); cdp.send('Profiler.setSamplingInterval', {'interval': 200}); cdp.send('Profiler.start')
    R("""(()=>{const B=window.__B;B.run=1;B.k=0;B.t0=performance.now();B.ints=[];let last=0;
      const step=t=>{if(!B.run)return;if(last)B.ints.push(t-last);last=t;B.k++;const ph=B.k*.11,x=B.x0+300+260*Math.sin(ph),y=B.y0+(B.h/2-8)*Math.sin(ph*.7);
        const q=PD&&PD.q,ad0=ad&&ad.q,o=(q||ad0)?[(q||ad0).b,(q||ad0).v].join():'';const t0=performance.now();B.ev('pointermove',x,y,arr);B.mvt+=performance.now()-t0;B.mv++;
        const q2=PD&&PD.q||ad&&ad.q;if(q2&&[q2.b,q2.v].join()!==o)B.moved++;requestAnimationFrame(step)};requestAnimationFrame(step);return 1})()""")
    pg.wait_for_timeout(int(A.secs * 1000))
    res = json.loads(R("""(()=>{const B=window.__B;B.run=0;const dt=(performance.now()-B.t0)/1000,s=a=>{a=a.slice().sort((x,y)=>x-y);const n=a.length;return p=>+(a[Math.min(n-1,Math.floor(n*p))]||0).toFixed(2)},I=s(B.ints),F=s(B.f);
      return JSON.stringify({secs:+dt.toFixed(1),frames:B.ints.length,fps:+(B.ints.length/dt).toFixed(1),frame_interval_median_ms:I(.5),frame_interval_worst1_ms:I(.99),
        frame_js_median_ms:F(.5),frame_js_worst1_ms:F(.99),drawArr_ms_per_call:+(B.da/Math.max(1,B.dn)).toFixed(2),drawArr_calls:B.dn,move_handlers_ms:+(B.mvt/Math.max(1,B.mv)).toFixed(3),
        moves_per_s:+(B.mv/dt).toFixed(1),points_moved_per_s:+(B.moved/dt).toFixed(1),tiles:UVT.n,why:UVT.why,last:UVT.last.mode})})()"""))
    if A.profile:
        prof = cdp.send('Profiler.stop')['profile']; nodes = {nd['id']: nd for nd in prof['nodes']}; cnt = {}
        for sid, d in zip(prof['samples'], prof['timeDeltas']):
            nd = nodes[sid]; kk = nd['callFrame']['functionName'] or '(anon)'; cnt[kk] = cnt.get(kk, 0) + d
        tot = sum(cnt.values())
        for kk, v in sorted(cnt.items(), key=lambda x: -x[1])[:18]: print('%7.1f ms %4.1f%% %s' % (v / 1000, 100 * v / tot, kk))
    R("(()=>{const B=window.__B;B.ev('pointerup',B.x0,B.y0,window);return 1})()"); pg.wait_for_timeout(300)
    print(json.dumps(res)); print('errors:', errs[:5])
    b.close()
