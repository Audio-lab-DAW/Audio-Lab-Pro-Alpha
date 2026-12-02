"""The played-track rule in the native engine (task NB H29, lane J's LT-2 and H29 rule; alengine 0.25). Any machine; the
engine on its null device, its output recorded (AL_NULL_RECORD).

    python3 tools/native-lab/nb_played_check.py build/alengine build/albus [outdir]

The page names the tracks it plays ({"cmd":"played","ids":"[...]"}: armed, or the computer keyboard's track). While a
track is played its delay drops to its own late nudge alone: no compensation hold, no early shift. Two clicks on one
beat, track a hard left (held back 96 samples by compensation and 240 by b's early nudge), track b hard right.
Checks: not played = a 336 samples after b; a played = both together; a nudged 5 ms late and played = a keeps its
240; switching while a sine plays makes no click; an export with a track played is byte for byte the export without;
the status counts the played tracks found; unknown ids are ignored.
"""
import json, math, os, struct, subprocess, sys, tempfile, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
exe, albus = sys.argv[1], sys.argv[2]
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())
os.makedirs(out, exist_ok=True)
sys.argv = [sys.argv[0], exe, albus, out]
src = open(os.path.join(HERE, "engine_project_test.py")).read()
g = {"__file__": os.path.join(HERE, "engine_project_test.py")}; exec(compile(src[:src.index("results = []")], "helpers", "exec"), g)
EngineBase, wav_floats = g["Engine"], g["wav_floats"]
SR = 48000
results = []
def check(ok, what, extra=None):
    results.append(bool(ok))
    print(("ok   " if ok else "FAIL ") + what + ("" if extra is None else "  " + json.dumps(extra)[:300]), flush=True)

def wav(path, xs):
    d = struct.pack("<%df" % len(xs), *xs)
    open(path, "wb").write(b"RIFF" + struct.pack("<I", 36 + len(d)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 3, 1, SR, SR * 4, 4, 32) + b"data" + struct.pack("<I", len(d)) + d)
click = os.path.join(out, "click.wav"); wav(click, [1.0] + [0.0] * 4799)
sine = os.path.join(out, "sine.wav"); wav(sine, [0.5 * math.sin(2 * math.pi * 220 * i / SR) for i in range(SR * 6)])

def scene(nua, nub, lead, file=click, dur=0.1, at=2, delay_a=96):
    def node(i, pan, nu, d):
        return {"id": i, "kind": "audio", "vol": 1, "pan": pan, "fx": [], "delay": d, "nudgeUs": nu,
                "aclips": [{"file": file, "at": at, "off": 0, "dur": dur, "gain": 1}]}
    return {"sr": SR, "quantum": 128, "bpm": 120, "frames": 4 * SR, "master": 1, "masterFx": [], "nudgeLeadUs": lead,
            "nodes": [node("a", -1, nua, delay_a), node("b", 1, nub, 0)], "inputs": {"@master": [{"from": "a"}, {"from": "b"}]}}

def engine(name):
    rec = os.path.join(out, name + ".wav")
    for f in os.listdir(out):
        if f.startswith(name + ".wav"): os.remove(os.path.join(out, f))
    E = EngineBase.__new__(EngineBase)
    E.p = subprocess.Popen([exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1, env=dict(os.environ, AL_NULL_RECORD=rec))
    E.answers = []; E.cv = threading.Condition()
    threading.Thread(target=E._read, daemon=True).start()
    time.sleep(0.2); E.rec = rec
    E.cmd(cmd="open", rate=SR, buffer=128)
    return E
def done(E):
    E.cmd(cmd="close"); E.cmd(cmd="quit"); E.p.wait(10)
    return wav_floats(E.rec) if os.path.exists(E.rec) else []
def first(x, ch):
    for i in range(ch, len(x), 2):
        if abs(x[i]) > 0.3: return i // 2
    return -1
def load(E, name, sc):
    sp = os.path.join(out, name + ".json"); json.dump(sc, open(sp, "w"))
    return E.cmd(cmd="project", path=sp)

def run(name, sc, played):
    E = engine(name); p = load(E, name, sc)
    r = E.cmd(cmd="played", ids=json.dumps(played)) if played is not None else {"ok": True, "played": 0}
    E.cmd(cmd="play", beat=0, inMs=50); time.sleep(1.6); E.cmd(cmd="stop"); time.sleep(0.1)
    x = done(E); return p, r, x

# b 5 ms early: a waits the shift (nudgeUs 5000), b none; a also holds 96 samples of compensation
p, r, x = run("none", scene(5000, 0, 5000), None)
check(p.get("ok") and first(x, 0) - first(x, 1) == 336, "not played: a 336 samples after b (96 hold + 240 shift)", [first(x, 0), first(x, 1)])
p, r, x = run("a_played", scene(5000, 0, 5000), ["a", "nope"])
check(r.get("ok") and r.get("played") == 1, "the engine finds the played track (unknown ids ignored)", r)
check(first(x, 0) >= 0 and first(x, 0) == first(x, 1), "a played: no hold, no early shift: a with b", [first(x, 0), first(x, 1)])
p, r, x = run("a_late", scene(5000, 0, 0), ["a"])
check(first(x, 0) - first(x, 1) == 240, "a nudged 5 ms late and played: it keeps its own 240 samples", [first(x, 0), first(x, 1)])

# switching while a sine sounds: crossfaded, no step
E = engine("switch"); load(E, "switch", scene(5000, 0, 5000, file=sine, dur=5, at=0, delay_a=2000))
E.cmd(cmd="play", beat=0, inMs=50); time.sleep(1.0)
E.cmd(cmd="played", ids='["a"]'); time.sleep(0.8)
st = E.cmd(cmd="status")
E.cmd(cmd="played", ids="[]"); time.sleep(0.8); E.cmd(cmd="stop"); time.sleep(0.1)
x = done(E)
L = x[0::2]
s0 = next((i for i, v in enumerate(L) if v != 0), 0) + 2600
step = max(abs(L[i] - L[i - 1]) for i in range(s0, len(L) - SR // 10)) if len(L) > s0 + SR else 1
check(st.get("played") == 1, "the status counts the played track", st.get("played"))
check(step < 0.03, "switching a sine track to played and back: no click (largest step under 0.03, sine 0.014)", round(step, 4))

# an export with a track played is the export without (renders never see the flag)
E = EngineBase(); time.sleep(0.2); E.cmd(cmd="open", rate=SR, buffer=128)
def bounce(name):
    o = os.path.join(out, name + ".out.wav"); a = E.cmd(timeout=60, cmd="bounce", out=o, to=6)
    return open(o, "rb").read() if a.get("ok") else b""
load(E, "exp", scene(5000, 0, 5000)); b1 = bounce("exp1")
E.cmd(cmd="played", ids='["a"]'); b2 = bounce("exp2")
check(b1 and b1 == b2, "an export with a played track: byte for byte the same")
E.p.kill()
print("%d/%d" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
