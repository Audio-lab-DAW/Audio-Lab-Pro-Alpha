"""Timing nudge in the native engine (task NB H29, lane J's per-channel nudge of v0.471). Any machine; the engine on its
null device.

    python3 tools/native-lab/nb_nudge_check.py build/alengine build/albus [outdir]

Two clicks on the same beat, track a hard left and track b hard right, exported with the engine's 'bounce' (the lead cut
off, so the file starts on the beat). The page sends each track's nudge in microseconds (nudgeUs, the early shift plus
its path's nudges, as lane J's ltNgPlan) and the early shift (nudgeLeadUs). Checks: no nudge = both on the beat; b 5 ms
late = b 240 samples after a, a still on the beat; b 5 ms early = b 240 samples before a, a still on the beat (the shift
is part of the lead); at 44.1 kHz 5 ms = 221 samples; the offline renderer (albus) gives the same offsets; two exports
of a nudged song byte for byte the same; a song without nudges exports as before (nudgeUs 0 changes no bit).
"""
import json, os, struct, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
exe, albus = sys.argv[1], sys.argv[2]
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())
os.makedirs(out, exist_ok=True)
sys.argv = [sys.argv[0], exe, albus, out]
src = open(os.path.join(HERE, "engine_project_test.py")).read()
g = {"__file__": os.path.join(HERE, "engine_project_test.py")}; exec(compile(src[:src.index("results = []")], "helpers", "exec"), g)
Engine, wav_floats = g["Engine"], g["wav_floats"]
SR, BPM = 48000, 120
results = []
def check(ok, what, extra=None):
    results.append(bool(ok))
    print(("ok   " if ok else "FAIL ") + what + ("" if extra is None else "  " + json.dumps(extra)[:300]), flush=True)

click = os.path.join(out, "click.wav"); n = 4800
d = struct.pack("<%df" % n, *([1.0] + [0.0] * (n - 1)))
open(click, "wb").write(b"RIFF" + struct.pack("<I", 36 + len(d)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 3, 1, SR, SR * 4, 4, 32) + b"data" + struct.pack("<I", len(d)) + d)

def scene(na=None, nb=None, lead=None):
    def node(i, pan, nu):
        o = {"id": i, "kind": "audio", "vol": 1, "pan": pan, "fx": [], "aclips": [{"file": click, "at": 2, "off": 0, "dur": 0.1, "gain": 1}]}
        if nu is not None: o["nudgeUs"] = nu
        return o
    s = {"sr": SR, "quantum": 128, "bpm": BPM, "frames": 4 * SR, "master": 1, "masterFx": [],
         "nodes": [node("a", -1, na), node("b", 1, nb)], "inputs": {"@master": [{"from": "a"}, {"from": "b"}]}}
    if lead is not None: s["nudgeLeadUs"] = lead
    return s

def first(x, ch, ch_n=2):
    for i in range(ch, len(x), ch_n):
        if abs(x[i]) > 0.3: return i // ch_n
    return -1

E = Engine(); time.sleep(0.2)
check(E.cmd(cmd="open", rate=SR, buffer=128).get("ok"), "device opens")
F0 = SR   # beat 2 at 120 bpm = 1 s
def bounce(name, sc, rate=None):
    sp = os.path.join(out, name + ".json"); json.dump(sc, open(sp, "w"))
    p = E.cmd(cmd="project", path=sp)
    if not p.get("ok"): check(False, name + " loads", p); return None, b""
    o = os.path.join(out, name + ".wav"); kw = {"rate": rate} if rate else {}
    a = E.cmd(timeout=60, cmd="bounce", out=o, to=6, **kw)
    if not a.get("ok"): check(False, name + " exports", a); return None, b""
    return wav_floats(o), open(o, "rb").read()

x, b0 = bounce("none", scene())
check(x and first(x, 0) == F0 and first(x, 1) == F0, "no nudge: both clicks on the beat", x and [first(x, 0), first(x, 1)])
_, b0z = bounce("zero", scene(0, 0, 0))
check(b0 == b0z, "nudgeUs 0 changes no bit")
x, bl = bounce("late", scene(0, 5000))
check(x and first(x, 0) == F0 and first(x, 1) == F0 + 240, "b 5 ms late: b 240 samples after a, a on the beat", x and [first(x, 0), first(x, 1)])
_, bl2 = bounce("late2", scene(0, 5000))
check(bl and bl == bl2, "two exports of a nudged song byte for byte the same")
x, _ = bounce("early", scene(5000, 0, 5000))
check(x and first(x, 0) == F0 and first(x, 1) == F0 - 240, "b 5 ms early: b 240 samples before a, a on the beat (the shift is in the lead)", x and [first(x, 0), first(x, 1)])
x, _ = bounce("late441", scene(0, 5000), 44100)
F1 = 44100
check(x and first(x, 0) == F1 and first(x, 1) == F1 + 221, "at 44.1 kHz 5 ms late = 221 samples", x and [first(x, 0), first(x, 1)])
sp = os.path.join(out, "early.json"); w = os.path.join(out, "early_albus.wav")
r = subprocess.run([albus, sp, w], capture_output=True, text=True)
y = wav_floats(w) if r.returncode == 0 else []
check(y and first(y, 0) - first(y, 1) == 240 and first(y, 1) == F0, "the offline renderer: the same offsets (lead kept)", y and [first(y, 0), first(y, 1)])
st = E.cmd(cmd="project", path=os.path.join(out, "early.json"))
check(st.get("ok") and st.get("latencyFrames") == 240, "the engine reports the early shift as latency", {k: st.get(k) for k in ("ok", "latencyFrames")})
E.p.kill()
print("%d/%d" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
