"""Task NP 7 (lane V): a song with a tempo map rendered by 421Brain. Any machine with node.

    python3 tools/native-lab/np_tempo_check.py build/alengine build/albus [outdir]

The page's own warp (npTmScene in tools/feature-lab/np/np7_block.js, with the page's secOf from index.html, run here by node)
puts a song with a tempo map (120 bpm, 60 bpm from beat 4, and a ramp song) on the engine's straight beat line. Checks: the
export (alengine 'bounce') renders, not silent, no NaN, sane level, no click; the warped song equals the same notes placed by
hand at their seconds (bit for bit), differs from the song played at one tempo (the map changes the sound), lasts the map's
seconds; every onset sits at its tempo-map second (within 1 ms); a ramp keeps notes in order and inside the clip; the warp of
a song without a map is the same scene; byte-identical twice.
"""
import json, math, os, struct, subprocess, sys, tempfile

albus = sys.argv[2] if len(sys.argv) > 2 else sys.argv[1]
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())
os.makedirs(out, exist_ok=True)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BLOCK = os.path.join(ROOT, "tools", "feature-lab", "np", "np7_block.js")
PAGE = os.path.join(ROOT, "index.html")
SR, BPM = 48000, 120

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

_E = []
def bounce(name, scene, to):
    if not _E:
        here = os.path.dirname(os.path.abspath(__file__)); sv = sys.argv[:]
        sys.argv = [sys.argv[0], sys.argv[1], albus, out]
        src = open(os.path.join(here, "engine_project_test.py")).read()
        g = {"__file__": os.path.join(here, "engine_project_test.py")}; exec(compile(src[:src.index("results = []")], "helpers", "exec"), g)
        sys.argv = sv; E = g["Engine"](); E.cmd(cmd="open", rate=SR, buffer=128); _E.append(E)
    sp = os.path.join(out, name + ".json"); json.dump(scene, open(sp, "w")); w = os.path.join(out, name + ".wav")
    r = _E[0].cmd(timeout=120, cmd="bounce", scene=sp, out=w, to=to, tail=.5, rate=SR)
    if not r.get("ok"): check(False, name + ": exports", r); return None, None, None
    L, R = wav(w); return L, R, open(w, "rb").read()

def warp(scene, tempo, ramp=False):
    """the page's npTmScene with the page's own secOf (index.html) under a tempo map; returns [scene, w(b) for the beats asked]"""
    js = ("const fs=require('fs');const page=fs.readFileSync(process.argv[1],'utf8'),blk=fs.readFileSync(process.argv[2],'utf8');"
          "const a=page.indexOf('let TMC=null;function tmapSegs'),z=page.indexOf('const secSpan=(a,b)=>secOf(b)-secOf(a);');"
          "if(a<0||z<0)throw new Error('secOf not found in index.html');const I=JSON.parse(fs.readFileSync(0,'utf8'));"
          "globalThis.S={bpm:I.bpm,tempo:I.tempo,tempoRamp0:I.ramp};"
          "const code=page.slice(a,z)+'const secSpan=(a,b)=>secOf(b)-secOf(a);'+blk+';return{npTmScene,npTmW,npTmOn}';"
          "const F=new Function(code)();const sc=F.npTmOn()?F.npTmScene(I.scene):I.scene;"
          "process.stdout.write(JSON.stringify({on:F.npTmOn(),scene:sc,w:I.beats.map(F.npTmW)}));process.exit(0)")
    inp = {"bpm": BPM, "tempo": tempo, "ramp": ramp, "scene": scene, "beats": list(range(0, 13))}
    r = subprocess.run(["node", "-e", js, PAGE, BLOCK], input=json.dumps(inp), capture_output=True, text=True)
    if r.returncode: check(False, "npTmScene runs in node", r.stderr[-300:]); return None
    return json.loads(r.stdout)

def peak(x): return max((abs(v) for v in x), default=0)
def rms(x): return math.sqrt(sum(v * v for v in x) / max(1, len(x)))
def nan(x): return any(not math.isfinite(v) for v in x)
def jump(x):
    d = [abs(x[i] - x[i - 1]) for i in range(1, len(x))]
    if not d: return 0
    s = sorted(d); return s[-1] / max(1e-9, s[int(len(s) * .999)])
def onsets(x, th):   # the first sample above th after at least 30 ms below it
    gap = int(.03 * SR); o, quiet = [], gap
    for i, v in enumerate(x):
        if abs(v) > th:
            if quiet >= gap: o.append(i / SR)
            quiet = 0
        else: quiet += 1
    return o

def song(notes, l=8):
    return {"sr": SR, "quantum": 128, "bpm": BPM, "master": .8, "masterFx": [],
            "nodes": [{"id": "k", "kind": "midi", "inst": {"preset": "kick"}, "vol": .8, "pan": 0, "fx": [],
                       "clips": [{"s": 0, "l": l, "off": 0, "notes": notes, "cc": {"1": [{"b": 6, "v": .5}]}}],
                       "aclips": [{"key": "x", "at": 6, "off": 0, "dur": 1}]}],
            "inputs": {"@master": [{"from": "k"}]}}

beats = list(range(8))
base = song([{"p": 36, "s": b, "l": .1, "v": .9} for b in beats])
W = warp(base, [{"b": 4, "bpm": 60}])
if W:
    sec = [b * .5 if b <= 4 else 2 + (b - 4) for b in beats]   # 120 bpm, then 60 bpm from beat 4
    check(W["on"] and [round(v, 9) for v in W["w"][:9]] == [0, 1, 2, 3, 4, 6, 8, 10, 12], "w(b): straight to beat 4, then two engine beats a beat", W["w"][:9])
    sc = W["scene"]; cl = sc["nodes"][0]["clips"][0]
    check(abs(cl["l"] - 12) < 1e-9 and abs(cl["cc"]["1"][0]["b"] - 8) < 1e-9 and abs(sc["nodes"][0]["aclips"][0]["at"] - 8) < 1e-9,
          "the clip 12 engine beats long, its controller point and the audio clip at engine beat 8", [cl["l"], cl["cc"], sc["nodes"][0]["aclips"][0]["at"]])
    for n in sc["nodes"]: n.pop("aclips", None)
    for n in base["nodes"]: n.pop("aclips", None)
    hand = song([{"p": 36, "s": s * 2, "l": .1 * (1 if b < 4 else 2), "v": .9} for b, s in zip(beats, sec)], 12)
    hand["nodes"][0]["clips"][0]["cc"] = {"1": [{"b": 8, "v": .5}]}
    Lw, Rw, bw = bounce("tempo-warped", sc, 12)
    Lh, Rh, _ = bounce("tempo-hand", hand, 12)
    Lf, Rf, _ = bounce("tempo-flat", base, 8)
    if Lw is not None:
        check(not nan(Lw) and not nan(Rw), "no NaN")
        check(rms(Lw + Rw) > 1e-3, "not silent", round(rms(Lw + Rw), 5))
        check(peak(Lw + Rw) < 4, "sane level", round(peak(Lw + Rw), 3))
        check(jump(Lw) < 40, "no click", round(jump(Lw), 1))
        check(abs(len(Lw) / SR - 6.5) < .01, "the export lasts the map's 6 s + the tail", len(Lw) / SR)
        on = onsets(Lw, .02 * peak(Lw))
        ref = onsets(Lh, .02 * peak(Lh)) if Lh is not None else []
        check(len(on) == 8 and all(abs(a - b - (on[0] - sec[0])) < .001 for a, b in zip(on, sec)), "every kick at its tempo-map second (1 ms)", [round(v, 4) for v in on])
        if Lh is not None: check(list(Lw) == list(Lh) and list(Rw) == list(Rh), "the warped song = the notes placed by hand, bit for bit")
        if Lf is not None: check(len(Lf) != len(Lw) or max(abs(a - b) for a, b in zip(Lf, Lw)) > 1e-3, "differs from the song at one tempo")
        _, _, bw2 = bounce("tempo-warped-2", sc, 12)
        check(bw2 == bw, "byte-identical twice")
# a ramp (120 to 60 over beats 0 to 4): notes in order, inside the clip, the first one unmoved
R = warp(song([{"p": 36, "s": b, "l": .1, "v": .9} for b in beats]), [{"b": 4, "bpm": 60}], ramp=True)
if R:
    ns = [n["s"] for n in R["scene"]["nodes"][0]["clips"][0]["notes"]]; L = R["scene"]["nodes"][0]["clips"][0]["l"]
    check(ns[0] == 0 and all(b > a for a, b in zip(ns, ns[1:])) and ns[-1] < L, "a ramp: notes in order and inside the clip", [round(v, 3) for v in ns])
    Lr, Rr, _ = bounce("tempo-ramp", R["scene"], L)
    if Lr is not None: check(not nan(Lr) and rms(Lr) > 1e-3 and peak(Lr) < 4, "a ramp renders: sound, no NaN, sane level")
# no tempo map: the same scene
N = warp(song([{"p": 36, "s": b, "l": .1, "v": .9} for b in beats]), [])
if N: check(not N["on"] and N["scene"] == song([{"p": 36, "s": b, "l": .1, "v": .9} for b in beats]), "no tempo map: the scene as it is")

if _E:
    try: _E[0].p.kill()
    except Exception: pass
print("np_tempo_check: %d/%d" % (sum(results), len(results)))
sys.exit(0 if results and all(results) else 1)
