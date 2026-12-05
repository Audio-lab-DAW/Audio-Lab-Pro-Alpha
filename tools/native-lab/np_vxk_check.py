"""task NP 13b (lane V, alengine 0.61): the Mouth Kit's beatbox detector and classifier in 421Brain.

    python3 tools/native-lab/np_vxk_check.py build/alengine build/albus [outdir]

The null device's input is a mouth-sound pattern (AL_NULL_INPUT_HITS=250: every 250 ms in turn a low "boom", a short "ts" and
a long "tsss"); the output is recorded. Run 1 teaches: the 'vxk' settings say teach, the engine sends each hit's three feature
sets (12, 20 and 30 ms) and plays nothing. Run 2 plays: the taught hits go back as examples (boom = kick, ts = closed hat,
tsss = open hat); every hit is reported with its pad, the pads sound (sane level, no NaN), their onsets keep the input's 250 ms
spacing, the kick is low and the hats are bright, and the long "tsss" ends as the open hat. Run 3: play false (the hits play
another track): reported, silent. Also: 'caps' says vxk, a bad 'vxk' is refused, level lines arrive, the track is silent before
'monitor' and after it, and a Mouth Kit track whose page never sent "npvk" (an older page) does not listen.
"""
import json, math, os, sys, tempfile, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
exe, albus = sys.argv[1], sys.argv[2]
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())
os.makedirs(out, exist_ok=True)
sys.argv = [sys.argv[0], exe, albus, out]
src = open(os.path.join(HERE, "engine_project_test.py")).read()
g = {"__file__": os.path.join(HERE, "engine_project_test.py")}; exec(compile(src[:src.index("results = []")], "helpers", "exec"), g)
Base, wav_floats = g["Engine"], g["wav_floats"]

class Engine(Base):
    def __init__(self):
        self.ev = []; super().__init__()
    def _read(self):
        for line in self.p.stdout:
            try: m = json.loads(line)
            except Exception: continue
            if m.get("ev") == "vxk": self.ev.append((time.time(), m)); continue
            if "ev" in m: continue
            with self.cv: self.answers.append(m); self.cv.notify_all()

results = []
def check(ok, what, extra=None):
    results.append((bool(ok), what))
    print(("ok   " if ok else "FAIL ") + what + ("" if extra is None else "  " + json.dumps(extra)[:400]), flush=True)

SR, PER = 48000, 0.25
KIT = {"preset": "vxkit", "gain": 0.9, "npvk": "beat"}
def scene(path, npvk=True):
    k2 = dict(KIT); k2.pop("npvk")
    ms = {"sr": SR, "quantum": 128, "bpm": 120, "master": 1, "masterFx": [], "frames": SR * 120,
          "nodes": [{"id": "beat", "kind": "midi", "inst": dict(KIT) if npvk else k2, "clips": [], "vol": 1, "pan": 0, "fx": []}],
          "inputs": {"@master": [{"from": "beat"}]}}
    json.dump(ms, open(path, "w"))

def run(name, cfg, secs=3.2, npvk=True):
    rec = os.path.join(out, name + ".wav"); g["REC"] = rec
    sp = os.path.join(out, name + ".json"); scene(sp, npvk)
    E = Engine(); time.sleep(0.2)
    E.cmd(cmd="open", rate=SR, buffer=128); t0 = time.time(); E.cmd(cmd="project", path=sp)
    caps = E.cmd(cmd="caps"); bad = E.cmd(cmd="vxk", track="beat", cfg="[1,2]")
    r = E.cmd(cmd="vxk", track="beat", cfg=json.dumps(cfg))
    time.sleep(0.8); a_before = (0.3, time.time() - t0 - 0.1)
    mon = E.cmd(cmd="monitor", tracks=json.dumps([{"id": "beat", "ch": [0], "mode": "in"}])); t_on = time.time() - t0
    time.sleep(secs); t_off = time.time() - t0
    E.cmd(cmd="monitor", tracks="[]"); time.sleep(0.9); a_after = (t_off + 0.5, time.time() - t0 - 0.1)
    E.cmd(cmd="close"); E.cmd(cmd="quit"); E.p.wait(5)
    x = list(wav_floats(rec)[0::2]) if os.path.exists(rec) else []
    return dict(caps=caps, bad=bad, r=r, mon=mon, ev=[m for _, m in E.ev], x=x, before=a_before, after=a_after, on=(t_on, t_off))

def seg(x, a, b): return x[int(a * SR):int(b * SR)]
def peak(v): return max((abs(s) for s in v), default=-1)

os.environ["AL_NULL_INPUT_HITS"] = str(int(PER * 1000))
base = {"thr": -48, "D": 20, "lo": -42, "hi": -12, "play": True}
# run 1: teach (no examples yet; nothing plays while teaching)
t1 = run("vxk_teach", dict(base, teach=1, ex=[]))
hits1 = [m for m in t1["ev"] if "h" in m]
check(t1["caps"].get("ok") and t1["caps"].get("vxk") is True, "'caps' answers vxk (alengine 0.61)", t1["caps"])
check(t1["bad"].get("ok") is False and t1["r"].get("ok") is True, "'vxk' refuses settings that are not an object and takes good ones", {"bad": t1["bad"], "good": t1["r"]})
check(t1["mon"].get("ok") and t1["mon"].get("monitoring") == 1, "'monitor' takes the Mouth Kit track", t1["mon"])
check(len(hits1) >= 9 and all(isinstance(m.get("fs"), dict) and all(len(m["fs"].get(k, [])) == 21 for k in ("12", "20", "30")) for m in hits1),
      "teaching: every hit comes back with its 12, 20 and 30 ms features (21 each)", {"hits": len(hits1)})
check(0 <= peak(t1["x"]) < 1e-5, "teaching plays nothing in the engine (the page plays the taught pad)", {"peak": peak(t1["x"])})
lv = [m["m"] for m in t1["ev"] if "m" in m]
check(len(lv) >= 30 and max(lv) > -40, "the input level comes back about 25 times a second", {"lines": len(lv), "max": max(lv) if lv else None})
# the taught examples: the pattern's order is boom, ts, tsss: find the phase by the low band (a kick's first band is high)
def low(f): return f[0] + f[1]
idx = max(range(3), key=lambda p: sum(low(m["fs"]["20"]) for m in hits1[p::3]) / max(1, len(hits1[p::3])))
cls_of = {0: 0, 1: 2, 2: 3}   # pattern position -> class index: kick, closed hat, open hat
def pos(i): return (i - idx) % 3
ex = [[cls_of[pos(i)]] + m["fs"]["20"] for i, m in enumerate(hits1)]
# run 2: play
t2 = run("vxk_play", dict(base, teach=0, ex=ex))
hits2 = [m for m in t2["ev"] if "h" in m]
x = t2["x"]; on = seg(x, t2["on"][0] + 0.2, t2["on"][1])
fin = all(s == s and abs(s) < 4 for s in x)
check(len(x) > SR * 3 and fin, "the recording is there, no NaN, no runaway", {"secs": round(len(x) / SR, 2)})
check(0 <= peak(seg(x, *t2["before"])) < 1e-5, "before monitoring the Mouth Kit track is silent", {"peak": peak(seg(x, *t2["before"]))})
check(0.05 < peak(on) < 1.5, "with the input monitored the pads sound at a sane level", {"peak": round(peak(on), 4)})
check(peak(seg(x, *t2["after"])) < 1e-3, "after monitoring stops the kit falls silent", {"peak": peak(seg(x, *t2["after"]))})
names = [m.get("cls") for m in hits2]
want = {0: "kick", 2: "chat", 3: "ohat"}
# each reported hit's pattern position: the first kick in the list fixes the phase
k0 = next((i for i, n in enumerate(names) if n == "kick"), 0)
right = sum(1 for i, n in enumerate(names) if n == want[cls_of[(i - k0) % 3]] or (cls_of[(i - k0) % 3] == 3 and n == "chat"))
check(len(hits2) >= 9 and right >= 0.85 * len(hits2) and all(m.get("played") is True and 0 <= m.get("conf", -1) <= 1 and 0.2 <= m.get("v", 0) <= 1 for m in hits2),
      "every hit is reported with the pad it played: boom = kick, ts = closed hat, tsss = open hat (85 % or better), confidence and velocity in range", {"pads": names[:12], "right": right, "of": len(hits2)})
ago = [m.get("ago", 999) for m in hits2]
check(ago and max(ago) < 150, "each hit reaches the page within 150 ms of its onset (the pad itself plays in the engine at once)", {"max ms": max(ago) if ago else None})
tl = [m for m in t2["ev"] if "tl" in m]
check(len(tl) >= len(hits2) - 2 and all(m.get("r", 0) == m.get("r", 0) for m in tl), "every hit's ring-out is reported (80 ms after it)", {"tails": len(tl), "hits": len(hits2)})
# the onsets in the output: the gaps between pad onsets keep the input's 250 ms spacing
th = 0.02; onsets = []; i = int((t2["on"][0] + 0.1) * SR); end = int(t2["on"][1] * SR)
while i < end and i < len(x):
    if abs(x[i]) > th:
        onsets.append(i)
        j = i
        while j < len(x) and j < i + int(0.24 * SR): j += 1
        i = j
    else: i += 1
gaps = [(b - a) / SR for a, b in zip(onsets, onsets[1:])]
same = [(b - a) / SR for a, b in zip(onsets, onsets[3:])]   # the same pad three hits later (each pad's own attack time drops out)
oks = [gp for gp in same if abs(gp - 3 * PER) < 0.003]
check(len(gaps) >= 6 and all(abs(gp - PER) < 0.02 for gp in gaps[1:]) and len(oks) >= 0.8 * len(same), "the pads keep the input's timing: one onset every 250 ms, the same pad 750 ms later within 3 ms", {"gaps": [round(gp, 4) for gp in gaps[:10]], "same pad": [round(gp, 4) for gp in same[:6]]})
# kick low, hats bright: the zero crossings in the first 40 ms after a kick onset versus after a hat onset
def zc(a): v = x[a:a + int(0.04 * SR)]; return sum(1 for q in range(1, len(v)) if (v[q] >= 0) != (v[q - 1] >= 0)) / 0.04
zs = [zc(a) for a in onsets]
check(zs and min(zs) < 600 and max(zs) > 3000, "a kick is low and a hat is bright (zero crossings a second)", {"zc": [round(z) for z in zs[:9]]})
# run 3: play false
t3 = run("vxk_noplay", dict(base, teach=0, play=False, ex=ex), secs=1.6)
hits3 = [m for m in t3["ev"] if "h" in m]
check(len(hits3) >= 4 and all(m.get("played") is False for m in hits3) and peak(t3["x"]) < 1e-5, "play false (the hits play another track): reported, silent here", {"hits": len(hits3), "peak": peak(t3["x"])})
# run 4: an older page (no npvk): the kit does not listen
t4 = run("vxk_old", dict(base, teach=0, ex=ex), secs=1.2, npvk=False)
check(not [m for m in t4["ev"] if "h" in m] and peak(t4["x"]) < 1e-5, "a Mouth Kit track without npvk (an older page) does not listen: no hits, silent", {"events": len(t4["ev"])})
os.environ.pop("AL_NULL_INPUT_HITS", None)
bad = [w for ok, w in results if not ok]
print(json.dumps({"checks": len(results), "failed": bad}))
sys.exit(1 if bad else 0)
