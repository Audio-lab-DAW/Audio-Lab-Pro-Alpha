"""Task NP 15 (lane V): Reference A/B (FT-F25) in 421Brain. Any machine; the engine on its null device.

    python3 tools/native-lab/np_refab_check.py build/alengine build/albus [outdir]

The page's npRfScene (tools/feature-lab/np/np15_block.js, run by node) sets the playback scene's master to 0 while the reference is
heard, and leaves it for an export; the master value it gives goes to the playing engine by the live knob path ('params', as the
page's nbKnobs). A 220 Hz tone plays live: mix, reference (master 0), mix again. Checks: the page's function (reference heard -> 0,
mix -> the project's value, export -> untouched); renders, no NaN, not silent, sane level; silent while the reference is heard (the
feature changes the sound); back to the same level; no click at either switch (the engine glides over one quantum); no reload.
"""
import json, math, os, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
exe, albus = sys.argv[1], sys.argv[2]
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())
os.makedirs(out, exist_ok=True)
REC = os.path.join(out, "rec.wav")
sys.argv = [sys.argv[0], exe, albus, out]
src = open(os.path.join(HERE, "engine_project_test.py")).read()
g = {"__file__": os.path.join(HERE, "engine_project_test.py")}; exec(compile(src[:src.index("results = []")], "helpers", "exec"), g)
Engine, wav_floats = g["Engine"], g["wav_floats"]
SR = 48000

results = []
def check(ok, what, extra=None):
    results.append(bool(ok))
    print(("ok   " if ok else "FAIL ") + what + ("" if extra is None else "  " + json.dumps(extra)[:300]), flush=True)

# the page's function, run by node on a stand-in panel and engine
js = r"""const fs=require('fs');const blk=fs.readFileSync(process.argv[1],'utf8');
const head=blk.slice(0,blk.indexOf('{const _ns=nbScene'));
const F=new Function('NBE','FTR',head+';return{npRfScene,NPRF}');const o={};
const mk=(on,act)=>F({on,ready:true},{mixG:{},act});
let x=mk(true,0);o.ref=x.npRfScene({master:.8}).master;
x=mk(true,-1);o.mix=x.npRfScene({master:.8}).master;
x=mk(false,0);o.off=x.npRfScene({master:.8}).master;
x=mk(true,0);x.NPRF.bounce=1;o.exp=x.npRfScene({master:.8}).master;
process.stdout.write(JSON.stringify(o))"""
r = subprocess.run(["node", "-e", js, os.path.join(ROOT, "tools", "feature-lab", "np", "np15_block.js")], capture_output=True, text=True)
P = json.loads(r.stdout) if r.returncode == 0 else {}
check(P == {"ref": 0, "mix": 0.8, "off": 0.8, "exp": 0.8}, "the page's npRfScene: reference heard 0, mix/engine off/export the project's master", P or r.stderr[-300:])

# a tone as an audio clip, 10 s at 60 bpm
n = 10 * SR; x = [.3 * math.sin(2 * math.pi * 220 * i / SR) for i in range(n)]
import struct
data = struct.pack("<%df" % (2 * n), *[v for v in x for _ in (0, 1)]); fmt = struct.pack("<HHIIHH", 3, 2, SR, SR * 8, 8, 32)
tone = os.path.join(out, "tone.wav")
open(tone, "wb").write(b"RIFF" + struct.pack("<I", 4 + 8 + len(fmt) + 8 + len(data)) + b"WAVE" + b"fmt " + struct.pack("<I", len(fmt)) + fmt + b"data" + struct.pack("<I", len(data)) + data)
scene = {"sr": SR, "quantum": 128, "bpm": 60, "master": 0.8, "masterFx": [], "frames": n,
         "nodes": [{"id": "mix", "kind": "audio", "vol": 1, "pan": 0, "fx": [], "aclips": [{"file": tone, "at": 0, "off": 0, "dur": 10, "gain": 1}]}],
         "inputs": {"@master": [{"from": "mix"}]}}
sp = os.path.join(out, "scene.json"); json.dump(scene, open(sp, "w"))
for f in os.listdir(out):
    if f.startswith("rec.wav"): os.remove(os.path.join(out, f))
E = Engine(); time.sleep(0.2)
check(E.cmd(cmd="open", rate=SR, buffer=128).get("ok"), "device opens (128 frames)")
check(E.cmd(cmd="project", path=sp).get("ok"), "the song loads")
loads0 = E.cmd(cmd="status").get("projectLoads")
E.cmd(cmd="play", beat=0); time.sleep(1.5)
a1 = E.cmd(cmd="params", seq=1, list=json.dumps([{"n": "@master", "k": "gain", "v": P.get("ref", 0)}])); time.sleep(1.5)
a2 = E.cmd(cmd="params", seq=2, list=json.dumps([{"n": "@master", "k": "gain", "v": P.get("mix", .8)}])); time.sleep(1.5)
E.cmd(cmd="stop"); time.sleep(0.2)
st = E.cmd(cmd="status")
check(a1.get("ok") and a2.get("ok") and st.get("projectLoads") == loads0, "both switches by 'params', no reload", {"a1": a1, "a2": a2})
check(st.get("protect", {}).get("nonFinite", 1) == 0, "no NaN in the engine", st.get("protect"))
E.cmd(cmd="close"); E.cmd(cmd="quit"); E.p.wait(5)
rec = wav_floats(REC) if os.path.exists(REC) else []
L = rec[0::2]
check(len(L) > 3 * SR, "the play is recorded", len(L))
if len(L) > 3 * SR:
    blk = 1024
    env = [math.sqrt(sum(v * v for v in L[i:i + blk]) / blk) for i in range(0, len(L) - blk, blk)]
    loud = max(env); on = [i for i, e in enumerate(env) if e > loud * .5]
    first = on[0] if on else 0
    q0 = next((i for i in range(first, len(env)) if env[i] < loud * 1e-4), None)   # the first quiet run after the mix starts
    quiet = []
    if q0 is not None:
        i = q0
        while i < len(env) and env[i] < loud * 1e-4: quiet.append(i); i += 1
    back = [i for i in range(quiet[-1] + 1 if quiet else len(env), len(env)) if env[i] > loud * .5]
    check(not any(not math.isfinite(v) for v in L), "no NaN")
    check(loud > .05 and max(abs(v) for v in L) < 1, "not silent, sane level", round(loud, 4))
    check(len(quiet) * blk > 1.0 * SR, "silent while the reference is heard (about 1.5 s)", round(len(quiet) * blk / SR, 2))
    if quiet and back:
        b = [e for e in env[back[0] + 4:back[0] + 40]]; a = [e for e in env[first + 4:quiet[0] - 4]]
        check(a and b and abs(sum(b) / len(b) / (sum(a) / len(a)) - 1) < .02, "back to the mix at the same level")
        d = [abs(L[i] - L[i - 1]) for i in range(1, len(L))]
        mx = max(d); norm = 2 * math.pi * 220 / SR * .3 * .8
        check(mx < norm * 1.5, "no click at either switch (the largest step is the tone's own)", {"maxStep": round(mx, 5), "toneStep": round(norm, 5)})
    else:
        check(False, "the mix comes back", {"quiet": len(quiet), "back": len(back)})
print("%d/%d" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
