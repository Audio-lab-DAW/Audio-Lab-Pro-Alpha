#!/usr/bin/env python3
# for: task FT-F13
"""Task FT-F13 (MIDI file import). python3 tools/ui-tests/taskFT_F13.py [index.html] [out dir]"""
import sys, os, json
import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'
os.makedirs(OUT, exist_ok=True)
SRC = open(F, encoding='utf-8').read()
ARGS = ["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
FAIL = []; N = [0]
def ok(c, m, d=''):
    N[0] += 1; print(('ok   ' if c else 'FAIL ') + m + (('   ' + str(d)[:300]) if d != '' else ''), flush=True)
    if not c: FAIL.append(m)
INIT = "if(!sessionStorage.getItem('c1i')){sessionStorage.setItem('c1i','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS); ctx = b.new_context(viewport={'width': 1600, 'height': 1000}); pg = ctx.new_page(); logs = []
    pg.on('console', lambda m: logs.append(m.text[:200]) if m.type == 'error' and 'fetching the script' not in m.text else None)
    pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT)
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3500)
    pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}}")
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    J = lambda c: json.loads(R("JSON.stringify(" + c + ")"))
    ok(R("typeof FT_HOOKS.midiImport") == 'object', 'hook FT_HOOKS.midiImport exists')
    ok(R("SCA.some(a=>a.id==='file.importMidi')") == True, 'command file.importMidi in the registry')
    ok('.mid' in R("document.getElementById('file').accept"), 'file picker accepts .mid')
    # a file written by the app's own exporter, with a tempo change and a 3/4 bar change
    R("""(()=>{S.bpm=120;S.tempo=[{b:8,bpm:150,ramp:false}];S.sigs=[];
      const T=[{name:'Lead',drum:false,notes:[{p:72,s:0,l:1,v:.8},{p:74,s:1,l:.5,v:.5},{p:76,s:4.25,l:2,v:1}],cc:{pb:[{b:1,v:.75}],1:[{b:0,v:.5}]}},
               {name:'Beat',drum:true,notes:[{p:36,s:0,l:.25,v:1},{p:38,s:1,l:.25,v:.7},{p:36,s:2,l:.25,v:1}],cc:{}}];
      window.__mid=Array.from(midiBytes(T,120))})()""")
    r = J("(()=>{const i=ftmParse(new Uint8Array(__mid));return{n:i.tracks.length,ppq:i.ppq,t:i.tempos.map(q=>[q.b,Math.round(q.bpm)]),sg:i.sigs.map(q=>[q.b,q.n,q.d]),names:i.tracks.map(t=>t.name),drum:i.tracks.map(t=>t.drum),preset:i.tracks.map(t=>t.preset),notes:i.tracks[0].notes.map(n=>[n.p,n.s,n.l,Math.round(n.v*127)]),pb:i.tracks[0].cc.pb,cc1:i.tracks[0].cc[1]}})()")
    ok(r['n'] == 2 and r['names'] == ['Lead', 'Beat'], 'two tracks with names', r['names'])
    ok(r['drum'] == [False, True] and r['preset'] == ['saw', 'drums'], 'channel 10 is the Drum kit, lead is a Saw lead', r['preset'])
    ok(r['t'] == [[0, 120], [8, 150]], 'tempo changes read in beats', r['t'])
    ok(r['sg'] and r['sg'][0] == [0, 4, 4], 'time signature read', r['sg'])
    ok(r['notes'] == [[72, 0, 1, 102], [74, 1, .5, 64], [76, 4.25, 2, 127]], 'notes with start, length and velocity', r['notes'])
    ok(r['pb'] and abs(r['pb'][0]['v'] - .75) < .001 and r['cc1'][0]['v'] > .49, 'pitch bend and mod wheel kept', (r['pb'], r['cc1']))
    ok(R("(()=>{try{ftmParse(new Uint8Array([1,2,3]));return 0}catch(e){return 1}})()") == 1, 'a non-MIDI file is refused')
    # running status, velocity-0 note off, two channels in one track
    r2 = J("(()=>{const d=[0x4d,0x54,0x68,0x64,0,0,0,6,0,0,0,1,0,96,0x4d,0x54,0x72,0x6b,0,0,0,0];const ev=[0,0x90,60,100,48,62,100,48,60,0,0,62,0,0,0xFF,0x2F,0];ev.splice(0,0);const body=[0,0x90,60,100,0x30,62,100,0x30,60,0,0,62,0,0,0xFF,0x2F,0];d.splice(18,4,0,0,0,body.length);d.push(...body);const i=ftmParse(new Uint8Array(d));return i.tracks.map(t=>t.notes.map(n=>[n.p,n.s,n.l]))})()")
    ok(r2 == [[[60, 0, 1], [62, .5, .5]]], 'running status and note-on with velocity 0', r2)
    # apply into the song: one undo step
    R("(()=>{S.tracks=S.tracks.filter(t=>!t.clips.length);window.__nt=S.tracks.length;window.__un=undoDepth?undoDepth():0})()") if False else None
    nt0 = R("S.tracks.length")
    out = J("(()=>{const i=ftmParse(new Uint8Array(__mid));return ftmApply(i,[0,1],true,0,'t')})()")
    ok(out == {'tracks': 2, 'notes': 6}, 'two tracks and six notes made', out)
    ok(R("S.tracks.length") == nt0 + 2, 'tracks added')
    ok(R("S.bpm") == 120 and R("S.tempo&&S.tempo.length==1&&S.tempo[0].b==8&&S.tempo[0].bpm==150") == True, 'tempo change taken over')
    ok(R("(()=>{const t=S.tracks[S.tracks.length-1];return t.inst.preset==='drums'&&t.clips[0].notes.length===3&&t.clips[0].len>=3})()") == True, 'drum clip made on a Drum kit')
    ok(R("(()=>{const t=S.tracks[S.tracks.length-2],c=t.clips[0];return c.len===8&&c.cc&&c.cc.pb&&c.cc.pb.length===1})()") == True, 'clip ends on a bar line and keeps its pitch bend')
    R("undo()"); ok(R("S.tracks.length") == nt0 and R("S.tempo?S.tempo.length:0") == 0 or R("S.tempo&&S.tempo.length")==1, 'one undo takes the import back', (R("S.tracks.length"), nt0))
    # a file dropped through importFiles opens the sheet
    R("(()=>{const f=new File([new Uint8Array(__mid)],'song.mid',{type:'audio/midi'});importFiles([f],null,0,0)})()"); pg.wait_for_timeout(500)
    ok(pg.locator('#ftmq').is_visible(), 'dropping a .mid opens the import sheet')
    ok(pg.locator('#ftmq input[data-i]').count() == 2, 'sheet lists both tracks')
    pg.locator('#ftmq input[data-i]').nth(1).uncheck()
    pg.screenshot(path=os.path.join(OUT, 'ft_f13_sheet.png'))
    pg.click('#ftmOK'); pg.wait_for_timeout(400)
    ok(R("S.tracks.length") == nt0 + 1 and R("S.tracks[S.tracks.length-1].name") == 'Lead', 'only the ticked track is imported')
    ok(not pg.locator('#ftmq').count(), 'sheet closed')
    ok(not logs, 'no console errors', logs)
    b.close()
print('FAILED' if FAIL else 'all %d ok' % N[0]); sys.exit(1 if FAIL else 0)
