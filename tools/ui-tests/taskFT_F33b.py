#!/usr/bin/env python3
# for: task FT-F33b
"""Task FT-F33b (lane I2): rack macros (mapping, audio, panel, automation, 421Brain scene and lanes) and rack presets (save, load with new ids,
   command fx.rackPreset), Undo and the .421 file. python3 tools/ui-tests/taskFT_F33b.py [index.html] [out dir]"""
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
# an offline render of a 6 kHz sine through one rack; returns the RMS of the last half
REN = """(async(p)=>{const sr=48000,n=24000,oc=new OfflineAudioContext(2,n,sr),b=oc.createBuffer(2,n,sr);for(let c=0;c<2;c++){const d=b.getChannelData(c);for(let i=0;i<n;i++)d[i]=.25*Math.sin(2*Math.PI*6000*i/sr)}
  await wlLoad(oc);const s=oc.createBufferSource();s.buffer=b;const x=mkFxNode(oc,'ftrack');x.set(p);s.connect(x.in);x.out.connect(oc.destination);s.start(0);const r=await oc.startRendering(),d=r.getChannelData(0);
  let e=0;for(let i=n/2;i<n;i++)e+=d[i]*d[i];return Math.sqrt(e/(n/2))})"""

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
    ok(R("typeof FT_HOOKS.racks.macros.map==='function'&&typeof FT_HOOKS.racks.presets.save==='function'&&FXDEF.ftrack.dial.join()") == 'm1,m2,m3,m4,out', 'four macro knobs on the Rack and hooks racks.macros, racks.presets')
    # audio: Macro 1 closes a low-pass filter in a chain
    base = "{out:0,m1:%s,ch:[{id:'a',n:'a',g:0,pan:0,m:false,s:false,fx:[{id:'d1',type:'filter',on:true,p:{freq:18000,q:.7}}]}],mm:[{m:1,d:'d1',k:'freq',lo:1,hi:0}]}"
    def ren(pjs): return R("(async()=>JSON.stringify(await (" + REN + ")(" + pjs + ")))()")
    r0 = json.loads(ren(base % 0)); r1 = json.loads(ren(base % 100)); rn = json.loads(ren("{out:0,ch:[{id:'a',n:'a',g:0,pan:0,m:false,s:false,fx:[{id:'d1',type:'filter',on:true,p:{freq:18000,q:.7}}]}]}"))
    ok(abs(r0 - rn) < 1e-4 and r0 > .15, 'macro at 0 with the range starting at the knob: unchanged sound', [r0, rn])
    ok(r1 < r0 * .1, 'macro at 100 %: the mapped filter closes', [r0, r1])
    ef = J("(()=>{const d={id:'d1',type:'filter',p:{freq:18000,q:.7}},p={m1:50,mm:[{m:1,d:'d1',k:'freq',lo:0,hi:1}]};const e=ftF33Eff(p,d);return[e.freq,d.p.freq,specD(FXDEF.filter.p.freq).v(.5)]})()")
    ok(abs(ef[0] - ef[2]) < 1e-6 and ef[1] == 18000, 'the stored knob stays; the played value follows the range', ef)
    # a track with a rack
    R("""(()=>{if(play.on)stop();ensureCtx();const t=mkTrack('audio',null,'Rk');S.tracks.push(t);t.fx.push(mkFx('filter'),mkFx('delay'));selT=t.id;window.__t=t;changed(true);ftF33Wrap(t);renderFx()})()""")
    pg.wait_for_timeout(300)
    ok(R("fxin.querySelectorAll('.dev[data-id=\"'+__t.fx[0].id+'\"] .kn[data-c$=\":m1\"]').length") == 1, 'the macro knobs show in the device strip')
    u0 = R("UNDO.length")
    q = J("(()=>{const f=__t.fx[0],d=f.p.ch[0].fx[0];return FT_HOOKS.racks.macros.map(f,2,d,'freq')})()")
    ok(q and q['m'] == 2 and q['hi'] == 1 and abs(q['lo'] - R("specD(FXDEF.filter.p.freq).n(2500)")) < 1e-3 and R("UNDO.length") == u0 + 1, 'mapping a knob: one undo step, the range starts at the knob', q)
    pg.wait_for_timeout(200)
    ok(R("!!fxin.querySelector('.ftrk .ftrk-dv .kn.ftrk-mp')") is True, 'the mapped knob is marked in the chain')
    ok('moves 1 knob' in R("(fxin.querySelector('.dev[data-id=\"'+__t.fx[0].id+'\"] .kn[data-c$=\":m2\"]')||{}).title||''"), 'the macro knob says what it moves')
    pg.click('#fxin .ftrk [data-f33="mac"]'); pg.wait_for_timeout(200)
    ok(R("fxin.querySelectorAll('.ftrk .ftrk-mc').length") == 4 and R("fxin.querySelectorAll('.ftrk .ftrk-mm').length") == 1, 'Macros shows the four macros and the mapping')
    R("__t.fx[0].p.m2=100;changed(false)"); pg.wait_for_timeout(150)
    ok(R("(()=>{syncGraph();const N=NODES.get(__t.id);return !!(N&&N.fxm.get(__t.fx[0].id))})()") is True, 'the rack still plays in the live graph')
    # 421Brain: the chain node gets the mapped value; a macro lane becomes a lane on the chain node
    sc = J("(()=>{const sc=nbScene().scene,id=String(__t.id),C=sc.nodes.find(x=>x.id===id+'~rk0c0');return C&&C.fx.map(f=>[f.type,f.p.freq])})()")
    ok(sc and sc[0][0] == 'filter' and abs(sc[0][1] - 18000) < 1, '421Brain: the chain node plays the mapped value', sc)
    ok(R("__t.fx[0].p.ch[0].fx[0].p.freq") == 2500, 'the stored knob value is untouched', R("__t.fx[0].p.ch[0].fx[0].p.freq"))
    au = J("(()=>{const f=__t.fx[0],id='f:'+__t.id+':'+f.id+':m2';S.pauto=S.pauto||{};S.pauto[id]=[{b:0,v:0},{b:4,v:1}];const L=nbAutoList();delete S.pauto[id];return L.filter(o=>String(o.n).startsWith(String(__t.id))).map(o=>[o.n,o.k,o.i,o.key,o.map[0],o.map[64]])})()")
    ok(len(au) == 1 and au[0][0].endswith('~rk0c0') and au[0][2] == 0 and au[0][3] == 'freq' and abs(au[0][4] - 2500) < 5 and abs(au[0][5] - 18000) < 1, '421Brain: a macro lane becomes a lane on the mapped knob', au)
    pg.click('#fxin .ftrk .ftrk-mm [data-f33="unm"]'); pg.wait_for_timeout(200)
    ok(R("__t.fx[0].p.mm.length") == 0, 'the cross removes a mapping')
    R("undo()"); pg.wait_for_timeout(200); R("__t=S.tracks.find(x=>String(x.id)===String(__t.id))")
    ok(R("__t.fx[0].p.mm.length") == 1, 'Undo brings the mapping back')
    R("__t.fx[0].p.mn=['','Close','','']")
    rt = R("""(async()=>{const{blob}=await pfPack(curP());const K=await unpackProject(new File([blob],'R.421'));const t=K.project.tracks.find(x=>String(x.id)===String(__t.id)),a=t&&t.fx[0].p,b=__t.fx[0].p;
      return a&&JSON.stringify([a.mm,a.mn,a.m2,a.ch])===JSON.stringify([b.mm,b.mn,b.m2,b.ch])?'same':JSON.stringify(a)})()""")
    ok(rt == 'same', 'macros, names and mappings save and reopen in the .421 file', rt)
    # presets
    o = J("(()=>{const o=FT_HOOKS.racks.presets.save(__t.fx[0],'Closer');return{n:o.n,l:FT_HOOKS.racks.presets.list().length,ui:JSON.parse(localStorage.getItem('audiolab-ui')||'{}').ftRackPre?1:0}})()")
    ok(o['n'] == 'Closer' and o['l'] >= 1, 'Presets saves the rack under a name', o)
    ad = J("(()=>{const t=mkTrack('audio',null,'P2');S.tracks.push(t);selT=t.id;window.__u=t;const r=FT_HOOKS.racks.presets.add(t,FT_HOOKS.racks.presets.list().find(x=>x.n==='Closer'));const s=__t.fx[0].p;"
           "return{ty:t.fx.map(f=>f.type),ch:r.p.ch.length,newIds:r.p.ch[0].id!==s.ch[0].id&&r.p.ch[0].fx[0].id!==s.ch[0].fx[0].id,mm:r.p.mm.length&&r.p.mm[0].d===r.p.ch[0].fx[0].id,mn:r.p.mn[1],m2:r.p.m2}})()")
    ok(ad['ty'] == ['ftrack'] and ad['ch'] == 1 and ad['newIds'] and ad['mm'] and ad['mn'] == 'Close' and ad['m2'] == 100, 'a saved rack loads with new ids and its mappings follow', ad)
    ok(R("(()=>{const f=__u.fx[0];f.p.ch=[];FT_HOOKS.racks.presets.load(f,FT_HOOKS.racks.presets.list()[0]);return f.p.ch.length===1&&f.p.mm.length===1})()") is True, 'Load into this rack replaces its chains')
    ok(R("SCA.some(c=>c.id==='fx.rackPreset')") is True, 'command fx.rackPreset')
    R("FT_HOOKS.racks.presets.del(FT_HOOKS.racks.presets.list()[0].id)")
    ok(R("FT_HOOKS.racks.presets.list().length") == 0, 'a saved rack can be deleted')
    R("S.tracks.splice(S.tracks.indexOf(__u),1);selT=__t.id;FT_HOOKS.racks.macros.view(__t.fx[0],false);changed(true)"); pg.wait_for_timeout(400)
    R("(()=>{const el=fxin.querySelector('div.ftrk');if(el)el.scrollIntoView({block:'center',inline:'center'})})()"); pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT, 'ft_f33b_rack.png'))
    R("FT_HOOKS.racks.macros.view(__t.fx[0],true)"); pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT, 'ft_f33b_macros.png'))
    pg.emulate_media(color_scheme='light'); R("(()=>{UI.tmFollow=true;tmApply('blueprint')})()"); pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(OUT, 'ft_f33b_light.png'))
    ok(not logs, 'no console errors', logs)
    b.close()
print('%d/%d' % (N[0] - len(FAIL), N[0]))
sys.exit(1 if FAIL else 0)
