"""task NB N0 (the user, 3 Dec 23:26: the Zoom AMS-24 chosen, 421Brain played through the Mac's speakers): 421Brain
opens exactly the output the page chose, follows every change, never the system default in its place. Any machine: the
engine on its null device, which has two outputs (al-null-1, the default, and al-null-2).

    python3 tools/native-lab/nb_output_check.py build/alengine build/albus [outdir]

Checks: "open" with strict and a uid plays on that device although the default is the other one; a change of the
system default does not move it; a rate change on the chosen device keeps it there (status: device, uid, rate); a new
choice is followed at once and sound runs on it; a chosen device that is unplugged or unknown is refused in one sentence
and the old output is closed (never the default instead); with no uid the system default is the choice and the status
says so; the page's name matching (Chromium's labels to the engine's names) by running the page's nbOutNorm.
"""
import json, os, re, subprocess, sys, tempfile, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
exe = sys.argv[1]
results = []
def check(ok, what, extra=None):
    results.append(bool(ok))
    print(("ok   " if ok else "FAIL ") + what + ("" if ok or extra is None else "  " + json.dumps(extra)[:400]), flush=True)

class Eng:
    def __init__(self):
        self.p = subprocess.Popen([exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1)
        self.answers, self.events = [], []; self.cv = threading.Condition()
        threading.Thread(target=self._read, daemon=True).start(); time.sleep(0.2)
    def _read(self):
        for line in self.p.stdout:
            try: m = json.loads(line)
            except Exception: continue
            with self.cv:
                (self.events if "ev" in m else self.answers).append(m); self.cv.notify_all()
    def cmd(self, timeout=20, **o):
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
    def st(self): return self.cmd(cmd="status")
    def runs(self):   # sound runs: the device's callbacks grow
        a = self.st().get("callbacks", 0); time.sleep(0.25); return self.st().get("callbacks", 0) > a

E = Eng()
pick = lambda s: {k: s.get(k) for k in ("ok", "error", "open", "device", "uid", "rate", "chosenUid", "followsDefault", "onChosen", "defaultUid")}
o = E.cmd(cmd="open", strict=True, uid="al-null-2", name="AudioLab null output 2", rate=48000)
s = E.st()
check(o.get("ok") and s.get("uid") == "al-null-2" and s.get("defaultUid") == "al-null-1" and s.get("onChosen") is True and E.runs(),
      "the chosen output (al-null-2) plays although the system default is al-null-1", pick(s))
E.cmd(cmd="null", change="default", value=0, id=2); time.sleep(0.2); E.cmd(cmd="null", change="default", value=0, id=1); time.sleep(0.3)
s = E.st()
check(s.get("uid") == "al-null-2" and s.get("open") is True, "a change of the system default does not move it", pick(s))
r = E.cmd(cmd="null", change="rate", value=96000, id=2); time.sleep(0.4); s = E.st()
check(r.get("ok") and s.get("uid") == "al-null-2" and s.get("rate") == 96000 and E.runs(), "a rate change on the chosen device keeps it there (status shows 96 kHz)", pick(s))
o = E.cmd(cmd="open", strict=True, uid="al-null-1", rate=48000); s = E.st()
check(o.get("ok") and s.get("uid") == "al-null-1" and s.get("chosenUid") == "al-null-1" and E.runs(), "a new choice is followed at once", pick(s))
o = E.cmd(cmd="open", strict=True, uid="al-null-2", rate=48000); s = E.st()
check(o.get("ok") and s.get("uid") == "al-null-2" and E.runs(), "and back while it plays", pick(s))
E.cmd(cmd="null", change="unplug", value=0, id=2); time.sleep(0.3)
o = E.cmd(cmd="open", strict=True, uid="al-null-2", name="AudioLab null output 2", rate=48000); s = E.st()
check(not o.get("ok") and "not connected" in (o.get("error") or "") and s.get("open") is False and s.get("uid") != "al-null-1",
      "the chosen output unplugged: refused in one sentence, the old output closed, never the default", pick(o))
E.cmd(cmd="null", change="plug", value=0, id=2); time.sleep(0.3)
o = E.cmd(cmd="open", strict=True, uid="al-null-2", rate=48000); s = E.st()
check(o.get("ok") and s.get("uid") == "al-null-2" and E.runs(), "plugged in again: it plays there", pick(s))
o = E.cmd(cmd="open", strict=True, uid="missing:ZOOM AMS-24", name="ZOOM AMS-24", rate=48000); s = E.st()
check(not o.get("ok") and "ZOOM AMS-24" in (o.get("error") or "") and s.get("open") is False and s.get("uid") != "al-null-1",
      "a device 421Brain does not see: refused by name, nothing plays on another device", pick(o))
o = E.cmd(cmd="open", strict=True, rate=48000); s = E.st()
check(o.get("ok") and s.get("uid") == "al-null-1" and s.get("followsDefault") is True and s.get("onChosen") is True, "no uid: the system default is the choice and the status says so", pick(s))
o = E.cmd(cmd="open", uid="al-null-2", rate=48000)   # old callers (no strict): unchanged
check(o.get("ok") and E.st().get("uid") == "al-null-2", "an open without strict works as before", None)
E.cmd(cmd="close"); E.cmd(cmd="quit"); E.p.wait(10)

# the page's matching (task AK's akNorm/akMatch and task NB's nbOutSure in index.html): Chromium's labels to the engine's (Core Audio) names
src = open(os.path.join(ROOT, "index.html")).read()
fns = [re.search(r"function %s\(.*?\n(?=function |async function |setInterval|/\*)" % n, src, re.S) for n in ("akNorm", "akMatch", "nbOutSure")]
check(all(fns), "the page has akNorm, akMatch and nbOutSure")
if all(fns):
    js = "".join(f.group(0) for f in fns) + """
const L=[{name:'MacBook Pro Speakers'},{name:'ZOOM AMS-24'},{name:'iFi (by AMR) HD USB Audio'},{name:'Bose Mini II SoundLink'},{name:'eqMac'}];
const T=[['ZOOM AMS-24 (1686:0428)','ZOOM AMS-24'],['MacBook Pro Speakers (Built-in)','MacBook Pro Speakers'],['Default - MacBook Pro Speakers','MacBook Pro Speakers'],
['iFi (by AMR) HD USB Audio (20b1:3008)','iFi (by AMR) HD USB Audio'],['Bose Mini II SoundLink (Bluetooth)','Bose Mini II SoundLink'],['eqMac (Virtual)','eqMac']];
const pick=a=>{const h=akMatch(a,L);return h&&nbOutSure(a,h.name)?h:null};const bad=T.filter(([a,b])=>{const h=pick(a);return!h||h.name!==b}).map(x=>x[0]);if(pick('Studio Display Speakers'))bad.push('a device not in the list matched');
console.log(JSON.stringify(bad));"""
    r = subprocess.run(["node", "-e", js], capture_output=True, text=True)
    check(r.returncode == 0 and r.stdout.strip() == "[]", "Chromium's labels (USB ids, Built-in, Bluetooth, Virtual, Default -) find the engine's device, an unknown one none", r.stdout + r.stderr)
print("nb_output_check: %d/%d" % (sum(results), len(results)))
sys.exit(0 if all(results) else 1)
