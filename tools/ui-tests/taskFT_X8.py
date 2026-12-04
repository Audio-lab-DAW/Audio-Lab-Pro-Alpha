#!/usr/bin/env python3
"""Task FT-X8 (bounce tap points, freeze up to a device): the chain stops at the tap, the default is the old bounce, the fader tap, freeze up to a device keeps later effects live.
   python3 tools/ui-tests/taskFT_X8.py [index.html] [out dir]"""
import sys, os, json
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F25a.py'), encoding='utf-8').read()
head = src[:src.index('# for: task FT-F25a')]
exec(compile(head, 'taskFT_F25a_head', 'exec'))
# for: task FT-X8
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139}); pg.wait_for_timeout(500)
    ok(R("typeof ftx8Chain==='function'&&typeof FT_HOOKS.bounceTap.chain==='function'"), 'the hook and the chain function exist')
    R("""(()=>{ensureCtx();const t=mkTrack('inst','keys','Keys','#4c8dff');t.clips.push(mkClip({start:0,len:2,name:'k',notes:[{p:60,s:0,l:1.5,v:.8}]}));
      const e1=mkFx('eq');e1.p.out=6;const e2=mkFx('eq');e2.p.out=6;t.fx=[e1,e2];t.vol=.5;S.tracks.push(t);window.__t=t;window.__e1=e1;window.__e2=e2})()""")
    rms = """(async(tap)=>{const b=await bounceRender(__t,__t.clips[0],null,undefined,1,1,tap);const d=b.getChannelData(0);let s=0;for(let i=0;i<d.length;i++)s+=d[i]*d[i];return Math.sqrt(s/d.length)})"""
    r = lambda tap: R("(" + rms + ")(%s)" % json.dumps(tap))
    a, a2, i0, f1, f2, fd = r(None), r('fx'), r('in'), r('d:' + R("__e1.id")), r('d:' + R("__e2.id")), r('fader')
    db = lambda x, y: 20 * __import__('math').log10(x / y)
    ok(a > 0 and abs(a - a2) < 1e-9, 'no tap and "after effects" are the same sound', (a, a2))
    ok(abs(db(a, i0) - 12) < 1.2, 'two +6 dB devices add about 12 dB over "before effects"', db(a, i0))
    ok(abs(db(f1, i0) - 6) < 1.0 and abs(f2 - a) < 1e-6 * max(a, 1), 'after the first device +6 dB, after the second = after effects', (db(f1, i0), f2, a))
    ok(abs(db(fd, a) - db(.5, 1)) < .5, 'after the fader the track volume (0.5) is in', db(fd, a))
    ok(R("ftx8Label(__t,'in')")=='before effects' and R("ftx8Label(__t,'fx')")=='', 'labels')
    R("(async()=>{await freezeTrack(__t,{upTo:__e1.id})})()"); pg.wait_for_timeout(200)
    for _ in range(60):
        if R("!!__t.frz"): break
        pg.wait_for_timeout(500)
    ok(R("!!__t.frz&&__t.fx.length===1&&__t.fx[0].id===__e2.id"), 'freeze up to the first device leaves the second live')
    R("freezeTrack(__t)"); pg.wait_for_timeout(300)
    ok(R("!__t.frz&&__t.fx.length===2"), 'unfreeze brings back both')
    R("openMenu=(x,y,items)=>{window.__m=items}"); R("ftx8FreezeMenu(__t,10,10)")
    ok(R("__m.filter(i=>i.label&&/^Freeze up to/.test(i.label)).length")==2, 'the right-click menu lists both devices')
    ok(not [l for l in logs if 'Failed to load resource' not in l], 'no console errors', logs)
    b.close()
print('\n%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
