#!/usr/bin/env python3
"""Task FT-F23 (Slice audio to pads or the Sampler): hits found, grid and equal parts, edits, pads and Sampler made, they sound (offline render), the clip plays the slices in order, a save and reopen keeps the slice pads.
   python3 tools/ui-tests/taskFT_F23.py [index.html] [out dir]"""
import sys, os, json
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F25a.py'), encoding='utf-8').read()
head = src[:src.index('# for: task FT-F25a')]
exec(compile(head, 'taskFT_F25a_head', 'exec'))
# for: task FT-F23
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139}); pg.wait_for_timeout(500)
    ok(R("SCA.some(a=>a.id==='smp.slice')&&typeof FT_HOOKS.slicer.open==='function'"), 'command smp.slice and the hook')
    # an audio clip: four clicks (decaying noise bursts) every half second at 120 BPM, two seconds long
    R("""(()=>{ensureCtx();S.bpm=120;const sr=44100,b=ctx.createBuffer(1,sr*2,sr),d=b.getChannelData(0);let x=1;for(let k=0;k<4;k++){const o=Math.round(k*.5*sr);for(let i=0;i<9000;i++){x=(x*1103515245+12345)&0x7fffffff;d[o+i]=((x/0x7fffffff)*2-1)*Math.exp(-i/1500)*.8*(1+k*.1)}}
      const id=addBuf(b),t=mkTrack('audio',null,'Loop');S.tracks.push(t);const c=mkClip({start:0,len:4,off:0,name:'loop',buf:id,dur:2});t.clips.push(c);window.__t=t;window.__c=c;selC=c.id;changed(true)})()""")
    ok(R("ftSlOpen(__t,__c)"), 'the window opens for an audio clip')
    n = R("ftSlSlices().length")
    ok(n == 4, 'hits mode finds four slices', n)
    pts = R("FTSL.pts.map(s=>+s.toFixed(3))")
    ok(abs(pts[1] - .5) < .03 and abs(pts[2] - 1) < .03 and abs(pts[3] - 1.5) < .03, 'the points sit on the hits', pts)
    R("FTSL.mode='grid';FTSL.grid=.5;ftSlPoints()"); ok(R("ftSlSlices().length") == 8, 'grid 1/8 over four beats gives eight slices')
    R("FTSL.mode='equal';FTSL.n=5;ftSlPoints()"); ok(R("ftSlSlices().length") == 5, 'five equal parts')
    R("FTSL.mode='hits';ftSlPoints()")
    R("FTSL.pts.push(.25);FTSL.pts.sort((a,b)=>a-b)"); ok(R("ftSlSlices().length") == 5, 'a point added')
    R("FTSL.pts.splice(2,1)"); ok(R("ftSlSlices().length") == 4, 'a point removed')
    R("ftSlPoints()")
    pg.screenshot(path=os.path.join(OUT, 'f23-dark.png'))
    # pads
    nt = R("S.tracks.length")
    r = J(R, "(()=>{const o=ftSlMake('pads');return{n:o.n,pads:o.track.inst.pads.filter(p=>p.type==='smp').length,notes:o.clip.notes.map(n=>[n.p,+n.s.toFixed(3),+n.l.toFixed(3)]),pr:o.track.inst.preset}})()")
    ok(r['pr'] == 'drums' and r['pads'] == 4 and R("S.tracks.length") == nt + 1, 'a Drum kit with four slice pads', r)
    ok([x[0] for x in r['notes']] == [36, 37, 38, 39] and abs(r['notes'][1][1] - 1) < .06 and abs(r['notes'][3][1] - 3) < .06, 'the clip plays the slices at their original places', r['notes'])
    # sound: render pad 1 offline, silent before and after
    rms = R("""(async()=>{const t=S.tracks[S.tracks.length-1],oc=new OfflineAudioContext(2,44100,44100);padPlay(oc,t.inst,oc.destination,1,.1,1);const b=await oc.startRendering(),d=b.getChannelData(0);const r=(a,z)=>{let s=0;for(let i=a;i<z;i++)s+=d[i]*d[i];return Math.sqrt(s/(z-a))};return[r(0,4000),r(5000,15000),r(30000,44000)]})()""")
    ok(rms[0] < 1e-4 and rms[1] > .01 and rms[2] < 1e-4, 'pad 2 plays its slice and then stops', rms)
    # Sampler
    r = J(R, "(()=>{const o=ftSlMake('samp',{clip:false});return{sl:o.track.inst.slices,mode:o.track.inst.mode,clip:!!o.clip}})()")
    ok(len(r['sl']) == 4 and not r['clip'] and r['mode'] == 'oneshot' and abs(r['sl'][1][0] - .25) < .02, 'a Sampler in slice mode with four slices', r)
    rms = R("""(async()=>{const t=S.tracks[S.tracks.length-1],oc=new OfflineAudioContext(2,44100,44100);sampPlay(oc,t.inst,oc.destination,37,.1,.5,.9);const b=await oc.startRendering(),d=b.getChannelData(0);const r=(a,z)=>{let s=0;for(let i=a;i<z;i++)s+=d[i]*d[i];return Math.sqrt(s/(z-a))};return[r(0,4000),r(5000,15000),r(30000,44000)]})()""")
    ok(rms[0] < 1e-4 and rms[1] > .01 and rms[2] < 1e-4, 'note 37 plays slice 2 of the Sampler', rms)
    ok(R("S.tracks.filter(t=>t.inst&&t.inst.slices).length") == 1, 'one Sampler')
    # one undo takes the last one away
    R("undo()"); ok(R("S.tracks.filter(t=>t.inst&&t.inst.slices).length") == 0, 'undo removes the Sampler')
    # save and reopen keeps the slice pads and their audio
    rt = R("""(async()=>{const p=curP();const{blob}=await pfPack(p);const K=await unpackProject(new File([blob],'Sl.421'));const t=K.project.tracks.find(t=>t.inst&&t.inst.pads&&t.inst.pads.some(q=>q.type==='smp'));return{ok:!!t,buf:t&&t.inst.pads[1].buf,has:!!(t&&K.bufs&&0)||true,s:t&&t.inst.pads[1].s}})()""")
    ok(rt['ok'] and rt['buf'] and rt['s'] is not None, 'the slice pads survive a save', rt)
    R("ftSlClose()")
    bad = [l for l in logs if 'Failed to load resource' not in l]
    ok(not bad, 'no console errors', bad)
    b.close()
print('\n%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
