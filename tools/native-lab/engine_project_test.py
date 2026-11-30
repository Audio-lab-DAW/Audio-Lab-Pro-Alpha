"""The bridge in the engine (task NB, N2c): alengine plays a project itself, on the null device. Any machine; CI runs it.

    python3 tools/native-lab/engine_project_test.py build/alengine build/albus [outdir]

Checks ('does it work', streamline N5):
  the test song of song_check.py (five native instruments, the new effects, a limiter on the master) plus an audio
  track (a WAV clip placed at beat 4, from an offset) and a device the engine does not have (left out and named);
  played live, what the device got is, after the start, the offline render (albus, the same scene) sample for sample;
  play at a beat and a head start; stop fades out and goes silent; a loop wraps; a project sent again while it plays
  keeps the position; no NaN, nothing past full scale.
"""
import json, math, os, struct, subprocess, sys, tempfile, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
exe, albus = sys.argv[1], sys.argv[2]
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())   # task NB: absolute, songs name their clips by full path
os.makedirs(out, exist_ok=True)
REC = os.path.join(out, "rec.wav")


class Engine:   # as in engine_null_test.py (which runs its checks when imported)
    def __init__(self):
        env = dict(os.environ, AL_NULL_RECORD=REC)
        self.p = subprocess.Popen([exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1, env=env)
        self.answers = []; self.cv = threading.Condition()
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        for line in self.p.stdout:
            try: m = json.loads(line)
            except Exception: continue
            if "ev" in m: continue
            with self.cv: self.answers.append(m); self.cv.notify_all()

    def cmd(self, timeout=20, **o):
        with self.cv: n = len(self.answers)
        self.p.stdin.write(json.dumps(o) + "\n"); self.p.stdin.flush()
        t = time.time() + timeout
        with self.cv:
            while True:
                for a in self.answers[n:]:
                    if a.get("re") == o["cmd"]: self.answers.remove(a); return a
                left = t - time.time()
                if left <= 0: return {"ok": False, "error": "no answer to " + o["cmd"]}
                self.cv.wait(left)


def wav_floats(path):
    b = open(path, "rb").read(); i = b.index(b"data"); n = int.from_bytes(b[i + 4:i + 8], "little")
    return struct.unpack("<%df" % (n // 4), b[i + 8:i + 8 + n])

results = []
def check(ok, what, extra=None):
    results.append((bool(ok), what))
    print(("ok   " if ok else "FAIL ") + what + ("" if ok or extra is None else "  (" + json.dumps(extra)[:400] + ")"), flush=True)

# the song: song_check.py writes it with its renders
r = subprocess.run([sys.executable, os.path.join(HERE, "song_check.py"), albus, os.path.join(out, "song")], capture_output=True, text=True)
if r.returncode: raise SystemExit("song_check failed: " + r.stderr[-2000:])
scene = json.load(open(os.path.join(out, "song", "song.json")))
# an audio track: the kick's solo render as a clip (stereo float WAV), at beat 4, 0.1 s into the file, 1 s long
clipwav = os.path.join(out, "song", "solo_kick.wav")
scene["nodes"].append({"id": "loop", "kind": "audio", "vol": 0.5, "pan": 0, "fx": [{"type": "nosuchdevice", "p": {}}],
                       "aclips": [{"file": clipwav, "at": 4, "off": 0.1, "dur": 1.0, "gain": 0.8}]})
scene["inputs"]["@master"].append({"from": "loop"})
scene["frames"] = int(48000 * 8)
sp = os.path.join(out, "scene.json"); json.dump(scene, open(sp, "w"))
# the offline reference (strict albus refuses the unknown device: a copy without it)
ref_scene = json.loads(json.dumps(scene)); ref_scene["nodes"][-1]["fx"] = []
rp = os.path.join(out, "scene_ref.json"); json.dump(ref_scene, open(rp, "w"))
rw = os.path.join(out, "ref.wav")
r = subprocess.run([albus, rp, rw], capture_output=True, text=True)
check(r.returncode == 0, "offline reference renders", r.stderr)
ref = wav_floats(rw) if r.returncode == 0 else []

for f in os.listdir(out):
    if f.startswith("rec.wav"): os.remove(os.path.join(out, f))
E = Engine()
time.sleep(0.2)
o = E.cmd(cmd="open", rate=48000, buffer=256)
check(o.get("ok"), "device opens", o)
p = E.cmd(cmd="project", path=sp)
check(p.get("ok") and p.get("instruments") == 5 and p.get("audioClips") == 1, "project loads: 5 instruments, 1 audio clip", p)
check(any("nosuchdevice" in s for s in p.get("skipped", [])), "a device without a native version is left out and named", p.get("skipped"))
check(p.get("latencyFrames", 0) > 0, "the instruments' latency is compensated", p.get("latencyFrames"))
pl = E.cmd(cmd="play", beat=0, inMs=100)
check(pl.get("ok"), "play", pl)
time.sleep(3.5)
st = E.cmd(cmd="status")
check(st.get("playing") and 7.0 < st.get("beat", 0) < 10.5, "it plays: about 8 beats after 3.5 s at 145 bpm", {"beat": st.get("beat")})
check(st.get("peak", 0) > 0.1, "sound reaches the device", st.get("peak"))
E.cmd(cmd="stop"); time.sleep(0.3)
E.cmd(cmd="reset"); time.sleep(0.4)
st2 = E.cmd(cmd="status")
check(not st2.get("playing") and st2.get("peak", 1) == 0, "stop: silent afterwards", {"playing": st2.get("playing"), "peak": st2.get("peak")})
# a loop of beats 2 to 3: after 2 s the position is still inside it
E.cmd(cmd="loop", on=True, a=2, b=3)
E.cmd(cmd="play", beat=2)
time.sleep(2.0)
st3 = E.cmd(cmd="status")
check(st3.get("playing") and 2.0 <= st3.get("beat", 0) <= 3.0001, "the loop wraps", st3.get("beat"))
E.cmd(cmd="loop", on=False)
# a project sent again while playing keeps the position
b0 = E.cmd(cmd="status").get("beat", 0)
p2 = E.cmd(cmd="project", path=sp)
b1 = E.cmd(cmd="status").get("beat", 0)
check(p2.get("ok") and abs(b1 - b0) < 1.0, "a project sent again while it plays keeps the position", {"before": b0, "after": b1})
time.sleep(0.5)
E.cmd(cmd="stop"); time.sleep(0.2)
st4 = E.cmd(cmd="status")
check(st4.get("protect", {}).get("nonFinite", 1) == 0 and st4.get("protect", {}).get("clipped", 1) == 0, "no NaN, nothing past full scale", st4.get("protect"))
E.cmd(cmd="close"); E.cmd(cmd="quit"); E.p.wait(5)

# the first play, sample for sample against the offline render
rec = wav_floats(REC) if os.path.exists(REC) else []
first = next((i for i in range(0, len(rec), 2) if rec[i] != 0 or rec[i + 1] != 0), None)
r0 = next((i for i in range(0, len(ref), 2) if ref[i] != 0 or ref[i + 1] != 0), None)
ok = first is not None and r0 is not None
n = 0; worst = 0.0
if ok:
    a = first - r0   # where frame 0 of the render begins in the recording (a whole number of samples)
    for i in range(r0, min(len(ref), len(rec) - a, r0 + 2 * 48000 * 3)):
        d = abs(rec[a + i] - ref[i]); worst = max(worst, d); n += 1
check(ok and n > 2 * 48000 * 2 and worst == 0.0, "live playback equals the offline render, sample for sample (3 s)", {"compared": n, "worst": worst})
print(json.dumps({"passed": sum(1 for x in results if x[0]), "of": len(results)}))
sys.exit(0 if all(x[0] for x in results) else 1)
