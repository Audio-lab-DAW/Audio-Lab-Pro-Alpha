#!/usr/bin/env python3
# for: task NP 7
"""Task NP 7 (lane V): a song with a tempo map in 421Brain. With a stand-in 421Brain: with a tempo map (120 bpm, 60 from beat 4)
   the scene's clips, notes, controller points and audio clips go on the engine's straight beat line (w(b) = secOf(b)*bpm/60),
   play, loop and automation points too, the export (nbBounceOk) goes to 421Brain with its range warped, takes coming back go
   the other way; without a tempo map every call is unchanged; a clip Bounce keeps its own timing; a tempo change sends again.
   python3 tools/ui-tests/taskNP_7.py"""
import sys, os, json
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F14a.py'), encoding='utf-8').read()
exec(compile(src.split("with sync_playwright() as p:")[0].replace('# for: task FT-F14a', ''), 'f14a_head', 'exec'))
STUB = """window.NPC=[];window.NPL=null;const NPAPI={live(o){},
  cmd(c,o){NPC.push([c,JSON.parse(JSON.stringify(o||{}))]);return Promise.resolve({ok:true})},on(f){NPL=f;return()=>{}},
  project(scene,bufs){NPC.push(['project',JSON.parse(JSON.stringify(scene))]);return Promise.resolve({ok:true})},
  record(o){return Promise.resolve({ok:true,takes:[{id:'x',beat:8,frames:10,rate:48000}]})},
  recList(){return Promise.resolve({ok:true,takes:[{id:'y',beat:12}]})},
  bounce(scene,bufs,o){NPC.push(['bounce',JSON.parse(JSON.stringify(scene)),o]);
    const n=Math.round(((o.to-o.from)*60/S.bpm+o.tail)*o.rate),L=new Float32Array(n).fill(.25),R=new Float32Array(n).fill(.25);return Promise.resolve({ok:true,L,R,frames:n,rate:o.rate,realtime:50})}};
  Object.freeze(NPAPI);window.audiolabDesktop=window.audiolabDesktop||{};window.audiolabDesktop.nativeEngine=NPAPI;
  NBE.ready=true;NBE.on=true"""
with sync_playwright() as sync:
    b, pg, logs, R = boot(sync)
    J = lambda c: json.loads(R("JSON.stringify(" + c + ")"))
    pg.evaluate('r => AudioLab.build(r)', {'tracks': [{'name': 'Lead', 'preset': 'acid', 'clips': []}]})
    pg.wait_for_timeout(600)
    R("S.bpm=120;const t=S.tracks[0];t.clips.push(mkClip({start:4,len:4,name:'np7',notes:[{p:57,s:0,l:1,v:.8},{p:60,s:2,l:1,v:.8},{p:62,s:5,l:1,v:.8}]}));t.clips[0].cc={pb:[{b:2,v:.7}]}")
    R(STUB)
    ok(R("typeof npTmApi==='function'&&typeof NPTM==='object'"), 'the block is there (npTmApi, NPTM)')
    ok(R("nbApi()===nbApi()&&typeof nbApi().bounce==='function'&&!!nbApi().recList"), 'one wrapper per engine API (a frozen one too), its calls there')
    # no tempo map: unchanged
    R("S.tempo=[];S.tempoV=(S.tempoV||0)+1;NPC.length=0")
    sc0 = J("nbScene().scene")
    R("nbApi().project(nbScene().scene,[]);nbApi().cmd('play',{beat:6,inMs:0});nbApi().cmd('loop',{on:true,a:5,b:6})")
    c = J("NPC")
    ok(c[0][1] == sc0 and c[1][1] == {'beat': 6, 'inMs': 0} and c[2][1] == {'on': True, 'a': 5, 'b': 6}, 'no tempo map: scene, play and loop unchanged', c[1:])
    ok(not R("nbBounceOk(0,8,null)===false") and R("nbBounceOk(0,8,'x')===false"), 'no tempo map: the export test as before')
    # tempo map: 120 bpm, 60 from beat 4
    R("S.tempo=[{b:4,bpm:60}];S.tempoV=(S.tempoV||0)+1;NPC.length=0")
    ok(R("tmapOn()&&Math.abs(npTmW(6)-8)<1e-9&&Math.abs(npTmW(3)-3)<1e-9&&Math.abs(npTmU(8)-6)<1e-9"), 'w(6)=8, w(3)=3, back again')
    R("nbApi().project(nbScene().scene,[])")
    cl = J("NPC[0][1].nodes[0].clips[0]")
    ns = [(round(n['s'], 6), round(n['l'], 6)) for n in cl['notes']]
    ok(abs(cl['s'] - 4) < 1e-9 and abs(cl['l'] - 8) < 1e-9 and cl['off'] == 0, 'the clip: from beat 4, 4 beats at 60 bpm = 8 engine beats', [cl['s'], cl['l'], cl['off']])
    ok(ns == [(0, 2), (4, 2)], 'notes on the engine line; the note past the clip end left out', ns)
    ok(abs(cl['cc']['pb'][0]['b'] - 4) < 1e-9, 'the pitch bend point too', cl['cc'])
    ok(abs(J("nbScene().scene.nodes[0].clips[0].s") - 4) < 1e-9 and J("S.tracks[0].clips[0].len") == 4, 'the project itself unchanged')
    R("NPC.length=0;nbApi().cmd('play',{beat:6,inMs:20});nbApi().cmd('loop',{on:true,a:5,b:6});nbApi().cmd('loop',{on:false});"
      "nbApi().cmd('auto',{list:JSON.stringify([{n:'1',k:'vol',pts:[0,.5,0,6,1,0],map:[0,1]}])});nbApi().cmd('status')")
    c = J("NPC")
    ok(c[0][1] == {'beat': 8, 'inMs': 20}, 'play from beat 6 = engine beat 8', c[0])
    ok(c[1][1] == {'on': True, 'a': 6, 'b': 8} and c[2][1] == {'on': False}, 'loop 5 to 6 = 6 to 8; loop off unchanged', c[1:3])
    ok(json.loads(c[3][1]['list'])[0]['pts'] == [0, .5, 0, 8, 1, 0] and c[4][0] == 'status', 'automation points warped, the other commands as they are', c[3])
    r = R("nbApi().record({on:false}).then(r=>r.takes[0].beat)")
    r2 = R("nbApi().recList().then(r=>r.takes[0].beat)")
    R("NPR=null;nbApi().on(e=>{window.NPR=e});NPL({ev:'rec',takes:[{id:'x',beat:8,n:1}]})")
    ok(abs(r - 6) < 1e-9 and abs(r2 - 8) < 1e-9 and abs(J("NPR.takes[0].beat") - 6) < 1e-9, 'takes back on the song\'s beats (record, crash list, live)', [r, r2])
    # export
    ok(R("nbBounceOk(0,8,null)===true") and R("nbBounceOk(0,8,'x')===false"), 'the export takes a song with a tempo map (stems by their own path)')
    R("NPC.length=0")
    r = R("nbBounce(48000,4,8,1,null).then(b=>({len:b.length,o:NPC.find(x=>x[0]==='bounce')[2]}))")
    ok(abs(r['o']['from'] - 4) < 1e-9 and abs(r['o']['to'] - 12) < 1e-9 and r['len'] == 5 * 48000, 'export beats 4 to 8: engine 4 to 12, 4 s + the tail', r)
    # a clip's Bounce keeps its own timing
    R("NPC.length=0")
    r = R("bounceRender(S.tracks[0],S.tracks[0].clips[0],null,undefined,undefined,1,'fx').then(()=>{const x=NPC.find(x=>x[0]==='bounce');return{o:x[2],s:x[1].nodes[0].clips[0].l}})")
    ok(r['o']['from'] == 0 and r['o']['to'] == 4 and r['s'] == 4 and R("NPTM.skip===0"), 'a clip Bounce: not warped (task NP 6 rules)', r)
    # a tempo change sends again
    R("NBE.sent='x';NPTM.key='';npTmWatch();NBE.sent='x';S.tempo=[{b:4,bpm:90}];S.tempoV++")
    pg.wait_for_timeout(600)
    ok(R("NBE.sent===''&&NBE.loop==='\\u0000'"), 'a changed tempo map: the project and the loop go again')
    errs = [l for l in logs if 'AudioContext' not in l and '404' not in l and 'native' not in l]
    ok(not errs, 'no console errors', errs[:3])
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
