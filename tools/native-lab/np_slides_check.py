"""Task NP 3 (lane V): per-note slides and pressure (FT-F14a, note.nex) in 421Brain. Any machine.

    python3 tools/native-lab/np_slides_check.py build/alengine build/albus [outdir]

A held A2 (110 Hz) on Analog, Acid and Psy Bass with a slide up an octave: the pitch climbs (half way about 6 semitones up);
a pressure swell in starts quiet and ends loud; a plain note under a sliding one keeps its pitch (the two render alone add up
to the pair, so the slide moves its own note only); an empty nex and a slide in a clip with its own bend lane sound bit for
bit like the plain note; six overlapping sliding notes render; no NaN, no runaway level, not silent, no click; two renders
are byte for byte the same.
"""
import json, math, os, struct, subprocess, sys, tempfile

albus = sys.argv[2] if len(sys.argv) > 2 else sys.argv[1]
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())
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

def pitch(x, c):   # Hz by normalised autocorrelation over 30 ms from sample c (60 to 400 Hz)
    w = int(.03 * SR); a0, a1 = int(SR / 400), int(SR / 60)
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

def rms(x, a, b):
    s = x[int(a):int(b)]
    return math.sqrt(sum(v * v for v in s) / max(1, len(s)))

def render(name, inst, clips, beats=6):
    scene = {"sr": SR, "quantum": 128, "bpm": BPM, "frames": int(beats * FPB), "master": .8, "masterFx": [],
             "nodes": [{"id": "t", "kind": "midi", "inst": inst, "clips": clips, "vol": .8, "pan": 0, "fx": []}],
             "inputs": {"@master": [{"from": "t"}]}}
    sp = os.path.join(out, name + ".json"); json.dump(scene, open(sp, "w"))
    w = os.path.join(out, name + ".wav")
    r = subprocess.run([albus, sp, w], capture_output=True, text=True)
    if r.returncode: check(False, name + ": renders", (r.stderr or r.stdout)[-300:]); return None, None
    return wav(w), open(w, "rb").read()

def note(p, s, l, nex=None):
    n = {"p": p, "s": s, "l": l, "v": .8}
    if nex is not None: n["nex"] = nex
    return n

UP12 = {"ps": [[0, 0], [1, 12]], "sk": "up", "sa": 12}
SWELL = {"pp": [[0, 0], [1, 1]], "pk": "in", "pd": 1}
setups = {"analog": {"preset": "analog"}, "acid": {"preset": "acid", "res": 0, "env": 0, "cut": 3000},
          "psyb": {"preset": "psyb", "gt": 95, "as": .9, "fe": 0, "cut": 2500, "sub": 0}}
for name, inst in setups.items():
    plain, pb = render(name + "-plain", inst, [{"s": 0, "l": 4, "off": 0, "notes": [note(45, 0, 4)]}])
    if plain is None: continue
    sl, sb = render(name + "-slide", inst, [{"s": 0, "l": 4, "off": 0, "notes": [note(45, 0, 4, UP12)]}])
    if sl is None: continue
    f0, fm = pitch(sl, int(.1 * FPB)), pitch(sl, int(2 * FPB))
    st = 12 * math.log2(fm / f0)
    check(abs(st - 6) < .6, name + ": the slide climbs (half way about 6 semitones up)", {"start": round(f0, 2), "middle": round(fm, 2), "st": round(st, 2)})
    check(abs(pitch(plain, int(2 * FPB)) / 110 - 1) < .01, name + ": the plain note stays at 110 Hz")
    check(all(v == v and abs(v) < 4 for v in sl) and rms(sl, 0, 4 * FPB) > 1e-3, name + ": no NaN, not silent, sane level", {"rms": round(rms(sl, 0, 4 * FPB), 4)})
    dp = max(abs(plain[i] - plain[i - 1]) for i in range(1, int(4 * FPB)))
    ds = max(abs(sl[i] - sl[i - 1]) for i in range(1, int(4 * FPB)))
    check(ds < dp * 2.2 + 1e-3, name + ": no click (largest step like the plain note's)", {"plain": round(dp, 4), "slide": round(ds, 4)})
    _, sb2 = render(name + "-slide2", inst, [{"s": 0, "l": 4, "off": 0, "notes": [note(45, 0, 4, UP12)]}])
    check(sb[44:] == sb2[44:], name + ": two renders are byte for byte the same")
    _, eb = render(name + "-empty", inst, [{"s": 0, "l": 4, "off": 0, "notes": [note(45, 0, 4, {})]}])
    check(eb is not None and eb[44:] == pb[44:], name + ": an empty nex sounds bit for bit like the plain note")
    if name == "analog":
        sw, _ = render(name + "-swell", inst, [{"s": 0, "l": 4, "off": 0, "notes": [note(45, 0, 4, SWELL)]}])
        a, z = rms(sw, .1 * FPB, .6 * FPB), rms(sw, 3.2 * FPB, 3.9 * FPB)
        check(z > .02 and a < z * .35, name + ": a pressure swell in starts quiet and ends loud", {"start": round(a, 4), "end": round(z, 4)})
        own, ob = render(name + "-own", inst, [{"s": 0, "l": 4, "off": 0, "notes": [note(45, 0, 4, UP12)], "cc": {"1": [{"b": 0, "v": 0}]}}])
        ref, rb = render(name + "-ownref", inst, [{"s": 0, "l": 4, "off": 0, "notes": [note(45, 0, 4)], "cc": {"1": [{"b": 0, "v": 0}]}}])
        check(ob is not None and ob[44:] == rb[44:], name + ": a clip with its own mod wheel lane ignores the slide (as the page)")
        both, _ = render(name + "-both", inst, [{"s": 0, "l": 4, "off": 0, "notes": [note(57, 0, 4), note(45, 0, 4, UP12)]}])
        hi, _ = render(name + "-hi", inst, [{"s": 0, "l": 4, "off": 0, "notes": [note(57, 0, 4)]}])
        d = max(abs(both[i] - hi[i] - sl[i]) for i in range(len(both)))
        check(d < 1e-4, name + ": a plain note under a sliding one is untouched (the two alone add up to the pair)", {"diff": d})
        many, _ = render(name + "-six", inst, [{"s": 0, "l": 4, "off": 0, "notes": [note(45 + k, k * .2, 3, UP12) for k in range(6)]}])
        check(many is not None and all(v == v and abs(v) < 8 for v in many) and rms(many, 0, 3 * FPB) > 1e-3, name + ": six overlapping slides render (4 lanes, then shared)")

print("%s: %d of %d" % ("PASS" if all(results) else "FAIL", sum(results), len(results)))
sys.exit(0 if all(results) else 1)
