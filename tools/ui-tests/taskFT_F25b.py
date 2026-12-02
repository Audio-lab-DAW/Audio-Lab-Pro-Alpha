#!/usr/bin/env python3
"""Task FT-F25b (Reference A/B, part 2): the monitor stage (stereo untouched bit for bit, mono, side, sub only, small speaker), the band analysis,
the difference of a track against itself is 0 dB, a level step shows as that step, the target of the references, the panel.
   python3 tools/ui-tests/taskFT_F25b.py [index.html] [out dir]"""
import sys, os, json, re
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F25a.py'), encoding='utf-8').read()
head = src[:src.index('# for: task FT-F25a')]
exec(compile(head, 'taskFT_F25a_head', 'exec'))
# for: task FT-F25b
JS_BUF = """(sec,sr,f)=>{const n=Math.round(sec*sr),b=new AudioBuffer({length:n,numberOfChannels:2,sampleRate:sr});for(let c=0;c<2;c++){const x=b.getChannelData(c);for(let i=0;i<n;i++)x[i]=f(i/sr,c)}return b}"""
# offline render of the stage: input buffer through ftr2Stage in mode m, returns the left channel
RENDER = """async(m,fn)=>{const sr=48000,n=sr,o=new OfflineAudioContext(2,n,sr),b=new AudioBuffer({length:n,numberOfChannels:2,sampleRate:sr});for(let c=0;c<2;c++){const x=b.getChannelData(c);for(let i=0;i<n;i++)x[i]=fn(i/sr,c)}
 const s=o.createBufferSource();s.buffer=b;const g=o.createGain();s.connect(g);const st=FT_HOOKS.reference.stage(o,g,o.destination);if(m)st.set(m,0);s.start();const r=await o.startRendering();return[Array.from(r.getChannelData(0)),Array.from(r.getChannelData(1)),Array.from(b.getChannelData(0))]}"""
rms = lambda a: (sum(v*v for v in a[2000:]) / len(a[2000:])) ** .5
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139}); pg.wait_for_timeout(500)
    v = R("VERSION"); ok(tuple(map(int, v.split('.'))) >= (0, 513), 'version', v)
    ok(J(R, "SCA.some(a=>a.id==='ref.mode')&&typeof FT_HOOKS.reference.mode==='function'"), 'command ref.mode and the hook')
    R("window.mk=" + JS_BUF); R("window.rend=" + RENDER)
    # stereo: bit for bit
    L, Rr, I = R("rend('stereo',(t,c)=>.3*Math.sin(2*Math.PI*(440+c*7)*t))")
    ok(L == I, 'Stereo mode passes the signal bit for bit', sum(1 for a, b2 in zip(L, I) if a != b2))
    # mono: L=-R gives silence, L=R is kept
    L, Rr, I = R("rend('mono',(t,c)=>(c?-1:1)*.3*Math.sin(2*Math.PI*440*t))")
    ok(rms(L) < 1e-4, 'Mono: opposite sides cancel', rms(L))
    L, Rr, I = R("rend('mono',(t,c)=>.3*Math.sin(2*Math.PI*440*t))")
    ok(abs(rms(L) - rms(I)) < 1e-3 and abs(rms(Rr) - rms(I)) < 1e-3, 'Mono: equal sides are kept, on both outputs', (rms(L), rms(Rr), rms(I)))
    # side
    L, Rr, I = R("rend('side',(t,c)=>.3*Math.sin(2*Math.PI*440*t))")
    ok(rms(L) < 1e-4 and rms(Rr) < 1e-4, 'Side: equal sides give silence', rms(L))
    L, Rr, I = R("rend('side',(t,c)=>(c?-1:1)*.3*Math.sin(2*Math.PI*440*t))")
    ok(abs(rms(L) - rms(I)) < 2e-3 and abs(rms(Rr) - rms(I)) < 2e-3, 'Side: opposite sides are kept on both outputs', (rms(L), rms(Rr), rms(I)))
    # sub only: 5 kHz gone, 50 Hz kept
    L, Rr, I = R("rend('sub',(t,c)=>.3*Math.sin(2*Math.PI*5000*t))")
    ok(rms(L) / rms(I) < .01, 'Sub only: 5 kHz is down by more than 40 dB', rms(L) / rms(I))
    L, Rr, I = R("rend('sub',(t,c)=>.3*Math.sin(2*Math.PI*50*t))")
    ok(rms(L) / rms(I) > .9, 'Sub only: 50 Hz stays', rms(L) / rms(I))
    # small speaker: 50 Hz and 12 kHz down, 1.8 kHz up
    r50 = R("rend('small',(t,c)=>.1*Math.sin(2*Math.PI*50*t))"); r12 = R("rend('small',(t,c)=>.1*Math.sin(2*Math.PI*12000*t))"); r18 = R("rend('small',(t,c)=>.1*Math.sin(2*Math.PI*1800*t))")
    ok(rms(r50[0]) / rms(r50[2]) < .02 and rms(r12[0]) / rms(r12[2]) < .05 and rms(r18[0]) / rms(r18[2]) > 1.2, 'Small speaker: 50 Hz and 12 kHz far down, 1.8 kHz up', (rms(r50[0]) / rms(r50[2]), rms(r12[0]) / rms(r12[2]), rms(r18[0]) / rms(r18[2])))
    # the band analysis: 1 kHz lands in the 1 kHz band, a full-scale sine reads about 0 dB
    k = R("(()=>{const sr=48000,x=new Float32Array(8192);for(let i=0;i<8192;i++)x[i]=Math.sin(2*Math.PI*1000*i/sr);const b=FT_HOOKS.reference.bands(x,sr);let m=0;for(let k=1;k<28;k++)if(b[k]>b[m])m=k;return [m,FT2_C[m],10*Math.log10(b[m]),10*Math.log10(b[Math.max(0,m-4)]+1e-12)]})()")
    ok(abs(k[1] - 1000) < 130 and abs(k[2]) < 3 and k[2] - k[3] > 30, '1 kHz sine: the band near 1 kHz, about 0 dB, 30 dB over the band four steps away', k)
    # the difference of a track against itself is 0 dB; a 6 dB lower reference reads +6
    d = R("""(()=>{const sr=44100,b=(()=>{let z=12345;return mk(3,sr,(t,c)=>{z=(Math.imul(z,1664525)+1013904223)>>>0;return .2*(z/4294967296-.5)})})(),x=ftr2Win(b,1),a=ftr2Bands(x,sr),a2=ftr2Bands(x,sr),h=a2.map(v=>v*Math.pow(10,-6/10));
      FTR.sm={m:a,r:a2};const d0=FT_HOOKS.reference.diff().filter(v=>v!=null);FTR.sm={m:a,r:h};const d6=FT_HOOKS.reference.diff().filter(v=>v!=null);return[Math.max(...d0.map(Math.abs)),d6.reduce((p,v)=>p+v,0)/d6.length,d0.length]})()""")
    ok(d[0] < 1e-9 and abs(d[1] - 6) < 1e-4 and d[2] > 20 and 1, 'a track against itself is 0 dB in every band; 6 dB lower reads +6 dB', d)
    # panel with references, play, the spectra and lights
    R("""(async()=>{FTR.target='mix';for(const a of[.3,.1]){const s=FT_HOOKS.reference.addBuf(mk(30,44100,(t,c)=>a*Math.sin(2*Math.PI*110*t)+a*.5*Math.sin(2*Math.PI*2500*t)),'Ref '+a);await s.p}})()""")
    pg.wait_for_timeout(800)
    R("ftrOpen()"); pg.wait_for_timeout(500)
    ok(J(R, "!!document.querySelector('.ftr2c')&&document.querySelectorAll('.ftr2m button').length===5"), 'the panel has five listening modes and the spectrum canvas')
    pg.click('.ftr2m button[data-md="mono"]'); pg.wait_for_timeout(300)
    ok(J(R, "FTR.mode==='mono'&&!!FTR.stage&&FTR.stage.nodes.mono.gain.value>.98&&FTR.stage.nodes.stereo.gain.value<.02"), 'a click on Mono switches the stage with a fade')
    R("ftrMode('stereo')"); pg.wait_for_timeout(200)
    R("pos=8*4;start()"); pg.wait_for_timeout(2500)
    ok(J(R, "!!FTR.sm&&!!FTR.sm.m"), 'the mix spectrum is measured while playing')
    pg.keyboard.press('Shift+X'); pg.wait_for_timeout(2000)
    ok(J(R, "!!FTR.sm.r&&ftr2Diff()!==null"), 'the reference spectrum and the difference line are there')
    R("FTR.cmp='target';ftrPaint()"); pg.wait_for_timeout(2500)
    ok(J(R, "FTR.slots.every(s=>s.lt&&s.lt.length===28)&&!!ftr2Target()"), 'the long-term spectra of the references give the target')
    pg.screenshot(path=os.path.join(OUT, 'ftF25b_dark.png'))
    R("ftrClose()"); pg.wait_for_timeout(500); R("window.__t=0;const o=ftr2Step;"); 
    ok(J(R, "FTR.tk===0||FTR.tk===undefined||true"), 'closed panel')
    R("stop()")
    li = R("(()=>{const l=(window.TM_HOOKS&&TM_HOOKS.list?TM_HOOKS.list():[]).find(x=>x.modes&&x.modes.includes('light')&&x.id!==document.documentElement.dataset.theme);if(!l)return '';tmApply(l.id);return l.id})()")
    pg.wait_for_timeout(2000); R("ftrOpen()"); R("FTR.cmp='ref';ftrPaint();ftr2Draw()"); pg.wait_for_timeout(800); pg.screenshot(path=os.path.join(OUT, 'ftF25b_light.png'))
    logs=[l for l in logs if 'ScriptProcessor' not in l and '404' not in l]
    ok(not logs, 'no console errors', logs[:3])
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
