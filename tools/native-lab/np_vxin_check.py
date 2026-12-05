"""task NP 13 (lane V, alengine 0.57): the Sing Synth's microphone in 421Brain. The engine hands a monitored instrument track's
input to an instrument that listens (the Sing Synth 'vxsyn'); its own tracker (the app's al-vxs YIN) plays the voice.

    python3 tools/native-lab/np_vxin_check.py build/alengine build/albus [outdir]

The null device's input is a 220 Hz sine (AL_NULL_INPUT_TONE, -12 dBFS); its output is recorded (REC). Checks: 'caps' says
instIn; before monitoring the Sing Synth track is silent; with 'monitor' In it plays (not silent, no NaN, a sane level, its
fundamental at the sung 220 Hz = A3, which is in A minor); an audio track monitored beside it still hears the raw input; after
an empty 'monitor' list the synth falls silent; a Sing Synth track that is not monitored stays silent the whole time; no
click when the voice starts (no sample step at the onset bigger than in the held voice).
"""
import json, math, os, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
exe, albus = sys.argv[1], sys.argv[2]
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

SR = 48000
VX = {"preset": "vxsyn", "ks": "minor", "kr": 9, "rt": 0, "lat": "fast", "w1": "saw", "cut": 3000, "rev": 0, "dly": 0}
def scene(path):
    ms = {"sr": SR, "quantum": 128, "bpm": 120, "master": 1, "masterFx": [], "frames": SR * 120,
          "nodes": [{"id": "sing", "kind": "midi", "inst": dict(VX), "clips": [], "vol": 1, "pan": 0, "fx": []},
                    {"id": "quiet", "kind": "midi", "inst": dict(VX), "clips": [], "vol": 1, "pan": 0, "fx": []},
                    {"id": "mic", "kind": "audio", "vol": 1, "pan": 0, "fx": []}],
          "inputs": {"@master": [{"from": "sing"}, {"from": "quiet"}, {"from": "mic"}]}}
    json.dump(ms, open(path, "w"))

def run(tracks_in, name):
    """one engine run: silence, then 'monitor' with tracks_in, then off; the recorded output and the phase marks"""
    rec = os.path.join(out, name + ".wav"); g["REC"] = rec
    sp = os.path.join(out, name + ".json"); scene(sp)
    E = Engine(); time.sleep(0.2)
    E.cmd(cmd="open", rate=SR, buffer=128); t0 = time.time(); E.cmd(cmd="project", path=sp)
    caps = E.cmd(cmd="caps")
    marks = {}
    def phase(n, secs=1.4):
        a = time.time() - t0; time.sleep(secs); marks[n] = (a + 0.4, time.time() - t0 - 0.15)
    phase("before")
    r_in = E.cmd(cmd="monitor", tracks=json.dumps(tracks_in)); t_on = time.time() - t0
    phase("on")
    r_off = E.cmd(cmd="monitor", tracks="[]")
    time.sleep(0.4); phase("after", 1.0)
    E.cmd(cmd="close"); E.cmd(cmd="quit"); E.p.wait(5)
    x = wav_floats(rec) if os.path.exists(rec) else []
    return caps, r_in, r_off, marks, list(x[0::2]), t_on

def seg(x, a, b): return x[int(a * SR):int(b * SR)]
def peak(v): return max((abs(s) for s in v), default=-1)
def goertzel(v, hz):
    if len(v) < 4800: return -1
    c = 2 * math.cos(2 * math.pi * hz / SR); s0 = s1 = 0.0
    for s in v: s0, s1 = s + c * s0 - s1, s0
    return math.sqrt(max(0.0, s0 * s0 + s1 * s1 - c * s0 * s1)) * 2 / len(v)

os.environ["AL_NULL_INPUT_TONE"] = "220"
# run 1: the Sing Synth alone listens ('quiet' and 'mic' are not monitored)
caps, r_in, r_off, mk, x, t_on = run([{"id": "sing", "ch": [0], "mode": "in"}], "vxin1")
# run 2: the same, with the audio track 'mic' monitored beside it (the raw input is heard there; the synth adds its sound)
_, r_in2, _, mk2, x2, _ = run([{"id": "sing", "ch": [0], "mode": "in"}, {"id": "mic", "ch": [0], "mode": "in"}], "vxin2")
# run 3: only the audio track: the Sing Synth tracks are not monitored and stay silent (only the raw 220 Hz sine)
_, _, _, mk3, x3, _ = run([{"id": "mic", "ch": [0], "mode": "in"}], "vxin3")
os.environ.pop("AL_NULL_INPUT_TONE", None)

check(caps.get("ok") and caps.get("instIn") is True, "'caps' answers instIn (alengine 0.57)", caps)
check(r_in.get("ok") and r_in.get("monitoring") == 1, "'monitor' takes the instrument track", r_in)
b, on, af = seg(x, *mk["before"]), seg(x, *mk["on"]), seg(x, *mk["after"])
fin = all(s == s and abs(s) < 4 for s in x)
check(len(x) > SR * 3 and fin, "the recording is there, no NaN, no runaway", {"secs": round(len(x) / SR, 2)})
check(0 <= peak(b) < 1e-5, "before monitoring the Sing Synth track is silent", {"peak": peak(b)})
pk = peak(on)
check(0.02 < pk < 1.5, "with the input monitored the Sing Synth plays at a sane level", {"peak": round(pk, 4)})
f220, f233, f208 = goertzel(on, 220), goertzel(on, 233.08), goertzel(on, 207.65)
check(f220 > 0.005 and f220 > 4 * max(f233, f208), "it plays the sung pitch (A3 = 220 Hz, in A minor), not a semitone off", {"220": round(f220, 4), "233": round(f233, 4), "208": round(f208, 4)})
check(0 <= peak(af) < 1e-3, "after monitoring stops the synth falls silent", {"peak": peak(af)})
# the onset: find where it starts sounding; the first 20 ms stay at or below the level later on (no click)
st = next((i for i, s in enumerate(x) if abs(s) > 1e-3 and i > int(t_on * SR) - SR), -1)
def jump(v): return max((abs(v[i] - v[i - 1]) for i in range(1, len(v))), default=-1)
head = jump(x[max(0, st - 64):st + int(.02 * SR)]) if st >= 0 else -1; later = jump(on)
check(st >= 0 and 0 < head <= later * 1.5, "the voice starts without a click (no step at the onset bigger than in the held voice)", {"onset step": round(head, 4), "held step": round(later, 4)})
on2, on3 = seg(x2, *mk2["on"]), seg(x3, *mk3["on"])
raw3 = goertzel(on3, 220); saw2 = goertzel(on2, 440)   # the synth's saw has a 2nd harmonic; the raw sine has none
check(r_in2.get("ok") and r_in2.get("monitoring") == 2 and goertzel(on2, 220) > 0.02 and saw2 > 0.002, "beside a monitored audio track both are heard (the raw input and the synth's overtones)", {"220 both": round(goertzel(on2, 220), 4), "220 raw": round(raw3, 4), "440 both": round(saw2, 4)})
check(abs(raw3 - 0.25) < 0.03 and goertzel(on3, 440) < 0.002, "an unmonitored Sing Synth track stays silent (only the raw input is heard)", {"220": round(raw3, 4), "440": round(goertzel(on3, 440), 4)})
bad = [w for ok, w in results if not ok]
print(json.dumps({"checks": len(results), "failed": bad}))
sys.exit(1 if bad else 0)
