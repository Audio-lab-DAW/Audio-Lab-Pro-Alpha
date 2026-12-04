"""Task NP 5 (lane V): stems (one file per track) rendered by 421Brain. Any machine with node.

    python3 tools/native-lab/np_stems_check.py build/alengine build/albus [outdir]

The page's own cut (npStemCut in tools/feature-lab/np/np5_block.js, run here by node) turns a song scene (two synth tracks,
a group with a device, a return with a reverb fed by sends, a rack-like split node chain, a Ducker on one track keyed by the
other, a master device) into one track's stem scene. Checks: each stem renders, not silent, no NaN, sane level, no click;
the stem differs from the mix (the cut changes the sound); the stem equals the same track rendered alone straight to the
master, bit for bit (sends and the group left out, the master kept); a Ducker whose key track is cut still renders; the
rack's '~rk' nodes stay; in a linear song (no devices) the stems add up to the mix within 1e-5; byte-identical twice.
"""
import json, math, os, struct, subprocess, sys, tempfile

albus = sys.argv[2] if len(sys.argv) > 2 else sys.argv[1]
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())
os.makedirs(out, exist_ok=True)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BLOCK = os.path.join(ROOT, "tools", "feature-lab", "np", "np5_block.js")
SR, BPM = 48000, 120
FPB = SR * 60 / BPM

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

def render(name, scene):
    sp = os.path.join(out, name + ".json"); json.dump(scene, open(sp, "w"))
    w = os.path.join(out, name + ".wav")
    r = subprocess.run([albus, sp, w], capture_output=True, text=True)
    if r.returncode: check(False, name + ": renders", (r.stderr or r.stdout)[-300:]); return None, None, None
    L, R = wav(w)
    return L, R, open(w, "rb").read()

_E = []
def bounce(name, scene):   # the export path itself (alengine 'bounce', lenient like the app: a Ducker keyed by a missing track listens to nothing)
    if not _E:
        here = os.path.dirname(os.path.abspath(__file__)); sv = sys.argv[:]
        sys.argv = [sys.argv[0], sys.argv[1], albus, out]
        src = open(os.path.join(here, "engine_project_test.py")).read()
        g = {"__file__": os.path.join(here, "engine_project_test.py")}; exec(compile(src[:src.index("results = []")], "helpers", "exec"), g)
        sys.argv = sv; E = g["Engine"](); E.cmd(cmd="open", rate=SR, buffer=128); _E.append(E)
    sp = os.path.join(out, name + ".json"); json.dump(scene, open(sp, "w")); w = os.path.join(out, name + ".wav")
    r = _E[0].cmd(timeout=120, cmd="bounce", scene=sp, out=w, to=4, tail=.5, rate=SR)
    if not r.get("ok"): check(False, name + ": exports", r); return None, None, None
    L, R = wav(w); return L, R, open(w, "rb").read()

def cut(scene, only):
    js = ("const fs=require('fs');const src=fs.readFileSync(process.argv[1],'utf8');"
          "const m=src.match(/function npStemCut[\\s\\S]*?\\n  return Object.assign\\(\\{\\},sc,\\{nodes,inputs\\}\\)\\}/);"
          "if(!m)throw new Error('npStemCut not found');const npStemCut=eval('('+m[0]+')');"
          "const sc=JSON.parse(fs.readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(npStemCut(sc,process.argv[2])))")
    r = subprocess.run(["node", "-e", js, BLOCK, only], input=json.dumps(scene), capture_output=True, text=True)
    if r.returncode: check(False, "npStemCut runs in node", r.stderr[-300:]); return None
    return json.loads(r.stdout)

def peak(x): return max((abs(v) for v in x), default=0)
def rms(x): return math.sqrt(sum(v * v for v in x) / max(1, len(x)))
def nan(x): return any(not math.isfinite(v) for v in x)
def jump(x):   # the biggest sample-to-sample step against the signal's own steepest typical step
    d = [abs(x[i] - x[i - 1]) for i in range(1, len(x))]
    if not d: return 0
    s = sorted(d); return s[-1] / max(1e-9, s[int(len(s) * .999)])

def notes(p0):
    return [{"p": p0 + k % 3 * 4, "s": k * .5, "l": .45, "v": .8} for k in range(8)]
def midi(i, preset, p0, fx=None, vol=.7, pan=0):
    return {"id": i, "kind": "midi", "inst": {"preset": preset}, "clips": [{"s": 0, "l": 4, "off": 0, "notes": notes(p0)}],
            "vol": vol, "pan": pan, "fx": fx or []}

frames = int(5 * FPB)
song = {"sr": SR, "quantum": 128, "bpm": BPM, "frames": frames, "master": .8,
        "masterFx": [{"type": "comp", "p": {"threshold": -12, "ratio": 1.5, "attack": 30, "release": 120, "makeup": 0}}],
        "nodes": [midi("a", "analog", 57, [{"type": "duck", "p": {"src": "b", "amt": 80, "th": -40, "at": 1, "hd": 20, "rl": 120, "fo": "all"}}]),
                  midi("b", "acid", 45, vol=.6, pan=-.3),
                  {"id": "a~rk0", "kind": "group", "vol": .9, "pan": .2, "fx": []},
                  {"id": "g", "kind": "group", "vol": .8, "pan": 0, "fx": [{"type": "comp", "p": {"threshold": -18, "ratio": 2, "attack": 25, "release": 120, "makeup": 1}}]},
                  {"id": "r", "kind": "return", "vol": 1, "pan": 0, "fx": [{"type": "reverb", "p": {"decay": 2.2, "predelay": 15, "damp": 6000, "lowcut": 120, "mix": 100}}]}],
        "inputs": {"@master": [{"from": "g"}, {"from": "r"}, {"from": "b"}], "a~rk0": [{"from": "a"}], "g": [{"from": "a~rk0"}],
                   "r": [{"from": "a~rk0", "send": .5}, {"from": "b", "send": .4}]}}

Lm, Rm, _ = bounce("mix", song)
cA = cut(song, "a"); cB = cut(song, "b")
if cA and cB:
    check(sorted(n["id"] for n in cA["nodes"]) == ["a", "a~rk0"], "stem a keeps its node and its rack node only", [n["id"] for n in cA["nodes"]])
    check(cA["inputs"] == {"@master": [{"from": "a~rk0"}], "a~rk0": [{"from": "a"}]}, "stem a: sends left out, the group bypassed", cA["inputs"])
    check(cA["masterFx"] == song["masterFx"] and cA["master"] == song["master"], "the master's devices and level stay")
    check([n["id"] for n in cB["nodes"]] == ["b"] and cB["inputs"] == {"@master": [{"from": "b"}]}, "stem b: one node to the master", cB["inputs"])
    La, Ra, ba = bounce("stem-a", cA); Lb, Rb, bb = render("stem-b", cB)
    for nm, L, R in (("a", La, Ra), ("b", Lb, Rb)):
        if L is None: continue
        check(not nan(L) and not nan(R), "stem %s: no NaN" % nm)
        check(rms(L + R) > 1e-3, "stem %s: not silent" % nm, round(rms(L + R), 5))
        check(peak(L + R) < 4, "stem %s: sane level" % nm, round(peak(L + R), 3))
        check(jump(L) < 40, "stem %s: no click" % nm, round(jump(L), 1))
    if La is not None and Lm is not None:
        check(max(abs(x - y) for x, y in zip(La, Lm)) > 1e-3, "stem a differs from the mix")
        # the same track alone, written by hand: the key track gone (the Ducker keeps working on nothing)
        alone = {"sr": SR, "quantum": 128, "bpm": BPM, "frames": frames, "master": .8, "masterFx": song["masterFx"],
                 "nodes": [song["nodes"][0], song["nodes"][2]], "inputs": {"@master": [{"from": "a~rk0"}], "a~rk0": [{"from": "a"}]}}
        L2, R2, _ = bounce("alone-a", alone)
        if L2 is not None: check(list(L2) == list(La) and list(R2) == list(Ra), "stem a = track a alone to the master, bit for bit")
        La2, Ra2, ba2 = bounce("stem-a-2", cA)
        check(ba2 == ba, "stem a: byte-identical twice")
# a linear song (instruments without latency: see the log's NB note on Analog and Kick) : the stems add up to the mix (through the export path, which cuts the delay compensation's lead as the app does)
lin = {"sr": SR, "quantum": 128, "bpm": BPM, "frames": frames, "master": .7, "masterFx": [],
       "nodes": [midi("a", "psyb", 57), midi("b", "acid", 45, vol=.5, pan=.4), {"id": "g", "kind": "group", "vol": .9, "pan": 0, "fx": []}],
       "inputs": {"@master": [{"from": "g"}, {"from": "b"}], "g": [{"from": "a"}]}}
sa, sb = cut(lin, "a"), cut(lin, "b")
if sa and sb:
    # in the linear song the group's level belongs in a's path: the web stem leaves it out too, so compare against a group at 1
    lin1 = json.loads(json.dumps(lin)); lin1["nodes"][2]["vol"] = 1
    Lm1, Rm1, _ = bounce("lin-mix-g1", lin1)
    La, Ra, _ = bounce("lin-a", sa); Lb, Rb, _ = bounce("lin-b", sb)
    if None not in (Lm1, La, Lb):
        e = max(max(abs(m - a - b) for m, a, b in zip(Lm1, La, Lb)), max(abs(m - a - b) for m, a, b in zip(Rm1, Ra, Rb)))
        check(e < 1e-5, "linear song: stem a + stem b = the mix", e)

if _E:
    try: _E[0].p.kill()
    except Exception: pass
print("np_stems_check: %d/%d" % (sum(results), len(results)))
sys.exit(0 if results and all(results) else 1)
