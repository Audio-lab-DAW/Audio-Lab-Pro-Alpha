#!/usr/bin/env python3
"""Task PF P6 (H37, project file v2): the start screen's recent list shows a song's key and its cover (from Song info), and the visible texts
   name .421 (Project file page, tips, the start screen's Open tile, the close question).
   python3 tools/ui-tests/taskPF_P6.py [index.html]"""
# for: task H37
import sys, os
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
F = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'index.html')
SRC = open(F, encoding='utf-8').read()
FAIL = []
def ok(c, m, d=''):
    print(('ok   ' if c else 'FAIL ') + m + (('   ' + str(d)[:300]) if d != '' else ''), flush=True)
    if not c: FAIL.append(m)
INIT = "if(!sessionStorage.getItem('c1i')){sessionStorage.setItem('c1i','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    cx = b.new_context(viewport={'width': 1400, 'height': 900}); pg = cx.new_page(); logs = []
    pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT)
    pg.goto('https://app.test/index.html', timeout=120000); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(2500)
    r = pg.evaluate("""()=>AudioLab.run(`(async()=>{const c=document.createElement('canvas');c.width=c.height=64;const g=c.getContext('2d');g.fillStyle='#ff0000';g.fillRect(0,0,64,64);
      const u=new Uint8Array(await (await new Promise(r=>c.toBlob(r,'image/png'))).arrayBuffer()),cv=await pfCoverPrep(u);pfCovKeep(cv);
      S.info={title:'Test',key:'A minor',coverId:cv.id};S.tracks[0]&&(S.tracks[0].clips=S.tracks[0].clips||[]);curP().name='PF6 song';curP().dirty=true;
      wsOpen({});await new Promise(r=>setTimeout(r,1500));const row=[...document.querySelectorAll('#wsList .wsRow')].find(x=>x.textContent.includes('PF6 song'));
      if(!row)return{row:false,rows:document.querySelectorAll('#wsList .wsRow').length};const k=row.querySelector('.pfWsKey'),m=row.querySelector('canvas.wsMini');
      const d=m.getContext('2d').getImageData(Math.round(m.width*10/72),Math.round(m.height/2),1,1).data;
      const tile=document.querySelector('#wsList')&&document.body.innerHTML.includes('A .421 song (or an older .audiolab project)');
      return{row:true,key:k&&k.textContent,cov:m.dataset.pfCov,px:[...d],tile}})()`)""")
    ok(r.get('row'), 'the song is in the recent list', r)
    ok(r.get('key') == ' · A minor', 'the key shows in the row', r.get('key'))
    ok(r.get('cov') == '1' and r['px'][0] > 200 and r['px'][1] < 60, 'the cover is drawn at the left of the song map', r.get('px'))
    ok(r.get('tile'), 'the Open tile names .421')
    t = pg.evaluate("""()=>{const pgF=document.querySelector('[data-page="files"]').innerHTML;return{inside:pgF.includes('Inside a .421 file'),old:pgF.includes('Inside a .audiolab file'),
      tips:/\\.audiolab file/.test(JSON.stringify([...document.querySelectorAll('#pfSave,#pfSaveAs,#pfOpen')].map(x=>x.title||x.dataset.tip||'')))}}""")
    ok(t['inside'] and not t['old'], 'the Project file page says Inside a .421 file', t)
    ok(not logs, 'no page errors', logs[:3])
    b.close()
print('taskPF_P6: %s' % ('ok' if not FAIL else 'FAIL ' + ', '.join(FAIL))); sys.exit(1 if FAIL else 0)
