"""The analysis devices in the native engine (task NB FX run 47, alengine 0.43): Loudness, Spectrum, Tuner and Meter.
Any machine; the engine on its null device, its output recorded (AL_NULL_RECORD).
# for: task NB FX

    python3 tools/native-lab/nb_tap_check.py build/alengine build/albus [outdir]

Checks: the song with a Spectrum and a Loudness on the kick track, a Meter on the master and a Tuner without an id loads with
nothing left out; while it plays the meter lines carry "tap" entries for the three devices with ids (none for the one
without); Loudness and Meter send a reading about every 100 ms (in order, finite, momentary within the master's range,
true peak >= sample peak); Spectrum and Meter send the frames that passed, adding up to the time played (no gap); the Meter's
samples are the master's own samples (the device is the last on the master: the same frames); the 'tap' reset command makes
the Meter's integrated reading start again; a reload keeps the readings going; nothing while 'meters' is off.
"""
import base64, json, os, struct, subprocess, sys, tempfile, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
exe, albus = sys.argv[1], sys.argv[2]
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())
os.makedirs(out, exist_ok=True)
sys.argv = [sys.argv[0], exe, albus, out]
src = open(os.path.join(HERE, "engine_project_test.py")).read()
g = {"__file__": os.path.join(HERE, "engine_project_test.py")}; exec(compile(src[:src.index("results = []")], "helpers", "exec"), g)
Base = g["Engine"]

class Engine(Base):   # keeps the meter lines
    def __init__(self):
        self.ev = []; self.evLock = threading.Lock(); super().__init__()
    def _read(self):
        for line in self.p.stdout:
            try: m = json.loads(line)
            except Exception: continue
            if m.get("ev") == "meters":
                with self.evLock: self.ev.append(m)
                continue
            if "ev" in m: continue
            with self.cv: self.answers.append(m); self.cv.notify_all()
    def take(self):
        with self.evLock: e, self.ev = self.ev, []
        return e

results = []
def check(ok, what, extra=None):
    results.append((bool(ok), what))
    print(("ok   " if ok else "FAIL ") + what + ("" if extra is None else "  " + json.dumps(extra)[:400]), flush=True)

r = subprocess.run([sys.executable, os.path.join(HERE, "song_check.py"), albus, os.path.join(out, "song")], capture_output=True, text=True)
if r.returncode: raise SystemExit("song_check failed: " + r.stderr[-2000:])
scene = json.load(open(os.path.join(out, "song", "song.json")))
scene["frames"] = 48000 * 30
kick = [n for n in scene["nodes"] if n["id"] == "kick"][0]
kick["fx"] = list(kick.get("fx") or []) + [{"type": "spec", "p": {"_nbid": "fxS", "fft": 8192}}, {"type": "loud", "p": {"_nbid": "fxL", "target": -14, "tpmax": -1}}, {"type": "tuner", "p": {"ref": 440}}]
scene["masterFx"] = list(scene.get("masterFx") or []) + [{"type": "measure", "p": {"_nbid": "fxM", "view": "over"}}]
sp = os.path.join(out, "scene.json"); json.dump(scene, open(sp, "w"))

def pcm(s):
    b = base64.b64decode(s); return struct.unpack("<%dh" % (len(b) // 2), b)

SR, BUF = 48000, 256
E = Engine(); time.sleep(0.2)
check(E.cmd(cmd="open", rate=SR, buffer=BUF).get("ok"), "device opens")
a = E.cmd(cmd="project", path=sp)
sk = [x for x in a.get("skipped", []) if any(t in x for t in ("loud", "spec", "tuner", "measure"))]
check(a.get("ok") and not sk, "the song with the four analysis devices loads, none left out", {"skipped": a.get("skipped")})
E.take()
E.cmd(cmd="play", beat=0); time.sleep(3.6)
L = E.take()
T = [m.get("tap", {}) for m in L]
ids = set(k for t in T for k in t)
check(ids == {"fxS", "fxL", "fxM"}, "the lines carry the three devices with an id (the Tuner without one sends nothing)", sorted(ids))
kinds = {k: v["k"] for t in T for k, v in t.items()}
check(kinds == {"fxS": 2, "fxL": 1, "fxM": 4}, "each with its kind", kinds)
msgs = {k: [x for t in T for x in t.get(k, {}).get("m", [])] for k in ("fxL", "fxM", "fxS")}
check(30 <= len(msgs["fxL"]) <= 38 and 30 <= len(msgs["fxM"]) <= 38 and not msgs["fxS"], "Loudness and Meter: a reading every 100 ms, the Spectrum none", {k: len(v) for k, v in msgs.items()})
fin = all(isinstance(x[f], (int, float)) for k in ("fxL", "fxM") for x in msgs[k] for f in ("M", "S", "I", "LRA", "tpL", "tpR", "pkL", "pkR", "corr"))
check(fin, "every reading has all its numbers")
lastL, lastM = msgs["fxL"][-1], msgs["fxM"][-1]
check(-40 < lastL["M"] < 3 and -40 < lastM["M"] < 3 and lastM["S"] > -40, "momentary and short-term read the music", {"kickM": lastL["M"], "masterM": lastM["M"], "masterS": lastM["S"]})
check(all(x["tpL"] >= x["pkL"] - 0.01 and x["tpR"] >= x["pkR"] - 0.01 for k in ("fxL", "fxM") for x in msgs[k]), "true peak >= sample peak in every reading")
check(lastM["I"] > -40 and len(lastM["pts"]) > 0 and len(lastM["wv"]) > 0, "the Meter's integrated value, goniometer points and waveform", {"I": lastM["I"], "pts": len(lastM["pts"]), "wv": len(lastM["wv"])})
masterMs = [m["m"][7] for m in L if m.get("m")][-1]
check(abs(lastM["M"] - masterMs) < 1.5, "the Meter on the master reads the master's momentary loudness (within 1.5 LU: other windows)", {"device": lastM["M"], "master": masterMs})
fS = sum(t["fxS"]["n"] for t in T if "fxS" in t); fM = sum(t["fxM"]["n"] for t in T if "fxM" in t)
mS = sum(len(pcm(t["fxS"]["s"])) // 2 for t in T if "fxS" in t and "s" in t["fxS"])
mm = sum(m["n"] for m in L)
check(abs(fM - mm) <= 4096 and fS == mS and fS > SR * 3, "the Spectrum's and Meter's frames add up to the time played, every frame sent", {"spec": fS, "specSent": mS, "meter": fM, "master": mm})
# the Meter is the last device on the master: its samples are the master's
seqM, seqT = [], []
for m in L:
    if "s" in m: seqT.extend(pcm(m["s"]))
    t = m.get("tap", {}).get("fxM")
    if t and "s" in t: seqM.extend(pcm(t["s"]))
n = min(len(seqM), len(seqT)) // 2 * 2
probe = seqM[n // 2:n // 2 + 256]
at = -1
for i in range(0, len(seqT) - 256, 2):
    if seqT[i:i + 256] == probe: at = i; break
check(at >= 0 and max(abs(x) for x in probe) > 100, "the Meter's samples are the master's own (the same 16-bit frames)", {"foundAt": at // 2})

# Reset: the Meter's integrated value starts again (the page's Reset button)
I0 = lastM["I"]
E.cmd(cmd="play", beat=8); time.sleep(0.3)
rr = E.cmd(cmd="tap", id="fxM", reset=True)
time.sleep(0.25); E.take(); time.sleep(0.8)
L2 = E.take(); m2 = [x for m in L2 for x in m.get("tap", {}).get("fxM", {}).get("m", [])]
check(rr.get("ok") and m2 and len(m2) >= 5, "the 'tap' reset command is answered and readings go on", {"answer": rr, "readings": len(m2)})
lra = [x["LRA"] for x in m2]
check(max(lra) == 0 and m2[-1]["I"] > -40, "after Reset the loudness range starts from nothing (it needs 10 short-term values), integrated reads the music again", {"LRA": lra[-3:], "Ibefore": I0, "Iafter": m2[-1]["I"]})
check(E.cmd(cmd="tap").get("ok") is False, "'tap' without an id is refused")

# a reload (the page sends the project again after a structural change): the readings go on, the integrated value is kept
I1 = m2[-1]["I"]
E.cmd(cmd="project", path=sp); time.sleep(0.2); E.take(); time.sleep(1.0)
L3 = E.take(); m3 = [x for m in L3 for x in m.get("tap", {}).get("fxM", {}).get("m", [])]
check(m3 and abs(m3[-1]["I"] - I1) < 6 and m3[-1]["I"] > -40 and max(x["LRA"] for x in m3) == 0, "after a reload the readings go on from where they were (not reset)", {"before": I1, "after": m3[-1]["I"] if m3 else None})

E.cmd(cmd="meters", on=False); time.sleep(0.2); E.take(); time.sleep(0.5)
check(len(E.take()) == 0, "'meters' off: no lines, no device readings")
E.cmd(cmd="meters", on=True)
E.cmd(cmd="stop"); E.cmd(cmd="close"); E.cmd(cmd="quit"); E.p.wait(10)
print(json.dumps({"passed": sum(1 for x in results if x[0]), "of": len(results)}))
sys.exit(0 if all(x[0] for x in results) else 1)
