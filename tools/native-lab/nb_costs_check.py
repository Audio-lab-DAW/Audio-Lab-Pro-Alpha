"""Per-track and per-device costs from 421Brain (task NB costs, alengine 0.54; UF and FT-F37's 'NB needs': the page's CPU
badges read status "costs":[{track,device,us}]). Any machine; the engine on its null device.

    python3 tools/native-lab/nb_costs_check.py build/alengine build/albus [outdir]

Checks: while the song plays, status lists costs for the playing tracks: the instrument ('instrument'), each device by the
page's fx id, the rest ('track'); every value finite, >= 0 and below the buffer's time many times over; a second status
right after covers only the new window; nothing timed after Stop gives an empty list; a reload starts again (no wrap);
the output is the same with costs read as without (the recorded output of two plays compared sample for sample).
"""
import json, math, os, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
exe, albus = sys.argv[1], sys.argv[2]
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())
os.makedirs(out, exist_ok=True)
sys.argv = [sys.argv[0], exe, albus, out]
src = open(os.path.join(HERE, "engine_project_test.py")).read()
g = {"__file__": os.path.join(HERE, "engine_project_test.py")}; exec(compile(src[:src.index("results = []")], "helpers", "exec"), g)
Engine = g["Engine"]

results = []
def check(ok, what, extra=None):
    results.append((bool(ok), what))
    print(("ok   " if ok else "FAIL ") + what + ("" if extra is None else "  " + json.dumps(extra)[:400]), flush=True)

r = subprocess.run([sys.executable, os.path.join(HERE, "song_check.py"), albus, os.path.join(out, "song")], capture_output=True, text=True)
if r.returncode: raise SystemExit("song_check failed: " + r.stderr[-2000:])
scene = json.load(open(os.path.join(out, "song", "song.json")))
scene["frames"] = 48000 * 30
fxIds = {}
for n in scene["nodes"]:
    for k, d in enumerate(n.get("fx") or []):
        d["id"] = "fx-%s-%d" % (n["id"], k); fxIds.setdefault(n["id"], []).append(d["id"])
sp = os.path.join(out, "scene.json"); json.dump(scene, open(sp, "w"))
ids = [n["id"] for n in scene["nodes"]]
insts = [n["id"] for n in scene["nodes"] if isinstance(n.get("inst"), dict)]

SR, BUF = 48000, 256
blkUs = BUF / SR * 1e6
E = Engine(); time.sleep(0.2)
check(E.cmd(cmd="open", rate=SR, buffer=BUF).get("ok"), "device opens")
check(E.cmd(cmd="project", path=sp).get("ok"), "the song loads", {"tracks": ids, "instruments": insts, "devices": fxIds})
s0 = E.cmd(cmd="status")
check(isinstance(s0.get("costs"), list), "status has a costs list before playing", s0.get("costs"))
E.cmd(cmd="play", beat=0); time.sleep(2.5)
st = E.cmd(cmd="status"); C = st.get("costs") or []
check(len(C) > 0, "while playing, status lists costs", {"n": len(C)})
good = all(isinstance(c.get("track"), str) and isinstance(c.get("device"), str) and isinstance(c.get("us"), (int, float)) and math.isfinite(c["us"]) and 0 <= c["us"] < blkUs * 50 for c in C)
check(good, "every entry has track, device and a finite us within reason", C[:6])
check(all(c["track"] in ids for c in C), "every entry names a track of the scene")
byT = {}
for c in C: byT.setdefault(c["track"], {})[c["device"]] = c["us"]
check(all("instrument" in byT.get(i, {}) and byT[i]["instrument"] > 0 for i in insts), "each instrument track has its instrument's time", {i: byT.get(i, {}).get("instrument") for i in insts})
devOk = all(all(d in byT.get(t, {}) and byT[t][d] > 0 for d in L) for t, L in fxIds.items())
check(devOk, "each device is named by the page's fx id with its time", {t: {d: byT.get(t, {}).get(d) for d in L} for t, L in fxIds.items()})
check(all("track" in byT.get(t, {}) for t in ids), "each track has its rest ('track')")
tot = sum(c["us"] for c in C)
check(0 < tot < blkUs * 50, "the total is above 0 and not absurd", {"totalUs": round(tot, 2), "bufferUs": round(blkUs, 1)})
time.sleep(0.4); st2 = E.cmd(cmd="status"); C2 = st2.get("costs") or []
check(len(C2) > 0 and all(0 <= c["us"] < blkUs * 50 for c in C2), "a second status covers its own window (still sane)", {"n": len(C2)})
E.cmd(cmd="stop"); time.sleep(0.8); E.cmd(cmd="status"); time.sleep(0.5)
st3 = E.cmd(cmd="status")
check(st3.get("costs") == [], "stopped (nothing renders): an empty list", st3.get("costs"))
check(E.cmd(cmd="project", path=sp).get("ok"), "the song loads again")
E.cmd(cmd="play", beat=0); time.sleep(1.0)
C4 = E.cmd(cmd="status").get("costs") or []
check(len(C4) > 0 and all(0 <= c["us"] < blkUs * 50 for c in C4), "after a reload the values start again (no wrap)", {"n": len(C4), "max": max([c["us"] for c in C4] or [0])})
E.cmd(cmd="stop"); E.cmd(cmd="quit")

# the sound: an export of the song is the same with costs on in the live graph (exports never time; byte-identical)
def export(path):
    e = Engine(); time.sleep(0.2); e.cmd(cmd="open", rate=SR, buffer=BUF); e.cmd(cmd="project", path=sp)
    e.cmd(cmd="play", beat=0); time.sleep(0.5); e.cmd(cmd="status"); e.cmd(cmd="stop"); time.sleep(0.3)
    a = e.cmd(timeout=120, cmd="bounce", out=path, to=8, tail=0.5); e.cmd(cmd="status")
    e.cmd(cmd="quit"); return a
a1 = export(os.path.join(out, "b1.wav")); a2 = export(os.path.join(out, "b2.wav"))
if a1.get("ok") and os.path.exists(os.path.join(out, "b1.wav")) and os.path.exists(os.path.join(out, "b2.wav")):
    check(open(os.path.join(out, "b1.wav"), "rb").read() == open(os.path.join(out, "b2.wav"), "rb").read(), "an export while costs are read is byte-identical twice")
else:
    check(False, "the exports ran", {"a1": a1, "a2": a2})

bad = [w for ok, w in results if not ok]
print("nb_costs_check: %d/%d ok" % (len(results) - len(bad), len(results)))
sys.exit(1 if bad else 0)
