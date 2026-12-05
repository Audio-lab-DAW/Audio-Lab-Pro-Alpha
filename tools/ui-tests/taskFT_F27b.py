#!/usr/bin/env python3
"""Task FT-F27b (VCA automation, grey line, Merge): lane in the parameter list, renders follow the VCA lane, Merge keeps the sound, 421Brain lanes, .421 round trip.
   python3 tools/ui-tests/taskFT_F27b.py [index.html] [out dir]"""
import sys, os, json, math
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F25a.py'), encoding='utf-8').read()
head = src[:src.index('# for: task FT-F25a')]
exec(compile(head, 'taskFT_F25a_head', 'exec'))
# for: task FT-F27b
OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp'
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139}); pg.wait_for_timeout(500)
    ok(R("typeof FT_HOOKS.vca.merge==='function'&&typeof FT_HOOKS.vca.lane==='function'"), 'hooks exist')
    R("""(()=>{ensureCtx();const mk=n=>{const t=mkTrack('inst','keys',n,'#4c8dff');t.clips.push(mkClip({start:0,len:8,name:'k',notes:[0,2,4,6].map(s=>({p:60,s,l:1.8,v:.8}))}));t.vol=.5;return t};
      const a=mk('A'),c=mk('C'),d=mk('D');S.tracks=[a,c,d];window.__T=n=>S.tracks.find(t=>t.name===n);changed(true)})()""")
    v = R("(()=>{const v=FT_HOOKS.vca.create('Keys');FT_HOOKS.vca.add(v.id,__T('A').id);FT_HOOKS.vca.add(v.id,__T('C').id);return v.id})()"); V = json.dumps(v)
    ok(R("paEnum().some(e=>e.id===FT_HOOKS.vca.lane(%s)&&/VCA/.test(e.label))" % V), 'the VCA level is in the parameter list')
    # VCA lane: 0 dB for beats 0..4, -12 dB from beat 4; C has its own volume lane too
    R("""(()=>{S.pauto=S.pauto||{};S.pauto[FT_HOOKS.vca.lane(%s)]=[{b:0,v:dbN(0)},{b:3.99,v:dbN(0)},{b:4,v:dbN(-12)},{b:8,v:dbN(-12)}];
      S.pauto['t:'+__T('C').id+':vol']=[{b:0,v:SPEC_VOL.n(.5)},{b:8,v:SPEC_VOL.n(.25)}];changed(false)})()""" % V)
    ok(abs(20 * math.log10(R("FT_HOOKS.vca.at(%s,6)" % V)) + 12) < .05, 'the lane value at beat 6 is -12 dB')
    rd = """(async()=>{const bf=await renderMix(48000,0,8,0,false,null,false);const sr=48000,spb=secOf(1),seg=(i0,i1)=>{const r=[];for(const ch of[0]){const d=bf.getChannelData(ch);let s=0;for(let i=i0;i<i1;i++)s+=d[i]*d[i];r.push(Math.sqrt(s/(i1-i0)))}return r[0]};
      return [seg(Math.round(.2*spb*sr),Math.round(1.6*spb*sr)),seg(Math.round(4.2*spb*sr),Math.round(5.6*spb*sr)),Array.from(bf.getChannelData(0))]})()"""
    def solo(n):
        R("(n=>{for(const t of S.tracks)t.solo=t.name===n;changed(true)})(%s)" % json.dumps(n))
    solo('A'); a0, a1, _ = R(rd)
    ok(a0 > 0 and abs(20 * math.log10(a1 / a0) + 12) < .5, 'render: a member without its own lane follows the VCA lane (-12 dB)', (a0, a1))
    solo('D'); d0, d1, _ = R(rd)
    ok(abs(20 * math.log10(d1 / d0)) < .3, 'render: a track outside the VCA is untouched', (d0, d1))
    R("for(const t of S.tracks)t.solo=false;changed(true)")
    full = R(rd)[2]
    nb = R("""(()=>{const L=nbAutoList(),a=L.find(o=>o.k==='vol'&&o.n===String(__T('A').id)),c=L.find(o=>o.k==='vol'&&o.n===String(__T('C').id));
      return {a:!!a&&a.pts.length===12,c:!!c&&c.pts.length>=6,d:!L.some(o=>o.k==='vol'&&o.n===String(__T('D').id))}})()""")
    ok(nb['a'] and nb['c'] and nb['d'], '421Brain lanes: fader x VCA for A, baked for C, none for D', nb)
    R("FT_HOOKS.vca.set(%s,{db:-6})" % V)
    nbS = R("""(()=>{delete S.pauto[FT_HOOKS.vca.lane(%s)];const L=nbAutoList(),c=L.find(o=>o.k==='vol'&&o.n===String(__T('C').id));const m=c.map[64]/SPEC_VOL.v(1);return m})()""" % V)
    ok(abs(20 * math.log10(nbS) + 6) < .05, '421Brain: a static VCA now scales a member own volume lane', nbS)
    R("""S.pauto[FT_HOOKS.vca.lane(%s)]=[{b:0,v:dbN(0)},{b:3.99,v:dbN(0)},{b:4,v:dbN(-12)},{b:8,v:dbN(-12)}];changed(false)""" % V)
    # grey line drawn on C's volume lane
    R("(()=>{const t=__T('C');t.lanes=['p:t:'+t.id+':vol'];renderHeaders();dirty=true})()"); pg.wait_for_timeout(400)
    pg.screenshot(path=os.path.join(OUT, 'ftF27b_dark.png'))
    R("FT_HOOKS.vca.open()"); pg.wait_for_timeout(250)
    ok(R("!!document.querySelector('#ft27Win .ft27b [data-b=mg]')&&/4 automation points/.test(document.querySelector('#ft27Win .ft27b small').textContent)"), 'window shows Automate, Merge and the point count')
    R("document.querySelector('#ft27Win .ft27b [data-b=au]').click()"); pg.wait_for_timeout(150)
    ok(R("__T('A').lanes.includes('p:'+FT_HOOKS.vca.lane(%s))" % V), 'Automate shows the lane under the first member')
    pg.screenshot(path=os.path.join(OUT, 'ftF27b_win_dark.png'))
    rt = R("""(async()=>{const{blob}=await pfPack(curP());const K=await unpackProject(new File([blob],'R.421'));const P=K.project;return JSON.stringify(P.pauto[FT_HOOKS.vca.lane(%s)])===JSON.stringify(S.pauto[FT_HOOKS.vca.lane(%s)])&&P.vca.length===1&&P.tracks.filter(t=>t.vca).length===2})()""" % (V, V))
    ok(rt, '.421 round trip keeps the VCA lane and members')
    R("FT_HOOKS.vca.set(%s,{db:0})" % V)
    full = R(rd)[2]
    x = R("FT_HOOKS.vca.merge(%s)" % V)
    ok(x and x['tracks'] == 2 and x['lanes'] == 2 and R("!S.vca.length&&!__T('A').vca&&!S.pauto[FT_HOOKS.vca.lane(%s)]" % V), 'Merge folds into two volume lanes and removes the VCA', x)
    after = R(rd)[2]
    err = 0; mx = 0; W = 2400; worst = None
    for i in range(0, min(len(full), len(after)) - W, W):
        e0 = math.sqrt(sum(x * x for x in full[i:i + W]) / W); e1 = math.sqrt(sum(x * x for x in after[i:i + W]) / W)
        if e0 > 1e-3:
            mx = max(mx, e0); d = abs(20 * math.log10(max(1e-9, e1) / e0))
            if d > err: err = d; worst = i / 48000
    ok(mx > 0 and err < .25, 'the merged render sounds the same (largest difference per 50 ms window %.3f dB)' % err)
    R("undo()")
    ok(R("S.vca.length===1&&__T('A').vca===%s&&!!S.pauto[FT_HOOKS.vca.lane(%s)]" % (V, V)), 'undo brings the VCA and its lane back')
    pg.emulate_media(color_scheme='light'); R("UI.tmFollow=true;tmApply('blueprint');FT_HOOKS.vca.open()"); pg.wait_for_timeout(400)
    pg.screenshot(path=os.path.join(OUT, 'ftF27b_light.png'))
    errs = [l for l in logs if 'VCA' in str(l) or 'Error' in str(l)]
    ok(not errs, 'no errors logged', errs[:3])
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL)), FAIL)
sys.exit(1 if FAIL else 0)
