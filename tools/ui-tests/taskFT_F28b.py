#!/usr/bin/env python3
# for: task FT-F28b
"""Task FT-F28b (lane I2): Mastering page export: the album mixed sample by sample, CD WAV with a cue sheet, one WAV per song
   gapless, limiter, same bytes twice, the album title in the .421 file. python3 tools/ui-tests/taskFT_F28b.py [index.html] [out dir]"""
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
SINE = "((sec,a,f)=>{const sr=ctx.sampleRate,n=Math.round(sec*sr),b=new AudioBuffer({numberOfChannels:2,length:n,sampleRate:sr});for(let c=0;c<2;c++){const d=b.getChannelData(c);for(let i=0;i<n;i++)d[i]=a*Math.sin(2*Math.PI*f*i/sr)}return b})"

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
    AJ = lambda c: json.loads(R("(async()=>JSON.stringify(await " + c + "))()"))
    ok(R("typeof FT_HOOKS.album.exportAlbum==='function'&&SCA.some(c=>c.id==='album.export')") is True, 'hook FT_HOOKS.album.exportAlbum and command album.export')
    R("(()=>{if(play.on)stop();ensureCtx();delete S.alb})()")
    # song A 3 s at 44.1k-independent rate (ctx rate), song B 2 s; pause 1.5 s; B fades in 0.5 s
    R("(()=>{FT_HOOKS.album.open();FT_HOOKS.album.addBuf(" + SINE + "(3,.5,441),'Song \"A\"');FT_HOOKS.album.addBuf(" + SINE + "(2,.25,220.5),'Song B');S.alb.it[1].gap=1.5;S.alb.it[1].fi=.5;S.alb.it[0].g=-6;changed(false)})()")
    pg.wait_for_function("()=>AudioLab.run('S.alb.it.every(x=>x.lu!=null)')", timeout=20000)
    # the mix at the context's own rate: song A times its gain, song B's fade in follows ftF28Env
    mx = AJ("""(async()=>{const sr=ctx.sampleRate,X=await FT_HOOKS.album.mix(sr),L=X.L,A=S.alb.it[0],B=S.alb.it[1],bA=BUFS.get(A.buf).buf,bB=BUFS.get(B.buf).buf;let e=0;
      for(const i of[100,sr,2*sr+7]){e=Math.max(e,Math.abs(X.ch[0][i]-bA.getChannelData(0)[i]*FT_HOOKS.album.env(A,3,i/sr)))}
      const o=Math.round(L[1].t0*sr);for(const j of[10,Math.round(.25*sr),Math.round(1.5*sr)])e=Math.max(e,Math.abs(X.ch[1][o+j]-bB.getChannelData(1)[j]*FT_HOOKS.album.env(B,2,j/sr)));
      let gap=0;for(let i=Math.round(3*sr)+2;i<o-2;i++)gap=Math.max(gap,Math.abs(X.ch[0][i]));return{e,gap,N:X.N,want:Math.ceil(6.5*sr)}})()""")
    ok(mx['e'] < 1e-6 and mx['gap'] == 0 and mx['N'] == mx['want'], 'the mix follows the layout, gains and fades sample by sample; the pause is silence', mx)
    R("FT_HOOKS.album.state().el.querySelector('[data-a=\"title\"]').value='Night \"Drive\"';FT_HOOKS.album.state().el.querySelector('[data-a=\"title\"]').dispatchEvent(new Event('change'))")
    ok(R("S.alb.n") == 'Night "Drive"', 'the album title field sets S.alb.n')
    cd = AJ("""(async()=>{const r=await FT_HOOKS.album.exportAlbum('cd',{save:false});const td=new TextDecoder(),w=r.files[0].data,dv=new DataView(w.buffer,w.byteOffset);
      return{names:r.files.map(f=>f.name),cue:td.decode(r.files[1].data),sr:dv.getUint32(24,true),bps:dv.getUint16(34,true),nc:dv.getUint16(22,true),data:dv.getUint32(40,true),N:r.N,marks:r.marks,lim:r.lim.on,warn:r.warn}})()""")
    ok(cd['names'] == ['Night -Drive-.wav', 'Night -Drive-.cue'], 'CD export: the WAV and the cue sheet, named after the album', cd['names'])
    ok(cd['sr'] == 44100 and cd['bps'] == 16 and cd['nc'] == 2 and cd['data'] == cd['N'] * 4, 'the WAV is 44.1 kHz, 16 bit, stereo, the whole album', [cd['sr'], cd['bps'], cd['data'], cd['N']])
    ok(all(k['m'] % 588 == 0 for k in cd['marks']) and cd['marks'][1]['m'] == round(4.5 * 44100 / 588) * 588 and cd['marks'][1]['pg'] == 3 * 44100, 'track marks on CD frames: song 2 at 4.5 s, its pause from 3 s', cd['marks'])
    cue = cd['cue']
    ok('TITLE "Night \'Drive\'"' in cue and 'TRACK 02 AUDIO' in cue and 'INDEX 00 00:03:00' in cue and 'INDEX 01 00:04:38' in cue and 'TITLE "Song \'A\'"' in cue and 'FILE "Night -Drive-.wav" WAVE' in cue, 'the cue sheet: titles, the pause as INDEX 00, the start as INDEX 01', cue)
    ok(cd['lim'] is False and any('4 s' in x for x in cd['warn']), 'no limiting under -1 dBTP; a song shorter than 4 s is noted', cd['warn'])
    same = R("""(async()=>{const a=await FT_HOOKS.album.exportAlbum('cd',{save:false}),b=await FT_HOOKS.album.exportAlbum('cd',{save:false});const x=a.files[0].data,y=b.files[0].data;if(x.length!==y.length)return false;for(let i=0;i<x.length;i++)if(x[i]!==y[i])return i;return true})()""")
    ok(same is True, 'two exports give the same bytes', same)
    sg = AJ("""(async()=>{const r=await FT_HOOKS.album.exportAlbum('hr',{save:false});return{names:r.files.map(f=>f.name),len:r.files.map(f=>(f.data.length-44)/6),N:r.N,m:r.marks.map(k=>k.m),bps:new DataView(r.files[0].data.buffer).getUint16(34,true)}})()""")
    ok(sg['names'] == ['01 Song -A-.wav', '02 Song B.wav'] and sg['bps'] == 24, 'one WAV per song, 24 bit', sg['names'])
    ok(sg['len'][0] == sg['m'][1] and sg['len'][0] + sg['len'][1] == sg['N'], 'gapless: song 1 runs to song 2\'s mark (with the pause), together the whole album', sg)
    # hot album: the limiter catches it
    R("S.alb.it[0].g=8;changed(false)")
    hot = AJ("(async()=>{const r=await FT_HOOKS.album.exportAlbum('songs',{save:false});return{lim:r.lim.on,pk:r.pk}})()")
    ok(hot['lim'] is True and hot['pk'] < 0.95, 'a song over -1 dBTP: the safety limiter catches it', hot)
    R("S.alb.it[0].g=-6;changed(false)")
    rt = R("""(async()=>{const{blob}=await pfPack(curP());const K=await unpackProject(new File([blob],'R.421'));return K.project.alb&&K.project.alb.n})()""")
    ok(rt == 'Night "Drive"', 'the album title saves and reopens in the .421 file', rt)
    u = R("UNDO.length"); R("undo()")
    ok(R("S.alb.n") is None or R("S.alb&&S.alb.n") in (None, ''), 'Undo takes the title back')
    R("redo()")
    pg.wait_for_timeout(300)
    pg.click('.ft28 [data-a="export"]'); pg.wait_for_timeout(300)
    ok(R("document.querySelectorAll('.cmenu .mi, .menu .mi, [role=menuitem]').length>=3||document.body.innerText.includes('CD: one WAV and a cue sheet')") is True, 'Export… opens the menu of three kinds')
    pg.screenshot(path=os.path.join(OUT, 'ft_f28b_export.png'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
    pg.emulate_media(color_scheme='light'); R("(()=>{UI.tmFollow=true;tmApply('blueprint')})()"); pg.wait_for_timeout(500); R("FT_HOOKS.album.open()")
    pg.wait_for_timeout(300)
    pg.click('.ft28 [data-a="export"]'); pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT, 'ft_f28b_light.png'))
    ok(not logs, 'no console errors', logs)
    b.close()
print('%d/%d' % (N[0] - len(FAIL), N[0]))
sys.exit(1 if FAIL else 0)
