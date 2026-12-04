"""Task NP 6 (lane V): Bounce with a tap point and Freeze rendered by 421Brain. Any machine with node.

    python3 tools/native-lab/np_bounce_check.py build/alengine build/albus [outdir]

The page's own track cut (npBxTrack in tools/feature-lab/np/np6_block.js, run here by node) gives the devices, fader and pan
for each tap point (before effects, after effects, after one device, after the fader) of an Acid track with a Compressor and
a Delay; each becomes a one-track scene (master at 1, no master devices) bounced by the engine's 'bounce' as the app does.
Checks: each renders, not silent, no NaN, sane level, no click; the taps change the sound (before != after a device != after
effects; after the fader = after effects times the fader's level on the left at pan 0); the clip moved to beat 0 and bounced
from 0 equals the same clip at beat 8 bounced from 8, bit for bit; byte-identical twice.
"""
import json, math, os, struct, subprocess, sys, tempfile

out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())
os.makedirs(out, exist_ok=True)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BLOCK = os.path.join(ROOT, "tools", "feature-lab", "np", "np6_block.js")
SR, BPM = 48000, 120

results = []
def check(ok, what, extra=None):
    results.append(bool(ok))
    print(("ok   " if ok else "FAIL ") + what + ("" if extra is None else "  " + json.dumps(extra)[:300]), flush=True)

def wav(path):
    b = open(path, "rb").read(); i = 12; ch = 2; data = b""
    while i < len(b):
        cid, n = b[i:i + 4], struct.unpack("<I", b[i + 4:i + 8])[0]
        if cid == b"fmt ": ch = struct.unpack("<H", b[i + 10:i + 12])[0]
        if cid == b"data": data = b[i + 8:i + 8 + n]
        i += 8 + n + (n & 1)
    x = struct.unpack("<%df" % (len(data) // 4), data)
    return x[0::ch], x[1::ch]

_E = []
def bounce(name, scene, frm=0, to=4, tail=1.0):   # the app's path: alengine 'bounce' (cuts the delay compensation's lead)
    if not _E:
        here = os.path.dirname(os.path.abspath(__file__)); sv = sys.argv[:]
        sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else sys.argv[1], out]
        src = open(os.path.join(here, "engine_project_test.py")).read()
        g = {"__file__": os.path.join(here, "engine_project_test.py")}; exec(compile(src[:src.index("results = []")], "helpers", "exec"), g)
        sys.argv = sv; E = g["Engine"](); E.cmd(cmd="open", rate=SR, buffer=128); _E.append(E)
    sp = os.path.join(out, name + ".json"); json.dump(scene, open(sp, "w")); w = os.path.join(out, name + ".wav")
    r = _E[0].cmd(timeout=120, cmd="bounce", scene=sp, out=w, **{"from": frm}, to=to, tail=tail, rate=SR)
    if not r.get("ok"): check(False, name + ": renders", r); return None, None, None
    L, R = wav(w); return L, R, open(w, "rb").read()

def cut(track, clip, tap):
    js = ("const fs=require('fs');const src=fs.readFileSync(process.argv[1],'utf8');"
          "const m=src.match(/function npBxTrack[\\s\\S]*?mute:false,solo:false\\}\\)\\}/);if(!m)throw new Error('npBxTrack not found');"
          "const MIDIFX=new Set(['chord','arp']),ftF27G=()=>1;const npBxTrack=eval('('+m[0]+')');"
          "const a=JSON.parse(fs.readFileSync(0,'utf8'));process.stdout.write(JSON.stringify(npBxTrack(a.t,a.c,a.tap)))")
    r = subprocess.run(["node", "-e", js, BLOCK], input=json.dumps({"t": track, "c": clip, "tap": tap}), capture_output=True, text=True)
    if r.returncode: check(False, "npBxTrack runs in node", r.stderr[-300:]); return None
    return json.loads(r.stdout)

def peak(x): return max((abs(v) for v in x), default=0)
def rms(x): return math.sqrt(sum(v * v for v in x) / max(1, len(x)))
def nan(x): return any(not math.isfinite(v) for v in x)
def jump(x):
    d = [abs(x[i] - x[i - 1]) for i in range(1, len(x))]
    if not d: return 0
    s = sorted(d); return s[-1] / max(1e-9, s[int(len(s) * .999)])
def diff(a, b): return max((abs(x - y) for x, y in zip(a, b)), default=0)

notes = [{"p": 45 + k % 3 * 5, "s": k * .5, "l": .45, "v": .8} for k in range(8)]
track = {"id": "a", "vol": .5, "pan": 0, "inst": {"preset": "acid"}, "fx": [
    {"id": "c1", "type": "comp", "on": True, "p": {"threshold": -24, "ratio": 4, "attack": 10, "release": 120, "makeup": 0}},
    {"id": "d1", "type": "delay", "on": True, "p": {"time": .25, "feedback": 40, "mix": 35}}]}
clip = {"start": 8, "len": 4, "off": 0, "notes": notes}

def scene_of(x, at=0):
    n = {"id": x["id"], "kind": "midi", "inst": x["inst"], "vol": x["vol"], "pan": x["pan"],
         "fx": [{"type": f["type"], "id": f["id"], "p": f["p"]} for f in x["fx"]],
         "clips": [{"s": at, "l": 4, "off": 0, "notes": notes}]}
    return {"sr": SR, "quantum": 128, "bpm": BPM, "master": 1, "masterFx": [], "nodes": [n], "inputs": {"@master": [{"from": x["id"]}]}}

W = {}
for tap in ("in", "d:c1", "fx", "fader"):
    x = cut(track, clip, tap)
    if not x: continue
    check(x["clips"][0]["start"] == 0 and x["clips"][0]["mute"] is False, tap + ": the clip at beat 0")
    L, R, by = bounce("tap-" + tap.replace(":", "-"), scene_of(x))
    if L is None: continue
    W[tap] = (L, R, by)
    check(not nan(L) and not nan(R), tap + ": no NaN")
    check(rms(L + R) > 1e-3, tap + ": not silent", round(rms(L + R), 5))
    check(peak(L + R) < 4, tap + ": sane level", round(peak(L + R), 3))
    check(jump(L) < 40, tap + ": no click", round(jump(L), 1))
if len(W) == 4:
    check(diff(W["in"][0], W["d:c1"][0]) > 1e-3, "after the Compressor differs from before effects")
    check(diff(W["d:c1"][0], W["fx"][0]) > 1e-3, "after effects (the Delay too) differs from after the Compressor")
    F, E = W["fader"][0], W["fx"][0]; k = sum(f * e for f, e in zip(F, E)) / max(1e-12, sum(e * e for e in E))
    g = max((abs(f - k * e) for f, e in zip(F, E)), default=1)
    check(.25 < k < .6 and g < 1e-4 * max(1e-9, peak(E)) + 1e-6, "after the fader = after effects at the fader's level (0.5, the pan law at the centre)", [round(k, 4), g])
    x = cut(track, clip, "fx")
    L8, R8, _ = bounce("at-8", scene_of(x, 8), 8, 12)
    if L8 is not None:
        check(list(L8) == list(W["fx"][0]) and list(R8) == list(W["fx"][1]), "the clip moved to beat 0 = the same clip bounced from beat 8, bit for bit")
    _, _, b2 = bounce("tap-fx-2", scene_of(x))
    check(b2 == W["fx"][2], "byte-identical twice")

if _E:
    try: _E[0].p.kill()
    except Exception: pass
print("np_bounce_check: %d/%d" % (sum(results), len(results)))
sys.exit(0 if results and all(results) else 1)
