"""Pitch bend and the mod wheel from a clip's lanes in the native engine (task NB, alengine 0.19). Any machine.

    python3 tools/native-lab/nb_bend_check.py build/albus [outdir]

A held A2 (110 Hz) on Analog, Acid and Psy Bass: the clip's pitch bend lane goes from the middle to the top at beat 2,
so the second half sounds 2 semitones higher; a second clip's mod wheel lane at the top makes a vibrato; after the
clip's end the bend is back in the middle (a later note sounds at its own pitch); two renders are the same.
"""
import json, math, os, struct, subprocess, sys, tempfile

albus = sys.argv[1]
out = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else tempfile.mkdtemp())
os.makedirs(out, exist_ok=True)
SR, BPM = 48000, 120
FPB = SR * 60 / BPM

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
    return x[0::ch]

def pitch(x, c):   # Hz by normalised autocorrelation over 40 ms from sample c (60 to 300 Hz)
    w = int(.04 * SR); a0, a1 = int(SR / 300), int(SR / 60)
    seg = x[c:c + w + a1 + 2]
    sc = {}
    for l in range(a0, a1 + 2):
        s = e = 1e-12
        for i in range(0, w, 2): s += seg[i] * seg[i + l]; e += seg[i + l] * seg[i + l]
        sc[l] = s / math.sqrt(e)
    bl = max(range(a0 + 1, a1 + 1), key=lambda l: sc[l])
    y0, y1, y2 = sc[bl - 1], sc[bl], sc[bl + 1]; den = y0 - 2 * y1 + y2
    d = .5 * (y0 - y2) / den if abs(den) > 1e-12 else 0
    return SR / (bl + d)

setups = {"analog": {"preset": "analog"}, "acid": {"preset": "acid", "res": 0, "env": 0, "cut": 3000},
          "psyb": {"preset": "psyb", "gt": 95, "as": .9, "fe": 0, "cut": 2500, "sub": 0}}
for name, inst in setups.items():
    clips = [{"s": 0, "l": 4, "off": 0, "notes": [{"p": 45, "s": 0, "l": 4, "v": .8}],
              "cc": {"pb": [{"b": 0, "v": .5}, {"b": 2, "v": 1}]}},
             {"s": 4, "l": 4, "off": 0, "notes": [{"p": 45, "s": 0, "l": 4, "v": .8}], "cc": {"1": [{"b": 0, "v": 1}]}},
             {"s": 8, "l": 2, "off": 0, "notes": [{"p": 45, "s": 0, "l": 2, "v": .8}]}]
    scene = {"sr": SR, "quantum": 128, "bpm": BPM, "frames": int(10.5 * FPB), "master": .8, "masterFx": [],
             "nodes": [{"id": "t", "kind": "midi", "inst": inst, "clips": clips, "vol": .8, "pan": 0, "fx": []}],
             "inputs": {"@master": [{"from": "t"}]}}
    sp = os.path.join(out, name + ".json"); json.dump(scene, open(sp, "w"))
    w1, w2 = os.path.join(out, name + "1.wav"), os.path.join(out, name + "2.wav")
    r1 = subprocess.run([albus, sp, w1], capture_output=True, text=True); r2 = subprocess.run([albus, sp, w2], capture_output=True, text=True)
    if r1.returncode or r2.returncode: check(False, name + ": renders", (r1.stderr + r2.stderr)[-300:]); continue
    x = wav(w1)
    f0, f1 = pitch(x, int(1.2 * FPB)), pitch(x, int(3.0 * FPB))
    want = 2 ** (2 / 12)
    check(abs(f1 / f0 / want - 1) < .01, name + ": the bend lane's top lands 2 semitones up", {"before": round(f0, 2), "after": round(f1, 2), "ratio": round(f1 / f0, 4)})
    v = [pitch(x, int(4.6 * FPB) + k * int(.03 * SR)) for k in range(14)]
    check(max(v) / min(v) > 1.015, name + ": the mod wheel lane makes a vibrato", {"lo": round(min(v), 2), "hi": round(max(v), 2)})
    f2 = pitch(x, int(8.6 * FPB))
    check(abs(f2 / 110 - 1) < .01, name + ": after the clips the bend and vibrato are gone", {"hz": round(f2, 2)})
    check(all(s == s and abs(s) < 4 for s in x), name + ": no NaN, no runaway level")
    check(open(w1, "rb").read() == open(w2, "rb").read(), name + ": two renders are byte for byte the same")

print("%s: %d of %d" % ("PASS" if all(results) else "FAIL", sum(results), len(results)))
sys.exit(0 if all(results) else 1)
