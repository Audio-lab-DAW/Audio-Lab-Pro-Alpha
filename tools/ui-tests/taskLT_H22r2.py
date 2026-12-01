"""Task LT H22 R2 (lane J): loop recording into take lanes; comp by dragging over a lane.
Headless Chromium with its fake microphone (a beep).
  python3 tools/ui-tests/taskLT_H22r2.py [index.html]"""
# for: task LT H22 R2 (lane J)
import sys, os, json
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
IDX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'index.html')
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info)
    else: FAIL.append(m); print('FAIL ', m, info)
src = open(IDX, encoding='utf-8').read()
with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required", "--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"])
    cx = b.new_context(viewport={"width": 1600, "height": 900}, permissions=["microphone"])
    pg = cx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    pg.route("https://app.test/**", lambda r: r.fulfill(body=src, content_type="text/html"))
    pg.goto("https://app.test/"); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=60000); pg.wait_for_timeout(3000)
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    W = lambda ms: pg.wait_for_timeout(ms)
    R("""(async()=>{try{if(play.on)stop()}catch(e){}S.bpm=145;UI.countIn=false;UI.preRoll=0;S.loopRange={a:0,b:4};S.loop=true;const t=mkTrack('audio',null,'Audio 2');S.tracks.push(t);pos=0;changed(true);ensureCtx();syncGraph();await armTrack(t);return 1})()""")
    W(1500)
    T = "S.tracks.find(t=>t.name==='Audio 2')"
    R("$('#bRec').click()"); W(6300); R("$('#bRec').click()"); W(2500)
    tk = json.loads(R("JSON.stringify(%s.tk||null)" % T))
    ok(tk and len(tk['P']) >= 3, 'a loop take with several passes becomes take lanes', tk and [(q['k'], round(q['x0'], 2), round(q['x1'], 2)) for q in tk['P']])
    if not tk: print('%d/%d' % (N[1], N[0])); sys.exit(1)
    ok(R("JSON.stringify(%s.lanes.filter(k=>/^tk:/.test(k)))" % T) == json.dumps(['tk:%d' % q['k'] for q in reversed(tk['P'])], separators=(',', ':')), 'one lane row per pass under the track, newest on top')
    cl = json.loads(R("JSON.stringify(%s.clips.filter(c=>c.ltTk).map(c=>({s:c.start,l:c.len,o:c.off,k:c.ltPass})))" % T))
    full = [q for q in tk['P'] if q['x0'] < 1e-9 and q['x1'] > tk['L'] - 1e-9]
    ok(len(cl) == 1 and abs(cl[0]['s']) < 1e-9 and abs(cl[0]['l'] - 4) < 1e-6 and cl[0]['k'] == full[-1]['k'] and abs(cl[0]['o'] - (tk['o'] + (cl[0]['k'] - 1) * tk['L'])) < 1e-6, 'the track plays the last full pass over the loop', cl)
    ok(R("!!document.querySelector('#hdrin .lhd[data-ek^=\"tk:\"]')&&!document.querySelector('#hdrin .lhd[data-ek^=\"tk:\"] [data-la=\"w\"]')"), 'take lane headers, without the automation buttons')
    k1 = full[0]['k']
    # drag across the first full take's lane, beats 1 to 3
    pos = json.loads(R("""(()=>{const t=%s,i=S.tracks.indexOf(t),j=t.lanes.indexOf('tk:%d');V.ppb=Math.max(V.ppb,60);V.x=0;V.y=Math.max(0,TRY[i]-40);layoutRows();drawArr();const r=arr.getBoundingClientRect(),y=AY+TRY[i]+V.th+j*LH-V.y+LH/2,xb=b=>X0+(b-V.x)*V.ppb;return JSON.stringify({x1:r.left+xb(1)*ZOOM,x2:r.left+xb(3)*ZOOM,y:r.top+y*ZOOM})})()""" % (T, k1)))
    pg.mouse.move(pos['x1'], pos['y']); pg.mouse.down(); pg.mouse.move((pos['x1'] + pos['x2']) / 2, pos['y'], steps=4); pg.mouse.move(pos['x2'], pos['y'], steps=4); pg.mouse.up(); W(300)
    cl = json.loads(R("JSON.stringify(%s.clips.filter(c=>c.ltTk).sort((a,b)=>a.start-b.start).map(c=>({s:c.start,l:c.len,o:c.off,k:c.ltPass,fi:c.fi,fo:c.fo})))" % T))
    ok(len(cl) == 3 and [c['k'] for c in cl] == [full[-1]['k'], k1, full[-1]['k']] and abs(cl[1]['s'] - 1) < 1e-6 and abs(cl[1]['l'] - 2) < 1e-6, 'dragging over beats 1 to 3 of an earlier take puts it into the comp', [(c['s'], c['l'], c['k']) for c in cl])
    ok(all(abs(c['o'] - (tk['o'] + (c['k'] - 1) * tk['L'] + c['s'])) < 1e-6 for c in cl), 'each comp piece reads its own pass at the same loop position')
    ok(cl[0]['fo'] > 0 and cl[1]['fi'] > 0 and cl[1]['fo'] > 0 and cl[2]['fi'] > 0 and cl[0]['fi'] == 0, 'short fades only at the joins')
    # the audio: the comp's middle piece is sample for sample pass k1
    same = R("""(()=>{const t=%s,T=t.tk,B=BUFS.get(T.buf).buf,d=B.getChannelData(0),sr=B.sampleRate,c=t.clips.filter(c=>c.ltTk).sort((a,b)=>a.start-b.start)[1],i0=Math.round(c.off*60/S.bpm*sr),i1=Math.round((T.o+(%d-1)*T.L+1)*60/S.bpm*sr);let e=0;for(let i=0;i<2000;i++)e=Math.max(e,Math.abs(d[i0+i]-d[i1+i]));return e})()""" % (T, k1))
    ok(same < 1e-6, 'the comp piece starts at the chosen pass in the take audio (difference %.2g)' % same)
    R("""(()=>{const t=%s,i=S.tracks.indexOf(t),j=t.lanes.indexOf('tk:%d');return 1})()""" % (T, full[-1]['k']))
    R("undo()"); W(200)
    ok(R("%s.clips.filter(c=>c.ltTk).length" % T) == 1, 'undo brings the previous comp back')
    # click a lane header: the whole take
    R("document.querySelector('#hdrin .lhd[data-ek=\"tk:%d\"]').click()" % k1); W(200)
    cl = json.loads(R("JSON.stringify(%s.clips.filter(c=>c.ltTk).map(c=>c.ltPass))" % T))
    ok(cl == [k1], 'a click on a take header uses that whole take', cl)
    sv = json.loads(R("JSON.stringify(JSON.parse(JSON.stringify(S)).tracks.find(t=>t.name==='Audio 2'))"))
    ok(sv.get('tk') and sv['tk']['comp'] and any(k.startswith('tk:') for k in sv['lanes']), 'the takes and the comp are saved with the song')
    ok(R("(()=>{const c=document.createElement('canvas').getContext('2d');ltTkDraw(c,1600,900);return 1})()") == 1, 'the lanes draw without errors')
    R("ltTkShow(%s,false)" % T); ok(not R("ltTkShown(%s)" % T) and R("!!%s.tk" % T), 'take lanes hide (and the takes stay)')
    R("ltTkFlat(%s)" % T); ok(not R("!!%s.tk" % T) and R("%s.clips.length" % T) >= 1 and not R("%s.clips.some(c=>c.ltTk)" % T), 'flatten keeps the comp clips and drops the lanes')
    # the native engine's path: a clip with ltLoop through the hook
    r = json.loads(R("""(()=>{const t=mkTrack('audio',null,'N');S.tracks.push(t);const b=ctx.createBuffer(1,Math.round(44100*60/120*13),44100),id=addBuf(b);S.bpm=120;const C=mkClip({start:0,len:4,off:5,buf:id,dur:b.duration,name:'N take'});t.clips.push(C);C.ltLoop={a:0,L:4,o:1,n:3};LT_HOOKS.takeLanes(t,C);return JSON.stringify(t.tk&&t.tk.P.map(p=>[p.k,p.x0,p.x1]))})()"""))
    ok(r == [[0, 3, 4], [1, 0, 4], [2, 0, 4], [3, 0, 4]], "the native engine's loop take (clip.ltLoop) gets the same lanes", r)
    ok(not errs, 'no page errors', errs[:3])
    b.close()
print('%d/%d' % (N[1], N[0]))
sys.exit(1 if FAIL else 0)
