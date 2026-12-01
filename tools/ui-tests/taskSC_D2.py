#!/usr/bin/env python3
"""Task SC-D2 (science look, lane G): W7 orbit loader in the Split sheet title, W8 picture while Audio to MIDI analyses.
   python3 tools/ui-tests/taskSC_D2.py [index.html] [shots-dir]"""
# for: task SC-D2 (lane G)
import sys, json, os
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
SH = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] != '-' else None
ARGS = ["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
INIT = "if(!localStorage.getItem('audiolab-ui'))localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))"
FAIL = []
def ok(c, m, d=''):
    print(('ok   ' if c else 'FAIL ') + m + (('   ' + str(d)) if d != '' else ''), flush=True)
    if not c: FAIL.append(m)
with sync_playwright() as p:
    src = open(F, encoding='utf-8').read(); logs = []
    ctx = p.chromium.launch(args=ARGS).new_context(viewport={"width": 1254, "height": 651}, device_scale_factor=1.75); pg = ctx.new_page()
    pg.on('console', lambda m: logs.append(m.text[:300]) if m.type == 'error' and 'fetching the script' not in m.text and 'icons.json' not in m.text else None)
    pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=src) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT); pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=90000); pg.wait_for_timeout(3000)
    pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}}")
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    J = lambda c: (lambda v: None if v is None else json.loads(v))(R("JSON.stringify(" + c + ")"))
    R("UI.lkMotion='ambient';lkApply();AT.reduce=false"); pg.wait_for_timeout(300)
    dark = lambda: R("document.body.classList.remove('lite')")
    # W7: a fake job through the real sheet
    dark()
    R("""(()=>{window.__j=sgJob({kind:'quick',name:'Test',len:44100*20,sr:44100,stems:['Drums','Bass','Vocals','Other'].map((n,i)=>({name:n,col:'#4cc9f0',k:i}))});const m=document.createElement('div');m.id='scT';m.className='modal';document.body.appendChild(m);sgSheet(m,__j);return 1})()""")
    pg.wait_for_timeout(500)
    ok(J("!!document.querySelector('#scT .scSgO .mdorb')"), 'W7: loader in the title')
    R("__j.phase='run';__j.fin=__j.total*.4;__j.ui.forEach(f=>f())"); pg.wait_for_timeout(200)
    ok(J("document.querySelector('#scT .scSgO .mdorb').getAttribute('aria-valuenow')") == '40', 'W7: shows the real progress', J("document.querySelector('#scT .scSgO .mdorb').getAttribute('aria-valuenow')"))
    if SH: os.makedirs(SH, exist_ok=True); pg.screenshot(path=os.path.join(SH, 'scD2_w7_dark.png'))
    R("document.body.classList.add('lite')"); pg.wait_for_timeout(200)
    ok(J("getComputedStyle(document.querySelector('#scT .scSgO')).display") == 'none', 'W7: nothing in Light mode')
    if SH: pg.screenshot(path=os.path.join(SH, 'scD2_w7_light.png'))
    dark()
    R("__j.on=[1,1,1,1];__j.lv=[-10,-12,-14,-16];__j.phase='done';__j.ui.forEach(f=>{try{f()}catch(e){}})"); ok(J("document.querySelector('#scT .scSgO').hidden"), 'W7: gone when done')
    R("document.getElementById('scT').remove()")
    # W8: open Audio to MIDI on an audio clip; hold the analysis to look at the waiting picture
    R("""(()=>{const t=S.tracks.find(x=>x.kind==='audio'&&x.clips.some(c=>c.buf&&BUFS.has(c.buf)));window.__a2=t?[t.id,t.clips.find(c=>c.buf&&BUFS.has(c.buf)).id]:null;return 1})()""")
    have = J("window.__a2")
    if not have:
        R("""(()=>{const sr=44100,b=ctx.createBuffer(1,sr*4,sr),d=b.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=.4*Math.sin(2*Math.PI*220*i/sr)*Math.exp(-(i%(sr/2))/sr*3);const id='sctest';BUFS.set(id,{buf:b});const t=mkTrack('audio');t.clips.push({id:rid(),name:'tone',start:0,len:8,off:0,buf:id});S.tracks.push(t);window.__a2=[t.id,t.clips[0].id];return 1})()""")
    R("window.__st=window.setTimeout;window.setTimeout=function(f,ms){if(ms===30){window.__hold=f;return 0}return window.__st.apply(this,arguments)};const [ti,ci]=__a2;const t=S.tracks.find(x=>x.id===ti);openA2M(t,t.clips.find(x=>x.id===ci))")
    pg.wait_for_timeout(700); dark(); R('AT.reduce=false;SCI.refresh()'); pg.wait_for_timeout(200)
    ok(J("!!document.getElementById('scA2C')"), 'W8: picture while analysing')
    g = J("(()=>{const r=document.getElementById('scA2C').getBoundingClientRect(),s=document.getElementById('a2mS').getBoundingClientRect();return{w:r.width,h:r.height,sx:s.x,rr:r.right}})()")
    ok(g['w'] > 300 and g['rr'] <= g['sx'] + 1, 'W8: covers the note area only, not the side panel', g)
    dark(); n0 = J("SCI.frames()"); pg.wait_for_timeout(600); ok(J("SCI.frames()") - n0 >= 3, 'W8: moves while waiting', J("SCI.frames()") - n0)
    if SH: pg.screenshot(path=os.path.join(SH, 'scD2_w8_dark.png'))
    R("document.body.classList.add('lite')"); pg.wait_for_timeout(300)
    ok(J("getComputedStyle(document.getElementById('scA2C')).display") == 'none', 'W8: nothing in Light mode')
    if SH: pg.screenshot(path=os.path.join(SH, 'scD2_w8_light.png'))
    dark(); R("window.setTimeout=window.__st;__hold()"); pg.wait_for_timeout(1500)
    ok(J("!document.getElementById('scA2C')"), 'W8: removed with the first result')
    ok(J("SCI.views()") == 0, 'no view left running', J("SCI.views()"))
    n0 = J("SCI.frames()"); pg.wait_for_timeout(800); ok(J("SCI.frames()") == n0, 'idle: nothing drawn per frame')
    R("UI.scOn=false;SCI.refresh()"); R("const [ti,ci]=__a2;const t=S.tracks.find(x=>x.id===ti);openA2M(t,t.clips.find(x=>x.id===ci))"); pg.wait_for_timeout(500)
    ok(J("!document.getElementById('scA2C')"), 'Science drawings off: no picture')
    ok(not logs, 'no console errors', logs[:3])
print('FAIL' if FAIL else 'all ok'); sys.exit(1 if FAIL else 0)
