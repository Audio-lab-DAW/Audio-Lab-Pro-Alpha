"""Live notes through the native engine (task NB, alengine 0.13; the user's first VST3 test, 30 Nov 17:42: keys gave no sound
from the plug-in). Any machine; the engine on its null device, its output recorded (AL_NULL_RECORD).

    python3 tools/native-lab/nb_live_check.py build/alengine build/albus [outdir]

Checks: a key sounds while the transport stands (no Play, no project reload), its key-up ends it, a key also sounds while
the song plays, controllers and pitch bend are taken, an unknown track is counted, a 'live' without "req" gets no answer,
and the time from the command to the device's thread (waitMaxUs) is measured. Key to sound = that wait + one buffer +
the device's output latency (on the Mac: the interface's own).
"""
import json, os, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
exe, albus = sys.argv[1], sys.argv[2]
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())
os.makedirs(out, exist_ok=True)
sys.argv = [sys.argv[0], exe, albus, out]
src = open(os.path.join(HERE, "engine_project_test.py")).read()
g = {"__file__": os.path.join(HERE, "engine_project_test.py")}; exec(compile(src[:src.index("results = []")], "helpers", "exec"), g)
Engine, wav_floats, REC = g["Engine"], g["wav_floats"], g["REC"]

results = []
def check(ok, what, extra=None):
    results.append((bool(ok), what))
    print(("ok   " if ok else "FAIL ") + what + ("" if extra is None else "  " + json.dumps(extra)[:400]), flush=True)

r = subprocess.run([sys.executable, os.path.join(HERE, "song_check.py"), albus, os.path.join(out, "song")], capture_output=True, text=True)
if r.returncode: raise SystemExit("song_check failed: " + r.stderr[-2000:])
scene = json.load(open(os.path.join(out, "song", "song.json")))
scene["frames"] = 48000 * 30
sp = os.path.join(out, "scene.json"); json.dump(scene, open(sp, "w"))
for f in os.listdir(out):
    if f.startswith("rec.wav"): os.remove(os.path.join(out, f))

SR, BUF = 48000, 128
E = Engine(); time.sleep(0.2)
check(E.cmd(cmd="open", rate=SR, buffer=BUF).get("ok"), "device opens (128 frames)")
check(E.cmd(cmd="project", path=sp).get("ok"), "the song loads")
E.cmd(cmd="play", beat=0); time.sleep(0.05); E.cmd(cmd="stop"); time.sleep(0.4)   # the engine's source is the project, standing
s0 = E.cmd(cmd="status"); loads0 = s0.get("projectLoads", 0)
t_quiet = time.time()
time.sleep(0.5)
t_on = time.time()
a = E.cmd(cmd="live", n="pad", t="on", p=48, v=0.9, req=1)
check(a.get("ok"), "a key on a track is taken", a)
time.sleep(0.6)
E.cmd(cmd="live", n="pad", t="cc", p=1, v=0.5, req=2)
E.cmd(cmd="live", n="pad", t="bend", v=0.25, req=3)
t_off = time.time()
E.cmd(cmd="live", n="pad", t="off", p=48, req=4)
time.sleep(1.5)
st = E.cmd(cmd="status"); lv = st.get("live", {})
check(lv.get("applied", 0) >= 4, "the device's thread applied the key, controller, bend and key-up", lv)
check(st.get("projectLoads", 0) == loads0, "no project reload for live keys", {"loads": st.get("projectLoads"), "before": loads0})
check(not st.get("playing"), "the transport stood still the whole time")
wait_ms = lv.get("waitMaxUs", 10**9) / 1000
check(wait_ms < 1000 * BUF / SR * 2 + 2, "command to the device's thread within about one buffer", {"waitMaxMs": wait_ms, "waitAvgMs": lv.get("waitAvgUs", 0) / 1000, "bufferMs": round(1000 * BUF / SR, 2)})

# a 'live' without req: no answer line (the page sends many, fire and forget)
n_before = len(E.answers)
E.p.stdin.write(json.dumps({"cmd": "live", "n": "pad", "t": "on", "p": 50, "v": 0.5}) + "\n"); E.p.stdin.flush()
E.p.stdin.write(json.dumps({"cmd": "live", "n": "pad", "t": "off", "p": 50}) + "\n"); E.p.stdin.flush()
st2 = E.cmd(cmd="status")
check(not any(x.get("re") == "live" for x in E.answers[n_before:]), "no answer to 'live' without req")
E.cmd(cmd="live", n="nosuchtrack", t="on", p=50, req=5); time.sleep(0.1)
st3 = E.cmd(cmd="status")
check(st3.get("live", {}).get("unknown", 0) >= 1, "an unknown track is counted, nothing breaks", st3.get("live"))
bad = E.cmd(cmd="live", n="pad", t="wiggle", req=6)
check(not bad.get("ok"), "an unknown kind is refused", bad)

# while the song plays: a key still goes in
E.cmd(cmd="play", beat=0); time.sleep(0.5)
ap0 = E.cmd(cmd="status").get("live", {}).get("applied", 0)
E.cmd(cmd="live", n="acid", t="on", p=40, v=0.8, req=7); time.sleep(0.3); E.cmd(cmd="live", n="acid", t="off", p=40, req=8); time.sleep(0.2)
ap1 = E.cmd(cmd="status").get("live", {}).get("applied", 0)
check(ap1 - ap0 == 2, "keys are taken while the song plays", {"applied": ap1 - ap0})
E.cmd(cmd="stop"); time.sleep(0.2)
# held through Stop: still sounds afterwards, the clips' notes end
E.cmd(cmd="live", n="pad", t="on", p=52, v=0.8, req=9); time.sleep(0.3); E.cmd(cmd="live", n="pad", t="panic", req=10); time.sleep(0.3)
E.cmd(cmd="quit"); time.sleep(0.5)

rec = wav_floats(REC) if os.path.exists(REC) else []
L = rec[0::2]
check(len(L) > SR, "the output was recorded", {"frames": len(L)})
# the recording starts when the device opened; find the quiet stretch and the key's sound by level in 20 ms windows
W = SR // 50
lev = [max(abs(x) for x in L[i:i + W]) if L[i:i + W] else 0 for i in range(0, len(L), W)]
# the stopped part: after the brief play (~0.05 s + 5 ms fade) the output is silent until the key
first_quiet = next((i for i, v in enumerate(lev) if i > 10 and v == 0), None)
check(first_quiet is not None, "silent while the transport stands and no key is held", {"window": first_quiet})
key_win = next((i for i in range(first_quiet or 0, len(lev)) if lev[i] > 0.001), None) if first_quiet is not None else None
check(key_win is not None, "the key sounds with the transport standing (no Play)", {"window": key_win, "level": lev[key_win] if key_win is not None else 0})
if key_win is not None:
    held = lev[key_win:key_win + 25]
    check(min(held[2:]) > 0.001 if len(held) > 3 else False, "the held key keeps sounding", {"min": min(held[2:]) if len(held) > 3 else 0})
    # after the key-up (about 0.6 s after on) the pad's release ends: quiet again within the 10 s idle tail
    later = lev[key_win + 30 + 50: key_win + 30 + 70]
    check(later and max(later) < 0.0005, "the key-up ends the note", {"maxAfterRelease": max(later) if later else None})
finite = all(x == x and abs(x) <= 1 for x in rec)
check(finite, "no NaN or overload")

bad = [w for ok, w in results if not ok]
print("\n%d/%d checks passed" % (len(results) - len(bad), len(results)))
print(json.dumps({"keyToEngineMs": {"max": wait_ms, "avg": lv.get("waitAvgUs", 0) / 1000}, "bufferMs": round(1000 * BUF / SR, 2)}))
sys.exit(1 if bad else 0)
