#!/usr/bin/env python3
"""Task FT-F31b (Sample browser, part 2): analysis (tempo, key, kind), cached across a reload, searchable; preview in the song's tempo and key, starts in under 50 ms once the file is decoded.
   python3 tools/ui-tests/taskFT_F31b.py [index.html] [out dir]"""
import sys, os, json, struct, math, tempfile, random
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F25a.py'), encoding='utf-8').read()
head = src[:src.index('with sync_playwright()')]
exec(compile(head, 'taskFT_F25a_head', 'exec'))
# for: task FT-F31b
def wav(path, fn, sec, sr=22050):
    n = int(sr * sec); d = b''.join(struct.pack('<h', max(-32000, min(32000, int(fn(i / sr))))) for i in range(n))
    open(path, 'wb').write(b'RIFF' + struct.pack('<I', 36 + len(d)) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16, 1, 1, sr, sr * 2, 2, 16) + b'data' + struct.pack('<I', len(d)) + d)
random.seed(3)
def loop(t):  # a click every half second (120 BPM): a short noise burst, 4 seconds
    ph = t % .5
    return 14000 * math.exp(-ph * 60) * (random.random() * 2 - 1) if ph < .1 else 0
root = tempfile.mkdtemp(); lib = os.path.join(root, 'Lab'); os.makedirs(lib)
wav(os.path.join(lib, 'groove.wav'), loop, 4.0)
wav(os.path.join(lib, 'note a.wav'), lambda t: 9000 * math.sin(2 * math.pi * 440 * t), 1.0)
wav(os.path.join(lib, 'pad 90 bpm.wav'), lambda t: 4000 * (math.sin(2 * math.pi * 261.63 * t) + math.sin(2 * math.pi * 329.63 * t) + math.sin(2 * math.pi * 392 * t)), 3.0)
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139}); pg.wait_for_timeout(500)
    pg.evaluate("()=>{window.showDirectoryPicker=undefined}")
    R("ftsbOpen()"); pg.wait_for_timeout(300)
    with pg.expect_file_chooser() as fc: pg.click('.ftsb [data-a="add"]')
    fc.value.set_files(lib); pg.wait_for_function("()=>AudioLab.run('FTSB.files.length>=3&&!FTSB.busy&&!FTA.run&&FTSB.files.every(e=>e.a)')", timeout=40000); pg.wait_for_timeout(300)
    A = lambda n: R("(FTSB.files.find(e=>e.n==%s)||{}).a" % json.dumps(n))
    g, n, d = A('groove.wav'), A('note a.wav'), A('pad 90 bpm.wav')
    ok(g and abs(g['b'] - 120) < 1.5 and g['t'] == 'loop', 'the click loop is a loop at 120 BPM', g)
    ok(n and n['k'] and n['k']['r'] == 9 and n['t'] == 'one-shot' and not n['b'], 'a 440 Hz note is an A, a one-shot, without a tempo', n)
    ok(d and d['b'] == 90 and d['bs'] == 'name', 'the tempo in the name wins', d)
    ok(d and d['k'] and d['k']['r'] == 0 and d['k']['m'] == 0, 'a C major chord is C major', d)
    ok(len(R("ftsbSearch('one-shot').map(e=>e.n)")) == 1 and len(R("ftsbSearch('120bpm').map(e=>e.n)")) == 1 and len(R("ftsbSearch('loop').map(e=>e.n)")) >= 1, 'kind and tempo are searchable')
    ok(R("FTSB.el.querySelectorAll('.ftsbr .x').length") >= 9, 'rows show tempo and key')
    pg.screenshot(path=os.path.join(OUT, 'f31b-dark.png'))
    # preview: tempo match and key match
    R("S.bpm=90"); R("FTP.tempo=true;FTP.key=-1")
    R("FTSB.sel=FTSB.files.find(e=>e.n==='groove.wav')")
    R("ftsbPvPlay(FTSB.sel)"); pg.wait_for_function("()=>AudioLab.run('!!FTP.src')", timeout=8000)
    ok(abs(R("FTP.src.playbackRate.value") - .75) < .01, 'a 120 BPM loop plays at 75 % in a 90 BPM song', R("FTP.src.playbackRate.value"))
    ok(R("FTP.src.loop") is True, 'a loop repeats')
    R("ftsbPvStop()"); pg.wait_for_timeout(200)
    R("FTP.key=0")
    R("FTSB.sel=FTSB.files.find(e=>e.n==='note a.wav')")
    R("ftsbPvPlay(FTSB.sel)"); pg.wait_for_function("()=>AudioLab.run('!!FTP.src')", timeout=8000)
    ok(abs(R("FTP.src.playbackRate.value") - 2 ** (3 / 12)) < .001, 'an A moves up three semitones to C', R("FTP.src.playbackRate.value"))
    R("ftsbPvStop()"); pg.wait_for_timeout(200)
    R("ftsbPvPlay(FTSB.sel)"); pg.wait_for_timeout(300)
    ms = R("FTP.ms"); ok(ms is not None and ms < 50, 'a decoded file starts in under 50 ms', ms)
    ok(R("FTSB.el.querySelector('[data-a=pi]').textContent").find('C') >= 0, 'the read-out names the key')
    pg.screenshot(path=os.path.join(OUT, 'f31b-preview.png'))
    R("ftsbPvStop()")
    # the analysis is kept: a reload brings it back without a new run
    pg.wait_for_timeout(500); pg.reload(); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(2500)
    R("ftsbLoad()"); pg.wait_for_timeout(800)
    ok(R("FTSB.files.length>=3&&FTSB.files.every(e=>e.a)") is True, 'after a reload every file is still analysed')
    ok(not logs, 'no console errors', logs[:3])
    b.close()
print('\n%d checks, %d failed' % (N[0], len(FAIL))); sys.exit(1 if FAIL else 0)
