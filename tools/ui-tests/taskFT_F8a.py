#!/usr/bin/env python3
# for: task FT-F8a
"""Task FT-F8a (lane I2): clip launcher part 1, clip slots and scenes.
   python3 tools/ui-tests/taskFT_F8a.py [index.html] [out dir]"""
import sys, os, json
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong  # task WS-F: the test songs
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
    b = p.chromium.launch(args=ARGS)
    pg = b.new_context(viewport={'width': 2194, 'height': 1139}, device_scale_factor=1.75).new_page(); logs = []
    def con(m):
        if (m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load resource' not in m.text) or (m.type == 'warning' and 'nominal range' not in m.text and 'GPU stall' not in m.text and 'willReadFrequently' not in m.text): logs.append(m.type + ': ' + m.text[:200])
    pg.on('console', con); pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT)
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3500)
    pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}}")
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    J = lambda c: json.loads(R("JSON.stringify(" + c + ")"))
    ok(R("typeof FT_HOOKS.clipSlots") == 'object', 'hook FT_HOOKS.clipSlots exists')
    ok(R("['ses.panel','ses.fromSections','ses.capture'].every(i=>SCA.some(a=>a.id===i))") == True, 'three commands in the registry')
    # a song with two sections and a MIDI track split over two clips
    R("""(()=>{const t=mkTrack('inst','keys','Keys');S.tracks.push(t);const bl=barStart(1)-barStart(0);
      t.clips.push(mkClip({start:0,len:bl,name:'A1',notes:[{p:60,s:0,l:1,v:.8},{p:64,s:2,l:3,v:.8}]}));
      t.clips.push(mkClip({start:bl,len:bl,name:'A2',off:1,notes:[{p:67,s:1,l:1,v:.8},{p:50,s:0,l:1,v:.8}]}));
      S.sections=[{id:'sA',name:'Verse',start:0,len:2*bl,color:'#48f'},{id:'sB',name:'Drop',start:2*bl,len:bl,color:'#f84'}];window.__t=t;window.__bl=bl;changed(true)})()""")
    before = R("JSON.stringify(S.tracks.map(t=>t.clips))")
    u0 = R("UNDO.length")
    R("FT_HOOKS.clipSlots.open()"); pg.wait_for_timeout(200)
    ok(pg.locator('.ftl8').is_visible(), 'panel opens')
    ok('No scenes yet' in pg.inner_text('.ftl8'), 'empty state explains scenes')
    pg.click('.ftl8 .h [data-a=secs]'); pg.wait_for_timeout(200)
    ok(R("UNDO.length") == u0 + 1, 'scenes from sections is one undo step')
    ok(J("S.ses.sc.map(x=>x.n)") == ['Verse', 'Drop'], 'one scene per section', J("S.ses.sc.map(x=>x.n)"))
    sl = J("FT_HOOKS.clipSlots.slot(__t.id,S.ses.sc[0].id)")
    ok(sl and abs(sl['len'] - 2 * R("__bl")) < 1e-6, 'verse slot is the section long', sl and sl['len'])
    ok(sl and sorted([(n['p'], n['s']) for n in sl['notes']]) == sorted([(60, 0), (64, 2), (67, R("__bl"))]), 'notes merged at their song positions (the one before the clip offset left out)', sl and sl['notes'])
    ok(sl and abs([n for n in sl['notes'] if n['p'] == 64][0]['l'] - 2) < 1e-6, 'a note crossing the clip end is cut at the clip end')
    ok(R("JSON.stringify(S.tracks.map(t=>t.clips))") == before, 'the arrangement is unchanged by making scenes')
    ok(pg.locator('.ftl8 .sl.full').count() >= 1, 'filled slots drawn')
    pg.wait_for_timeout(200); pg.screenshot(path=os.path.join(OUT, 'ft_f8a_panel.png'))
    # slot clips never play: the render list of the arrangement does not see them
    ok(R("S.tracks.every(t=>t.clips.every(c=>!FT_HOOKS.clipSlots.find(c.id)))") == True, 'slot clips are not arrangement clips')
    # edit in the piano roll
    ok(R("(()=>{const sc=S.ses.sc[0].id;FT_HOOKS.clipSlots.state.sel=[String(__t.id),sc];return ftF8Edit(__t.id,sc)})()") == True, 'a MIDI slot clip opens in the piano roll')
    pg.wait_for_timeout(300)
    ok(R("!!(PR.open&&prClip()&&prClip().c===FT_HOOKS.clipSlots.slot(__t.id,S.ses.sc[0].id))") == True, 'prClip finds the slot clip')
    R("(()=>{pushUndo();prClip().c.notes.push({p:72,s:1,l:1,v:.7});changed(false)})()")
    ok(R("FT_HOOKS.clipSlots.slot(__t.id,S.ses.sc[0].id).notes.length") == 4, 'an edit lands in the slot')
    R("closePR()")
    # new MIDI clip in an empty slot of the drop scene for a second track
    R("(()=>{const t2=mkTrack('inst','sub','Bass');S.tracks.push(t2);window.__t2=t2;changed(true)})()")
    R("ftF8New(__t2.id,S.ses.sc[1].id)"); pg.wait_for_timeout(200)
    ok(R("!!FT_HOOKS.clipSlots.slot(__t2.id,S.ses.sc[1].id)") == True, 'new MIDI clip in an empty slot')
    R("closePR()")
    # move with drag semantics and duplicate into the next scene (creates one)
    R("FT_HOOKS.clipSlots.move([String(__t2.id),S.ses.sc[1].id],[String(__t2.id),S.ses.sc[0].id],false)")
    ok(R("!!FT_HOOKS.clipSlots.slot(__t2.id,S.ses.sc[0].id)&&!FT_HOOKS.clipSlots.slot(__t2.id,S.ses.sc[1].id)") == True, 'move to another slot')
    ok(R("ftF8DupNext(__t.id,S.ses.sc[0].id).id===S.ses.sc[1].id")==True, 'duplicate into the next scene')
    ok(R("ftF8DupNext(__t.id,S.ses.sc[1].id).id===S.ses.sc[2].id&&!!FT_HOOKS.clipSlots.slot(__t.id,S.ses.sc[2].id)") == True, 'duplicate into the next scene adds a scene at the end')
    # capture the selection
    R("SELR={b0:0,b1:__bl,r0:S.tracks.indexOf(__t),r1:S.tracks.indexOf(__t)}")
    sc = J("FT_HOOKS.clipSlots.capture()")
    ok(sc and sc['n'].startswith('Bars 1 to 1'), 'capture names the scene by its bars', sc)
    ok(R("FT_HOOKS.clipSlots.slot(__t.id,S.ses.sc[S.ses.sc.length-1].id).notes.length") == 2, 'capture keeps the notes of the range')
    R("SELR=null")
    # place the verse scene at bar 5: it overwrites that range
    R("(()=>{const bl=__bl;__t.clips.push(mkClip({start:4*bl,len:4*bl,name:'Long',notes:[{p:40,s:0,l:1,v:.8},{p:41,s:3*bl,l:1,v:.8}]}))})()")
    n = R("FT_HOOKS.clipSlots.place(S.ses.sc[0].id,4*__bl)")
    ok(n >= 2 and R("__t2.clips.some(c=>Math.abs(c.start-4*__bl)<1e-6)") == True, 'scene placed on its tracks', n)
    cl = J("__t.clips.filter(c=>c.start>=4*__bl-1e-6).sort((a,b)=>a.start-b.start).map(c=>[c.start/__bl,c.len/__bl,c.name])")
    ok([round(x[0], 3) for x in cl] == [4, 6] and round(cl[0][1], 3) == 2 and round(cl[1][1], 3) == 2, 'the range is cleared and the rest of the long clip kept', cl)
    ok(R("__t.clips.every(c=>!c.link)") == True, 'placed copies are plain copies')
    # save, reopen through the .421 file: the scenes round-trip
    rt = R("""(async()=>{const p=curP();const{blob}=await pfPack(p);const K=await unpackProject(new File([blob],'Ses.421'));const s=K.project.ses;
      return JSON.stringify(s)===JSON.stringify(S.ses)?'same':JSON.stringify(s).slice(0,200)})()""")
    ok(rt == 'same', 'the .421 project file keeps the scenes and slots', rt)
    # undo takes it all back, step by step
    k = R("UNDO.length") - u0
    for _ in range(k): R("undo()")
    ok(R("!S.ses") == True, 'undo removes the scenes')
    # Light look
    R("FT_HOOKS.clipSlots.fromSections()"); pg.emulate_media(color_scheme='light'); R("(()=>{UI.tmFollow=true;tmApply('blueprint')})()"); pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(OUT, 'ft_f8a_light.png'))
    pg.keyboard.press('Escape'); R("FT_HOOKS.clipSlots.close()")
    ok(not pg.locator('.ftl8').is_visible(), 'panel closes')
    ok(not logs, 'no console errors', logs)
    b.close()
print('FAILED' if FAIL else 'all %d ok' % N[0]); sys.exit(1 if FAIL else 0)
