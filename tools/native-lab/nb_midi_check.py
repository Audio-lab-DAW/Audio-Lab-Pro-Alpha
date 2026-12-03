"""task NB FX run 48: the MIDI devices in the native engine (alengine 0.44, core/dev_midi.h and BusNode::nOn/nOff).

    python3 tools/native-lab/nb_midi_check.py build/alengine build/albus [outdir]

Offline (albus): a Chord on an instrument track renders bit for bit like the same chord written out as notes (strum 0,
strum across quantum edges, the added notes' velocity, notes past the keyboard's ends left out); an off Chord is not in
the scene and changes nothing; Arpeggiator, MIDI Toolkit and Bouncy Notes pass the sound bit for bit and are not skipped.
Live (alengine on its null device): a played key goes through the Chord (louder than one note), a changed chord reaches
the playing project as a 'params' value with no reload, and a panic while strummed notes still wait leaves no note hanging.
"""
import json, math, os, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
exe, albus = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())
os.makedirs(out, exist_ok=True)
sys.argv = [sys.argv[0], exe, albus, out]
src = open(os.path.join(HERE, "engine_project_test.py")).read()
g = {"__file__": os.path.join(HERE, "engine_project_test.py")}; exec(compile(src[:src.index("results = []")], "helpers", "exec"), g)
Engine, wav_floats = g["Engine"], g["wav_floats"]

results = []
def check(ok, what, extra=None):
    results.append((bool(ok), what))
    print(("ok   " if ok else "FAIL ") + what + ("" if extra is None else "  " + json.dumps(extra)[:400]), flush=True)

SR, BPM = 48000, 120
n_r = [0]
def render(fx, notes, inst="pad", frames=SR * 4):
    n_r[0] += 1; p = os.path.join(out, "m%d.json" % n_r[0]); w = os.path.join(out, "m%d.wav" % n_r[0])
    sc = {"sr": SR, "quantum": 128, "bpm": BPM, "frames": frames, "master": 1, "masterFx": [],
          "nodes": [{"id": "k", "kind": "midi", "inst": {"preset": inst}, "clips": [{"s": 0, "l": 8, "off": 0, "notes": notes}], "vol": 0.5, "pan": 0, "fx": fx}],
          "inputs": {"@master": [{"from": "k"}]}}
    json.dump(sc, open(p, "w"))
    r = subprocess.run([albus, p, w], capture_output=True, text=True)
    if r.returncode: raise SystemExit("albus failed: " + r.stderr[-800:])
    return list(wav_floats(w))

mel = [{"p": 60, "s": 0, "l": 0.75, "v": 0.9}, {"p": 64, "s": 1, "l": 0.5, "v": 0.7}, {"p": 55, "s": 2.25, "l": 1.5, "v": 1.0}, {"p": 121, "s": 4, "l": 1, "v": 0.8}]
def written(iv, strum_beats, vel):
    o = []
    for n in mel:
        for i, s in enumerate(iv):
            q = n["p"] + s
            if 0 <= q <= 127: o.append({"p": q, "s": n["s"] + i * strum_beats, "l": n["l"], "v": n["v"] if s == 0 else n["v"] * vel})
    return o
def chord(iv, strum=0, vel=85): return [{"type": "chord", "p": {"notes": iv, "strum": strum, "vel": vel, "cp": "x"}}]
rms = lambda x: math.sqrt(sum(v * v for v in x) / max(1, len(x)))

plain = render([], mel)
check(rms(plain) > 1e-3 and all(math.isfinite(v) for v in plain), "the instrument sounds without a Chord", rms(plain))
for inst in ("pad", "psyb"):
    for iv, strum, vel, what in (([0, 4, 7], 0, 85, "a major chord"), ([0, 3, 7, 10], 31.25, 85, "a strummed minor 7 (1500 frames apart: across quantum edges)"),
                                 ([0, 7, 12], 0, 50, "the added notes at 50 %"), ([-12, 0, 12], 62.5, 100, "an octave stack, notes past 127 left out")):
        a = render(chord(iv, strum, vel), mel, inst); b = render([], written(iv, strum / 1000 * BPM / 60, vel / 100), inst)
        diff = max(abs(x - y) for x, y in zip(a, b))
        check(a == b and rms(a) > 1e-3, "%s: %s renders bit for bit like the chord written out" % (inst, what), {"maxDiff": diff, "rms": rms(a)})
check(render(chord([0]), mel) == plain, "a Chord of one note changes nothing")
check(render([{"type": "chord", "p": {}}], mel) == plain, "a Chord with no settings plays the note itself")
for ty in ("arp", "mutil", "bnotes"):
    check(render([{"type": ty, "p": {"rate": "1/16"}}], mel) == plain, "%s passes the sound bit for bit (its notes come from the page)" % ty)

# ---- live, on the null device
def session(name, fx, steps):
    g["REC"] = os.path.join(out, name + ".wav")
    if os.path.exists(g["REC"]): os.remove(g["REC"])
    sc = {"sr": SR, "quantum": 128, "bpm": BPM, "frames": SR * 10, "master": 1, "masterFx": [],
          "nodes": [{"id": "pad", "kind": "midi", "inst": {"preset": "pad"}, "clips": [], "vol": 0.5, "pan": 0, "fx": fx}], "inputs": {"@master": [{"from": "pad"}]}}
    sp = os.path.join(out, name + ".json"); json.dump(sc, open(sp, "w"))
    E = Engine(); time.sleep(0.2)
    E.cmd(cmd="open", rate=SR, buffer=128); E.cmd(cmd="project", path=sp)
    E.cmd(cmd="play", beat=0); time.sleep(0.05); E.cmd(cmd="stop"); time.sleep(0.3)
    res = steps(E)
    E.cmd(cmd="quit"); time.sleep(0.5)
    rec = list(wav_floats(g["REC"])) if os.path.exists(g["REC"]) else []
    return rec, res
def key(E, p=57, hold=0.6):
    E.cmd(cmd="live", n="pad", t="on", p=p, v=0.9, req=1); time.sleep(hold); E.cmd(cmd="live", n="pad", t="off", p=p, req=2); time.sleep(0.8)
one, _ = session("live1", chord([0]), key)
three, _ = session("live3", chord([0, 7, 12, 19]), key)
check(rms(one) > 1e-4, "a key sounds with a one-note Chord", rms(one))
check(rms(three) > rms(one) * 1.3, "a key played live becomes the chord", {"rms1": rms(one), "rmsChord": rms(three)})
def changed(E):
    l0 = E.cmd(cmd="status").get("projectLoads", 0)
    a = E.cmd(cmd="params", seq=1, list=json.dumps([{"n": "pad", "k": "fx", "i": 0, "p": {"notes": [0, 7, 12, 19], "strum": 0, "vel": 85}}]))
    time.sleep(0.1); key(E)
    return {"ok": a.get("ok"), "missing": a.get("missing"), "reloads": E.cmd(cmd="status").get("projectLoads", 0) - l0}
ch, res = session("live_params", chord([0]), changed)
check(res["ok"] and not res["missing"] and res["reloads"] == 0, "a changed chord reaches the playing project with no reload", res)
check(rms(ch) > rms(one) * 1.3, "and the next key plays the new chord", {"rms": rms(ch), "rms1": rms(one)})
def panic(E):
    E.cmd(cmd="live", n="pad", t="on", p=50, v=0.9, req=1); time.sleep(0.01); E.cmd(cmd="live", n="pad", t="panic", req=2); time.sleep(3.0)
    return None
pn, _ = session("live_panic", chord([0, 4, 7, 12, 16], 400), panic)
tail = pn[-2 * SR:]   # the last second (stereo)
check(len(pn) > 4 * SR and rms(tail) < 1e-5, "a panic while strummed notes still wait: nothing hangs on", {"tailRms": rms(tail), "frames": len(pn) // 2})

ok = all(r[0] for r in results)
print("nb_midi_check: %s %d/%d" % ("PASS" if ok else "FAIL", sum(r[0] for r in results), len(results)))
sys.exit(0 if ok else 1)
