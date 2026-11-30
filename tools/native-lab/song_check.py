#!/usr/bin/env python3
"""song_check (task NB): a small song made only of the native instruments (task NB2) and native devices, rendered by
albus; 'does it work' checks only (N5): every track makes sound, nothing is NaN or past full scale, the oversampled
instruments are delay compensated (their kicks line up with the Kick track), and two renders are byte-identical.
  python3 tools/native-lab/song_check.py build/albus [outdir]
"""
import json, os, struct, subprocess, sys, math

ALBUS = sys.argv[1] if len(sys.argv) > 1 else 'build/albus'
OUT = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else 'out/song')   # task NB: absolute, songs name their clips by full path
os.makedirs(OUT, exist_ok=True)
BPM, BARS, SR = 145, 4, 48000
beats = BARS * 4

def clip(notes): return [{"s": 0, "l": beats, "off": 0, "notes": notes}]
kick = [{"p": 36, "s": b, "l": 0.25, "v": 1} for b in range(beats)]
bass = [{"p": 40 + (7 if (i // 3) % 4 == 3 else 0), "s": b + o, "l": 0.2, "v": 0.85}
        for i, (b, o) in enumerate((b, o) for b in range(beats) for o in (0.25, 0.5, 0.75))]
acid_line = [40, 52, 43, 40, 47, 40, 45, 52]
acid = [{"p": acid_line[i % 8] + 12, "s": i * 0.5, "l": 0.3 if i % 5 else 0.6, "v": 0.95 if i % 3 == 0 else 0.7} for i in range(beats * 2)]
drums = [{"p": 42, "s": b + 0.5, "l": 0.1, "v": 0.6} for b in range(beats)] + [{"p": 38, "s": b, "l": 0.2, "v": 0.8} for b in range(1, beats, 2)]
pad = [{"p": p, "s": bar * 4, "l": 4, "v": 0.6} for bar in range(BARS) for p in ((57, 60, 64) if bar % 2 == 0 else (55, 59, 62))]

def node(i, preset, notes, vol, fx=None, pan=0):
    return {"id": i, "kind": "midi", "inst": {"preset": preset}, "clips": clip(notes), "vol": vol, "pan": pan, "fx": fx or []}

def scene(solo=None):
    # the effects written fresh on the toolkit (29 Nov): the bass ducks under the kick, an echo on the acid, the pad
    # filtered, the drums through the Utility
    duck = [{"type": "duck", "p": {"src": "kick", "amt": 60, "th": -30, "at": 1, "hd": 20, "rl": 120, "fo": "low", "ff": 120}}]
    nodes = [node("kick", "kick", kick, 0.9), node("bass", "psyb", bass, 0.55, fx=duck if not solo else None),
             node("acid", "acid", acid, 0.35, pan=0.2, fx=[{"type": "delay", "p": {"sync": "1/8", "feedback": 35, "mix": 20, "lowcut": 200, "highcut": 6000}}]),
             node("drums", "drums", drums, 0.5, pan=-0.15, fx=[{"type": "util", "p": {"gain": -1, "width": 120}}]),
             node("pad", "pad", pad, 0.25, fx=[{"type": "filter", "p": {"freq": 3000, "q": 2}}])]
    if solo: nodes = [n for n in nodes if n["id"] == solo]
    return {"sr": SR, "quantum": 128, "bpm": BPM, "frames": int((beats * 60 / BPM + 1.5) * SR), "master": 0.8,
            "masterFx": [{"type": "limit", "p": {}}], "nodes": nodes,
            "inputs": {"@master": [{"from": n["id"]} for n in nodes]}}

def render(sc, name):
    p = os.path.join(OUT, name + '.json'); w = os.path.join(OUT, name + '.wav')
    json.dump(sc, open(p, 'w'))
    r = subprocess.run([ALBUS, p, w], capture_output=True, text=True)
    if r.returncode: raise SystemExit('albus failed: ' + r.stderr)
    return w, json.loads(r.stdout)

def samples(w):
    d = open(w, 'rb').read(); i = 12; fmt = None
    while i < len(d):
        cid, sz = d[i:i + 4], struct.unpack('<I', d[i + 4:i + 8])[0]
        if cid == b'fmt ': fmt = struct.unpack('<HHIIHH', d[i + 8:i + 24])
        if cid == b'data':
            body = d[i + 8:i + 8 + sz]
            if fmt[0] == 3: return list(struct.unpack('<%df' % (len(body) // 4), body))
            return [x / 32768 for x in struct.unpack('<%dh' % (len(body) // 2), body)]
        i += 8 + sz + (sz & 1)
    return []

checks = []
def check(name, ok, value): checks.append({"check": name, "ok": bool(ok), "value": value})

w, info = render(scene(), 'song')
x = samples(w)
peak = max(abs(v) for v in x); fin = all(math.isfinite(v) for v in x)
rms = math.sqrt(sum(v * v for v in x) / len(x))
check("song_finite", fin, fin); check("song_peak_below_full_scale", peak <= 1.0, peak); check("song_loud_enough_rms", rms > 0.03, rms)
check("song_faster_than_real_time", info["timesRealTime"] > 2, info["timesRealTime"])
w2, _ = render(scene(), 'song_again')
check("song_two_renders_byte_identical", open(w, 'rb').read() == open(w2, 'rb').read(), True)
onset = {}
for t in ("kick", "bass", "acid", "drums", "pad"):
    wt, _ = render(scene(t), 'solo_' + t); y = samples(wt)
    r = math.sqrt(sum(v * v for v in y) / len(y)); check("track_%s_sounds_rms" % t, r > 0.005, r)
    th = 0.02 * max(abs(v) for v in y); first = next(i for i, v in enumerate(y) if abs(v) > th) // 2
    onset[t] = first
# delay compensation: with Psy Bass and Acid (20 frames late) in the song, the Kick's first sound comes 20 frames later
# than when the kick plays alone (it is held back to them)
k_alone = onset["kick"]
y = samples(w); th = 0.02; first = next(i for i, v in enumerate(y) if abs(v) > th) // 2
check("pdc_kick_held_back_frames", 15 <= first - k_alone <= 40, first - k_alone)
ok = all(c["ok"] for c in checks)
print(json.dumps({"tool": "song_check", "ok": ok, "checks": checks}, indent=1))
sys.exit(0 if ok else 1)
