#!/usr/bin/env python3
# for: task FT-F39a
"""Task FT-F39a (lane I2): MIDI clock and MIDI time code, sent and followed, with a fake MIDI system (a stub of
   navigator.requestMIDIAccess that records what is sent, with its time stamp). python3 tools/ui-tests/taskFT_F39a.py [index.html] [out dir]"""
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
FAKE = r"""(()=>{const F=window.FAKEMIDI={sent:[],acc:null};const acc={inputs:new Map(),outputs:new Map(),onstatechange:null,sysexEnabled:true};F.acc=acc;
 const fire=p=>{if(acc.onstatechange)acc.onstatechange({port:p})};
 F.plug=(name)=>{const i={id:'in-'+name,name,manufacturer:'Fake',type:'input',state:'connected',onmidimessage:null};
   const o={id:'out-'+name,name,manufacturer:'Fake',type:'output',state:'connected',send(d,ts){F.sent.push({port:name,data:Array.from(d),ts:ts||0,t:performance.now()})}};
   acc.inputs.set(i.id,i);acc.outputs.set(o.id,o);fire(i)};
 F.msg=(name,b,ts)=>{const i=acc.inputs.get('in-'+name);if(i&&i.onmidimessage)i.onmidimessage({data:new Uint8Array(b),timeStamp:ts||performance.now()})};
 Object.defineProperty(navigator,'requestMIDIAccess',{configurable:true,value:()=>Promise.resolve(acc)})})()"""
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
    ok(R("typeof FT_HOOKS.midiSync.open==='function'&&SCA.some(c=>c.id==='midi.sync')") is True, 'hook FT_HOOKS.midiSync and the command midi.sync')
    # labels: time code and back
    rt = J("[[0,'25'],[10.52,'25'],[3599.99,'24'],[61.3,'29.97'],[600.04,'29.97'],[7.5,'30']].map(([s,f])=>{const L=ftF39Lab(s,f);return[ftF39LabS(L),+(ftF39Sec(L,L.r)).toFixed(4)]})")
    ok(rt[0] == ['00:00:00:00', 0] and rt[1][0] == '00:00:10:13' and rt[2][0] == '00:59:59:23', 'time code labels at 24 and 25 fps', rt)
    ok(rt[3][0] == '00:01:01:09' and abs(rt[3][1] - 61.3) < 1 / 29.97 and abs(rt[4][1] - 600.04) < 1 / 29.97 and rt[4][0] == '00:10:00:01', '29.97 drop frame: labels skip frames 0 and 1 each minute except every tenth, and turn back into seconds', rt)
    # devices
    R("(()=>{FAKEMIDI.plug('Fake Synth');FAKEMIDI.plug('Fake Keys');ctlStart();return 1})()"); pg.wait_for_timeout(300)
    R("FT_HOOKS.midiSync.open()"); pg.wait_for_timeout(200)
    ok(J("FT_HOOKS.midiSync.outs()") == ['Fake Synth', 'Fake Keys'], 'the window lists the MIDI outputs', J("FT_HOOKS.midiSync.outs()"))
    # nothing picked: playing sends nothing
    R("(()=>{if(play.on)stop();S.loop=false;setBpm(120);pos=0;FAKEMIDI.sent.length=0;start();return 1})()"); pg.wait_for_timeout(600); R("stop()"); pg.wait_for_timeout(100)
    ok(J("FAKEMIDI.sent.length") == 0, 'with no output picked nothing is sent (as before)')
    # clock and time code out
    R("(()=>{const c=FT_HOOKS.midiSync.cfg();c.co=['Fake Synth'];c.mo=['Fake Keys'];c.fr='25';c.mh=0;c.ofs=0;c.so=true;pos=0;FAKEMIDI.sent.length=0;start();return 1})()")
    pg.wait_for_timeout(1600); R("stop()"); pg.wait_for_timeout(150)
    S = J("FAKEMIDI.sent")
    syn = [x for x in S if x['port'] == 'Fake Synth']; keys = [x for x in S if x['port'] == 'Fake Keys']
    ok(syn and syn[0]['data'] == [0xFA], 'Play from bar 1 sends Start', syn[:2])
    clk = [x for x in syn if x['data'] == [0xF8]]
    ts = [x['ts'] for x in clk if x['ts']]
    d = [clk[i + 1]['ts'] - clk[i]['ts'] for i in range(len(clk) - 1) if clk[i]['ts'] and clk[i + 1]['ts']]
    ok(len(clk) >= 50, 'clock ticks while playing', len(clk))
    ok(d and max(abs(x - 1000 / 48) for x in d) < .3, 'ticks are time stamped 1/24 beat apart (20.83 ms at 120 BPM)', (min(d) if d else None, max(d) if d else None))
    ok(len(ts) >= len(clk) * .75, 'ticks go out ahead with a time stamp (a late one goes out at once, none is lost)', (len(ts), len(clk)))
    st = [x['data'] for x in syn[len(syn) - 3:]]
    ok([0xFC] in st and any(x[0] == 0xF2 for x in st), 'Stop sends Stop, then the song position where it stopped', st)
    qf = [x['data'][1] for x in keys if x['data'][0] == 0xF1]
    ok(keys and keys[0]['data'][:5] == [0xF0, 0x7F, 0x7F, 1, 1] and keys[0]['data'][5:9] == [1 << 5, 0, 0, 0], 'time code: a full frame 00:00:00:00 at 25 fps on Play', keys[:1])
    ok(len(qf) >= 120 and [q >> 4 for q in qf[:16]] == list(range(8)) * 2, 'quarter frames, pieces 0 to 7 in turn, about 100 a second', (len(qf), [q >> 4 for q in qf[:9]]))
    # decode the last complete quarter-frame group
    k0 = max(i for i in range(len(qf) - 7) if qf[i] >> 4 == 0)
    g = [qf[k0 + j] & 15 for j in range(8)]
    fr = g[0] | (g[1] & 1) << 4; sc = g[2] | (g[3] & 3) << 4; rate = (g[7] >> 1) & 3
    ok(rate == 1 and .6 <= sc + fr / 25 <= 2.2, 'the quarter frames spell the running time at 25 fps', (sc, fr, rate))
    # from beat 4: song position then Continue
    R("(()=>{FAKEMIDI.sent.length=0;pos=4;start();return 1})()"); pg.wait_for_timeout(300); R("stop()"); pg.wait_for_timeout(100)
    s2 = [x['data'] for x in J("FAKEMIDI.sent") if x['port'] == 'Fake Synth']
    ok(s2[:2] == [[0xF2, 16, 0], [0xFB]], 'Play from beat 5 sends the song position (16 sixteenths) and Continue', s2[:2])
    # loop: song position at the jump back
    R("(()=>{FAKEMIDI.sent.length=0;S.loopRange={a:0,b:2};S.loop=true;pos=0;start();return 1})()"); pg.wait_for_timeout(1700); R("(()=>{stop();S.loop=false;return 1})()"); pg.wait_for_timeout(100)
    s3 = J("FAKEMIDI.sent"); sp = [x for x in s3 if x['port'] == 'Fake Synth' and x['data'] == [0xF2, 0, 0]]
    ff = [x for x in s3 if x['port'] == 'Fake Keys' and x['data'][0] == 0xF0]
    ok(len(sp) >= 1, 'the loop jumping back sends the song position of the loop start', len(sp))
    ok(len(ff) >= 2, 'and a new full frame of time code', len(ff))
    # follow clock from Fake Keys at 125 BPM
    R("(()=>{const c=FT_HOOKS.midiSync.cfg();c.co=[];c.mo=[];c.ik='clock';c.id='Fake Keys';c.ft=true;c.fp=true;pos=0;return 1})()")
    R("(()=>{FAKEMIDI.msg('Fake Keys',[0xFA]);const t0=performance.now(),dt=60000/125/24;let k=0;window.__ck=setInterval(()=>{const n=performance.now();while(t0+k*dt<=n){FAKEMIDI.msg('Fake Keys',[0xF8],t0+k*dt);k++}},10);return 1})()")
    pg.wait_for_timeout(2500)
    f1 = J("{on:play.on,bpm:S.bpm,st:FT_HOOKS.midiSync.state().text}")
    ok(f1['on'] and abs(f1['bpm'] - 125) <= 1, 'following clock: Start and the first tick start playing, the tempo becomes 125', f1)
    R("(()=>{clearInterval(window.__ck);FAKEMIDI.msg('Fake Keys',[0xFC]);return 1})()"); pg.wait_for_timeout(100)
    ok(J("play.on") is False, 'Stop from the leader stops')
    R("FAKEMIDI.msg('Fake Keys',[0xF2,32,0])")
    ok(J("pos") == 8, 'a song position while stopped moves the play head (32 sixteenths = beat 9)', J("pos"))
    # a loop: following the device we also send to
    R("(()=>{FT_HOOKS.midiSync.cfg().co=['Fake Keys'];FAKEMIDI.msg('Fake Keys',[0xFA]);FAKEMIDI.msg('Fake Keys',[0xF8]);return 1})()"); pg.wait_for_timeout(200)
    ok(J("play.on") is False and 'Paused' in J("FT_HOOKS.midiSync.state().text"), 'clock from the device we send to is not followed (a loop)', J("FT_HOOKS.midiSync.state().text"))
    # follow time code
    R("(()=>{const c=FT_HOOKS.midiSync.cfg();c.co=[];c.ik='mtc';c.id='Fake Keys';c.mh=0;return 1})()")
    R("setBpm(120)")
    R("FAKEMIDI.msg('Fake Keys',[0xF0,0x7F,0x7F,1,1,1<<5,0,10,0,0xF7])")
    ok(abs(J("pos") - 20) < 1e-6, 'a full frame 00:00:10:00 moves the play head to 10 s (beat 21 at 120 BPM)', J("pos"))
    R("setBpm(120)")
    R("""(()=>{let fr=500,k=0;window.__mq=setInterval(()=>{const f=fr+2*Math.floor(k/8),s=Math.floor(f/25),ff=f%25,pc=k%8,v=[ff&15,ff>>4,s&15,s>>4&3,0,0,0,1<<1][pc];FAKEMIDI.msg('Fake Keys',[0xF1,(pc<<4)|v]);k++},10);return 1})()""")
    pg.wait_for_timeout(1200)
    m1 = J("{on:play.on,b:curBeat(),lab:FT_HOOKS.midiSync.state().lab}")
    ok(m1['on'] and 38 < m1['b'] < 46, 'running time code starts playing near its time (20 s = beat 41)', m1)
    R("clearInterval(window.__mq)"); pg.wait_for_timeout(600)
    ok(J("play.on") is False, 'time code stopping stops playing')
    # generic notes still play
    R("(()=>{const c=FT_HOOKS.midiSync.cfg();c.ik='off';window.__n=0;const o=noteOn;noteOn=function(){window.__n++;return o.apply(this,arguments)};FAKEMIDI.msg('Fake Keys',[0x90,60,100]);FAKEMIDI.msg('Fake Keys',[0x80,60,0]);return 1})()")
    ok(J("window.__n") == 1, 'notes from a keyboard still play as before')
    # the window
    R("(()=>{const c=FT_HOOKS.midiSync.cfg();c.co=['Fake Synth'];c.mo=[];c.ik='clock';c.id='Fake Keys';FT_HOOKS.midiSync.close();FT_HOOKS.midiSync.open();return 1})()"); pg.wait_for_timeout(300)
    ok(J("[...document.querySelectorAll('.ft39 input[data-k=\"co\"]')].map(x=>x.checked)") == [True, False], 'the window shows the picked clock output')
    pg.screenshot(path=os.path.join(OUT, 'ft_f39a_sync.png'))
    pg.emulate_media(color_scheme='light'); R("(()=>{UI.tmFollow=true;tmApply('blueprint')})()"); pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(OUT, 'ft_f39a_light.png'))
    R("(()=>{const c=FT_HOOKS.midiSync.cfg();c.co=[];c.ik='off';return 1})()")
    ok(not logs, 'no console errors', logs[:5])
    b.close()
print('%d/%d' % (N[0] - len(FAIL), N[0])); sys.exit(1 if FAIL else 0)
