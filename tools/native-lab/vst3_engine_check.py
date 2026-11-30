"""VST3 in the engine (task NB, N4): alengine built with the VST 3 SDK hosts plug-ins in the project it plays.
Any machine with the SDK's example plug-ins built (CI: native-ci's plug-in job, native-app.yml); null device off the Mac.

    python3 tools/native-lab/vst3_engine_check.py build/alengine <folder with mda-vst3.vst3, adelay.vst3, al-strict-synth.vst3> [outdir]

'Does it work' checks (streamline N5): the scan lists the plug-ins; a project with a plug-in instrument (mda JX10), a
plug-in effect (ADelay) and a native Kick plays with sound, no NaN, nothing past full scale; the plug-in's state comes
back as base64 and is taken again; a project sent again keeps the instances (nothing reloaded); a plug-in taken out is
let go; a plug-in that is not there is left out and named while the rest plays; the strict test synth (which sounds
only when the host sets it up as Phase Plant and Pigments need) sounds in the engine.
alengine 0.9 (VST3 part 3): the plug-in's own window (command 'editor': opens, comes to the front, closes, is closed
when the plug-in is let go and when the engine quits; on Linux it answers that windows open on the Mac); a plug-in that
says its latency changed (the strict synth, through its state) makes the engine load the project again, so delay
compensation follows, and it says so ({"ev":"pluglatency"}), while the song keeps playing.
"""
import base64, json, os, struct, subprocess, sys, tempfile, threading, time

exe, folder = sys.argv[1], os.path.abspath(sys.argv[2])
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())   # task NB: absolute, songs name their clips by full path
os.makedirs(out, exist_ok=True)


class Engine:
    def __init__(self):
        self.p = subprocess.Popen([exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1)
        self.answers = []; self.events = []; self.cv = threading.Condition()
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        for line in self.p.stdout:
            try: m = json.loads(line)
            except Exception: continue
            if "ev" in m:
                with self.cv: self.events.append(m); self.cv.notify_all()
                continue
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

# ---- alengine 0.9: the plug-in's own window ----
MAC = sys.platform == "darwin" and os.environ.get("AL_ENGINE_NO_UI", "") in ("", "0")
ls = E.cmd(cmd="editor", action="list")
check(ls.get("ok") and ls.get("windows") is MAC and ls.get("open") == [], "the engine says whether plug-in windows can open here (" + ("the Mac" if MAC else "no windows") + ")", ls)
ed = E.cmd(cmd="editor", key="strict:inst", action="open", timeout=15)
if MAC:
    check(ed.get("ok") and ed.get("width") == 420 and ed.get("height") == 160, "the strict synth's window opens (420 x 160)", ed)
    ed2 = E.cmd(cmd="editor", key="strict:inst", action="open")
    ls2 = E.cmd(cmd="editor", action="list")
    check(ed2.get("ok") and ls2.get("open") == ["strict:inst"], "opened again it comes to the front (still one window)", [ed2, ls2])
    cl = E.cmd(cmd="editor", key="strict:inst", action="close")
    check(cl.get("ok") and cl.get("wasOpen") is True and E.cmd(cmd="editor", action="list").get("open") == [], "it closes", cl)
    E.cmd(cmd="editor", key="strict:inst", action="open")
else:
    check(ed.get("ok") is False and "Mac" in ed.get("error", ""), "asked for a window, it answers that windows open in the Mac app", ed)
nk = E.cmd(cmd="editor", key="nobody", action="open")
check(nk.get("ok") is False and "not loaded" in nk.get("error", ""), "a window for a plug-in that is not loaded: refused, with the reason", nk)

# ---- alengine 0.9: a plug-in's latency changes while the song plays ----
sj = E.cmd(cmd="plugstate", key="strict:inst")
raw = base64.b64decode(sj.get("states", {}).get("strict:inst", {}).get("state", "") or b"")
ok_fmt = raw[:4] == b"ALV3"
if ok_fmt:
    la = struct.unpack_from("<I", raw, 4)[0]; comp = raw[8:8 + la]; rest = raw[8 + la:]
    comp2 = struct.pack("<ii", 42, 512)
    st_new = base64.b64encode(b"ALV3" + struct.pack("<I", len(comp2)) + comp2 + rest).decode()
check(ok_fmt, "the strict synth's state comes back (as ALV3)", {"head": raw[:4].hex()})
lat0 = p6.get("latencyFrames", 0)
with E.cv: E.events.clear()
E.cmd(cmd="reset"); E.cmd(cmd="play", beat=0); time.sleep(0.4)
s7 = scene(jx_state=state, with_delay=False, strict=True)
for n in s7["nodes"]:
    if n["id"] == "strict": n["inst"]["vst3"]["state"] = st_new if ok_fmt else ""
    else: n["vol"] = 0
p7 = load(s7, "s7.json")
ev = None; t_end = time.time() + 3
with E.cv:
    while time.time() < t_end and ev is None:
        ev = next((e for e in E.events if e.get("ev") == "pluglatency"), None)
        if ev is None: E.cv.wait(0.1)
ch = (ev or {}).get("changed", [])
check(p7.get("ok") and ev and ev.get("reloaded") and any(c.get("key") == "strict:inst" and c.get("latency") == 512 for c in ch), "the plug-in says its latency changed: the engine loads the project again and says so", {"ev": ev, "p7": p7})
check(ev and ev.get("latencyFrames", 0) >= lat0 + 512, "delay compensation takes the new latency (" + str(lat0) + " -> " + str((ev or {}).get("latencyFrames")) + " frames)", ev)
time.sleep(0.8)
st7 = E.cmd(cmd="status"); E.cmd(cmd="stop")
check(st7.get("playing") and st7.get("peak", 0) > 0.01 and st7.get("protect", {}).get("nonFinite", 1) == 0, "the song kept playing through it, with sound", {"playing": st7.get("playing"), "peak": st7.get("peak")})
if MAC:
    p8 = load(scene(jx_state=state, with_delay=False), "s8.json")
    E.cmd(cmd="editor", key="strict:inst", action="open")
    l8 = E.cmd(cmd="editor", action="list")
    check(p8.get("pluginsFreed", 0) >= 1 and l8.get("open") == [], "a plug-in taken out of the project: its window closes", [p8, l8])
    p9 = load(scene(jx_state=state, with_delay=False, strict=True), "s9.json")
    E.cmd(cmd="editor", key="strict:inst", action="open")

# task NB, live notes (alengine 0.13): a key on the plug-in's track sounds with the transport standing; bend and the mod
# wheel go through the plug-in's MIDI mapping without breaking anything
E.cmd(cmd="stop"); time.sleep(0.2)
pl = load(scene(jx_state=state, with_delay=False), "s10.json"); time.sleep(1.5); E.cmd(cmd="reset"); time.sleep(0.3)
q0 = E.cmd(cmd="status").get("peak", 1)
E.cmd(cmd="live", n="jx", t="on", p=48, v=0.9, req=1); time.sleep(0.4)
E.cmd(cmd="live", n="jx", t="bend", v=0.5, req=2); E.cmd(cmd="live", n="jx", t="cc", p=1, v=0.7, req=3); time.sleep(0.3)
ql = E.cmd(cmd="status"); E.cmd(cmd="live", n="jx", t="off", p=48, req=4); E.cmd(cmd="live", n="jx", t="bend", v=0, req=5); time.sleep(0.2)
check(pl.get("ok") and q0 < 0.001 and ql.get("peak", 0) > 0.01 and not ql.get("playing") and ql.get("protect", {}).get("nonFinite", 1) == 0,
      "live notes: a key on the plug-in's track sounds with the transport standing, bend and mod wheel taken", {"before": q0, "peak": ql.get("peak"), "live": ql.get("live")})
# task NB, item 6: the 5 s read-back (no key) asks a plug-in for its state only when it changed, its window is open or a
# minute passed (a plug-in serialising its state can hold its own audio lock); "all" reads every one (before a save)
E.cmd(cmd="editor", action="close", key="strict:inst"); time.sleep(0.2)
r1 = E.cmd(cmd="plugstate"); r2 = E.cmd(cmd="plugstate"); r3 = E.cmd(cmd="plugstate", all=True)
n1, n2, n3 = len(r1.get("states", {})), len(r2.get("states", {})), len(r3.get("states", {}))
check(r2.get("ok") and n3 >= 1 and n2 < n3, "the periodic state read skips unchanged plug-ins; 'all' reads every one", {"first": n1, "again": n2, "all": n3})
E.cmd(cmd="close"); t_q = time.time(); E.cmd(cmd="quit"); E.p.wait(10); t_q = time.time() - t_q
check(E.p.returncode == 0 and t_q < 3, "the engine quits cleanly with plug-ins loaded" + (" and a window open" if MAC else "") + " (%.2f s)" % t_q, E.p.returncode)
print(json.dumps({"passed": sum(1 for x in results if x[0]), "of": len(results)}))
sys.exit(0 if all(x[0] for x in results) else 1)
