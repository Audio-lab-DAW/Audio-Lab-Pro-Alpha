#!/usr/bin/env python3
"""Task FT-F24 (Sampler zones and round robin): file-name roots, spread, zone choice by note and velocity, round robin in turn and random (seeded), sound offline, window, save and reopen.
   python3 tools/ui-tests/taskFT_F24.py [index.html] [out dir]"""
import sys, os, json
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F25a.py'), encoding='utf-8').read()
head = src[:src.index('# for: task FT-F25a')]
exec(compile(head, 'taskFT_F25a_head', 'exec'))
# for: task FT-X20
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139}); pg.wait_for_timeout(500)
    ok(R("SCA.some(a=>a.id==='fx.fairOff')&&typeof FT_HOOKS.fairCompare.toggle==='function'"), 'command fx.fairOff and the hook')
    R("""(()=>{ensureCtx();const sr=44100,n=sr*20,bf=ctx.createBuffer(2,n,sr);for(let c=0;c<2;c++){const d=bf.getChannelData(c);for(let i=0;i<n;i++)d[i]=Math.sin(2*Math.PI*220*i/sr)*.1}
      const id=addBuf(bf),t=mkTrack('audio',null,'Tone','#4c8dff');t.clips.push(mkClip({start:0,len:20,name:'tone',buf:id,dur:20,gain:0,fi:0,fo:0}));const f=mkFx('eq');f.p.out=6;t.fx.push(f);S.tracks.push(t);window.__t=t;window.__f=f;selectTrack(t.id)})()""")
    ok(R("ftXfG(__t)") == 1, 'no match by default: gain 1')
    db = R("ftXfMeasure(__t,__f)")
    ok(db is not None and abs(db - 6) < .6, 'the EQ adds about 6 dB, measured', db)
    ok(R("ftXfToggle(__t,__f)"), 'the toggle runs')
    ok(R("__f.on===false") and abs(R("20*Math.log10(ftXfG(__t))") - 6) < .6, 'bypassed with about +6 dB matched')
    R("undo()"); ok(R("ftXfG(__t)") == 1, 'undo: the device is on and the match is gone')
    R("window.__t=S.tracks.find(t=>t.id===__t.id);window.__f=__t.fx[0]");R("ftXfToggle(__t,__f)"); R("ftXfToggle(__t,__f)")
    ok(R("__f.on===true&&ftXfG(__t)===1&&FTXF.size===0"), 'switching on again drops the match')
    ok(not [l for l in logs if 'Failed to load resource' not in l], 'no console errors', logs)
    b.close()
print('\n%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
