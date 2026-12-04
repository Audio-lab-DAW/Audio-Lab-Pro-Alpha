"""task NP 2 (lane V): the Sampler's key and velocity zones with round robin (FT-F24) in 421Brain (scene "npz", setZoneSample).

    python3 tools/native-lab/np_zones_check.py build/alengine build/albus [outdir]

Offline (albus), the zones' own files written next to the scene as the shell writes them (<key>.wav): a note plays the zone that
holds its key at the zone's root pitch, velocity picks the velocity zone, zones sharing a range take turns (in turn; at random never
twice in a row), a built-in zone sounds, Grains mode ignores the zones, no zones = the Sampler as before (bit for bit), no NaN, sane
level, no clicks, and two renders are byte-identical.
"""
import json, math, os, struct, sys, tempfile, subprocess

albus = os.path.abspath(sys.argv[2])
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())
os.makedirs(out, exist_ok=True)
SR, BPM = 48000, 120
results = []
def check(ok, what, extra=None):
    results.append((bool(ok), what))
    print(("ok   " if ok else "FAIL ") + what + ("" if extra is None else "  " + json.dumps(extra)[:400]), flush=True)

def wav_write(path, hz, secs=1.0, amp=0.5):
    n = int(SR * secs); d = struct.pack("<%df" % n, *[amp * math.sin(2 * math.pi * hz * i / SR) for i in range(n)])
    h = b"RIFF" + struct.pack("<I", 36 + len(d)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 3, 1, SR, SR * 4, 4, 32) + b"data" + struct.pack("<I", len(d))
    open(path, "wb").write(h + d)
def wav_floats(path):
    b = open(path, "rb").read(); i = b.index(b"data"); n = int.from_bytes(b[i + 4:i + 8], "little")
    return struct.unpack("<%df" % (n // 4), b[i + 8:i + 8 + n])

for k, hz in (("nbza_1", 220), ("nbzb_2", 660), ("nbzc_3", 300), ("nbzd_4", 500), ("nbze_5", 400)): wav_write(os.path.join(out, k + ".wav"), hz)
n_r = [0]
def render(inst, notes, raw=False):
    n_r[0] += 1; p = os.path.join(out, "z%d.json" % n_r[0]); w = os.path.join(out, "z%d.wav" % n_r[0])
    sc = {"sr": SR, "quantum": 128, "bpm": BPM, "frames": SR * (2 + len(notes) // 2), "master": 1, "masterFx": [],
          "nodes": [{"id": "s", "kind": "midi", "inst": dict({"preset": "sampler"}, **inst), "clips": [{"s": 0, "l": 64, "off": 0, "notes": notes}], "vol": 1, "pan": 0, "fx": []}],
          "inputs": {"@master": [{"from": "s"}]}}
    json.dump(sc, open(p, "w"))
    r = subprocess.run([albus, p, w], capture_output=True, text=True)
    if r.returncode: raise SystemExit("albus failed: " + r.stderr[-800:])
    if raw: return open(w, "rb").read()
    x = wav_floats(w); return list(x[0::2])
def freq(L, beat):   # zero crossings in the note's middle (30 to 200 ms after its start)
    a, b = int((beat * 60 / BPM + .03) * SR), int((beat * 60 / BPM + .2) * SR); x = L[a:b]
    z = sum(1 for i in range(1, len(x)) if (x[i - 1] < 0) != (x[i] < 0))
    return z / 2 / ((b - a) / SR)
def near(f, hz): return abs(f - hz) < hz * .03
notes = lambda ps, v=0.8: [{"p": p, "s": i, "l": 0.5, "v": v} for i, p in enumerate(ps)]
def sane(L, what):
    pk = max(abs(v) for v in L); dmax = max(abs(L[i] - L[i - 1]) for i in range(1, len(L)))
    check(all(math.isfinite(v) for v in L) and 1e-3 < pk < 2 and dmax < .2, what + ": no NaN, not silent, sane level, no clicks", {"peak": pk, "maxStep": dmax})

Z = lambda f, lo=0, hi=127, root=60, vlo=1, vhi=127: {"f": f, "lo": lo, "hi": hi, "root": root, "vlo": vlo, "vhi": vhi}
# 1. key zones: 0..64 the 220 Hz file at root 60, 65..127 the 660 Hz file at root 72
kz = {"npz": [Z("nbza_1", 0, 64, 60), Z("nbzb_2", 65, 127, 72)]}
L = render(kz, notes([60, 72, 62, 76]))
fs = [freq(L, b) for b in range(4)]
check(near(fs[0], 220) and near(fs[1], 660), "a note plays its key zone at the zone's root pitch", fs)
check(near(fs[2], 220 * 2 ** (2 / 12)) and near(fs[3], 660 * 2 ** (4 / 12)), "notes above a root play the zone's sample transposed", fs)
sane(L, "key zones")
# 2. velocity zones
vz = {"npz": [Z("nbzc_3", vlo=1, vhi=64), Z("nbzd_4", vlo=65, vhi=127)]}
L = render(vz, [{"p": 60, "s": 0, "l": .5, "v": .3}, {"p": 60, "s": 1, "l": .5, "v": .9}])
fs = [freq(L, b) for b in range(2)]
check(near(fs[0], 300) and near(fs[1], 500), "velocity picks the velocity zone", fs)
# 3. round robin in turn
rr = {"npz": [Z("nbzc_3"), Z("nbzd_4")]}
L = render(rr, notes([60] * 4))
fs = [freq(L, b) for b in range(4)]
check(near(fs[0], 300) and near(fs[1], 500) and near(fs[2], 300) and near(fs[3], 500), "zones sharing a range take turns (in turn)", fs)
sane(L, "round robin")
# 4. at random: three partners, never the same twice in a row, all of them heard
r3 = {"zrr": "rand", "npz": [Z("nbzc_3"), Z("nbzd_4"), Z("nbze_5")]}
L = render(r3, notes([60] * 12))
fs = [min((300, 500, 400), key=lambda h: abs(freq(L, b) - h)) for b in range(12)]
check(all(fs[i] != fs[i - 1] for i in range(1, 12)) and len(set(fs)) == 3, "at random: never twice in a row, every partner heard", fs)
a, b = render(r3, notes([60] * 12), True), render(r3, notes([60] * 12), True)
check(a == b, "two renders with random round robin are byte-identical")
# 5. a built-in zone, and a zone whose file is missing (silent, not an error)
L = render({"npz": [{"b": "@glass", "lo": 0, "hi": 127, "root": 60, "vlo": 1, "vhi": 127}]}, notes([60, 67]))
sane(L, "a built-in zone ('@glass')")
L = render({"npz": [Z("nbz_missing")]}, notes([60]))
check(max(abs(v) for v in L) < 1e-6, "a zone whose file is missing is silent")
# 6. no zones: the Sampler as before; Grains ignores the zones
base = render({}, notes([60, 64]), True)
check(render({"npz": []}, notes([60, 64]), True) == base, "an empty zone list changes nothing (bit for bit)")
g0, g1 = render({"mode": "grain"}, notes([60, 64]), True), render({"mode": "grain", "npz": kz["npz"]}, notes([60, 64]), True)
check(g0 == g1, "Grains mode ignores the zones (bit for bit)")
check(render(kz, notes([60, 72]), True) != base, "the zones change the sound")
bad = [w for ok, w in results if not ok]
print("np_zones_check: %s %d/%d" % ("PASS" if not bad else "FAIL", len(results) - len(bad), len(results)))
sys.exit(1 if bad else 0)
