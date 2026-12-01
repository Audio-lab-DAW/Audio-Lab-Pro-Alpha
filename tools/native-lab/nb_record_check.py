"""Recording in the native engine (task NB, alengine 0.12: the 'input' and 'record' commands). Any machine; the engine on
its null device, whose input is a loop-back cable from its own output with the round trip a real interface has (the
output's latency plus the input's). Measured in the cloud, not on the Mac.

    python3 tools/native-lab/nb_record_check.py build/alengine build/albus [outdir]

Checks ('does it work', streamline N5): the input opens (channels, rate, its latency); tracks arm (stereo and mono); a play
makes one take per armed track, a stop ends it, the next play makes new takes; each take is a valid 32-bit float WAV;
what was recorded is what was heard, and the beat the engine gives each take puts it under the song to within 1 ms (the
output and input latency and the delay compensation's lead taken off); the mono take has the input's first channel on
both sides; 'record off' answers every take; nothing is lost (no overruns); bad arguments are refused; 'input off' is
refused while recording.
alengine 0.16 (R1 R6 R7 R8, the user's H22 picks): each take has a sidecar (open while recording, closed after) and its WAV
is valid on disk while it records; 'rec' events bring the takes' peak blocks while recording; a stall of the input is
counted and filled with silence (the take keeps its length); recording goes on past the song's end.
alengine 0.17 (R3, R4): a count-in head start longer than 2 s; input monitoring In / Auto / Off per track (the null
device's input a 1 kHz tone: AL_NULL_INPUT_TONE).
"""
import json, os, struct, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
exe, albus = sys.argv[1], sys.argv[2]
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())   # task NB: absolute, songs name their clips by full path
os.makedirs(out, exist_ok=True)
sys.argv = [sys.argv[0], exe, albus, out]
src = open(os.path.join(HERE, "engine_project_test.py")).read()
g = {"__file__": os.path.join(HERE, "engine_project_test.py")}; exec(compile(src[:src.index("results = []")], "helpers", "exec"), g)
Engine0, wav_floats = g["Engine"], g["wav_floats"]
os.environ["AL_REC_TEST"] = "1"   # alengine 0.16: the 'rectest' command (hold the input back)
class Engine(Engine0):   # keeps the engine's events too (the base class drops them)
    def __init__(self):
        self.evs = []; super().__init__()
    def _read(self):
        for line in self.p.stdout:
            try: m = json.loads(line)
            except Exception: continue
            if "ev" in m: self.evs.append(m); continue
            with self.cv: self.answers.append(m); self.cv.notify_all()

results = []
def check(ok, what, extra=None):
    results.append((bool(ok), what))
    print(("ok   " if ok else "FAIL ") + what + ("" if extra is None else "  " + json.dumps(extra)[:400]), flush=True)

r = subprocess.run([sys.executable, os.path.join(HERE, "song_check.py"), albus, os.path.join(out, "song")], capture_output=True, text=True)
if r.returncode: raise SystemExit("song_check failed: " + r.stderr[-2000:])
scene = json.load(open(os.path.join(out, "song", "song.json")))
scene["frames"] = 48000 * 30
sp = os.path.join(out, "scene.json"); json.dump(scene, open(sp, "w"))
FPB = 48000 * 60 / scene["bpm"]

E = Engine(); time.sleep(0.2)
check(E.cmd(cmd="open", rate=48000, buffer=128).get("ok"), "device opens")
p = E.cmd(cmd="project", path=sp)
check(p.get("ok"), "the song loads", {k: p.get(k) for k in ("ok", "latencyFrames", "error")})
lead = p.get("latencyFrames", 0)
# the song as it should be heard from a beat on (the engine's own export from that beat: the lead cut off, on the beat)
REFS = {}
for fb in (2, 5):
    refp = os.path.join(out, "ref%d.wav" % fb)
    b = E.cmd(timeout=120, cmd="bounce", out=refp, **{"from": fb}, to=fb + 6, tail=0)
    check(b.get("ok"), "the reference: an export from beat %d" % fb)
    REFS[fb] = wav_floats(refp) if b.get("ok") else []

takes = os.path.join(out, "takes"); os.makedirs(takes, exist_ok=True)
for f in os.listdir(takes): os.unlink(os.path.join(takes, f))
bad = E.cmd(cmd="record", dir=takes, tracks="[]")
check(not bad.get("ok"), "an empty track list is refused", bad)
bad = E.cmd(cmd="record", tracks=json.dumps([{"id": "a", "ch": [0, 1]}]))
check(not bad.get("ok"), "no folder is refused", bad)
i = E.cmd(cmd="input", on=True)
check(i.get("ok") and i.get("channels") == 2 and i.get("rate") == 48000 and i.get("latencyFrames", 0) > 0, "the input opens (2 channels, 48 kHz, its latency)", i)
bad = E.cmd(cmd="record", dir=takes, tracks=json.dumps([{"id": "a", "ch": [0, 5]}]))
check(not bad.get("ok") and "channels" in bad.get("error", ""), "a channel the input does not have is refused", bad)
a = E.cmd(cmd="record", dir=takes, tracks=json.dumps([{"id": "st", "ch": [0, 1]}, {"id": "mono/1", "ch": [0]}]))
check(a.get("ok") and a.get("armed") == 2, "two tracks arm (stereo, mono)", a)
check(not E.cmd(cmd="input", on=False).get("ok"), "the input cannot close while armed")
s = E.cmd(cmd="status")
check(s.get("recArmed") is True and s.get("recording") is False, "armed, not recording before play", {k: s.get(k) for k in ("recArmed", "recording", "inputOn")})

def take_round(beat, secs):
    E.cmd(cmd="play", beat=beat); time.sleep(0.4)
    st = E.cmd(cmd="status")
    time.sleep(secs - 0.4)
    E.cmd(cmd="stop"); time.sleep(0.15)
    return st
s1 = take_round(2, 2.0)
check(s1.get("recording") is True and s1.get("recFrames", 0) > 0, "recording while playing", {k: s1.get(k) for k in ("recording", "recFrames", "inPeak")})
p2 = E.cmd(cmd="project", path=sp)   # a fresh copy (the page sends one after an edit): no tails from the first play in the second take
check(p2.get("ok"), "the song loads again while armed")
s2 = take_round(5, 1.2)
st = E.cmd(cmd="status")
check(st.get("recording") is False, "a stop ends the take")
o = E.cmd(timeout=10, cmd="record", off=True)
tk = o.get("takes", [])
check(o.get("ok") and len(tk) == 4, "record off answers every take: two plays x two tracks", {"n": len(tk), "overruns": o.get("overruns")})
check(o.get("overruns") == 0, "nothing was lost", o.get("overruns"))

def best_offset(x, start_frame, ref):
    """the frame offset (from the engine's placement) at which the take matches the reference best, and the error there"""
    n0 = 1024; n = 24000
    seg = x[2 * n0: 2 * (n0 + n)]
    best = (None, 9)
    for off in range(-480, 481):
        base = 2 * (start_frame + n0 + off)
        if base < 0 or base + len(seg) > len(ref): continue
        err = 0.0
        for k in range(0, len(seg), 64):
            d = abs(seg[k] - ref[base + k])
            if d > err: err = d
            if err > best[1]: break
        if err < best[1]: best = (off, err)
    return best

for t in tk:
    pth = t.get("path", "")
    ok = os.path.isfile(pth)
    x = wav_floats(pth) if ok else []
    hdr = open(pth, "rb").read(44) if ok else b""
    fmt = struct.unpack("<HHI", hdr[20:28]) if len(hdr) == 44 else None
    check(ok and fmt == (3, 2, 48000) and len(x) == 2 * t.get("frames", -1) and t.get("frames", 0) > 30000, "take %s at beat %.3f is a stereo 32-bit float WAV with every frame" % (t.get("id"), t.get("beat", -1)), {"frames": t.get("frames"), "fmt": fmt})
    if not x: continue
    fb = 2 if t["beat"] < 4 else 5
    sf = t["beat"] * FPB - fb * FPB
    off, err = best_offset(x, int(round(sf)), REFS[fb])
    ms = None if off is None else abs(off) / 48.0
    check(off is not None and err < 1e-4 and ms <= 1.0, "take %s: what was heard, placed under the song to within 1 ms" % t.get("id"), {"offsetFrames": off, "ms": ms, "err": err, "beat": t.get("beat"), "lead": lead})
    if t["id"] == "mono/1":
        check(all(x[2 * k] == x[2 * k + 1] for k in range(0, len(x) // 2, 97)), "the mono take has the input's first channel on both sides")
    check(all(v == v and abs(v) <= 1.0 for v in x[::5]), "take %s: no NaN, no runaway level" % t.get("id"))
beats = sorted(set(round(t.get("beat", 0), 2) for t in tk))
check(len(beats) == 2 and abs(beats[0] - 2) < 0.2 and abs(beats[1] - 5) < 0.2, "each play's takes start where the play started", beats)
check(E.cmd(cmd="input", on=False).get("ok"), "the input closes after record off")
# alengine 0.15 (run #21's red line): an export that stops a playing song left the device's published frame stale; the next
# take then started at the old play's beat plus the seconds since (36 instead of 8). Play, export while playing, then record.
E.cmd(cmd="play", beat=12); time.sleep(0.6)
rp = os.path.join(out, "mid.wav"); E.cmd(timeout=120, cmd="bounce", out=rp, **{"from": 0}, to=2, tail=0)
time.sleep(1.0)
E.cmd(cmd="input", on=True); E.cmd(cmd="record", dir=takes, tracks=json.dumps([{"id": "after-export", "ch": [0, 1]}]))
E.cmd(cmd="play", beat=3); time.sleep(1.2); E.cmd(cmd="stop"); time.sleep(0.15)
o = E.cmd(timeout=10, cmd="record", off=True); tk = o.get("takes", [])
check(len(tk) == 1 and abs(tk[0].get("beat", -1) - 3) < 0.2, "after an export stopped a play, the next take starts at its own play's beat", [t.get("beat") for t in tk])

# alengine 0.16 (R1, R7, R6, the live peaks)
d2 = os.path.join(out, "takes2"); os.makedirs(d2, exist_ok=True)
for f in os.listdir(d2): os.unlink(os.path.join(d2, f))
E.cmd(cmd="input", on=True)
a = E.cmd(cmd="record", dir=d2, project="Check song", tracks=json.dumps([{"id": "v1", "name": "Vocal", "ch": [0, 1]}]))
E.evs.clear()
E.cmd(cmd="play", beat=2); time.sleep(1.6)
side = [f for f in os.listdir(d2) if f.endswith(".json")]
sj = json.load(open(os.path.join(d2, side[0]))) if side else {}
wavp = sj.get("wav", "")
hb = open(wavp, "rb").read() if wavp and os.path.isfile(wavp) else b""
dl = int.from_bytes(hb[40:44], "little") if len(hb) >= 44 else -1
check(sj.get("open") is True and sj.get("name") == "Vocal" and sj.get("project") == "Check song" and sj.get("rate") == 48000, "R1: while recording the take's sidecar says open, with its track's name, the project and the rate", sj)
check(dl > 48000 * 8 * 0.5 and abs(len(hb) - 44 - dl) <= 48000 * 8 * 1.2, "R1: while recording the WAV on disk is valid (its sizes written every second)", {"dataLen": dl, "file": len(hb)})
ev = [e for e in E.evs if e.get("ev") == "rec"]
pk = "".join(t.get("pk", "") for e in ev for t in e.get("takes", []) if t.get("id") == "v1")
b0s = [t.get("b0") for e in ev for t in e.get("takes", []) if t.get("id") == "v1" and t.get("pk")]
check(len(ev) >= 15 and len(pk) // 2 >= 48000 * 1.0 / 256 and b0s == sorted(b0s) and max(int(pk[i:i + 2], 16) for i in range(0, len(pk), 2)) > 10, "live: 'rec' events bring the take's peak blocks while recording (about 25 a second)", {"events": len(ev), "blocks": len(pk) // 2})
# R7: the input stalls for 1.5 s: counted, the take goes on and keeps its length
t0 = time.time(); E.cmd(cmd="rectest", holdMs=1500); time.sleep(2.6)
st = [e for e in E.evs if e.get("ev") == "rec"][-1]
check(st.get("stall") == 1, "R7: no input for 1.5 s is counted once ('stall'), the take goes on", {k: st.get(k) for k in ("stall", "input", "disk", "drop")})
E.cmd(cmd="stop"); time.sleep(0.15)
o = E.cmd(timeout=10, cmd="record", off=True); tk = o.get("takes", [])
secs = tk[0]["frames"] / 48000 if tk else 0
check(len(tk) == 1 and o.get("stall") == 1 and o.get("gapFrames", 0) > 48000 and 4.0 < secs < 4.8, "R7: record off counts it too; the gap is silence, so the take is as long as the play (about 4.2 s)", {"secs": secs, "gap": o.get("gapFrames"), "stall": o.get("stall")})
sj = json.load(open(os.path.join(d2, side[0]))) if side else {}
check(sj.get("open") is False and sj.get("frames") == (tk[0]["frames"] if tk else -1), "R1: the sidecar says closed, with the take's length", sj)
# R6: recording goes on past the song's end (the engine never stops by itself)
endb = scene["frames"] / FPB
E.cmd(cmd="record", dir=d2, tracks=json.dumps([{"id": "past", "ch": [0]}]))
E.cmd(cmd="play", beat=endb - 1); time.sleep(2.0)
s = E.cmd(cmd="status")
E.cmd(cmd="stop"); time.sleep(0.15)
o = E.cmd(timeout=10, cmd="record", off=True); tk = o.get("takes", [])
check(s.get("playing") is True and s.get("beat", 0) > endb + 1 and len(tk) == 1 and tk[0]["frames"] > 48000 * 1.5, "R6: playing and recording go on past the song's end", {"beat": s.get("beat"), "end": endb, "frames": tk[0]["frames"] if tk else None})
E.cmd(cmd="input", on=False)
E.cmd(cmd="quit")

# alengine 0.17, R4: a count-in longer than 2 s (4 bars at a slow tempo) keeps the song waiting for all of it
E = Engine(); time.sleep(0.2)
E.cmd(cmd="open", rate=48000, buffer=128); E.cmd(cmd="project", path=sp)
a = E.cmd(cmd="play", beat=0, inMs=4000); time.sleep(3.0); s1 = E.cmd(cmd="status"); time.sleep(1.6); s2 = E.cmd(cmd="status")
E.cmd(cmd="stop"); E.cmd(cmd="quit")
check(a.get("ok") and s1.get("beat", 9) < 0.01 and s2.get("beat", 0) > 0.2, "R4: a 4 s count-in head start is taken whole (the song starts after it, not after 2 s)", {"ok": a.get("ok"), "at3s": s1.get("beat"), "at4.6s": s2.get("beat")})

# alengine 0.17, R3: input monitoring per track (the null device's input is a 1 kHz tone here: no feedback loop)
import math
MREC = os.path.join(out, "monitor_out.wav"); g["REC"] = MREC
os.environ["AL_NULL_INPUT_TONE"] = "1000"
ms = {"sr": 48000, "quantum": 128, "bpm": 120, "master": 1, "masterFx": [], "frames": 48000 * 120,
      "nodes": [{"id": "mon1", "kind": "audio", "vol": 1, "pan": 0, "fx": []}, {"id": "other", "kind": "audio", "vol": 1, "pan": 0, "fx": []}],
      "inputs": {"@master": [{"from": "mon1"}, {"from": "other"}]}}
msp = os.path.join(out, "monitor.json"); json.dump(ms, open(msp, "w"))
E = Engine(); time.sleep(0.2)
E.cmd(cmd="open", rate=48000, buffer=128); t0 = time.time(); E.cmd(cmd="project", path=msp)
marks = []
def phase(name, secs=1.2):
    a = time.time() - t0; time.sleep(secs); marks.append((name, a + 0.35, time.time() - t0 - 0.15))
d3 = os.path.join(out, "takes3"); os.makedirs(d3, exist_ok=True)
phase("none")
r_in = E.cmd(cmd="monitor", tracks=json.dumps([{"id": "mon1", "ch": [0], "mode": "in"}]))
phase("in, stopped"); st_in = E.cmd(cmd="status")
E.cmd(cmd="play", beat=0); phase("in, playing")
E.cmd(cmd="stop")
r_au = E.cmd(cmd="monitor", tracks=json.dumps([{"id": "mon1", "ch": [0], "mode": "auto", "armed": True}]))
phase("auto armed, stopped")
E.cmd(cmd="play", beat=0); phase("auto armed, playing")
E.cmd(cmd="stop"); time.sleep(0.1)
E.cmd(cmd="record", dir=d3, tracks=json.dumps([{"id": "mon1", "ch": [0]}]))
E.cmd(cmd="play", beat=0); phase("auto armed, recording")
E.cmd(cmd="stop"); time.sleep(0.1); E.cmd(timeout=10, cmd="record", off=True)
E.cmd(cmd="monitor", tracks=json.dumps([{"id": "mon1", "ch": [0], "mode": "auto", "armed": False}]))
phase("auto not armed, stopped")
r_off = E.cmd(cmd="monitor", tracks="[]"); phase("off"); st_off = E.cmd(cmd="status")
E.cmd(cmd="close"); E.cmd(cmd="quit"); E.p.wait(5)
os.environ.pop("AL_NULL_INPUT_TONE", None)
mo = wav_floats(MREC) if os.path.exists(MREC) else []
def tone(a, b):   # the 1 kHz level (Goertzel, left channel) between seconds a and b
    i0, i1 = int(a * 48000), int(b * 48000); x = mo[2 * i0:2 * i1:2]
    if len(x) < 4800: return -1
    c = 2 * math.cos(2 * math.pi * 1000 / 48000); s0 = s1 = 0.0
    for v in x: s0, s1 = v + c * s0 - s1, s0
    return math.sqrt(max(0.0, s0 * s0 + s1 * s1 - c * s0 * s1)) * 2 / len(x)
lv = {n: round(tone(a, b), 4) for n, a, b in marks}
want = {"none": 0, "in, stopped": 1, "in, playing": 1, "auto armed, stopped": 1, "auto armed, playing": 0, "auto armed, recording": 1, "auto not armed, stopped": 0, "off": 0}
check(r_in.get("ok") and r_in.get("monitoring") == 1 and 0 < r_in.get("latencyMs", 99) < 30, "R3: 'monitor' opens the input and answers the latency (under 30 ms here)", r_in)
check(all((lv.get(n, -1) > 0.15) if w else (0 <= lv.get(n, -1) < 0.01) for n, w in want.items()), "R3: In is heard stopped and playing; Auto is heard armed when stopped or recording, not on playback or unarmed; Off and before: silence", lv)
check(st_in.get("monitor", {}).get("live") is True and st_in.get("monitor", {}).get("under", 9) <= 2 and st_in.get("monitor", {}).get("drop", 9) == 0, "R3: while stopped the engine renders for the listening track, without gaps", st_in.get("monitor"))
check(r_off.get("ok") and st_off.get("inputOn") is False and st_off.get("monitor", {}).get("live") is False, "R3: an empty list ends monitoring and closes the input (nothing records)", {"inputOn": st_off.get("inputOn"), "monitor": st_off.get("monitor")})
bad = [w for ok, w in results if not ok]
print(json.dumps({"checks": len(results), "failed": bad}))
sys.exit(1 if bad else 0)
