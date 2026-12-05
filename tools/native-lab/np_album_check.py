"""Task NP 8 (lane V): the Mastering page's album (FT-F28a) played by 421Brain. Any machine with node.

    python3 tools/native-lab/np_album_check.py build/alengine build/albus [outdir]

The page's own scene (npAlScene in tools/feature-lab/np/np8_block.js) with the page's own layout (ftF28Layout from index.html,
run here by node) for an album of two songs (a 440 Hz and a 660 Hz tone, 2 s each; the second 6 dB down, starting 0.5 s before
the first ends: a crossfade; fades in and out with the Smooth, Straight and Slow curves) is rendered by alengine's 'bounce'.
Checks: renders, no NaN, not silent, sane level, no click; it lasts the album (3.5 s); the first song alone before 1.5 s at its
level, the second alone after 2 s at half of it (its -6 dB); both in the crossfade; the fades start from silence and rise as
their curve; the gain and the fades change the sound; playing from 1 s equals the full album from 1 s; byte-identical twice.
"""
import json, math, os, struct, subprocess, sys, tempfile

albus = sys.argv[2] if len(sys.argv) > 2 else sys.argv[1]
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())
os.makedirs(out, exist_ok=True)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BLOCK = os.path.join(ROOT, "tools", "feature-lab", "np", "np8_block.js")
PAGE = os.path.join(ROOT, "index.html")
SR = 48000

results = []
def check(ok, what, extra=None):
    results.append(bool(ok))
    print(("ok   " if ok else "FAIL ") + what + ("" if extra is None else "  " + json.dumps(extra)[:300]), flush=True)

def wav(path):
    b = open(path, "rb").read(); i = 12; ch = 2; data = b""
    while i < len(b):
        cid, n = b[i:i + 4], struct.unpack("<I", b[i + 4:i + 8])[0]
        if cid == b"fmt ": ch = struct.unpack("<H", b[i + 10:i + 12])[0]
        if cid == b"data": data = b[i + 8:i + 8 + n]
        i += 8 + n + (n & 1)
    x = struct.unpack("<%df" % (len(data) // 4), data)
    return x[0::ch], x[1::ch]

def write_wav(path, L, R):   # 32-bit float stereo
    n = len(L); data = struct.pack("<%df" % (2 * n), *[v for p in zip(L, R) for v in p])
    fmt = struct.pack("<HHIIHH", 3, 2, SR, SR * 8, 8, 32)
    open(path, "wb").write(b"RIFF" + struct.pack("<I", 4 + 8 + len(fmt) + 8 + len(data)) + b"WAVE" + b"fmt " + struct.pack("<I", len(fmt)) + fmt + b"data" + struct.pack("<I", len(data)) + data)

_E = []
def bounce(name, scene, frm, to):
    if not _E:
        here = os.path.dirname(os.path.abspath(__file__)); sv = sys.argv[:]
        sys.argv = [sys.argv[0], sys.argv[1], albus, out]
        src = open(os.path.join(here, "engine_project_test.py")).read()
        g = {"__file__": os.path.join(here, "engine_project_test.py")}; exec(compile(src[:src.index("results = []")], "helpers", "exec"), g)
        sys.argv = sv; E = g["Engine"](); E.cmd(cmd="open", rate=SR, buffer=128); _E.append(E)
    sp = os.path.join(out, name + ".json"); json.dump(scene, open(sp, "w")); w = os.path.join(out, name + ".wav")
    r = _E[0].cmd(timeout=120, cmd="bounce", scene=sp, out=w, **{"from": frm}, to=to, tail=0, rate=SR)
    if not r.get("ok"): check(False, name + ": exports", r); return None, None, None
    L, R = wav(w); return L, R, open(w, "rb").read()

def album(items):
    """the page's ftF28Layout and npAlScene (index.html, np8_block.js) run by node; the songs' keys are their wav files"""
    js = ("const fs=require('fs');const page=fs.readFileSync(process.argv[1],'utf8'),blk=fs.readFileSync(process.argv[2],'utf8');"
          "const a=page.indexOf('function ftF28Items(){'),z=page.indexOf('function ftF28Shape(');"
          "if(a<0||z<0)throw new Error('ftF28Layout not found in index.html');const I=JSON.parse(fs.readFileSync(0,'utf8'));"
          "globalThis.BUFS=new Map();globalThis.S={alb:{v:1,it:I.items}};globalThis.ftF28Alb=()=>S.alb;"
          "const F=new Function(page.slice(a,z)+blk+';return{ftF28Layout,npAlScene}')();const G=F.ftF28Layout();"
          "const sc=F.npAlScene(G.L,it=>it.file,"+str(SR)+");"
          "process.stdout.write(JSON.stringify({total:G.total,t0:G.L.map(l=>l.t0),scene:sc}));process.exit(0)")
    r = subprocess.run(["node", "-e", js, PAGE, BLOCK], input=json.dumps({"items": items}), capture_output=True, text=True)
    if r.returncode: check(False, "ftF28Layout and npAlScene run in node", r.stderr[-300:]); return None
    o = json.loads(r.stdout)
    for n in o["scene"]["nodes"]:   # the bridge turns a key into its file; here the key is the file already
        for c in n["aclips"]: c["file"] = c.pop("key")
    return o

def tone(f, sec, amp=.5):
    n = int(sec * SR); x = [amp * math.sin(2 * math.pi * f * i / SR) for i in range(n)]; return x, x
for nm, f in (("a440", 440), ("b660", 660)):
    write_wav(os.path.join(out, nm + ".wav"), *tone(f, 2))

def rms(x): return math.sqrt(sum(v * v for v in x) / max(1, len(x)))
def peak(x): return max((abs(v) for v in x), default=0)
def nan(x): return any(not math.isfinite(v) for v in x)
def jump(x):
    d = [abs(x[i] - x[i - 1]) for i in range(1, len(x))]
    if not d: return 0
    s = sorted(d); return s[-1] / max(1e-9, s[int(len(s) * .999)])
def seg(x, a, b): return x[int(a * SR):int(b * SR)]
def band(x, f):   # the level of one frequency (a Goertzel-style projection)
    n = len(x); c = sum(v * math.cos(2 * math.pi * f * i / SR) for i, v in enumerate(x)); s = sum(v * math.sin(2 * math.pi * f * i / SR) for i, v in enumerate(x))
    return 2 * math.hypot(c, s) / max(1, n)

A = {"id": "a", "n": "A", "file": "a440.wav", "len": 2, "g": 0, "gap": 0, "fi": .3, "fo": .5, "fc": "eq"}
B = {"id": "b", "n": "B", "file": "b660.wav", "len": 2, "g": -6, "gap": -.5, "fi": .5, "fo": .3, "fc": "lin"}
G = album([A, B])
if G:
    sc = G["scene"]; n0 = sc["nodes"]
    check(abs(G["total"] - 3.5) < 1e-9 and G["t0"] == [0, 1.5], "the page's layout: B starts 0.5 s before A ends, 3.5 s", [G["total"], G["t0"]])
    check(sc["bpm"] == 60 and sc["master"] == 1 and sc["masterFx"] == [] and len(n0) == 2 and n0[1]["aclips"][0]["at"] == 1.5
          and n0[0]["aclips"][0]["ki"] == .5 and n0[1]["aclips"][0]["ko"] == 1 and abs(n0[1]["aclips"][0]["gain"] - 10 ** (-6 / 20)) < 1e-12,
          "the scene: 60 bpm, one track per song at its second, gain and fade curves", n0[1]["aclips"][0])
    L, R, b1 = bounce("album", sc, 0, G["total"])
    if L is not None:
        M = [(l + r) / 2 for l, r in zip(L, R)]
        check(not nan(L) and not nan(R), "no NaN")
        check(rms(M) > 1e-2, "not silent", round(rms(M), 4))
        check(peak(L + R) < 1.5, "sane level", round(peak(L + R), 3))
        check(jump(L) < 40, "no click", round(jump(L), 1))
        check(abs(len(L) / SR - 3.5) < .01, "it lasts the album, 3.5 s", len(L) / SR)
        a1, b1x = band(seg(M, .5, 1.4), 440), band(seg(M, .5, 1.4), 660)
        a2, b2 = band(seg(M, 2.1, 3.1), 440), band(seg(M, 2.1, 3.1), 660)
        check(a1 > .1 and b1x < .01 * a1, "0.5 to 1.4 s: the first song alone", [round(a1, 4), round(b1x, 5)])
        check(b2 > .05 and a2 < .01 * b2 and abs(b2 / a1 - 10 ** (-6 / 20)) < .06, "2.1 to 3.1 s: the second song alone, 6 dB down", [round(b2, 4), round(b2 / a1, 3)])
        ax, bx = band(seg(M, 1.6, 1.9), 440), band(seg(M, 1.6, 1.9), 660)
        check(ax > .01 and bx > .01, "1.6 to 1.9 s: the crossfade, both songs", [round(ax, 4), round(bx, 4)])
        e0, e1 = peak(seg(M, 0, .0005)), peak(seg(M, .14, .16))
        check(e0 < .08 * a1 and .55 * a1 < e1 < 1.05 * a1, "the fade in starts from silence and rises as Smooth (past half by half way)", [round(e0, 4), round(e1, 4)])
        check(peak(seg(M, 3.48, 3.5)) < .1 * b2, "the album ends in its fade out", round(peak(seg(M, 3.48, 3.5)), 4))
        # the gain and the fades change the sound
        G2 = album([dict(A, fi=0, fo=0), dict(B, g=0, fi=0, fo=0)])
        if G2:
            L2, R2, _ = bounce("album-flat", G2["scene"], 0, G2["total"])
            if L2 is not None:
                M2 = [(l + r) / 2 for l, r in zip(L2, R2)]
                check(abs(band(seg(M2, 2.1, 3.1), 660) / band(seg(M2, .5, 1.4), 440) - 1) < .06 and peak(seg(M2, 0, .01)) > .3 * a1,
                      "without the -6 dB and the fades: the second song as loud, no fade in (the settings change the sound)")
        # playing from 1 s = the album from 1 s
        Lf, Rf, _ = bounce("album-from1", sc, 1, G["total"])
        if Lf is not None:
            k = int(SR); d = max((abs(a - b) for a, b in zip(Lf, L[k:])), default=1)
            check(len(Lf) == len(L) - k and d < 1e-6, "Play from 1 s = the album from 1 s", [len(Lf), len(L) - k, d])
        _, _, b2x = bounce("album-2", sc, 0, G["total"])
        check(b2x == b1, "byte-identical twice")
# a song with no recording is left out; an empty album is an empty scene
G3 = album([dict(A, file=None)])
if G3: check(G3["scene"]["nodes"] == [] and G3["scene"]["inputs"] == {"@master": []}, "no recording: the song is left out")
if _E:
    try: _E[0].p.kill()
    except Exception: pass
print("np_album_check: %d/%d" % (sum(results), len(results)))
if not all(results): print("FAIL np_album_check"); sys.exit(1)
