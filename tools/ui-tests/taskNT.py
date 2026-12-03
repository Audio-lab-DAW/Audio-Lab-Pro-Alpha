#!/usr/bin/env python3
# for: task NT
"""Task NT: clickable notifications.
   python3 tools/ui-tests/taskNT.py [index.html] [out dir]
   - arm a track, click its card: the track is selected and visible in the arrangement
   - a controller card opens the Controllers window
   - a deleted target says so gently; the recent list keeps the targets
   - old toast calls (no target) behave as before
   - screenshots at 2194 x 1139 at 1.75x, dark and Light"""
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
FAKE = r"""(()=>{const F=window.FAKEMIDI={acc:null};const acc={inputs:new Map(),outputs:new Map(),onstatechange:null,sysexEnabled:false};F.acc=acc;
 const fire=p=>{if(acc.onstatechange)acc.onstatechange({port:p})};
 F.plug=(name)=>{try{AudioLab.run('UI.ctlOn=Object.assign({},UI.ctlOn||{},{'+JSON.stringify(name)+':1})')}catch(e){}const i={id:'in-'+name,name,manufacturer:'Fake',type:'input',state:'connected',onmidimessage:null};
   const o={id:'out-'+name,name,manufacturer:'Fake',type:'output',state:'connected',send(){}};acc.inputs.set(i.id,i);acc.outputs.set(o.id,o);fire(i)};
 Object.defineProperty(navigator,'requestMIDIAccess',{configurable:true,value:o=>{acc.sysexEnabled=!!(o&&o.sysex);return Promise.resolve(acc)}})})()"""
INIT = "if(!sessionStorage.getItem('c1i')){sessionStorage.setItem('c1i','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"

with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS)
    ctx = b.new_context(viewport={'width': 2194, 'height': 1139}, device_scale_factor=1.75); pg = ctx.new_page(); logs = []
    def con(m):
        if (m.type == 'error' and 'fetching the script' not in m.text) or m.type == 'pageerror': logs.append(m.type + ': ' + m.text[:200])
    pg.on('console', con); pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT + ';' + FAKE)
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3500)
    pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}try{wsClose()}catch(e){}}")
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    R("UI.lite=false;applyLite();0")
    ok(R("typeof NT_HOOKS.go")=='function' and R("typeof ntGo")=='function', 'hook NT_HOOKS.go exists')
    clear = "for(const c of OVN.list.slice())ovnDrop(c);0"
    card = lambda txt: "[...document.querySelectorAll('#ovNt .ovn')].find(e=>!e.classList.contains('out')&&e.textContent.includes(%s))" % json.dumps(txt)

    # 1. arm a track far from view, click the card
    n = R("while(S.tracks.filter(t=>t.kind==='inst').length<14){S.tracks.push(mkTrack('inst','acid','NT track '+S.tracks.length))}layoutRows();renderHeaders();S.tracks.length")
    R("V.y=0;clampV();layoutRows();renderHeaders();selectTrack(S.tracks[0].id);" + clear)
    tid = R("(()=>{const L=S.tracks.filter(t=>t.kind==='inst'&&!HIDT.has(t));const t=L[L.length-1];armTrack(t);return t.id})()")
    pg.wait_for_timeout(300)
    vis0 = R("(()=>{const i=S.tracks.findIndex(t=>t.id==='%s');const y=TRY[i]-V.y;return y>=0&&y+V.th<=laneH})()" % tid)
    ok(R("!!" + card('is armed') + "&&" + card('is armed') + ".classList.contains('ntGo')"), 'the armed card has a target (arrow, pointer)')
    ok(R(card('is armed') + ".querySelector('.ntArr')!=null&&getComputedStyle(" + card('is armed') + ").cursor==='pointer'"), 'arrow and pointer cursor')
    ok('Go to' in (R(card('is armed') + ".getAttribute('data-tip')") or ''), 'tooltip says where it goes', R(card('is armed') + ".getAttribute('data-tip')"))
    pg.screenshot(path=os.path.join(OUT, 'nt_card_dark.png'))
    pg.evaluate("()=>{const e=" + card('is armed') + ";e.querySelector('.ovnT').click()}"); pg.wait_for_timeout(300)
    ok(R("selT")==tid, 'click: the track is selected', R("selT"))
    ok(R("(()=>{const i=S.tracks.findIndex(t=>t.id==='%s');const y=TRY[i]-V.y;return y>=0&&y+V.th<=laneH+1})()" % tid), 'click: the track is visible in the arrangement', 'was visible before: %s' % vis0)
    ok(R("!" + card('is armed')), 'click: the card closes')

    # 2. a controller card opens the Controllers window
    R(clear); pg.evaluate("FAKEMIDI.plug('NT Keys')"); pg.wait_for_timeout(900)
    has = R("!!" + card('Controller connected'))
    if not has:  # the first scan does not announce: plug a second one
        pg.evaluate("FAKEMIDI.plug('NT Pads')"); pg.wait_for_timeout(900); has = R("!!" + card('Controller connected'))
    ok(has, 'a controller card appears')
    if has:
        pg.evaluate("()=>{" + card('Controller connected') + ".querySelector('.ovnT').click()}"); pg.wait_for_timeout(400)
        ok(R("(()=>{const w=document.getElementById('ctlWin');return !!w&&!w.hidden})()"), 'the controller card opens the Controllers window')
        R("{const w=document.getElementById('ctlWin');if(w)w.hidden=true}0")

    # 3. a deleted target says so gently, the recent list keeps targets
    R(clear)
    R("(()=>{const t=mkTrack('inst','acid','NT gone');S.tracks.push(t);layoutRows();toast('NT gone is here',{track:t.id});delTrack(t);return 0})()")
    pg.wait_for_timeout(200)
    logs0 = len(logs)
    pg.evaluate("()=>{" + card('NT gone is here') + ".querySelector('.ovnT').click()}"); pg.wait_for_timeout(300)
    ok(R("!!" + card('was deleted')), 'a deleted track says so gently', R("[...document.querySelectorAll('#ovNt .ovnT')].map(e=>e.textContent).join(' / ')"))
    ok(len(logs) == logs0, 'no error from the deleted target', logs[logs0:])
    ok(R("OVN.log.some(o=>o.text==='NT gone is here'&&o.go&&o.go.track)"), 'the recent list keeps the target')
    ok(R("OVN.log.find(o=>o.text==='NT gone is here').go._d.includes('NT gone')"), 'the kept target still names the track')
    R(clear)
    R("(()=>{const t=S.tracks.find(x=>x.fx&&x.fx.length);if(!t)return 0;const f=t.fx[0];toast('NT device here',{device:[t.id,'nope']});return 1})()")
    pg.evaluate("()=>{const e=" + card('NT device here') + ";if(e)e.querySelector('.ovnT').click()}"); pg.wait_for_timeout(300)
    ok(len(logs) == logs0, 'a removed device: no error')

    # 4. old toast calls are unchanged
    R(clear); R("toast('NT plain message');0"); pg.wait_for_timeout(100)
    ok(R("!!" + card('NT plain message') + "&&!" + card('NT plain message') + ".classList.contains('ntGo')&&!" + card('NT plain message') + ".hasAttribute('tabindex')"), 'a toast without a target has no arrow, no pointer')
    pg.evaluate("()=>{" + card('NT plain message') + ".querySelector('.ovnT').click()}"); pg.wait_for_timeout(200)
    ok(R("!!" + card('NT plain message')), 'clicking it does nothing (it stays)')
    ok(R("toast('NT n',4000);typeof OVN.log.find(o=>o.text==='NT n').go") in ('object',) and R("OVN.log.find(o=>o.text==='NT n').go")==None, 'a second argument that is not a target is ignored')

    # 5. Settings target and Light
    R(clear); R("toast('NT audio here',{settings:'audio'});0"); pg.wait_for_timeout(100)
    pg.evaluate("()=>{" + card('NT audio here') + ".querySelector('.ovnT').click()}"); pg.wait_for_timeout(400)
    ok(R("!$('#set').hidden"), 'a Settings target opens Settings')
    R("closeSet();UI.lite=true;applyLite();" + clear)
    R("(()=>{const t=S.tracks.find(x=>x.kind==='inst');toast(t.name+' is armed and listening to your input. Press Record to capture.',{track:t.id});return 0})()"); pg.wait_for_timeout(300)
    pg.hover('#ovNt .ovn.ntGo .ovnT'); pg.wait_for_timeout(700)
    pg.screenshot(path=os.path.join(OUT, 'nt_card_light.png'))
    ok(not [l for l in logs], 'no console errors', logs[:4])
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
