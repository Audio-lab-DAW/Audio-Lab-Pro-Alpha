#!/usr/bin/env python3
"""Task P1G: Push 1 second round (brightness sliders per group, touch read-outs that go at once on release, song position on the
swing knob, a MIDI controllers tab in Settings), with the fake Push 1 of the C2 and P1F tests.
   python3 tools/ui-tests/taskP1G.py [index.html] [out dir]"""
# for: task P1G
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
# the fake MIDI system: FAKEMIDI.plug(name), .unplug(name), .msg(name,[bytes]); every byte AudioLab sends lands in FAKEMIDI.sent
FAKE = r"""(()=>{const F=window.FAKEMIDI={sent:[],asked:[],refuse:!!window.__refuseSysex,acc:null};
 const acc={inputs:new Map(),outputs:new Map(),onstatechange:null,sysexEnabled:false};F.acc=acc;
 const fire=p=>{if(acc.onstatechange)acc.onstatechange({port:p})};
 F.plug=(name,man,outName)=>{if(!window.__noOn)/* from v0.261 (task HF1) a control surface works only once the user turned it on in Controllers: these tests turn every fake device on */try{AudioLab.run('UI.ctlOn=Object.assign({},UI.ctlOn||{},{'+JSON.stringify(name)+':1})')}catch(e){}const id='in-'+name,oid='out-'+name;const i={id,name,manufacturer:man||'Fake',type:'input',state:'connected',onmidimessage:null};i.open=()=>{i.opened=(i.opened||0)+1;return Promise.resolve(i)};i.close=()=>{i.closed=(i.closed||0)+1;return Promise.resolve(i)};
   const o={id:oid,name:outName||name,manufacturer:man||'Fake',type:'output',state:'connected',send(d){F.sent.push({port:o.name,data:Array.from(d),t:performance.now()})}};
   acc.inputs.set(id,i);acc.outputs.set(oid,o);fire(i)};
 F.unplug=name=>{const i=acc.inputs.get('in-'+name),o=acc.outputs.get('out-'+name);if(i){i.state='disconnected';acc.inputs.delete(i.id)}if(o){o.state='disconnected';acc.outputs.delete(o.id)}fire(i)};
 F.msg=(name,b)=>{const i=acc.inputs.get('in-'+name);if(i&&i.onmidimessage)i.onmidimessage({data:new Uint8Array(b)})};
 Object.defineProperty(navigator,'requestMIDIAccess',{configurable:true,value:o=>{F.asked.push(!!(o&&o.sysex));if(o&&o.sysex&&F.refuse)return Promise.reject(new DOMException('SysEx refused','NotAllowedError'));acc.sysexEnabled=!!(o&&o.sysex);return Promise.resolve(acc)}})})()"""
INIT = "if(!sessionStorage.getItem('c1i')){sessionStorage.setItem('c1i','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"

def boot(p, refuse=False, dsf=1):
    b = p.chromium.launch(args=ARGS)
    ctx = b.new_context(viewport={'width': 1600, 'height': 1000}, device_scale_factor=dsf); pg = ctx.new_page(); logs = []
    def con(m):
        if (m.type == 'error' and 'fetching the script' not in m.text) or (m.type == 'warning' and 'nominal range' not in m.text and 'GPU stall' not in m.text and 'willReadFrequently' not in m.text): logs.append(m.type + ': ' + m.text[:200])
    pg.on('console', con); pg.on('pageerror', lambda e: logs.append('pageerror: ' + str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT + (';window.__refuseSysex=1;' if refuse else ';') + FAKE)
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(3500)
    pg.evaluate("()=>{for(const i of['splash','liteNote']){const s=document.getElementById(i);if(s)s.remove()}}")
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    return b, pg, logs, R
J = lambda R, c: json.loads(R("JSON.stringify(" + c + ")"))


PUSH = 'Ableton Push'
def sx(R): return J(R, "FAKEMIDI.sent.filter(x=>x.port==='Ableton Push'&&x.data[0]===0xF0).map(x=>x.data)")
LP, UP = 'Ableton Push Live Port', 'Ableton Push User Port'
def sent(R, port, st): return J(R, "FAKEMIDI.sent.filter(x=>x.port===%s&&x.data[0]===%d).map(x=>x.data)" % (json.dumps(port), st))
def lines(R):
    out = {}
    for d in sent(R, LP, 0xF0):
        if d[:4] == [0xF0, 0x47, 0x7F, 0x15] and 0x18 <= d[4] <= 0x1B: out[d[4] - 0x18] = ''.join(chr(c) for c in d[8:-1])
        if d[:4] == [0xF0, 0x47, 0x7F, 0x15] and 0x1C <= d[4] <= 0x1F: out[d[4] - 0x1C] = ''
    return out
def msg(R, *ms): R(";".join("FAKEMIDI.msg(%s,%s)" % (json.dumps(LP), json.dumps(list(m))) for m in ms))
def press(R, cc): msg(R, [0xB0, cc, 127], [0xB0, cc, 0])
P1KEYS = "[...LIVE.keys()].filter(k=>typeof k==='string'&&/^p1d?:/.test(k))"
DEV = "[...CTL.devs.values()].find(d=>d.name===%s)" % json.dumps(LP)
def last(R, st):
    o = {}
    for d in sent(R, LP, st): o[d[1]] = d[2]
    return o
def disp_n(R): return len([d for d in sent(R, LP, 0xF0) if d[:4] == [0xF0, 0x47, 0x7F, 0x15] and 0x18 <= d[4] <= 0x1F])
def slide(R, k, v): R("(()=>{const r=document.querySelector('#ctlWin .p1gbr input[data-p1g=%s]');r.value=%d;r.dispatchEvent(new Event('input',{bubbles:true}));return 1})()" % (k, v))
G = DEV + ".p1g"
with sync_playwright() as p:
    b, pg, logs, R = boot(p)
    v = R("VERSION"); ok(tuple(map(int, v.split('.'))) >= (0, 594), 'version with task P1G', v)
    R("initMidi()"); pg.wait_for_timeout(200)
    bass = J(R, "(()=>{const t=S.tracks.find(t=>t.name==='Bass');selectTrack(t.id);PR.root=9;PR.scale='minor';return t.id})()")
    R("FAKEMIDI.plug(%s,'Ableton');FAKEMIDI.plug(%s,'Ableton')" % (json.dumps(LP), json.dumps(UP))); pg.wait_for_timeout(1200)
    ok(J(R, DEV + ".prof.id") == 'push1', 'the fake Push 1 is on as a control surface')
    # --- 2. the defaults ---
    c = last(R, 0xB0)
    ok(c.get(29) == 1 and c.get(119) == 1 and c.get(85) == 1, 'used buttons that are off glow dim (Stop, Undo, Play while stopped)', [c.get(29), c.get(119), c.get(85)])
    ok(c.get(62) == 1, 'a used button that cannot act now (< on the first bank) is dim, not dark', c.get(62))
    ok(c.get(50) == 4 and c.get(110) == 4, 'buttons that are on are bright (Note, Device)', [c.get(50), c.get(110)])
    ok(all(c.get(u) == 0 for u in [28, 48, 52, 53, 56, 57, 89, 90, 111, 112, 113, 117]), 'unused buttons dark', {u: c.get(u) for u in [28, 52, 117]})
    row = J(R, "p1bRow(%s).map(t=>t.id)" % DEV); si = row.index(bass) if bass in row else -1
    ok(si >= 0 and c.get(20 + si) == 10 and all(c.get(20 + i) == 7 for i in range(len(row)) if i != si), 'upper row: the selected track bright orange, the others dim', [c.get(20 + i) for i in range(8)])
    R("toggle()"); pg.wait_for_timeout(300); ok(last(R, 0xB0).get(85) == 4, 'Play while playing: bright'); R("stop()"); pg.wait_for_timeout(200)
    # --- 6. the MIDI controllers tab ---
    R("ctlPage()"); pg.wait_for_timeout(400)
    tab = J(R, "(()=>{const s=document.getElementById('set'),b=document.querySelector('#setNav [data-tab=midi]'),w=document.getElementById('ctlWin');return[!s.hidden,ST5.cur,b?b.textContent.trim():null,b?!!b.title:false,!!(w&&w.closest('section[data-page=midi]')),document.querySelectorAll('#ctlWin').length,CTL.host===(w&&w.querySelector('.fwb'))]})()")
    ok(tab[0] and tab[1] == 'midi' and tab[2] == 'MIDI controllers' and tab[3], 'ctlPage() opens Settings on its own tab, MIDI controllers', tab)
    ok(tab[4] and tab[5] == 1 and tab[6], 'one page only: drawn in the Settings tab, no separate window', tab)
    sec = J(R, "(()=>{const n=[...document.querySelectorAll('#setNav [data-tab]')].map(b=>b.dataset.tab);return[n.indexOf('recording'),n.indexOf('midi')]})()")
    ok(sec[1] == sec[0] + 1, 'the tab sits in Sound, after Recording and metronome', sec)
    cont = J(R, "(()=>{const w=document.getElementById('ctlWin');return{dev:!!w.querySelector('.cdev,.cmdev,.hfsurf'),learn:!!w.querySelector('[data-ck=learn],[data-k2=learn],button'),p1:!!w.querySelector('.p1set'),br:w.querySelectorAll('.p1gbr input[type=range]').length}})()")
    ok(cont['dev'] and cont['p1'] and cont['br'] == 6, 'the tab holds the devices, the Push 1 block and the 6 brightness sliders', cont)
    sl = J(R, "[...document.querySelectorAll('#ctlWin .p1gbr input[type=range]')].map(r=>[r.dataset.p1g,r.dataset.sid,+r.max,r.value,!!r.title,r.parentNode.querySelector('span').textContent,r.parentNode.querySelector('output').textContent])")
    ok([x[0] for x in sl] == ['pad', 'r1', 'r2', 'on', 'off', 'un'] and all(x[1] == 'p1.lv.' + x[0] and x[4] for x in sl), 'sliders grouped in order with settings ids and tooltips', [x[:2] for x in sl])
    ok([x[2] for x in sl] == [2, 2, 2, 2, 2, 2] and [x[6] for x in sl] == ['Full', 'Full', 'Full', 'Bright', 'Dim', 'Off'], 'each snaps to the Push 1 steps (3 each); defaults Full, Full, Full, Bright, Dim, Off', sl)
    ok(all('snap' in x for x in J(R, "[...document.querySelectorAll('#ctlWin .p1gbr input[data-p1g=pad],#ctlWin .p1gbr input[data-p1g=on]')].map(r=>r.title)")), 'the tooltips say they snap to the real steps')
    pg.screenshot(path=os.path.join(OUT, 'p1g_tab.png'))
    # --- 1. the sliders, step by step ---
    full = {k: v for k, v in J(R, "[..." + DEV + ".p1.led]")}
    R("FAKEMIDI.sent.length=0"); slide(R, 'pad', 1); med = last(R, 0x90)
    def dim(c, to):
        if c == 0: return 0
        if c <= 3: return (2 if c == 3 else 1) if to == 2 else 1
        g = c - (c - 4) % 4; return c if (c - 4) % 4 >= to else g + to
    ok(len(med) == 64 and all(med[n] == dim(full[n], 2) for n in med) and J(R, "UI.p1.lv.pad") == 1, 'Pads Medium: every pad in the darker shade, kept in UI.p1.lv', {n: (full[n], med[n]) for n in list(med)[:4]})
    R("FAKEMIDI.sent.length=0"); slide(R, 'pad', 0); low = last(R, 0x90); ok(all(low[n] == dim(full[n], 3) for n in low) and len(low) == 64, 'Pads Low: the darkest shades')
    slide(R, 'pad', 2)
    for lv, want_sel, want_rest in [(1, 10, 0), (0, 7, 0), (2, 10, 7)]:
        R("FAKEMIDI.sent.length=0"); slide(R, 'r1', lv); c = last(R, 0xB0)
        ok(c.get(20 + si) == want_sel and all(c.get(20 + i) == want_rest for i in range(len(row)) if i != si), 'upper row step %d: selected %d, others %d' % (lv, want_sel, want_rest), [c.get(20 + i) for i in range(8)])
    armi = J(R, "p1bRow(%s).findIndex(t=>t.kind==='inst'&&t.id!==%s)" % (DEV, json.dumps(bass)))
    R("(()=>{const t=p1bRow(%s)[%d];t.arm=true;p1All();return 1})()" % (DEV, armi))
    for lv, want_a, want_r in [(2, 5, 7), (1, 6, 7), (0, 7, 0)]:
        R("FAKEMIDI.sent.length=0"); slide(R, 'r2', lv); c = last(R, 0xB0)
        rest = [c.get(102 + i) for i in range(len(row)) if i != armi and J(R, "['inst','audio'].includes(p1bRow(%s)[%d].kind)" % (DEV, i))]
        ok(c.get(102 + armi) == want_a and rest and all(x == want_r for x in rest), 'arm row step %d: armed %d, the others %d (armed stays brighter)' % (lv, want_a, want_r), [c.get(102 + i) for i in range(8)])
    R("(()=>{const t=p1bRow(%s)[%d];t.arm=false;p1All();return 1})()" % (DEV, armi)); slide(R, 'r2', 2)
    press(R, 60); c = last(R, 0xB0); ok(c.get(60) == 4 and any(c.get(102 + i) == 15 for i in range(8)), 'Mute switches the lower row: its colours follow the same slider', [c.get(102 + i) for i in range(8)])
    R("FAKEMIDI.sent.length=0"); slide(R, 'r2', 0); c = last(R, 0xB0); ok(all(c.get(102 + i, 0) == 0 for i in range(len(row))), 'arm row Low while showing mute: unmuted tracks dark', [c.get(102 + i) for i in range(8)])
    slide(R, 'r2', 2); press(R, 60)
    R("FAKEMIDI.sent.length=0"); slide(R, 'on', 1); c = last(R, 0xB0); ok(c.get(50) == 1 and c.get(110) == 1, 'Buttons that are on: Dim', [c.get(50), c.get(110)])
    R("FAKEMIDI.sent.length=0"); slide(R, 'off', 2); c = last(R, 0xB0); ok(c.get(29) == 4 and c.get(62) == 4, 'Buttons that are off but used: Bright', [c.get(29), c.get(62)])
    R("FAKEMIDI.sent.length=0"); slide(R, 'off', 0); c = last(R, 0xB0); ok(c.get(29) == 0 and c.get(119) == 0, 'Buttons that are off but used: Off', [c.get(29), c.get(119)])
    R("FAKEMIDI.sent.length=0"); slide(R, 'un', 1); c = last(R, 0xB0); ok(all(c.get(u) == 1 for u in [28, 52, 117]) and c.get(36) == 7, 'Unused buttons: Dim (one colour 1, scene buttons orange dim)', [c.get(28), c.get(117), c.get(36)])
    ok(J(R, "UI.p1.lv") == {'pad': 2, 'r1': 2, 'r2': 2, 'on': 1, 'off': 0, 'un': 1}, 'all six kept in UI.p1.lv (every project)', J(R, "UI.p1.lv"))
    R("FAKEMIDI.sent.length=0;document.querySelector('#ctlWin .p1gbr [data-p1g=def]').click()"); pg.wait_for_timeout(100); c = last(R, 0xB0)
    ok(J(R, "UI.p1.lv") == {} and c.get(50) == 4 and c.get(29) == 1 and c.get(28) == 0, 'Default brightness: back to bright, dim, dark', [c.get(50), c.get(29), c.get(28)])
    ok(J(R, "[...document.querySelectorAll('#ctlWin .p1gbr output')].map(o=>o.textContent)") == ['Full', 'Full', 'Full', 'Bright', 'Dim', 'Off'], 'the sliders show the defaults again')
    # --- 3. touch a knob ---
    R("ST5.close()"); pg.wait_for_timeout(100)
    L0 = lines(R); R("FAKEMIDI.sent.length=0"); msg(R, [0x90, 0, 127]); L1 = lines(R); n1 = disp_n(R)
    lab = J(R, "(()=>{const P=p1bParams(%s),C=CT.get(P.ids[0]);return[C.label,P.devs[P.i].name,C.spec.f(C.get())]})()" % DEV)
    ok(L1.get(0, '')[:7].strip() == lab[0].upper()[:7].strip() and L1.get(1, '').startswith('>'), 'touching knob 1: its name in capitals and its value marked, at once', [L1.get(0, '')[:17], L1.get(1, '')[:17]])
    ok(lab[0] in L1.get(2, '') and L1.get(2, '').startswith(lab[1][:10]) and '[' in L1.get(3, '') and L1.get(2, '').rstrip() == L1.get(2, '')[:34].rstrip(), 'its full name and value with a bar across its column, the rest calm', [L1.get(2), L1.get(3)])
    ok(1 <= n1 <= 4, 'only the changed display lines are sent', n1)
    R("FAKEMIDI.sent.length=0"); msg(R, [0x90, 0, 127]); ok(disp_n(R) == 0, 'touching again sends nothing')
    v0 = L1.get(3, ''); R("FAKEMIDI.sent.length=0"); msg(R, *[[0xB0, 71, 20]] * 3); L2 = lines(R)
    ok(L2.get(3, '') != v0 and L2.get(3) and disp_n(R) <= 9, 'turning while touched: the value updates live', [v0[:30], L2.get(3, '')[:30]])
    R("FAKEMIDI.sent.length=0"); msg(R, [0x90, 0, 0]); L3 = lines(R); now = {**L1, **L2, **L3}
    ok(L3 and all(now.get(i) == J(R, DEV + ".p1.disp[%d]" % i) for i in range(4)) and not now.get(2, '').startswith(lab[1][:10]), 'released: the normal view back at once (no wait)', L3)
    ok(J(R, G + ".turnT") == 0, 'no timer left after the release')
    msg(R, *[[0xB0, 71, 108]] * 3)
    msg(R, [0x90, 5, 127]); L4 = lines(R); ok(L4.get(2, '').strip() != '' and L4.get(2, '')[:34].strip() == '' or L4.get(2, '').find(L4.get(2, '').strip()) > 0, 'knob 6: its read-out sits in its own column (right side)', L4.get(2)); msg(R, [0x80, 5, 0])
    press(R, 114); msg(R, [0x90, 1, 127]); L5 = lines(R); tn = J(R, "p1bRow(%s)[1].name" % DEV)
    ok(tn in L5.get(2, '') and 'volume' in L5.get(2, ''), 'Volume mode: the knob names its track and volume', L5.get(2)); msg(R, [0x90, 1, 0]); press(R, 110)
    press(R, 58); msg(R, [0x90, 1, 127]); L6 = lines(R); ok(L6.get(2, '').strip().startswith('Scale'), 'Scales: the knob names Scale', L6.get(2)); msg(R, [0x90, 1, 0]); press(R, 58)
    # --- 4. tempo and master only while touched ---
    msg(R, [0x90, 10, 127]); L = lines(R)
    ok(L.get(0, '').startswith('Tempo  %.2f BPM' % J(R, "S.bpm")) and len(L[0]) == 68, 'touching the tempo knob: the tempo at once', L.get(0))
    msg(R, [0x90, 10, 0]); ok(not lines(R).get(0, '').startswith('Tempo'), 'let go: gone at once (no 1.5 s hold)', lines(R).get(0))
    t0 = J(R, "S.bpm"); msg(R, [0xB0, 14, 1]); ok(J(R, "S.bpm") == t0 + 1 and lines(R).get(0, '').startswith('Tempo  %.2f' % (t0 + 1)), 'a turn without a touch: shown for the turn')
    pg.wait_for_timeout(500); ok(not lines(R).get(0, '').startswith('Tempo') and J(R, G + ".turnT") == 0, 'and gone right after the turn'); msg(R, [0xB0, 14, 127])
    msg(R, [0x90, 8, 127]); L = lines(R); ok('Master' in L.get(0, '')[34:], 'touching the master knob: its level on the right', L.get(0))
    msg(R, [0x80, 8, 0]); ok('Master' not in lines(R).get(0, ''), 'let go: gone at once')
    # --- 5. song position ---
    R("stop();pos=0;dirty=true")
    msg(R, *[[0xB0, 15, 1]] * 3); ok(abs(J(R, "pos") - 1) < 1e-9, 'the swing knob: one beat on', J(R, "pos"))
    ok(lines(R).get(0, '').startswith('Position  1.2'), 'shown for the turn: bar.beat', lines(R).get(0))
    msg(R, *[[0xB0, 15, 1]] * 3); ok(abs(J(R, "pos") - 2) < 1e-9, 'another beat')
    msg(R, [0xB0, 49, 127]); msg(R, *[[0xB0, 15, 1]] * 3); ok(abs(J(R, "pos") - 4) < 1e-9, 'Shift: to the next bar', J(R, "pos"))
    msg(R, *[[0xB0, 15, 1]] * 3); ok(abs(J(R, "pos") - 8) < 1e-9, 'Shift: a bar on', J(R, "pos"))
    msg(R, *[[0xB0, 15, 127]] * 3); ok(abs(J(R, "pos") - 4) < 1e-9, 'Shift: a bar back', J(R, "pos")); msg(R, [0xB0, 49, 0])
    msg(R, *[[0xB0, 15, 127]] * 3); ok(abs(J(R, "pos") - 3) < 1e-9, 'a beat back', J(R, "pos"))
    pg.wait_for_timeout(500)
    msg(R, [0x90, 9, 127]); ok(lines(R).get(0, '').startswith('Position  1.4'), 'touched: bar.beat', lines(R).get(0))
    msg(R, [0x90, 9, 0]); ok(not lines(R).get(0, '').startswith('Position'), 'let go: gone at once')
    R("setBpm(60);pos=0;start()"); pg.wait_for_timeout(600); j0 = J(R, "P1G.n.jump"); R("FAKEMIDI.sent.length=0")
    msg(R, [0x90, 9, 127]); msg(R, *[[0xB0, 15, 1]] * 3); q = J(R, G + ".q"); b0 = q and q['b']
    ok(q and q['at'] == int(q['at']) and b0 < q['at'] <= b0 + 1.04 and q['to'] == q['at'] + 1, 'playing: the jump waits for the next beat, one beat on', (q, b0))
    j1 = [''.join(chr(c) for c in d[8:-1]) for d in sent(R, LP, 0xF0) if d[:5] == [0xF0, 0x47, 0x7F, 0x15, 0x19]]; ok(any(x.startswith('Jump to %d.' % (q['to'] // 4 + 1)) for x in j1), 'the display says where it jumps', j1[-2:])
    pg.wait_for_timeout(max(0, int((J(R, "secOf(%f)-secOf(curBeat())" % q['at'])) * 1000)) + 300)
    ok(J(R, "P1G.n.jump") == j0 + 1 and J(R, "play.on") and J(R, G + ".q") is None, 'it jumped on the beat and plays on', J(R, "[P1G.n.jump,play.on]"))
    bb = J(R, "curBeat()"); ok(bb >= q['to'] - .01 and bb < q['to'] + 1.5, 'from the target beat', (bb, q['to']))
    ok(J(R, G + ".iv") != 0, 'while touched and playing the position follows on the display')
    msg(R, [0x90, 9, 0]); R("stop()"); pg.wait_for_timeout(400)
    ok(J(R, G + ".iv") == 0 and J(R, G + ".qT") == 0, 'released and stopped: nothing left running')
    # --- 6. the old entry points ---
    R("SCM.get('ctl.mappings').run()"); pg.wait_for_timeout(300); ok(J(R, "!document.getElementById('set').hidden&&ST5.cur==='midi'"), 'the Controllers command opens the tab')
    R("ST5.close();toast('test card',{win:'ctlWin'})"); pg.wait_for_timeout(200)
    R("ntGo({ctl:%s})" % json.dumps(LP)); pg.wait_for_timeout(300)
    ok(J(R, "!document.getElementById('set').hidden&&ST5.cur==='midi'&&!!document.querySelector('#ctlWin .cdev,#ctlWin .cmdev,#ctlWin .hfsurf')"), 'a clickable notification for a controller opens the tab')
    R("openSettings('recording')"); pg.wait_for_timeout(200)
    st5 = J(R, "(()=>{const b=document.getElementById('st5CtlB');return b?[b.textContent,b.dataset.tab5]:null})()")
    if st5:
        R("document.getElementById('st5CtlB').click()"); pg.wait_for_timeout(200)
        ok(st5[1] == 'midi' and J(R, "!document.getElementById('set').hidden&&ST5.cur==='midi'"), 'the card on Recording leads to the tab', st5)
    mi = J(R, "(()=>{const s=document.querySelector('#setBody section[data-page=midi]');return s?[...s.querySelectorAll('[id]')].map(e=>e.id).filter((x,i,a)=>a.indexOf(x)!==i):null})()")
    ok(mi == [], 'no id twice on the page', mi)
    R("ST5.close()")
    # --- nothing runs while the Push is still ---
    pg.wait_for_timeout(800); c0 = J(R, "[CTL.n.out," + G + ".turnT," + G + ".qT," + G + ".iv]"); pg.wait_for_timeout(1200)
    ok(J(R, "[CTL.n.out," + G + ".turnT," + G + ".qT," + G + ".iv]") == c0 and c0[1:] == [0, 0, 0], 'nothing runs or is sent while the Push is still', c0)
    ok(not logs, 'no console errors', logs)
    b.close()
print('%d checks, %d failed' % (N[0], len(FAIL)))
sys.exit(1 if FAIL else 0)
