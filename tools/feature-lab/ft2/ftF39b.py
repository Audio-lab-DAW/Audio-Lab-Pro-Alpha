#!/usr/bin/env python3
"""Task FT-F39b (lane I2): OSC remote control. Anchored, re-runnable on a fresh checkout.
   python3 tools/feature-lab/ft2/ftF39b.py [repo root] [version]
   index.html: block after F39a's hook line, command osc.panel. desktop/: main.js one require line, preload.js audiolabOsc, package.json files."""
import sys, os, re, json
R = sys.argv[1] if len(sys.argv) > 1 else '.'
VER = sys.argv[2] if len(sys.argv) > 2 else None
H = os.path.dirname(os.path.abspath(__file__))
P = lambda f: os.path.join(R, f)
def rd(f): return open(P(f), encoding='utf-8').read()
def wr(f, s): open(P(f), 'w', encoding='utf-8').write(s)

s = rd('index.html')
if 'task FT-F39b, lane I2)' not in s:
    assert 'task FT-F39a, lane I2)' in s, 'F39a first'
    blk = open(os.path.join(H, 'ftF39b_block.js'), encoding='utf-8').read().rstrip('\n')
    for nm in sorted(set(re.findall(r'^(?:async )?function (\w+)', blk, re.M)) | {'FT39B'}):
        assert not re.search(r'(function|const|let|var) ' + nm + r'\b', s), nm + ' already defined'
    m = re.search(r"const VERSION='(\d\.\d{3})'", s); cur = m.group(1)
    if not VER: VER = '0.%03d' % (int(cur[2:]) + 1)
    blk = blk.replace('/* v0.6xx (task FT-F39b', '/* v%s (task FT-F39b' % VER, 1)
    s = s.replace("const VERSION='%s'" % cur, "const VERSION='%s'" % VER, 1)
    a = "FT_HOOKS.midiSync={open:ftF39Open,"
    assert s.count(a) == 1
    i = s.index(a); j = s.index('\n', i) + 1
    s = s[:j] + blk + '\n' + s[j:]
    a = " {id:'midi.sync',"
    assert s.count(a) == 1
    i = s.index(a); j = s.index("\n", i) + 1
    s = s[:j] + " {id:'osc.panel',g:'project',l:'OSC remote control…',d:'control Fortuan 4:2:1 from a phone, a tablet or another program over the network',ic:'M4 10a6 6 0 0 1 12 0M7 10a3 3 0 0 1 6 0M10 10v6',run:()=>ftF39bToggle()},\n" + s[j:]
    wr('index.html', s)
    print('index ok', cur, '->', VER)

m = rd('desktop/main.js')
if 'ft-osc' not in m:
    a = "    try { require('./lt-rec').setup({ ipcMain, app }); }"
    assert m.count(a) == 1
    i = m.index(a); j = m.index('\n', i) + 1
    m = m[:j] + "    try { require('./ft-osc').setup({ ipcMain }); } catch (e) { console.warn('OSC', e && e.message); }  // task FT-F39b: OSC remote control, idle until the page turns it on (desktop/ft-osc.js)\n" + m[j:]
    wr('desktop/main.js', m)
p = rd('desktop/preload.js')
if 'audiolabOsc' not in p:
    p = p.rstrip('\n') + """
// task FT-F39b (lane I2): OSC remote control (desktop/ft-osc.js): the page codes OSC, the shell moves the bytes over UDP
contextBridge.exposeInMainWorld('audiolabOsc', {
  open: (o) => ipcRenderer.invoke('al:osc-open', o || {}),
  close: () => ipcRenderer.invoke('al:osc-close'),
  send: (h, p, b) => ipcRenderer.send('al:osc-send', { h: String(h || ''), p: +p || 0, b }),
  onIn: (cb) => { const f = (e, x) => { try { cb(x); } catch (err) { /* ignore */ } }; ipcRenderer.on('al:osc-in', f); return () => ipcRenderer.removeListener('al:osc-in', f); }
});
"""
    wr('desktop/preload.js', p)
k = rd('desktop/package.json')
if '"ft-osc.js"' not in k:
    a = '      "as-key-preload.js"\n    ],'
    assert k.count(a) == 1
    k = k.replace(a, '      "as-key-preload.js",\n      "ft-osc.js"\n    ],'); json.loads(k)
    wr('desktop/package.json', k)
print('desktop ok')
