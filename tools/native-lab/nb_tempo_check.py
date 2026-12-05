"""task NB tempo (alengine 0.57, task NP 7's 'NB needs'): tempo-synced devices follow the song's tempo map in 421Brain.

    python3 tools/native-lab/nb_tempo_check.py build/alengine build/albus [outdir]

The page (index.html's tempo map, task NP 7's npTmScene and task NB's nbTmTable, run by node) adds 'tmap' to the scene of a song
with a tempo map. Checks: the table (a step: the point and just before it; a ramp: rising beats, bpm going from 120 to 60);
no map: no 'tmap'; index.html carries native/bridge/nb_tempo_block.js as it is. 421Brain ('bounce'): an Echo synced to 1/4
repeats a kick 1 s later where the song is at 60 bpm (0.5 s without the map); a map that equals the line gives the same bytes
as no map; an unusable map is skipped (named) and plays as no map; the Sidechain's pump dips once a second at 60 bpm; a ramp
renders (no NaN, sane level); byte-identical twice.
"""
import json, math, os, struct, subprocess, sys, tempfile

albus = sys.argv[2] if len(sys.argv) > 2 else sys.argv[1]
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())
os.makedirs(out, exist_ok=True)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
NP7 = os.path.join(ROOT, "tools", "feature-lab", "np", "np7_block.js")
NBT = os.path.join(ROOT, "native", "bridge", "nb_tempo_block.js")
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
    if not r.get("ok"): check(False, name + ": exports", r); return None, None, None, r
    L, R = wav(w); return L, R, open(w, "rb").read(), r

def page(scene, tempo, ramp=False):
    js = ("const fs=require('fs');const page=fs.readFileSync(process.argv[1],'utf8'),blk=fs.readFileSync(process.argv[2],'utf8'),nb=fs.readFileSync(process.argv[3],'utf8');"
          "const a=page.indexOf('let TMC=null;function tmapSegs'),z=page.indexOf('/* ===== time signatures');"
          "if(a<0||z<0)throw new Error('the tempo map code not found in index.html');const I=JSON.parse(fs.readFileSync(0,'utf8'));"
          "globalThis.S={bpm:I.bpm,tempo:I.tempo,tempoRamp0:I.ramp};"
          "const code=page.slice(a,z)+'let npTmScene;'+blk.replace('function npTmScene(','npTmScene=function(')+';'+nb+';return{sc:npTmScene,on:npTmOn}';"
          "const F=new Function(code)();const sc=F.on()?F.sc(I.scene):I.scene;"
          "process.stdout.write(JSON.stringify({on:F.on(),scene:sc}));process.exit(0)")
    r = subprocess.run(["node", "-e", js, PAGE, NP7, NBT], input=json.dumps({"bpm": BPM, "tempo": tempo, "ramp": ramp, "scene": scene}), capture_output=True, text=True)
    if r.returncode: check(False, "the page's blocks run in node", r.stderr[-400:]); return None
    return json.loads(r.stdout)

def peak(x): return max((abs(v) for v in x), default=0)
def rms(x): return math.sqrt(sum(v * v for v in x) / max(1, len(x)))
def nan(x): return any(not math.isfinite(v) for v in x)
def onsets(x, th):
    gap = int(.03 * SR); o, quiet = [], gap
    for i, v in enumerate(x):
        if abs(v) > th:
            if quiet >= gap: o.append(i / SR)
            quiet = 0
        else: quiet += 1
    return o

def song(notes, fx, l=16, inst="kick"):
    return {"sr": SR, "quantum": 128, "bpm": BPM, "master": .8, "masterFx": [],
            "nodes": [{"id": "k", "kind": "midi", "inst": {"preset": inst}, "vol": .8, "pan": 0, "fx": fx,
                       "clips": [{"s": 0, "l": l, "off": 0, "notes": notes}]}],
            "inputs": {"@master": [{"from": "k"}]}}

blk = open(NBT).read()
check(blk in open(PAGE).read(), "index.html carries native/bridge/nb_tempo_block.js as it is")
ECHO = [{"type": "delay", "p": {"sync": "1/4", "feedback": 0, "mix": 100, "lowcut": 20, "highcut": 20000}}]
kick = [{"p": 36, "s": 6, "l": .1, "v": .9}]   # song beat 6: 3 s at 120 then 60 bpm from beat 4 (2 s + 2 s = 4 s)
P = page(song(kick, ECHO), [{"b": 4, "bpm": 60}])
if P:
    T = P["scene"].get("tmap")
    check(P["on"] and T and [round(v, 6) for v in T[0]] == [0, 0, 120] and abs(T[-1][0] - 4) < 1e-9 and T[-1][1:] == [4, 60]
          and abs(T[-2][1] - 4) < 1e-5 and T[-2][2] == 120, "a step: the table has beat 0, just before beat 4 at 120 and beat 4 at 60", T)
    Lm, Rm, bm, _ = bounce("tempo-echo-map", P["scene"], 10)
    flat = dict(P["scene"]); flat.pop("tmap", None)
    Lf, Rf, _, _ = bounce("tempo-echo-line", flat, 10)
    if Lm is not None and Lf is not None:
        om, of = onsets(Lm, .05 * peak(Lm)), onsets(Lf, .05 * peak(Lf))
        check(len(om) == 2 and abs(om[0] - 4.0) < .003 and abs(om[1] - 5.0) < .003, "the map: the kick at 4 s, the Echo's 1/4 repeat 1 s after it (60 bpm there)", [round(v, 4) for v in om])
        check(len(of) == 2 and abs(of[0] - 4.0) < .003 and abs(of[1] - 4.5) < .003, "the same scene without 'tmap': 0.5 s (the line's 120 bpm)", [round(v, 4) for v in of])
        check(not nan(Lm) and peak(Lm) < 4, "no NaN, sane level")
        _, _, bm2, _ = bounce("tempo-echo-map-2", P["scene"], 10)
        check(bm2 == bm, "byte-identical twice")
    same = dict(flat); same["tmap"] = [[0, 0, 120], [100, 100, 120]]
    _, _, bs, _ = bounce("tempo-echo-same", same, 10)
    _, _, bf, _ = bounce("tempo-echo-line-2", flat, 10)
    check(bs is not None and bs == bf, "a map that equals the line: the same bytes as no map")
    bad = dict(flat); bad["tmap"] = [[0, 0, 120], [0, 1, 60]]
    _, _, bb, rb = bounce("tempo-echo-bad", bad, 10)
    check(bb == bf and any("tmap" in s for s in rb.get("skipped", [])), "an unusable map: named in skipped, plays as no map", rb.get("skipped"))
# the Sidechain's pump on a held pad: at 60 bpm (song beats 4 on, line seconds 2 on) one dip a second
PUMP = [{"type": "side", "p": {"depth": 100, "shape": 30, "sync": "1/4", "punch": 0, "sustain": 0}}]
Q = page(song([{"p": 60, "s": 0, "l": 9, "v": .9}], PUMP, 10, "pad"), [{"b": 4, "bpm": 60}])
if Q:
    L, R, _, _ = bounce("tempo-pump", Q["scene"], 14)
    if L is not None:
        win = int(.01 * SR); env = [rms(L[i:i + win]) for i in range(0, len(L) - win, win)]
        mid = sorted(env[200:700])[len(env[200:700]) // 2]
        dips = []; low = False
        for k in range(250, 700):   # 2.5 s to 7 s
            if env[k] < .25 * mid and not low: dips.append(k * win / SR); low = True
            elif env[k] > .6 * mid: low = False
        sp = [round(b - a, 3) for a, b in zip(dips, dips[1:])]
        check(len(dips) >= 4 and all(abs(s - 1) < .03 for s in sp), "the pump dips once a second at 60 bpm", {"dips": [round(d, 3) for d in dips], "spacing": sp})
# a ramp (120 to 60 over beats 0 to 4): the table rises, bpm falls from 120 to 60, it renders
Rp = page(song(kick, ECHO), [{"b": 4, "bpm": 60}], ramp=True)
if Rp:
    T = Rp["scene"].get("tmap") or []
    check(len(T) > 20 and all(b[0] > a[0] and b[1] > a[1] for a, b in zip(T, T[1:])) and T[0][2] == 120 and abs(T[-1][2] - 60) < 1e-9
          and all(b[2] <= a[2] + 1e-9 for a, b in zip(T, T[1:])), "a ramp: beats rise, bpm falls from 120 to 60", [T[:2], T[-2:]])
    Lr, Rr, _, _ = bounce("tempo-ramp", Rp["scene"], 12)
    if Lr is not None: check(not nan(Lr) and rms(Lr) > 1e-4 and peak(Lr) < 4, "a ramp renders: sound, no NaN, sane level")
N = page(song(kick, ECHO), [])
if N: check(not N["on"] and "tmap" not in N["scene"], "no tempo map: no 'tmap' in the scene")

if _E:
    try: _E[0].p.kill()
    except Exception: pass
print("nb_tempo_check: %d/%d" % (sum(results), len(results)))
sys.exit(0 if results and all(results) else 1)
