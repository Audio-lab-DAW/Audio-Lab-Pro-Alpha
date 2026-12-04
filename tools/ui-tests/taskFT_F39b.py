#!/usr/bin/env python3
# for: task FT-F39b
"""Task FT-F39b (lane I2): OSC remote control. The shell's UDP module (desktop/ft-osc.js) on the loopback with node, and the page's
   codec, address map and feedback with a fake bridge (window.audiolabOsc stub that records what is sent).
   python3 tools/ui-tests/taskFT_F39b.py [index.html] [out dir]"""
import sys, os, json, subprocess
import sys as _ws_sys, os as _ws_os; _ws_sys.path.insert(0, _ws_os.path.join(_ws_os.path.dirname(_ws_os.path.abspath(__file__)), '../test-songs')); from alsong import alsong  # task WS-F: the test songs
from playwright.sync_api import sync_playwright
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
OUT = sys.argv[2] if len(sys.argv) > 2 else '.'
os.makedirs(OUT, exist_ok=True)
SRC = open(F, encoding='utf-8').read()
ROOT = os.path.dirname(os.path.abspath(F))
ARGS = ["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
FAIL = []; N = [0]
def ok(c, m, d=''):
    N[0] += 1; print(('ok   ' if c else 'FAIL ') + m + (('   ' + str(d)[:300]) if d != '' else ''), flush=True)
    if not c: FAIL.append(m)
# 1. the shell's socket: open, receive, send back, port taken, close
NODE = r"""const O=require(process.argv[1]),d=require('dgram');const ev=[];const snd={isDestroyed:()=>false,send:(c,x)=>ev.push([c,x]),once(){}};
(async()=>{const r=await O.open(snd,39417);const r2=await new Promise(res=>{const s=d.createSocket('udp4');s.on('error',e=>{res(e.code);s.close()});s.bind(39417,()=>{res('bound');s.close()})});
 const c=d.createSocket('udp4');const got=new Promise(res=>{c.on('message',m=>res([...m]))});await new Promise(res=>c.bind(39418,res));
 c.send(Buffer.from([47,112,108,97,121,0,0,0,44,0,0,0]),39417,'127.0.0.1');await new Promise(res=>setTimeout(res,300));
 const sent=O.send({h:'127.0.0.1',p:39418,b:new Uint8Array([47,120,0,0,44,0,0,0])});const back=await Promise.race([got,new Promise(res=>setTimeout(()=>res(null),800))]);
 const bad=O.send({h:'',p:39418,b:new Uint8Array([1])});O.close();const st=O.state();c.close();
 console.log(JSON.stringify({r,r2,ev:ev.map(([c,x])=>[c,Array.from(x.b),x.h]),sent,back,bad,st}))})()"""
try:
    o = json.loads(subprocess.run(['node', '-e', NODE, os.path.join(ROOT, 'desktop', 'ft-osc.js')], capture_output=True, text=True, timeout=20).stdout)
except Exception as e:
    o = {'err': str(e)}
ok(o.get('r', {}).get('ok') is True and o['r'].get('port') == 39417, 'the shell opens a UDP port', o.get('r'))
ok(o.get('r2') == 'EADDRINUSE', 'the port is really taken while OSC is on', o.get('r2'))
ok(o.get('ev') and o['ev'][0][0] == 'al:osc-in' and o['ev'][0][1][:5] == [47, 112, 108, 97, 121] and o['ev'][0][2] == '127.0.0.1', 'a packet received goes to the page as bytes with its sender', o.get('ev'))
ok(o.get('sent') is True and o.get('back') == [47, 120, 0, 0, 44, 0, 0, 0] and o.get('bad') is False and o.get('st', {}).get('open') is False, 'bytes are sent to the address given; an empty address is refused; close closes', o)

FAKE = r"""(()=>{const F=window.FAKEOSC={sent:[],cb:null,opened:0,closed:0};window.audiolabOsc={open:o=>{F.opened++;F.port=o.port;return Promise.resolve({ok:true,port:o.port,addrs:['192.168.1.5']})},
 close:()=>{F.closed++;return Promise.resolve(true)},send:(h,p,b)=>F.sent.push({h,p,b:Array.from(b)}),onIn:cb=>{F.cb=cb;return()=>{F.cb=null}}}})()"""
INIT = "if(!sessionStorage.getItem('c1i')){sessionStorage.setItem('c1i','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
with sync_playwright() as p:
    b = p.chromium.launch(args=ARGS)
    pg = b.new_context(viewport={'width': 2194, 'height': 1139}, device_scale_factor=1.75).new_page(); logs = []
    def con(m):
        if (m.type == 'error' and 'fetching the script' not in m.text and 'Failed to load resource' not in m.text) or (m.type == 'warning' and 'nominal range' not in m.text and 'GPU stall' not in m.text and 'willReadFrequently' not in m.text): logs.append(m.type + ': ' + m.text[:200])
    pg.on('console', con); pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT + ';' + FAKE)
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3500)
    pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}}")
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    J = lambda c: json.loads(R("JSON.stringify(" + c + ")"))
    ok(R("typeof FT_HOOKS.osc.open==='function'&&SCA.some(c=>c.id==='osc.panel')&&FT39B.on===false&&FAKEOSC.opened===0") is True, 'hook FT_HOOKS.osc, command osc.panel; nothing opens while OSC is off')
    # codec
    rt = J("(()=>{const H=FT_HOOKS.osc,u=H.enc('/track/2/volume',[0.5,{i:7},'hi',true]);const d=H.dec(u);"
           "const m1=H.enc('/a',[1]),m2=H.enc('/b/c',['x']),bun=new Uint8Array(16+8+m1.length+m2.length),dv=new DataView(bun.buffer);bun.set(new TextEncoder().encode('#bundle'));dv.setInt32(16,m1.length);bun.set(m1,20);dv.setInt32(20+m1.length,m2.length);bun.set(m2,24+m1.length);"
           "return{len:u.length,d,bd:H.dec(bun),junk:H.dec(new Uint8Array([1,2,3,4,5])).length}})()")
    ok(rt['len'] % 4 == 0 and rt['d'] == [{'a': '/track/2/volume', 'v': [0.5, 7, 'hi', True]}], 'OSC messages code and decode (float, int, string, true; 4-byte padding)', rt)
    ok(rt['bd'] == [{'a': '/a', 'v': [1]}, {'a': '/b/c', 'v': ['x']}] and rt['junk'] == 0, 'bundles are opened; junk is ignored', rt)
    # turn on
    R("(()=>{const c=FT_HOOKS.osc.cfg();c.host='192.168.1.20';c.out=9001;c.fb=true;FT_HOOKS.osc.set('on',true);return 1})()"); pg.wait_for_timeout(300)
    st = J("FT_HOOKS.osc.state()")
    ok(st['on'] and st['port'] == 9000 and st['addrs'] == ['192.168.1.5'], 'turning OSC on opens port 9000 and shows this computer\'s address', st)
    snt = J("FAKEOSC.sent.map(x=>[x.h,x.p,FT_HOOKS.osc.dec(new Uint8Array(x.b))[0].a])")
    ok(snt and all(x[0] == '192.168.1.20' and x[1] == 9001 for x in snt) and '/tempo' in [x[2] for x in snt] and '/track/1/name' in [x[2] for x in snt], 'on start the whole state goes back to the send address', len(snt))
    # incoming packets through the bridge
    send = lambda a, args: R("(()=>{FAKEOSC.cb({b:FT_HOOKS.osc.enc(%s,%s),h:'192.168.1.20',p:9001});return 1})()" % (json.dumps(a), args))
    R("(()=>{if(play.on)stop();S.loop=false;FAKEOSC.sent.length=0;return 1})()")
    send('/tempo', '[133.4]'); pg.wait_for_timeout(150)
    ok(J("S.bpm") == 133, '/tempo sets the tempo', J("S.bpm"))
    fb = J("FAKEOSC.sent.map(x=>FT_HOOKS.osc.dec(new Uint8Array(x.b))[0])")
    ok({'a': '/tempo', 'v': [133]} in fb and len(fb) < 6, 'only the changed value goes back', fb)
    send('/track/1/volume', '[0.25]'); send('/track/1/mute', '[{i:1}]'); send('/track/2/solo', '[{i:1}]'); send('/track/2/solo', '[{i:1}]')
    t = J("(()=>{const t=S.tracks[0],C=CT.get('hd:'+t.id);return{v:+C.spec.n(C.get()).toFixed(3),m:t.mute,s:S.tracks[1].solo}})()")
    ok(t['v'] == 0.25 and t['m'] is True and t['s'] is True, 'track volume (0 to 1 like the fader), mute and solo; a switch sent twice stays on', t)
    send('/track/1/mute', '[{i:0}]'); send('/track/2/solo', '[{i:0}]')
    ok(J("[S.tracks[0].mute,S.tracks[1].solo]") == [False, False], 'mute and solo off with 0')
    send('/loop', '[{i:1}]'); ok(J("S.loop") is True, '/loop 1 turns the loop on'); send('/loop', '[{i:0}]')
    send('/bar', '[{i:3}]'); ok(abs(J("pos") - J("barStart(2)")) < 1e-9, '/bar 3 moves the play head to bar 3', J("pos"))
    FAKE_OUT = "FAKEOSC.sent.length=0"
    R(FAKE_OUT); send('/play', '[{i:1}]'); pg.wait_for_timeout(700)
    pl = J("play.on"); fb = J("FAKEOSC.sent.map(x=>FT_HOOKS.osc.dec(new Uint8Array(x.b))[0])")
    ok(pl is True and {'a': '/play', 'v': [1]} in fb, '/play starts playing and /play 1 goes back', [x['a'] for x in fb][:8])
    tm = [x for x in fb if x['a'] == '/time']
    ok(tm and tm[0]['v'][0].startswith('3.') and 2 <= len(tm) <= 9, 'while playing /time (bar.beat.sixteenth) is sent, at most 10 a second', tm[:3])
    send('/play', '[{i:0}]'); ok(J("play.on") is True, 'a button release (0) does nothing')
    send('/stop', '[]'); pg.wait_for_timeout(100); ok(J("play.on") is False, '/stop stops')
    send('/cmd', "['click']"); ok(J("S.click") is True, '/cmd runs a command by its id'); send('/metronome', '[{i:0}]'); ok(J("S.click") is False, '/metronome 0 turns the click off')
    n0 = J("FT_HOOKS.osc.state().n.bad"); send('/nothing/here', '[1]'); send('/track/99/volume', '[0.5]')
    ok(J("FT_HOOKS.osc.state().n.bad") == n0 + 2, 'unknown addresses and missing tracks are counted, nothing breaks')
    # the window
    R("FT_HOOKS.midiSync.open()"); pg.wait_for_timeout(150)
    ok(R("!!document.querySelector('.ft39:not(.ft39b) [data-a=\"osc\"]')") is True, 'the MIDI sync window has an OSC… button')
    R("(()=>{FT_HOOKS.midiSync.close();document.querySelector('.ft39 [data-a=\"osc\"]').click();const d=document.querySelector('.ft39b details');if(d)d.open=true;return 1})()"); pg.wait_for_timeout(300)
    txt = J("document.querySelector('.ft39b [data-a=\"ost\"]').textContent")
    ok('192.168.1.5' in txt and '9000' in txt, 'the window says where to send', txt)
    pg.screenshot(path=os.path.join(OUT, 'ft_f39b_osc.png'))
    pg.emulate_media(color_scheme='light'); R("(()=>{UI.tmFollow=true;tmApply('blueprint')})()"); pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(OUT, 'ft_f39b_light.png'))
    R("FT_HOOKS.osc.set('on',false)"); ok(J("[FT39B.on,FAKEOSC.closed]") == [False, 1], 'turning OSC off closes the port')
    ok(not logs, 'no console errors', logs[:5])
    b.close()
print('%d/%d' % (N[0] - len(FAIL), N[0])); sys.exit(1 if FAIL else 0)
