"""Knobs through the bridge (task NB, the user's report of 30 Nov 05:56: knob and automation lag). Any machine; the engine on
its null device. Measured in the cloud, not on the Mac.

    python3 tools/native-lab/nb_params_check.py build/alengine build/albus [outdir]

Before (alengine 0.9 and the page until v0.389): a knob reached the engine only as a whole new project, sent by the page's
once-a-second check: up to 1000 ms waiting, then the reload (a new graph: voices, delay lines and reverb tails start
again). Now the 'params' command changes the playing project's values; the device's thread applies them at its next
callback. Checks: the time from the command to the value in the sound (status paramsDone), for a volume, a pan, an
effect's knob, an instrument's knob and the master; no reload; unknown targets named; a volume jump glides over one
quantum (no click); the project's position and voices are kept.
"""
import json, os, statistics, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
exe, albus = sys.argv[1], sys.argv[2]
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())   # task NB: absolute, songs name their clips by full path
os.makedirs(out, exist_ok=True)
REC = os.path.join(out, "rec.wav")
sys.argv = [sys.argv[0], exe, albus, out]   # engine_project_test's helpers read argv when imported: import only the class
import importlib.util
src = open(os.path.join(HERE, "engine_project_test.py")).read()
helpers = src[:src.index("results = []")]
g = {"__file__": os.path.join(HERE, "engine_project_test.py")}; exec(compile(helpers, "engine_project_test_helpers", "exec"), g)
Engine, wav_floats = g["Engine"], g["wav_floats"]

results = []
def check(ok, what, extra=None):
    results.append((bool(ok), what))
    print(("ok   " if ok else "FAIL ") + what + ("" if extra is None else "  " + json.dumps(extra)[:400]), flush=True)

r = subprocess.run([sys.executable, os.path.join(HERE, "song_check.py"), albus, os.path.join(out, "song")], capture_output=True, text=True)
if r.returncode: raise SystemExit("song_check failed: " + r.stderr[-2000:])
scene = json.load(open(os.path.join(out, "song", "song.json")))
scene["frames"] = 48000 * 30
sp = os.path.join(out, "scene.json"); json.dump(scene, open(sp, "w"))
# only the pad sounds in the second part (the click check): a copy with the other tracks at 0
pad_only = json.loads(json.dumps(scene))
for n in pad_only["nodes"]:
    if n["id"] != "pad": n["vol"] = 0
pad_only["masterFx"] = []; pad_only["master"] = 1; pad_only["frames"] = 48000 * 4   # no limiter: the gain is the only change
pp = os.path.join(out, "pad_only.json"); json.dump(pad_only, open(pp, "w"))
rw = os.path.join(out, "pad_ref.wav")
r = subprocess.run([albus, pp, rw], capture_output=True, text=True)
ref = wav_floats(rw)[0::2] if r.returncode == 0 else []
padVol = [n for n in pad_only["nodes"] if n["id"] == "pad"][0]["vol"]

for f in os.listdir(out):
    if f.startswith("rec.wav"): os.remove(os.path.join(out, f))
E = Engine(); time.sleep(0.2)
check(E.cmd(cmd="open", rate=48000, buffer=128).get("ok"), "device opens (128 frames)")
check(E.cmd(cmd="project", path=sp).get("ok"), "the song loads")
E.cmd(cmd="play", beat=0); time.sleep(1.0)

# before: a change as a whole project (what the page did), the reload alone
t = []
for i in range(5):
    scene["nodes"][4]["vol"] = 0.2 + 0.02 * i; json.dump(scene, open(sp, "w"))
    t0 = time.perf_counter(); a = E.cmd(cmd="project", path=sp); t.append((time.perf_counter() - t0) * 1000)
before = {"reloadMsMedian": round(statistics.median(t), 1), "reloadMsMax": round(max(t), 1), "plusPageWaitMs": "0 to 1000 (the page's once-a-second check)"}
check(a.get("ok"), "before: a knob as a whole project reload", before)

seq = [0]
def params(lst):
    seq[0] += 1; s = seq[0]
    loads0 = E.cmd(cmd="status").get("projectLoads")
    t0 = time.perf_counter()
    a = E.cmd(cmd="params", seq=s, list=json.dumps(lst))
    while True:
        st = E.cmd(cmd="status")
        if st.get("paramsDone", 0) >= s or time.perf_counter() - t0 > 2: break
    ms = (time.perf_counter() - t0) * 1000
    return a, st, ms, st.get("projectLoads") == loads0

cases = [("a track's volume", [{"n": "pad", "k": "vol", "v": 0.3}]),
         ("a track's pan", [{"n": "acid", "k": "pan", "v": -0.4}]),
         ("an effect's knob (the pad's Filter)", [{"n": "pad", "k": "fx", "i": 0, "p": {"freq": 900}}]),
         ("an instrument's knob (Acid cutoff)", [{"n": "acid", "k": "inst", "p": {"cut": 0.3}}]),
         ("the master volume", [{"n": "@master", "k": "gain", "v": 0.7}]),
         ("a master effect (the Limiter)", [{"n": "@master", "k": "fx", "i": 0, "p": {"ceil": -1.5}}])]
alls = []
for what, lst in cases:
    ms_list = []; ok = True
    for k in range(10):
        a, st, ms, noReload = params(lst); ms_list.append(ms)
        ok = ok and a.get("ok") and a.get("queued") == 1 and not a.get("missing") and st.get("paramsDone", 0) >= seq[0] and noReload
    alls += ms_list
    check(ok and max(ms_list) < 50, "after: " + what + " reaches the sound without a reload", {"msMedian": round(statistics.median(ms_list), 2), "msMax": round(max(ms_list), 2)})
a, st, ms, _ = params([{"n": "nosuch", "k": "vol", "v": 1}, {"n": "pad", "k": "fx", "i": 7, "p": {}}])
check(a.get("ok") and a.get("queued") == 0 and len(a.get("missing", [])) == 2, "unknown tracks and devices are named (the page then sends the project)", a.get("missing"))
b0 = E.cmd(cmd="status").get("beat", 0); time.sleep(0.5); b1 = E.cmd(cmd="status").get("beat", 0)
check(b1 > b0, "it keeps playing through the changes", {"beat": [b0, b1]})

# a volume jump while the pad sustains: glides over one quantum (no step)
E.cmd(cmd="stop"); time.sleep(0.2)
E.cmd(cmd="project", path=pp); E.cmd(cmd="reset")
E.cmd(cmd="play", beat=0); time.sleep(1.2)
params([{"n": "pad", "k": "vol", "v": 1.0}]); time.sleep(0.6)
params([{"n": "pad", "k": "vol", "v": 0.1}]); time.sleep(0.6)
E.cmd(cmd="stop"); time.sleep(0.2)
st = E.cmd(cmd="status")
check(st.get("protect", {}).get("nonFinite", 1) == 0, "no NaN", st.get("protect"))
# task NB, item 6: status lists the last slow blocks (over half the buffer's time) with what was going on
ss = E.cmd(cmd="status")
check(isinstance(ss.get("slow"), list) and isinstance(ss.get("slowBlocks"), int) and all(set(x) >= {"us", "budgetUs", "why", "agoMs"} for x in ss["slow"]), "status names the last slow blocks and their likely cause", {"slowBlocks": ss.get("slowBlocks"), "slow": ss.get("slow", [])[-2:]})
E.cmd(cmd="close"); E.cmd(cmd="quit"); E.p.wait(5)
rec = wav_floats(REC) if os.path.exists(REC) else []
L = rec[0::2]
# the recording's last play against the offline render of the same scene (sample for sample without changes): their
# ratio is the gain the pad got, frame by frame. A gain step shows as one big jump; the glide moves it by 1/128 a frame.
starts = [i for i in range(1, len(L)) if L[i] != 0 and L[i - 1] == 0 and all(x == 0 for x in L[max(0, i - 4800):i])]
r0 = next((i for i, x in enumerate(ref) if x != 0), None)
gains = []
if starts and r0 is not None:
    a0 = starts[-1] - r0
    for i in range(r0, min(len(ref), len(L) - a0)):
        if abs(ref[i]) > 0.02: gains.append((i, L[a0 + i] / ref[i] * padVol))
jumps = [abs(gains[k + 1][1] - gains[k][1]) for k in range(len(gains) - 1) if gains[k + 1][0] - gains[k][0] <= 2]
gv = [x[1] for x in gains]
ok = bool(gv) and max(gv) > 0.95 and min(gv) < 0.12 and max(jumps) < 0.05
check(ok, "the volume jumps (0.25 -> 1 -> 0.1) glide over one quantum: no click", {"gainMax": round(max(gv), 3) if gv else None, "gainMin": round(min(gv), 3) if gv else None, "largestGainStepPerFrame": round(max(jumps), 4) if jumps else None, "stepWithoutGlide": 0.75})
summary = {"before": before, "afterMsMedian": round(statistics.median(alls), 2), "afterMsMax": round(max(alls), 2), "quantumMs": round(128 / 48, 2)}
print(json.dumps(summary))
print(json.dumps({"passed": sum(1 for x in results if x[0]), "of": len(results)}))
sys.exit(0 if all(x[0] for x in results) else 1)
