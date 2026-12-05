"""task FT-F23n (lane I2): the zones a sliced Sampler sends (one per key, a slice each, One-shot, no loop) play in 421Brain's offline
   renderer as the page plays them: key 36 slice 1, 37 slice 2, ... wrapping round, each at its own pitch, sane level, no NaN.
   python3 tools/feature-lab/ft2/ftF23n_engine_check.py build/albus [outdir]   (not in ci_local; run by hand after an engine change)"""
import json, math, os, struct, sys, tempfile, subprocess
albus = os.path.abspath(sys.argv[1]); out = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else tempfile.mkdtemp()); os.makedirs(out, exist_ok=True)
SR, BPM = 48000, 120; res = []
def check(ok, what, x=None): res.append(bool(ok)); print(("ok   " if ok else "FAIL ") + what + ("" if x is None else "  " + json.dumps(x)[:300]), flush=True)
def wav_write(path, hz, secs=.4, amp=.5):
    n = int(SR * secs); d = struct.pack("<%df" % n, *[amp * math.sin(2 * math.pi * hz * i / SR) * min(1, i / 96, (n - 1 - i) / 288) for i in range(n)])
    open(path, "wb").write(b"RIFF" + struct.pack("<I", 36 + len(d)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 3, 1, SR, SR * 4, 4, 32) + b"data" + struct.pack("<I", len(d)) + d)
def wav_floats(path):
    b = open(path, "rb").read(); i = b.index(b"data"); n = int.from_bytes(b[i + 4:i + 8], "little"); return struct.unpack("<%df" % (n // 4), b[i + 8:i + 8 + n])
HZ = [220, 330, 440, 550]; keys = ["nbsl_%d" % i for i in range(4)]
for k, hz in zip(keys, HZ): wav_write(os.path.join(out, k + ".wav"), hz)
npz = [{"f": keys[((p - 36) % 4)], "lo": p, "hi": p, "root": p, "vlo": 1, "vhi": 127} for p in range(128)]
inst = {"preset": "sampler", "mode": "oneshot", "loop": False, "rev": False, "start": 0, "end": 1, "npz": npz}
ps = [36, 37, 38, 39, 40, 35]
sc = {"sr": SR, "quantum": 128, "bpm": BPM, "frames": SR * 4, "master": 1, "masterFx": [],
      "nodes": [{"id": "s", "kind": "midi", "inst": inst, "clips": [{"s": 0, "l": 64, "off": 0, "notes": [{"p": p, "s": i, "l": .1, "v": .8} for i, p in enumerate(ps)]}], "vol": 1, "pan": 0, "fx": []}],
      "inputs": {"@master": [{"from": "s"}]}}
p = os.path.join(out, "sl.json"); w = os.path.join(out, "sl.wav"); json.dump(sc, open(p, "w"))
r = subprocess.run([albus, p, w], capture_output=True, text=True)
if r.returncode: raise SystemExit("albus failed: " + r.stderr[-800:])
L = list(wav_floats(w)[0::2])
def freq(beat):
    a, b = int((beat * .5 + .03) * SR), int((beat * .5 + .2) * SR); x = L[a:b]
    return sum(1 for i in range(1, len(x)) if (x[i - 1] < 0) != (x[i] < 0)) / 2 / ((b - a) / SR)
fs = [round(freq(b)) for b in range(len(ps))]
want = [HZ[(q - 36) % 4] for q in ps]
check(all(abs(f - h) < h * .03 for f, h in zip(fs, want)), "each key plays its slice at its own pitch, wrapping round (35 = slice 4)", {"got": fs, "want": want})
mid = max(abs(v) for v in L[int(.2 * SR):int(.35 * SR)]); tail = max(abs(v) for v in L[int(.42 * SR):int(.49 * SR)])
check(mid > .05 and tail < 1e-3, "One-shot: a short note plays the whole slice, which ends with its sample (no loop)", {"mid": mid, "tail": tail})
pk = max(abs(v) for v in L); check(all(math.isfinite(v) for v in L) and 1e-3 < pk < 2, "no NaN, sane level", pk)
print("ftF23n_engine_check: %s %d/%d" % ("PASS" if all(res) else "FAIL", sum(res), len(res))); sys.exit(0 if all(res) else 1)
