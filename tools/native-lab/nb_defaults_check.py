"""Task NB defaults (4 Dec, NP 5's two 'NB needs'). Any machine.

    python3 tools/native-lab/nb_defaults_check.py build/alengine build/albus [outdir]

(1) A device given only some of its knobs (a Reverb with only {mix}, a Compressor with unknown keys, a Delay without p) plays
with the page's defaults (native/engine/core/fx_defaults.h, made by make_fx_defaults.js from FXDEF): renders, no NaN, sound.
(2) The export's lead is the alignment target: a track beside an instrument that reports latency comes out at the same frame as
the track alone (before: 20 frames early), and a song whose instruments all report latency (Acid, Psy Bass: 20) starts on time.
"""
import json, math, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp()); os.makedirs(out, exist_ok=True)
src = open(os.path.join(HERE, "np_stems_check.py")).read()
sv = sys.argv[:]; sys.argv = [sv[0], sv[1], sv[2] if len(sv) > 2 else sv[1], out]
g = {"__file__": os.path.join(HERE, "np_stems_check.py"), "__name__": "helpers"}
exec(compile(src[:src.index("frames = int(5 * FPB)")], "helpers", "exec"), g)
sys.argv = sv
check, bounce, render, midi, results = g["check"], g["bounce"], g["render"], g["midi"], g["results"]
SR, BPM, FPB = g["SR"], g["BPM"], g["FPB"]; frames = int(5 * FPB)
def sc(nodes, ins): return {"sr": SR, "quantum": 128, "bpm": BPM, "frames": frames, "master": .8, "masterFx": [], "nodes": nodes, "inputs": {"@master": ins}}
def first(L): return next((i for i, v in enumerate(L) if abs(v) > 1e-6), -1)

for name, fx in (("reverb with only mix", {"type": "reverb", "p": {"mix": 40}}), ("reverb with no knobs", {"type": "reverb", "p": {}}),
                 ("compressor with unknown keys", {"type": "comp", "p": {"th": -20, "ratio": 4}}), ("delay without p", {"type": "delay"})):
    L, R, _ = render("part-" + name.replace(" ", "-"), sc([midi("a", "acid", 45, [fx])], [{"from": "a"}]))
    if L is None: continue
    check(not any(not math.isfinite(v) for v in L + R), name + ": no NaN")
    check(max(abs(v) for v in L + R) > 1e-3, name + ": sound", round(max(abs(v) for v in L + R), 4))

silent = lambda i, p: {"id": i, "kind": "midi", "inst": {"preset": p}, "clips": [], "vol": .7, "pan": 0, "fx": []}
for tr, other in (("analog", "acid"), ("acid", "analog")):   # a plain track beside a latent one, and a latent one beside a plain one
    t = midi("a", tr, 57)
    La, _, _ = bounce("lead-alone-" + tr, sc([t], [{"from": "a"}]))
    Lb, _, _ = bounce("lead-beside-" + tr, sc([t, silent("k", other)], [{"from": "a"}, {"from": "k"}]))
    if La is not None and Lb is not None:
        check(first(La) == first(Lb), tr + " beside " + other + ": same first frame as alone", [first(La), first(Lb)])
        check(max(abs(x - y) for x, y in zip(La, Lb)) < 1e-6, tr + " beside " + other + ": same samples as alone")
Ac, _, _ = bounce("lead-acid", sc([midi("a", "acid", 45)], [{"from": "a"}]))
Ar, _, _ = render("lead-acid-raw", sc([midi("a", "acid", 45)], [{"from": "a"}]))
if Ac is not None and Ar is not None:
    check(first(Ar) - first(Ac) == 20, "an all-latent song: the export cuts the instrument's 20 frames", [first(Ar), first(Ac)])
if g["_E"]:
    try: g["_E"][0].p.kill()
    except Exception: pass
print("nb_defaults_check: %d/%d" % (sum(results), len(results)))
sys.exit(0 if results and all(results) else 1)
