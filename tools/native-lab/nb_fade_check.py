"""Audio clip fades in the native engine (task NB, alengine 0.20). Any machine.

    python3 tools/native-lab/nb_fade_check.py build/albus [outdir]

A clip of a steady level (0.5) with a fade in and a fade out, rendered against the same clip without fades: the ratio
follows the page's curve (straight, and fadeK's bent curves), the middle is untouched, the clip ends at zero, a fade
longer than the clip is clamped, two renders are byte for byte the same, no NaN.
"""
import json, os, struct, subprocess, sys, tempfile

albus = sys.argv[1]
out = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else tempfile.mkdtemp())
os.makedirs(out, exist_ok=True)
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
    return x[0::ch]

src = os.path.join(out, "dc.wav"); n = 3 * SR
d = struct.pack("<%df" % n, *([0.5] * n))
open(src, "wb").write(b"RIFF" + struct.pack("<I", 36 + len(d)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 3, 1, SR, SR * 4, 4, 32) + b"data" + struct.pack("<I", len(d)) + d)

def render(name, clip):
    scene = {"sr": SR, "quantum": 128, "bpm": BPM, "frames": int(3 * SR), "master": 1, "masterFx": [],
             "nodes": [{"id": "a", "kind": "audio", "vol": 1, "pan": 0, "fx": [], "aclips": [dict({"file": src, "at": 1, "off": 0, "dur": 2.0, "gain": 1}, **clip)]}],
             "inputs": {"@master": [{"from": "a"}]}}
    sp = os.path.join(out, name + ".json"); json.dump(scene, open(sp, "w")); w = os.path.join(out, name + ".wav")
    r = subprocess.run([albus, sp, w], capture_output=True, text=True)
    if r.returncode: check(False, name + " renders", r.stderr[-300:]); return None, None
    return wav(w), open(w, "rb").read()

A0 = SR // 2   # beat 1 at 120 bpm = 0.5 s
ref, _ = render("ref", {})
lin, b1 = render("lin", {"fi": 0.4, "fo": 0.5})
_, b2 = render("lin", {"fi": 0.4, "fo": 0.5})
bent, _ = render("bent", {"fi": 0.4, "fo": 0.5, "ki": 4, "ko": 0.25})
over, _ = render("over", {"fi": 9, "fo": 9})
if ref and lin and bent and over:
    R = lambda x, t: x[A0 + int(t * SR)] / ref[A0 + int(t * SR)]
    check(abs(ref[A0 + SR]) > 0.1, "the clip sounds", ref[A0 + SR])
    check(abs(lin[A0]) < 1e-6 and abs(R(lin, 0.2) - 0.5) < 0.01 and abs(R(lin, 0.1) - 0.25) < 0.01, "fade in: from zero, straight (half way = half)", [lin[A0], R(lin, 0.1), R(lin, 0.2)])
    check(abs(R(lin, 1.0) - 1) < 1e-6, "the middle is untouched", R(lin, 1.0))
    check(abs(R(lin, 1.75) - 0.5) < 0.01 and abs(lin[A0 + 2 * SR - 1]) < 0.001, "fade out: straight, down to zero at the clip's end", [R(lin, 1.75), lin[A0 + 2 * SR - 1]])
    check(abs(R(bent, 0.2) - 0.5 ** 4) < 0.01 and abs(R(bent, 1.75) - 0.5 ** 0.25) < 0.01, "the bent curves follow the page's fadeK (x^k)", [R(bent, 0.2), R(bent, 1.75)])
    check(all(v == v and abs(v) <= 0.5001 for v in over[::5]) and abs(R(over, 1.0) - 0.5) < 0.01, "fades longer than the clip are clamped to it, no runaway level", R(over, 1.0))
    check(b1 == b2, "two renders are byte for byte the same")
print("%d/%d" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
