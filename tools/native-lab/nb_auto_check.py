"""Automation in the engine (task NB, after the user's report of 30 Nov 05:56: knob and automation lag). Any machine; the
engine on its null device. Measured in the cloud, not on the Mac.

    python3 tools/native-lab/nb_auto_check.py build/alengine build/albus [outdir]

Before (alengine 0.9 and the page until v0.390): the engine had no automation. The page moved the knob itself every
33 ms (paApply) and sent the value as a 'params' command: up to 33 ms late plus the trip to the engine, in 33 ms steps.
Now the page sends the lanes once ('auto'); the device's thread reads them at every quantum (128 frames, 2.7 ms at
48 kHz) from the play position. Checks: a volume step lands within one quantum of its beat; a ramp follows the line;
no click (the volume glides over the quantum); an effect's knob, an instrument's knob, a master lane; a reloaded project
keeps the lanes; unknown targets are named; no NaN. alengine 0.45: a send's level as a lane and as a live value (the pad heard
only through a send into a return).
"""
import json, os, statistics, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
exe, albus = sys.argv[1], sys.argv[2]
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())   # task NB: absolute, songs name their clips by full path
os.makedirs(out, exist_ok=True)
REC = os.path.join(out, "rec.wav")
sys.argv = [sys.argv[0], exe, albus, out]   # engine_project_test's helpers read argv when imported: only the helpers
src = open(os.path.join(HERE, "engine_project_test.py")).read()
g = {"__file__": os.path.join(HERE, "engine_project_test.py")}; exec(compile(src[:src.index("results = []")], "helpers", "exec"), g)
Engine, wav_floats = g["Engine"], g["wav_floats"]

results = []
def check(ok, what, extra=None):
    results.append((bool(ok), what))
    print(("ok   " if ok else "FAIL ") + what + ("" if extra is None else "  " + json.dumps(extra)[:400]), flush=True)

r = subprocess.run([sys.executable, os.path.join(HERE, "song_check.py"), albus, os.path.join(out, "song")], capture_output=True, text=True)
if r.returncode: raise SystemExit("song_check failed: " + r.stderr[-2000:])
scene = json.load(open(os.path.join(out, "song", "song.json")))
FPB = 48000 * 60 / scene["bpm"]; Q = 128
# the pad alone at volume 1, no master effects: the recording over this reference is the gain the lane gave
pad = json.loads(json.dumps(scene))
for n in pad["nodes"]:
    n["vol"] = 1 if n["id"] == "pad" else 0
pad["masterFx"] = []; pad["master"] = 1; pad["frames"] = int(FPB * 8)
pp = os.path.join(out, "pad.json"); json.dump(pad, open(pp, "w"))
rw = os.path.join(out, "pad_ref.wav")
r = subprocess.run([albus, pp, rw], capture_output=True, text=True)
ref = wav_floats(rw)[0::2] if r.returncode == 0 else []
check(len(ref) > FPB * 6, "the reference renders", {"frames": len(ref)})

# the lane: 1 until beat 2, a step to 0.3 at beat 2, held to beat 4, a straight ramp to 1 at beat 6 (map 0..1 = the gain)
LANE = [0, 1, 0, 2, 1, 0, 2, 0.3, 0, 4, 0.3, 0, 6, 1, 0]
def lane(b):
    if b < 2: return 1.0
    if b < 4: return 0.3
    if b < 6: return 0.3 + 0.7 * (b - 4) / 2
    return 1.0

for f in os.listdir(out):
    if f.startswith("rec.wav"): os.remove(os.path.join(out, f))
E = Engine(); time.sleep(0.2)
check(E.cmd(cmd="open", rate=48000, buffer=128).get("ok"), "device opens (128 frames)")
check(E.cmd(cmd="project", path=pp).get("ok"), "the pad loads")
a = E.cmd(cmd="auto", list=json.dumps([{"n": "pad", "k": "vol", "pts": LANE, "map": [0, 1]}]))
check(a.get("ok") and a.get("lanes") == 1 and not a.get("missing"), "a volume lane is taken", a)
E.cmd(cmd="reset"); E.cmd(cmd="play", beat=0); time.sleep(8 * 60 / scene["bpm"] + 0.5)
E.cmd(cmd="stop"); time.sleep(0.2)
st = E.cmd(cmd="status")
check(st.get("autoQuanta", 0) > 100, "the device's thread reads the lane every quantum", {"autoQuanta": st.get("autoQuanta")})

# an effect's knob, an instrument's knob and the master, on the whole song (the sound must change, nothing breaks)
sp = os.path.join(out, "song.json"); song = json.loads(json.dumps(scene)); song["frames"] = int(FPB * 16); json.dump(song, open(sp, "w"))
check(E.cmd(cmd="project", path=sp).get("ok"), "the song loads (the lane's pad track is in it too)")
st = E.cmd(cmd="status")
check(st.get("autoLanes") == 1, "a reloaded project keeps the lanes", {"autoLanes": st.get("autoLanes")})
lanes = [{"n": "pad", "k": "fx", "i": 0, "key": "freq", "pts": [0, 0, 0, 8, 1, 0.5], "map": [200, 1000, 5000, 12000]},
         {"n": "acid", "k": "inst", "key": "cut", "pts": [0, 0.1, 0, 8, 0.9, -0.5], "map": [0, 1]},
         {"n": "@master", "k": "gain", "pts": [0, 0.5, 0, 8, 1, 0], "map": [0, 1]},
         {"n": "@master", "k": "fx", "i": 0, "key": "ceil", "pts": [0, 0, 0, 8, 1, 0], "map": [-6, 0]},
         {"n": "nosuch", "k": "vol", "pts": [0, 1, 0], "map": [0, 1]},
         {"n": "pad", "k": "fx", "i": 5, "key": "freq", "pts": [0, 1, 0], "map": [0, 1]},
         {"n": "pad", "k": "vol", "pts": [2, 1, 0, 1, 0, 0], "map": [0, 1]}]
a = E.cmd(cmd="auto", list=json.dumps(lanes))
check(a.get("ok") and a.get("lanes") == 4 and len(a.get("missing", [])) == 3, "effect, instrument and master lanes are taken; unknown ones and points out of order are named", a)
q0 = E.cmd(cmd="status").get("autoQuanta", 0)
E.cmd(cmd="play", beat=0); time.sleep(2.0)
b = E.cmd(cmd="status")
check(b.get("autoQuanta", 0) > q0 + 300 and b.get("playing"), "the song plays with them", {"autoQuanta": b.get("autoQuanta"), "beat": b.get("beat")})
# a knob from the page on an automated value: the lane's value is back at the next quantum (the lane wins while it plays)
E.cmd(cmd="params", seq=1, list=json.dumps([{"n": "@master", "k": "gain", "v": 0.01}])); time.sleep(0.2)
a = E.cmd(cmd="auto", list="[]"); check(a.get("ok") and a.get("lanes") == 0, "an empty list clears the lanes")
E.cmd(cmd="stop"); time.sleep(0.2)
st = E.cmd(cmd="status")
check(st.get("protect", {}).get("nonFinite", 1) == 0, "no NaN", st.get("protect"))
E.cmd(cmd="close"); E.cmd(cmd="quit"); E.p.wait(5)

# the first play of the recording (the pad with its volume lane) over the reference
rec = wav_floats(REC) if os.path.exists(REC) else []
L = rec[0::2]
s0 = next((i for i, x in enumerate(L) if x != 0), None); r0 = next((i for i, x in enumerate(ref) if x != 0), None)
gains = []
if s0 is not None and r0 is not None:
    a0 = s0 - r0
    for i in range(r0, min(len(ref), len(L) - a0, int(FPB * 7.5))):
        if abs(ref[i]) > 0.01: gains.append((i, L[a0 + i] / ref[i]))
# where the step (beat 2) is heard: the first frame past beat 2 whose gain is below the middle of 1 and 0.3
stepF = int(round(2 * FPB))
after = [i for i, gv in gains if i >= stepF - Q and gv < 0.65]
delay = (after[0] - stepF) if after else None
check(delay is not None and abs(delay) <= Q // 2 + 1, "a step is heard within half a quantum of its beat (64 frames, 1.3 ms)", {"frames": delay, "ms": round(delay / 48, 2) if delay is not None else None})
# the ramp (beats 4 to 6) follows the line, to the quantum
err = [abs(gv - lane(i / FPB)) for i, gv in gains if 4.1 * FPB < i < 5.9 * FPB]
check(err and max(err) < 0.003, "a ramp follows the line (within 0.003)", {"worst": round(max(err), 4) if err else None, "points": len(err)})
# no click: away from the step the gain moves at most a quantum's glide a frame
jumps = [abs(gains[k + 1][1] - gains[k][1]) for k in range(len(gains) - 1) if gains[k + 1][0] - gains[k][0] == 1]
check(jumps and max(jumps) < 0.7 / Q * 1.5 + 0.002, "no click: even the 1 -> 0.3 step glides over one quantum", {"largestGainStepPerFrame": round(max(jumps), 4) if jumps else None, "stepWithoutGlide": 0.7})
# task NB send lanes (alengine 0.45): the pad reaches the master only through a send into a return; the send starts at 0 (a send
# kept for its lane, lane C's FX throws) and its lane draws the same step and ramp. The return at volume 1 and centre passes it.
sd = json.loads(json.dumps(pad))
sd["nodes"].append({"id": "ret", "kind": "return", "vol": 1, "pan": 0, "fx": []})
sd["inputs"]["@master"] = [c for c in sd["inputs"].get("@master", []) if c.get("from") != "pad"] + [{"from": "ret"}]
for k in list(sd["inputs"]):
    if k not in ("@master",): sd["inputs"][k] = [c for c in sd["inputs"][k] if c.get("from") != "pad"]
sd["inputs"]["ret"] = [{"from": "pad", "send": 0}]
sd.pop("order", None)
sdp = os.path.join(out, "send.json"); json.dump(sd, open(sdp, "w"))
REC2 = os.path.join(out, "rec_send.wav"); g["REC"] = REC2
for f in os.listdir(out):
    if f.startswith("rec_send.wav"): os.remove(os.path.join(out, f))
E = Engine(); time.sleep(0.2)
E.cmd(cmd="open", rate=48000, buffer=128)
r1 = E.cmd(cmd="project", path=sdp)
check(r1.get("ok"), "a song with the pad only through a send at 0 loads", r1 if not r1.get("ok") else None)
a = E.cmd(cmd="auto", list=json.dumps([{"n": "ret", "k": "send", "from": "pad", "pts": LANE, "map": [0, 1]},
                                        {"n": "ret", "k": "send", "from": "nosuch", "pts": LANE, "map": [0, 1]}]))
check(a.get("ok") and a.get("lanes") == 1 and len(a.get("missing", [])) == 1, "a send lane is taken, a send the project lacks is named", a)
E.cmd(cmd="reset"); E.cmd(cmd="play", beat=0); time.sleep(8 * 60 / scene["bpm"] + 0.5)
E.cmd(cmd="stop"); time.sleep(0.2)
p1 = E.cmd(cmd="params", seq=7, list=json.dumps([{"n": "ret", "k": "send", "from": "pad", "v": 0.5}, {"n": "ret", "k": "send", "from": "acid", "v": 1}]))
check(p1.get("ok") and p1.get("queued") == 1 and len(p1.get("missing", [])) == 1, "a send level from the page is queued as a value (no reload); a send the project lacks is named", p1)
st = E.cmd(cmd="status")
check(st.get("protect", {}).get("nonFinite", 1) == 0, "send lanes: no NaN", st.get("protect"))
E.cmd(cmd="close"); E.cmd(cmd="quit"); E.p.wait(5)
rec2 = wav_floats(REC2) if os.path.exists(REC2) else []
L2 = rec2[0::2]
s2 = next((i for i, x in enumerate(L2) if x != 0), None)
g2 = []
if s2 is not None and r0 is not None:
    # the send starts at 1 (the lane's first point): the first sound is the pad's first sound
    a2 = s2 - r0
    for i in range(r0, min(len(ref), len(L2) - a2, int(FPB * 7.5))):
        if abs(ref[i]) > 0.01: g2.append((i, L2[a2 + i] / ref[i]))
after2 = [i for i, gv in g2 if i >= stepF - Q and gv < 0.65]
d2 = (after2[0] - stepF) if after2 else None
check(d2 is not None and abs(d2) <= Q // 2 + 1, "a send lane's step is heard within half a quantum of its beat", {"frames": d2})
e2 = [abs(gv - lane(i / FPB)) for i, gv in g2 if 4.1 * FPB < i < 5.9 * FPB]
check(e2 and max(e2) < 0.003, "a send lane's ramp follows the line (within 0.003)", {"worst": round(max(e2), 4) if e2 else None, "points": len(e2)})
j2 = [abs(g2[k + 1][1] - g2[k][1]) for k in range(len(g2) - 1) if g2[k + 1][0] - g2[k][0] == 1]
check(j2 and max(j2) < 0.7 / Q * 1.5 + 0.002, "no click on a send: the 1 -> 0.3 step glides over one quantum", {"largestGainStepPerFrame": round(max(j2), 4) if j2 else None})
summary = {"before": "page tick every 33 ms (paApply) + params trip: 0 to 33 ms late plus 2.8 to 24 ms IPC, in 33 ms steps",
           "after": {"stepFrames": delay, "stepMs": round(delay / 48, 2) if delay is not None else None, "quantumMs": round(Q / 48, 2)}}
print(json.dumps(summary))
print(json.dumps({"passed": sum(1 for x in results if x[0]), "of": len(results)}))
sys.exit(0 if all(x[0] for x in results) else 1)
