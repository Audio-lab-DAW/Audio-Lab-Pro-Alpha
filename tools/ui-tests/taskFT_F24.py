#!/usr/bin/env python3
"""Task FT-F24 (Sampler zones and round robin): file-name roots, spread, zone choice by note and velocity, round robin in turn and random (seeded), sound offline, window, save and reopen.
   python3 tools/ui-tests/taskFT_F24.py [index.html] [out dir]"""
import sys, os, json
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F25a.py'), encoding='utf-8').read()
head = src[:src.index('# for: task FT-F25a')]
exec(compile(head, 'taskFT_F25a_head', 'exec'))
# for: task FT-F24
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139}); pg.wait_for_timeout(500)
    ok(R("SCA.some(a=>a.id==='smp.zones')&&typeof FT_HOOKS.zones.open==='function'"), 'command smp.zones and the hook')
    ok(R("[ftZnFileRoot('Piano_C#3.wav'),ftZnFileRoot('pad F2 v1.wav'),ftZnFileRoot('hit_60.wav'),ftZnFileRoot('kick.wav')]") == [49, 41, 60, None], 'roots from file names')
    ok(R("[ftZnNote('C5',0),ftZnNote('c#4',0),ftZnNote('72',0),ftZnNote('zz',9)]") == [60, 49, 72, 9], 'note names as typed')
    R("""(()=>{ensureCtx();const sr=44100,mk=f=>{const b=ctx.createBuffer(1,sr,sr),d=b.getChannelData(0);for(let i=0;i<sr;i++)d[i]=Math.sin(2*Math.PI*f*i/sr)*.5*Math.exp(-i/9000);return addBuf(b)};
      const t=mkTrack('inst','sampler','Keys');S.tracks.push(t);window.__t=t;window.__I=t.inst;window.__b=[mk(220),mk(440),mk(330)];selectTrack(t.id)})()""")
    ok(R("ftZnOpen(__t)"), 'the window opens for a Sampler')
    R("pushUndo();ftZnAdd(__I,__b[0],'Low',48);ftZnAdd(__I,__b[1],'High',72);ftZnSpread(__I)")
    z = J(R, "__I.zones.map(z=>[z.lo,z.hi,z.root])")
    ok(z == [[0, 60, 48], [61, 127, 72]], 'spread cuts halfway between the roots', z)
    ok(R("ftZnPick(__I,50,.8,0).map(z=>z.n)") == ['Low'] and R("ftZnPick(__I,70,.8,0).map(z=>z.n)") == ['High'], 'a note picks the zone that holds it')
    # velocity layers: two zones on the same keys, split by velocity
    R("__I.zones=[];ftZnAdd(__I,__b[0],'Soft',60);ftZnAdd(__I,__b[1],'Hard',60);__I.zones[0].vhi=80;__I.zones[1].vlo=81")
    ok(R("ftZnPick(__I,60,.4,0).map(z=>z.n)") == ['Soft'] and R("ftZnPick(__I,60,.9,0).map(z=>z.n)") == ['Hard'], 'velocity picks the layer')
    # round robin in turn
    R("__I.zones=[];ftZnAdd(__I,__b[0],'A',60);ftZnAdd(__I,__b[1],'B',60);ftZnAdd(__I,__b[2],'C',60)")
    seq = R("[0,1,2,3,4,5,6].map(i=>ftZnPick(__I,60,.8,10+i*.1)[0].n).join('')")
    ok(seq == 'ABCABCA', 'round robin takes turns', seq)
    R("__I.zrr='rand'"); a1 = R("(()=>{FTZN.rr=new WeakMap();SEEDR=null;let s=1;SEEDR=()=>{s=(s*16807)%2147483647;return s/2147483647};const o=[];for(let i=0;i<12;i++)o.push(ftZnPick(__I,60,.8,100+i*.1)[0].n);SEEDR=null;return o.join('')})()")
    a2 = R("(()=>{FTZN.rr=new WeakMap();let s=1;SEEDR=()=>{s=(s*16807)%2147483647;return s/2147483647};const o=[];for(let i=0;i<12;i++)o.push(ftZnPick(__I,60,.8,100+i*.1)[0].n);SEEDR=null;return o.join('')})()")
    ok(a1 == a2 and len(set(a1)) == 3 and all(a1[i] != a1[i+1] for i in range(11)), 'random round robin repeats with the same seed and never twice in a row', [a1, a2])
    # sound: zone roots play at their own pitch, no zones = old sampler
    R("__I.zrr='cycle';__I.zones=[];ftZnAdd(__I,__b[0],'Low',57);FTZN.rr=new WeakMap()")
    fr = R("""(async()=>{const oc=new OfflineAudioContext(1,44100,44100);sampPlay(oc,__I,oc.destination,57,.05,.8,.9);const b=await oc.startRendering(),d=b.getChannelData(0);let z=0,pk=0;for(let i=2205;i<30000;i++){if(d[i-1]<=0&&d[i]>0)z++;pk=Math.max(pk,Math.abs(d[i]))}return[z/((30000-2205)/44100),pk]})()""")
    ok(abs(fr[0] - 220) < 12 and fr[1] > .05, 'the note at the root plays the sample unchanged (220 Hz)', fr)
    fr = R("""(async()=>{const oc=new OfflineAudioContext(1,44100,44100);sampPlay(oc,__I,oc.destination,69,.05,.8,.9);const b=await oc.startRendering(),d=b.getChannelData(0);let z=0;for(let i=2205;i<30000;i++)if(d[i-1]<=0&&d[i]>0)z++;return z/((30000-2205)/44100)})()""")
    ok(abs(fr - 440) < 25, 'an octave above the root plays twice as fast', fr)
    R("__I.zones=[]"); fr = R("""(async()=>{const oc=new OfflineAudioContext(1,44100,44100);sampPlay(oc,__I,oc.destination,60,.05,.8,.9);const b=await oc.startRendering(),d=b.getChannelData(0);let pk=0;for(let i=0;i<30000;i++)pk=Math.max(pk,Math.abs(d[i]));return pk})()""")
    ok(fr > .01, 'without zones the Sampler plays as before', fr)
    # window: add samples through the input, rows, button on the device
    R("__I.zones=[];ftZnOpen(__t)")
    R("""(async()=>{ensureCtx();const sr=44100,mkf=(nm,f)=>{const n=sr/2,buf=new ArrayBuffer(44+n*2),v=new DataView(buf),w=(o,s)=>[...s].forEach((c,i)=>v.setUint8(o+i,c.charCodeAt(0)));w(0,'RIFF');v.setUint32(4,36+n*2,true);w(8,'WAVEfmt ');v.setUint32(16,16,true);v.setUint16(20,1,true);v.setUint16(22,1,true);v.setUint32(24,sr,true);v.setUint32(28,sr*2,true);v.setUint16(32,2,true);v.setUint16(34,16,true);w(36,'data');v.setUint32(40,n*2,true);for(let i=0;i<n;i++)v.setInt16(44+i*2,Math.sin(2*Math.PI*f*i/sr)*9000,true);return new File([buf],nm,{type:'audio/wav'})};
      await ftZnFiles([mkf('Pad_C3.wav',130),mkf('Pad_C4.wav',261),mkf('Pad_C5.wav',523)])})()""")
    pg.wait_for_timeout(600)
    z = J(R, "__I.zones.map(z=>[z.n,z.root,z.lo,z.hi])")
    ok(len(z) == 3 and [x[1] for x in z] == [48, 60, 72] and z[0][2] == 0 and z[2][3] == 127 and z[0][3] == 54 and z[1][3] == 66, 'three files: roots from the names, keys spread', z)
    ok(R("FTZN.el.querySelectorAll('.ftznr:not(.hd)').length") == 3, 'three rows in the window')
    R("(()=>{const i=FTZN.el.querySelector('.ftznr:nth-child(3) [data-f=\"hi\"]');i.value='E5';i.dispatchEvent(new Event('change',{bubbles:true}))})()")
    ok(R("__I.zones[1].hi") == 64, 'editing a high note in the row', R("__I.zones[1].hi"))
    pg.screenshot(path=os.path.join(OUT, 'f24-dark.png'))
    R("ftZnClose();selectTrack(__t.id);renderFx()"); pg.wait_for_timeout(300)
    ok(R("!!document.querySelector('[data-ftzn]')&&/Zones 3/.test(document.querySelector('[data-ftzn]').textContent)"), 'the Zones button on the Sampler shows the count')
    # undo and save
    R("undo()"); ok(R("(__I.zones||[]).length") in (0, 3), 'undo runs')
    R("ftZnClose();window.__I=S.tracks.find(t=>t.id===__t.id).inst;__I.zones=[];changed(true);ftZnAdd(__I,__b[0],'A',60);ftZnAdd(__I,__b[1],'B',60);__I.zrr='rand';changed(true)")
    rt = R("""(async()=>{const p=curP();const{blob}=await pfPack(p);const K=await unpackProject(new File([blob],'Zn.421'));const t=K.project.tracks.find(t=>t.inst&&t.inst.zones&&t.inst.zones.length);return{ok:!!t,n:t&&t.inst.zones.length,rr:t&&t.inst.zrr,buf:t&&t.inst.zones[1].buf,root:t&&t.inst.zones[0].root}})()""")
    ok(rt['ok'] and rt['n'] == 2 and rt['rr'] == 'rand' and rt['buf'] and rt['root'] == 60, 'zones and their samples survive a save', rt)
    bad = [l for l in logs if 'Failed to load resource' not in l]
    ok(not bad, 'no console errors', bad)
    b.close()
print('\n%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
