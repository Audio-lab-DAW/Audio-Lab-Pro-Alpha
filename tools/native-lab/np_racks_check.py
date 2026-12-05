"""Task NP 9 (lane V): racks (FT-F33) in 421Brain, with the Rack's Output automation. Any machine with node.

    python3 tools/native-lab/np_racks_check.py build/alengine build/albus [outdir]

The page's own rack split (ftF33NbSplit from index.html, run here by node) and the page's own Output lane (npRkOutLanes in
tools/feature-lab/np/np9_block.js) for one audio track (a 440 Hz tone, 4 s at 60 bpm) with a Rack of two chains (0 dB and
-6 dB, both dry) are rendered by alengine's 'bounce'. Checks: renders, no NaN, not silent, sane level, no click; the two chains
add up (1.5 x the track without the rack); a muted chain leaves 1 x; the Output lane (0 dB, then a ramp to -6 dB from 2 to
2.5 s) halves the level after 2.5 s and keeps it before 2 s (the lane changes the sound); the lane goes to both chain nodes;
an empty rack with its lane; byte-identical twice.
"""
import json, math, os, struct, subprocess, sys, tempfile

albus = sys.argv[2] if len(sys.argv) > 2 else sys.argv[1]
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())
os.makedirs(out, exist_ok=True)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BLOCK = os.path.join(ROOT, "tools", "feature-lab", "np", "np9_block.js")
PAGE = os.path.join(ROOT, "index.html")
SR = 48000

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
    return x[0::ch], x[1::ch]

def write_wav(path, L, R):   # 32-bit float stereo
    n = len(L); data = struct.pack("<%df" % (2 * n), *[v for p in zip(L, R) for v in p])
    fmt = struct.pack("<HHIIHH", 3, 2, SR, SR * 8, 8, 32)
    open(path, "wb").write(b"RIFF" + struct.pack("<I", 4 + 8 + len(fmt) + 8 + len(data)) + b"WAVE" + b"fmt " + struct.pack("<I", len(fmt)) + fmt + b"data" + struct.pack("<I", len(data)) + data)

_E = []
def bounce(name, scene, lanes, frm=0, to=4):
    if not _E:
        here = os.path.dirname(os.path.abspath(__file__)); sv = sys.argv[:]
        sys.argv = [sys.argv[0], sys.argv[1], albus, out]
        src = open(os.path.join(here, "engine_project_test.py")).read()
        g = {"__file__": os.path.join(here, "engine_project_test.py")}; exec(compile(src[:src.index("results = []")], "helpers", "exec"), g)
        sys.argv = sv; E = g["Engine"](); E.cmd(cmd="open", rate=SR, buffer=128); _E.append(E)
    sp = os.path.join(out, name + ".json"); json.dump(scene, open(sp, "w")); w = os.path.join(out, name + ".wav")
    r = _E[0].cmd(timeout=120, cmd="bounce", scene=sp, out=w, **{"from": frm}, to=to, tail=0, rate=SR, auto=json.dumps(lanes))
    if not r.get("ok"): check(False, name + ": exports", r); return None, None, None
    L, R = wav(w); return L, R, open(w, "rb").read()

def page(tracks, pauto):
    """the page's ftF33NbSplit (index.html) on a one-track scene and npRkOutLanes (np9_block.js), run by node"""
    js = r"""const fs=require('fs');const page=fs.readFileSync(process.argv[1],'utf8'),blk=fs.readFileSync(process.argv[2],'utf8');
const cut=(a,z)=>{const i=page.indexOf('\n'+a)+1,j=page.indexOf(z,i);if(i<0||j<0)throw new Error('not found: '+a);return page.slice(i,j)};
const line=a=>{let i=page.indexOf('\n'+a);if(i<0)throw new Error('not found: '+a);i++;return page.slice(i,page.indexOf('\n',i))};
const I=JSON.parse(fs.readFileSync(0,'utf8'));
const src=[line('const clamp='),line('const toS='),line('const fromS='),line('const specD='),'const fmt=(v)=>String(v);',
  cut('const FTR33=','function ftF33Node('),cut('function ftF33NbSplit(','function ftF33NbScene('),cut('function ftF33NbPlan(t){','{const _na=nbAutoList'),
  'function nbFx(L){return(L||[]).filter(f=>f&&f.on!==false&&f.type).map(f=>({type:f.type,id:f.id,p:f.p||{}}))}',
  'function ftF33EffDev(p,d){return d}','const FXDEF={ftrack:{p:{out:[-24,12,0,"dB"]}}},MIDIFX=new Set();',
  'let nbAutoList=()=>[];const NBM={t:new Map()};function nbMIn(){}function ftF37Nat(){return null}',
  blk,';return{ftF33NbSplit,npRkOutLanes,nbAutoList,set S(v){S=v}}'].join('\n');
globalThis.S=I.S;const F=new Function(src)();
const t=I.S.tracks[0],n={id:String(t.id),kind:'audio',vol:1,pan:0,fx:F.ftF33EffDev?[]:[],aclips:[{key:'tone.wav',at:0,off:0,dur:4,gain:1}]};
n.fx=t.fx.filter(f=>f&&f.on!==false&&f.type).map(f=>({type:f.type,id:f.id,p:f.p}));
const sc={sr:48000,quantum:128,bpm:60,master:1,masterFx:[],nodes:[n],inputs:{'@master':[{from:n.id}]}};
F.ftF33NbSplit(sc,n,n.id,0);
for(const x of sc.nodes){x.fx=(x.fx||[]).filter(f=>f.type!=='ftrack');for(const c of x.aclips||[])c.file=c.key}
process.stdout.write(JSON.stringify({scene:sc,lanes:F.nbAutoList()}));process.exit(0)"""
    r = subprocess.run(["node", "-e", js, PAGE, BLOCK], input=json.dumps({"S": {"tracks": tracks, "pauto": pauto}}), capture_output=True, text=True)
    if r.returncode: check(False, "ftF33NbSplit and npRkOutLanes run in node", r.stderr[-400:]); return None
    o = json.loads(r.stdout)
    for nd in o["scene"]["nodes"]:
        for c in nd.get("aclips", []):
            c["file"] = os.path.join(out, "tone.wav"); c.pop("key", None)
    return o

n = 4 * SR; x = [.25 * math.sin(2 * math.pi * 440 * i / SR) for i in range(n)]
write_wav(os.path.join(out, "tone.wav"), x, x)

def rms(x): return math.sqrt(sum(v * v for v in x) / max(1, len(x)))
def peak(x): return max((abs(v) for v in x), default=0)
def nan(x): return any(not math.isfinite(v) for v in x)
def jump(x):
    d = [abs(x[i] - x[i - 1]) for i in range(1, len(x))]
    if not d: return 0
    s = sorted(d); return s[-1] / max(1e-9, s[int(len(s) * .999)])
def seg(x, a, b): return x[int(a * SR):int(b * SR)]

def rack(chains, out_db=0): return {"id": "rk1", "type": "ftrack", "on": True, "p": {"ch": chains, "out": out_db, "m1": 0, "m2": 0, "m3": 0, "m4": 0}}
CH = [{"id": "c1", "n": "A", "g": 0, "pan": 0, "m": False, "s": False, "fx": []}, {"id": "c2", "n": "B", "g": -6, "pan": 0, "m": False, "s": False, "fx": []}]
ODB = lambda db: (db + 24) / 36   # the Output knob's 0..1 for a dB value (-24..12 dB, linear)
LANE = [{"b": 0, "v": ODB(0)}, {"b": 2, "v": ODB(0)}, {"b": 2.5, "v": ODB(-6)}, {"b": 4, "v": ODB(-6)}]

plain = page([{"id": "t1", "fx": []}], {})
P = page([{"id": "t1", "fx": [rack(CH)]}], {})
A = page([{"id": "t1", "fx": [rack(CH)]}], {"f:t1:rk1:out": LANE})
if plain and P and A:
    L0, _, _ = bounce("plain", plain["scene"], [])
    L1, R1, _ = bounce("rack", P["scene"], P["lanes"])
    ids = sorted(nd["id"] for nd in P["scene"]["nodes"])
    check(ids == ["t1", "t1~rk0", "t1~rk0c0", "t1~rk0c1"], "the page's split: the track, two chain nodes, the after-rack node", ids)
    check(P["lanes"] == [], "no Output lane: no lanes")
    if L0 is not None and L1 is not None:
        r0 = rms(seg(L0, .5, 3.5)); r1 = rms(seg(L1, .5, 3.5))
        check(not nan(L1) and not nan(R1), "no NaN")
        check(r1 > 1e-2, "not silent", round(r1, 4))
        check(peak(L1 + R1) < 1.0, "sane level", round(peak(L1 + R1), 3))
        check(jump(L1) < 40, "no click", round(jump(L1), 1))
        check(abs(r1 / r0 - (1 + 10 ** (-6 / 20))) < .02, "the two chains add up (0 dB + -6 dB = 1.5 x)", round(r1 / r0, 4))
        M = page([{"id": "t1", "fx": [rack([CH[0], dict(CH[1], m=True)])]}], {})
        if M:
            Lm, _, _ = bounce("rack-mute", M["scene"], M["lanes"])
            if Lm is not None: check(abs(rms(seg(Lm, .5, 3.5)) / r0 - 1) < .02, "a muted chain is left out (1 x)", round(rms(seg(Lm, .5, 3.5)) / r0, 4))
        ln = A["lanes"]
        check(len(ln) == 2 and sorted(l["n"] for l in ln) == ["t1~rk0c0", "t1~rk0c1"] and all(l["k"] == "vol" and len(l["map"]) == 65 for l in ln),
              "the Output lane: a volume lane on each chain node", [(l["n"], l["k"]) for l in ln])
        if len(ln) == 2:
            m0 = [l for l in ln if l["n"] == "t1~rk0c0"][0]["map"]; m1 = [l for l in ln if l["n"] == "t1~rk0c1"][0]["map"]
            check(abs(m0[0] - 10 ** (-24 / 20)) < 1e-5 and abs(m0[-1] - 10 ** (12 / 20)) < 1e-4 and abs(m1[-1] / m0[-1] - 10 ** (-6 / 20)) < 1e-4,
                  "its map: -24 to +12 dB, times the chain's level", [m0[0], m0[-1], m1[-1]])
        L2, R2, b2 = bounce("rack-lane", A["scene"], A["lanes"])
        if L2 is not None:
            a = rms(seg(L2, .5, 1.9)); z = rms(seg(L2, 2.6, 3.9))
            check(not nan(L2) and jump(L2) < 40, "with the lane: no NaN, no click", round(jump(L2), 1))
            check(abs(a / r1 - 1) < .02, "before 2 s: as without the lane (0 dB)", round(a / r1, 4))
            check(abs(z / r1 - 10 ** (-6 / 20)) < .03, "after 2.5 s: 6 dB down (the lane changes the sound)", round(z / r1, 4))
            _, _, b3 = bounce("rack-lane-2", A["scene"], A["lanes"])
            check(b3 == b2, "byte-identical twice")
        E = page([{"id": "t1", "fx": [rack([])]}], {"f:t1:rk1:out": LANE})
        if E:
            check([l["n"] for l in E["lanes"]] == ["t1~rk0c"], "an empty rack: the lane on its dry node", [l["n"] for l in E["lanes"]])
            Le, _, _ = bounce("rack-empty-lane", E["scene"], E["lanes"])
            if Le is not None:
                check(abs(rms(seg(Le, .5, 1.9)) / r0 - 1) < .02 and abs(rms(seg(Le, 2.6, 3.9)) / r0 - 10 ** (-6 / 20)) < .03,
                      "an empty rack plays dry, its Output lane 6 dB down after 2.5 s", [round(rms(seg(Le, .5, 1.9)) / r0, 4), round(rms(seg(Le, 2.6, 3.9)) / r0, 4)])
if _E:
    try: _E[0].p.kill()
    except Exception: pass
print("np_racks_check: %d/%d" % (sum(results), len(results)))
if not all(results): print("FAIL np_racks_check"); sys.exit(1)
