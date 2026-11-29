"""VST3 in the engine (task NB, N4): alengine built with the VST 3 SDK hosts plug-ins in the project it plays.
Any machine with the SDK's example plug-ins built (CI: native-ci's plug-in job, native-app.yml); null device off the Mac.

    python3 tools/native-lab/vst3_engine_check.py build/alengine <folder with mda-vst3.vst3, adelay.vst3, al-strict-synth.vst3> [outdir]

'Does it work' checks (streamline N5): the scan lists the plug-ins; a project with a plug-in instrument (mda JX10), a
plug-in effect (ADelay) and a native Kick plays with sound, no NaN, nothing past full scale; the plug-in's state comes
back as base64 and is taken again; a project sent again keeps the instances (nothing reloaded); a plug-in taken out is
let go; a plug-in that is not there is left out and named while the rest plays; the strict test synth (which sounds
only when the host sets it up as Phase Plant and Pigments need) sounds in the engine.
"""
import json, os, subprocess, sys, tempfile, threading, time

exe, folder = sys.argv[1], os.path.abspath(sys.argv[2])
out = sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp()
os.makedirs(out, exist_ok=True)


class Engine:
    def __init__(self):
        self.p = subprocess.Popen([exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1)
        self.answers = []; self.cv = threading.Condition()
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        for line in self.p.stdout:
            try: m = json.loads(line)
            except Exception: continue
            if "ev" in m: continue
            with self.cv: self.answers.append(m); self.cv.notify_all()

    def cmd(self, timeout=30, **o):
        with self.cv: n = len(self.answers)
        self.p.stdin.write(json.dumps(o) + "\n"); self.p.stdin.flush()
        t = time.time() + timeout
        with self.cv:
            while True:
                for a in self.answers[n:]:
                    if a.get("re") == o["cmd"]: self.answers.remove(a); return a
                left = t - time.time()
                if left <= 0: return {"ok": False, "error": "no answer to " + o["cmd"]}
                self.cv.wait(left)


results = []
def check(ok, what, extra=None):
    results.append((bool(ok), what))
    print(("ok   " if ok else "FAIL ") + what + ("" if ok or extra is None else "  (" + json.dumps(extra)[:500] + ")"), flush=True)

E = Engine()
time.sleep(0.2)
sc = E.cmd(cmd="plugins", folders=folder, timeout=120)
plugs = {p["name"]: dict(p, path=b["path"]) for b in sc.get("bundles", []) if b.get("ok") for p in b["plugins"]}
check(sc.get("ok") and "mda JX10" in plugs and "ADelay" in plugs and "AL Strict Synth" in plugs, "the scan lists mda JX10, ADelay and AL Strict Synth", {"found": sorted(plugs)[:40], "error": sc.get("error")})
if not results[-1][0]:
    E.cmd(cmd="quit"); sys.exit(1)

def spec(name, key, state=None):
    p = plugs[name]; s = {"path": p["path"], "uid": p["uid"], "name": name, "key": key}
    if state: s["state"] = state
    return s

BPM = 120
notes = [{"s": b * 0.5, "l": 0.4, "p": 48 + (b * 7) % 24, "v": 0.9} for b in range(32)]
def scene(jx_state=None, with_delay=True, missing=False, strict=False):
    nodes = [
        {"id": "jx", "kind": "inst", "vol": 0.3, "pan": 0, "inst": {"preset": "vst3", "vst3": spec("mda JX10", "jx:inst", jx_state)},
         "clips": [{"s": 0, "l": 16, "off": 0, "notes": notes}],
         "fx": ([{"type": "vst3", "p": spec("ADelay", "jx:fx1")}] if with_delay else [])},
        {"id": "kick", "kind": "inst", "vol": 0.3, "pan": 0, "inst": {"preset": "kick"},
         "clips": [{"s": 0, "l": 16, "off": 0, "notes": [{"s": b, "l": 0.25, "p": 36, "v": 1} for b in range(16)]}]},
    ]
    if missing:
        nodes.append({"id": "gone", "kind": "inst", "vol": 1, "pan": 0, "inst": {"preset": "vst3", "vst3": {"path": "/nowhere/Gone.vst3", "uid": "", "name": "Gone", "key": "gone:inst"}},
                      "clips": [{"s": 0, "l": 4, "off": 0, "notes": notes[:4]}]})
    if strict:
        nodes.append({"id": "strict", "kind": "inst", "vol": 0.8, "pan": 0, "inst": {"preset": "vst3", "vst3": spec("AL Strict Synth", "strict:inst")},
                      "clips": [{"s": 0, "l": 16, "off": 0, "notes": notes}]})
    return {"sr": 48000, "quantum": 128, "bpm": BPM, "master": 1, "frames": 48000 * 8, "masterFx": [], "nodes": nodes,
            "inputs": {"@master": [{"from": n["id"]} for n in nodes]}}

def load(sc_, name):
    p = os.path.join(out, name); json.dump(sc_, open(p, "w")); return E.cmd(cmd="project", path=p)

def play_peak(sec=2.0):
    E.cmd(cmd="reset"); E.cmd(cmd="play", beat=0); time.sleep(sec)
    st = E.cmd(cmd="status"); E.cmd(cmd="stop"); time.sleep(0.2)
    return st

o = E.cmd(cmd="open", rate=48000, buffer=256)
check(o.get("ok"), "device opens", o)
p = load(scene(), "s1.json")
loaded = [x for x in p.get("plugins", []) if x.startswith("loaded")]
check(p.get("ok") and p.get("instruments") == 2 and len(loaded) == 2 and not p.get("skipped"), "a project with a plug-in instrument and a plug-in effect loads (2 loaded, nothing left out)", p)
st = play_peak()
check(st.get("playing") and st.get("peak", 0) > 0.05, "it plays with sound", {"peak": st.get("peak"), "beat": st.get("beat")})
pr = st.get("protect", {})
check(pr.get("nonFinite", 1) == 0 and pr.get("clipped", 1) == 0, "no NaN, nothing past full scale", pr)
lst = E.cmd(cmd="pluglist")
check(lst.get("ok") and {x["key"] for x in lst.get("loaded", [])} == {"jx:inst", "jx:fx1"}, "the engine lists the two instances", lst)
sj = E.cmd(cmd="plugstate", key="jx:inst")
state = sj.get("states", {}).get("jx:inst", {}).get("state", "")
check(sj.get("ok") and len(state) > 16, "the plug-in's state comes back as base64", {"len": len(state)})
p2 = load(scene(jx_state=state), "s2.json")
check(p2.get("ok") and p2.get("plugins") == [] and p2.get("pluginsFreed") == 0, "sent again (with the state it gave): nothing reloaded, nothing freed, state accepted", p2)
p3 = load(scene(jx_state=state, with_delay=False), "s3.json")
check(p3.get("ok") and p3.get("pluginsFreed") == 1, "the effect taken out is let go", p3)
p4 = load(scene(jx_state=state, with_delay=False, missing=True), "s4.json")
check(p4.get("ok") and any("Gone" in s for s in p4.get("skipped", [])), "a plug-in that is not there is left out and named", p4.get("skipped"))
st4 = play_peak(1.0)
check(st4.get("peak", 0) > 0.05, "the rest still plays", {"peak": st4.get("peak")})
p5 = load(scene(jx_state=state, with_delay=False, strict=True), "s5.json")
check(p5.get("ok") and any("AL Strict Synth" in s for s in p5.get("plugins", [])), "the strict test synth loads", p5)
# the strict synth alone: the other tracks muted by volume 0 in a scene of its own
s6 = scene(jx_state=state, with_delay=False, strict=True)
for n in s6["nodes"]:
    if n["id"] != "strict": n["vol"] = 0
p6 = load(s6, "s6.json")
st6 = play_peak(1.5)
check(st6.get("peak", 0) > 0.01, "the strict test synth sounds in the engine", {"peak": st6.get("peak"), "load": p6})
E.cmd(cmd="close"); E.cmd(cmd="quit"); E.p.wait(10)
check(E.p.returncode == 0, "the engine quits cleanly with plug-ins loaded", E.p.returncode)
print(json.dumps({"passed": sum(1 for x in results if x[0]), "of": len(results)}))
sys.exit(0 if all(x[0] for x in results) else 1)
