#!/usr/bin/env python3
# for: task FT-F33a
"""Task FT-F33a (lane I2): racks, parallel chains in one device slot: audio (sum, level, mute, solo, latency), panel, Move in and out,
   command fx.rack, undo, the .421 file, the 421Brain scene split. python3 tools/ui-tests/taskFT_F33a.py [index.html] [out dir]"""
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
# an offline render of a 0.25 s ramp through one device; returns [peak ratio out/in at sample 2000, first non-zero sample]
REN = """(async(p,on)=>{const sr=48000,n=12000,oc=new OfflineAudioContext(2,n,sr),b=oc.createBuffer(2,n,sr);for(let c=0;c<2;c++){const d=b.getChannelData(c);for(let i=0;i<n;i++)d[i]=i<10?0:.25}
  await wlLoad(oc);const s=oc.createBufferSource();s.buffer=b;const x=mkFxNode(oc,'ftrack');x.set(p);s.connect(x.in);x.out.connect(oc.destination);s.start(0);const r=await oc.startRendering(),d=r.getChannelData(0);
  let f=-1;for(let i=0;i<n;i++)if(Math.abs(d[i])>1e-6){f=i;break}return[+(d[6000]/.25).toFixed(4),f]})"""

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
    A = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    ok(R("typeof FT_HOOKS.racks.wrap==='function'&&FXDEF.ftrack&&FXDEF.ftrack.name") == 'Rack', 'device Rack and hook FT_HOOKS.racks')
    ok(R("FBG.some(g=>g[2].includes('ftrack'))") is True, 'Rack is in the device browser')
    ch = lambda **k: "{id:'%s',n:'%s',g:%s,pan:0,m:%s,s:%s,fx:[]}" % (k.get('id', 'a'), k.get('id', 'a'), k.get('g', 0), str(k.get('m', False)).lower(), str(k.get('s', False)).lower())
    def ren(pjs): return R("(async()=>JSON.stringify(await (" + REN + ")(" + pjs + ")))()")
    r = json.loads(ren("{out:0,ch:[]}")); ok(r[0] == 1.0, 'no chains: the sound passes through', r)
    r = json.loads(ren("{out:0,ch:[%s,%s]}" % (ch(id='a'), ch(id='b')))); ok(r[0] == 2.0, 'two dry chains add up (x2)', r)
    r = json.loads(ren("{out:0,ch:[%s,%s]}" % (ch(id='a'), ch(id='b', g=-6.0206)))); ok(abs(r[0] - 1.5) < 1e-3, 'chain level -6 dB: 1 + 0.5', r)
    r = json.loads(ren("{out:0,ch:[%s,%s]}" % (ch(id='a'), ch(id='b', m=True)))); ok(r[0] == 1.0, 'a muted chain is silent', r)
    r = json.loads(ren("{out:0,ch:[%s,%s,%s]}" % (ch(id='a'), ch(id='b', s=True), ch(id='c', g=-6.0206)))); ok(r[0] == 1.0, 'solo: only the soloed chain plays', r)
    r = json.loads(ren("{out:-6.0206,ch:[%s,%s]}" % (ch(id='a'), ch(id='b')))); ok(abs(r[0] - 1.0) < 1e-3, 'Output after the sum', r)
    lat = R("(()=>{const d=mkFx('drive');return[fxLat(d,48000),fxLat({type:'ftrack',on:true,p:{ch:[{id:'a',fx:[d]},{id:'b',fx:[]}]}},48000)]})()")
    ok(lat[0] > 0 and lat[1] == lat[0], 'a rack reports its longest chain\'s latency', lat)
    r = json.loads(R("(async()=>{const d=mkFx('drive');d.on=true;return JSON.stringify(await (" + REN + ")({out:0,ch:[{id:'a',g:0,fx:[d],m:true},{id:'b',g:0,fx:[]}]}))})()"))
    ok(r[1] == 10 + lat[0], 'the dry chain is delayed to the longest chain', r)
    # a track with a rack
    R("""(()=>{if(play.on)stop();ensureCtx();const t=mkTrack('audio',null,'Rk');S.tracks.push(t);t.fx.push(mkFx('filter'),mkFx('delay'));selT=t.id;window.__t=t;changed(true)})()""")
    u0 = R("UNDO.length")
    R("ftF33Wrap(__t)")
    ok(J("__t.fx.map(f=>f.type)") == ['ftrack'] and J("__t.fx[0].p.ch[0].fx.map(f=>f.type)") == ['filter', 'delay'] and R("UNDO.length") == u0 + 1, 'command fx.rack: the track\'s effects become chain 1 of a rack, one undo step', J("__t.fx.map(f=>f.type)"))
    ok(R("(()=>{syncGraph();const N=NODES.get(__t.id);return !!(N&&N.fxm.get(__t.fx[0].id))})()") is True, 'the rack plays in the live graph')
    pg.wait_for_timeout(300)
    ok(R("!!fxin.querySelector('.dev[data-id=\"'+__t.fx[0].id+'\"] .ftrk .ftrk-ch')") is True, 'the panel shows the chain')
    pg.click('#fxin .ftrk [data-f33="add"]'); pg.wait_for_timeout(200)
    ok(R("__t.fx[0].p.ch.length") == 2 and R("fxin.querySelectorAll('.ftrk .ftrk-ch').length") == 2, '+ Chain adds a second chain and selects it')
    pg.click('#fxin .ftrk .ftrk-ch:nth-child(2) [data-f33="m"]'); pg.wait_for_timeout(150)
    ok(R("__t.fx[0].p.ch[1].m") is True, 'M mutes the chain')
    R("__t.fx.push(mkFx('reverb'));renderFx()"); pg.wait_for_timeout(150)
    R("FT_HOOKS.racks.moveIn(__t,__t.fx[0],__t.fx[1])")
    ok(J("__t.fx.map(f=>f.type)") == ['ftrack'] and J("__t.fx[0].p.ch[1].fx.map(f=>f.type)") == ['reverb'], 'Move in: a track device goes into the selected chain')
    ok(R("fxin.querySelectorAll('.ftrk .ftrk-dv .kn').length") > 0, 'the chain\'s devices show their knobs')
    pg.click('#fxin .ftrk .ftrk-dv [data-f33="mo"]'); pg.wait_for_timeout(200)
    ok(J("__t.fx.map(f=>f.type)") == ['ftrack', 'reverb'] and R("__t.fx[0].p.ch[1].fx.length") == 0, 'the arrow moves a device back out, after the rack')
    R("undo()"); pg.wait_for_timeout(200); R("__t=S.tracks.find(x=>String(x.id)===String(__t.id))")
    ok(J("__t.fx[0].p.ch[1].fx.map(f=>f.type)") == ['reverb'], 'Undo puts it back in the chain')
    rt = R("""(async()=>{const{blob}=await pfPack(curP());const K=await unpackProject(new File([blob],'R.421'));const t=K.project.tracks.find(x=>String(x.id)===String(__t.id));
      return t&&JSON.stringify(t.fx[0].p.ch)===JSON.stringify(__t.fx[0].p.ch)?'same':JSON.stringify(t&&t.fx)})()""")
    ok(rt == 'same', 'the rack saves and reopens in the .421 file', rt)
    # 421Brain: the scene splits the track at the rack
    R("__t.fx[0].p.ch[1].m=false;__t.fx.push(mkFx('comp'));__t.vol=.5;__t.pan=.25;changed(false)")
    sc = J("(()=>{const sc=nbScene().scene,id=String(__t.id),n=sc.nodes.find(x=>x.id===id),F=sc.nodes.find(x=>x.id===id+'~rk0'),C=sc.nodes.filter(x=>x.id.startsWith(id+'~rk0c'));"
           "return{n:n&&{fx:n.fx.length,vol:n.vol,pan:n.pan},F:F&&{fx:F.fx.map(f=>f.type),vol:F.vol,pan:F.pan},C:C.map(c=>({fx:c.fx.map(f=>f.type),i:sc.inputs[c.id]})),Fi:sc.inputs[id+'~rk0'],m:sc.inputs['@master'].some(c=>c.from===id+'~rk0'),m0:sc.inputs['@master'].some(c=>c.from===id),rk:JSON.stringify(sc).includes('ftrack')}})()")
    ok(sc['n'] == {'fx': 0, 'vol': 1, 'pan': 0} and sc['F'] == {'fx': ['comp'], 'vol': .5, 'pan': .25} and len(sc['C']) == 2 and sc['C'][0]['fx'] == ['filter', 'delay'] and sc['C'][1]['fx'] == ['reverb']
       and len(sc['Fi']) == 2 and sc['m'] and not sc['m0'] and not sc['rk'], '421Brain: the track splits into chain nodes and a node after the rack with the fader', sc)
    au = J("(()=>{const c=__t.fx[1];S.pauto=S.pauto||{};S.pauto['f:'+__t.id+':'+c.id+':threshold']=[{b:0,v:.2},{b:4,v:.8}];S.pauto['t:'+__t.id+':vol']=[{b:0,v:.5}];const L=nbAutoList();delete S.pauto['f:'+__t.id+':'+c.id+':threshold'];delete S.pauto['t:'+__t.id+':vol'];return L.filter(o=>String(o.n).startsWith(String(__t.id))).map(o=>[o.n,o.k,o.i])})()")
    ok(['%s~rk0' % R("String(__t.id)"), 'vol', None] in au and any(a[1] == 'fx' and a[0].endswith('~rk0') and a[2] == 0 for a in au), '421Brain lanes: fader and the device after the rack point at the node after it', au)
    ok(R("(()=>{const t=mkTrack('audio',null,'Plain');S.tracks.push(t);const sc=nbScene().scene;S.tracks.pop();return !sc.nodes.some(n=>n.id.startsWith(String(t.id)+'~'))})()") is True, 'a track without a rack is sent as before')
    R("selT=__t.id;renderFx()"); pg.wait_for_timeout(400)
    R("(()=>{const el=fxin.querySelector('.ftrk');if(el)el.scrollIntoView({block:'center',inline:'center'})})()"); pg.wait_for_timeout(300)
    pg.screenshot(path=os.path.join(OUT, 'ft_f33a_rack.png'))
    pg.emulate_media(color_scheme='light'); R("(()=>{UI.tmFollow=true;tmApply('blueprint')})()"); pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(OUT, 'ft_f33a_light.png'))
    ok(not logs, 'no console errors', logs)
    b.close()
print('%d/%d' % (N[0] - len(FAIL), N[0]))
sys.exit(1 if FAIL else 0)
