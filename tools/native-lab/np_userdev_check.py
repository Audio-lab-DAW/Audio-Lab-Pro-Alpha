"""Task NP 16 (lane V): user devices (XT-EX4's .audiolabdevice files) in 421Brain, device "xu" (alengine 0.60). Any machine with node.

    python3 tools/native-lab/np_userdev_check.py build/alengine build/albus [outdir]

The page's own checker (xtDvCheck from index.html) and the page's own conversion (npXuFx from tools/feature-lab/np/np16_block.js),
run by node, turn device files into the engine's "xu" entries; alengine's 'bounce' renders a tone burst through them. Checks per
device: renders, no NaN, not silent, sane level, no click, the device changes the sound: the starter Warm echo repeats after the
burst; a low-pass filter takes a 5 kHz tone down; an lfo on a gain makes a tremolo; a reverb + comp + drive + pan device leaves a
tail; a far too loud device is held under -1 dB and muted by the safety stage; byte-identical twice; a knob (Time) moves the echo.
"""
import json, math, os, struct, subprocess, sys, tempfile

albus = sys.argv[2] if len(sys.argv) > 2 else sys.argv[1]
out = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else tempfile.mkdtemp())
os.makedirs(out, exist_ok=True)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
BLOCK = os.path.join(ROOT, "tools", "feature-lab", "np", "np16_block.js")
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


def page(files):
    """xtDvCheck (index.html) and npXuFx (np16_block.js) on device files with knob values: the engine's fx entries"""
    js = r"""const fs=require('fs');const page=fs.readFileSync(process.argv[1],'utf8'),blk=fs.readFileSync(process.argv[2],'utf8');
const cut=(a,z)=>{const i=page.indexOf('\n'+a)+1,j=page.indexOf(z,i);if(i<1||j<0)throw new Error('not found: '+a);return page.slice(i,j)};
const line=a=>{let i=page.indexOf('\n'+a);if(i<0)throw new Error('not found: '+a);i++;return page.slice(i,page.indexOf('\n',i))};
const I=JSON.parse(fs.readFileSync(0,'utf8'));
const src=[line('const clamp='),"const VERSION='9.999';",cut('const XT_DV={','function xtDvDrive('),
  'const XTU={dev:{}};let nbScene=()=>({}),nbSkel=()=>"",xtuReg=()=>"";const NACT={};',blk,';return{xtDvCheck,npXuFx,XTU}'].join('\n');
const F=new Function(src)();const out=[];
for(const[k,o,vals]of I){const r=F.xtDvCheck(o);if(!r.d||r.errs.length)throw new Error('device '+k+': '+r.errs.join(' '));const ty='xu_'+r.d.id.replace(/[^a-z0-9]/g,'_');F.XTU.dev[ty]=r.d;
  out.push(F.npXuFx({type:ty,id:k,p:vals||{}}))}
process.stdout.write(JSON.stringify(out));process.exit(0)"""
    r = subprocess.run(["node", "-e", js, PAGE, BLOCK], input=json.dumps(files), capture_output=True, text=True)
    if r.returncode: check(False, "xtDvCheck and npXuFx run in node", r.stderr[-600:]); return None
    return json.loads(r.stdout)

def dev(i, params, blocks, wires):
    return {"format": "audiolab.device", "formatVersion": 1, "id": "user.t%d" % i, "name": "T%d" % i, "params": params, "blocks": blocks, "wires": wires}
ECHO = {"format": "audiolab.device", "formatVersion": 1, "id": "user.warm-echo", "name": "Warm echo", "version": "1.0.0",
        "params": [{"id": "time", "name": "Time", "min": 40, "max": 1200, "default": 330, "unit": "ms", "curve": "log"}, {"id": "feedback", "name": "Feedback", "min": 0, "max": 90, "default": 48, "unit": "%"}],
        "blocks": [{"id": "d", "type": "delay", "time": "$time / 1000"}, {"id": "fb", "type": "gain", "gain": "$feedback / 100"}],
        "wires": [["in", "d"], ["d", "fb"], ["fb", "d"], ["d", "out"], ["in", "out"]]}
LP = dev(2, [{"id": "cut", "min": 50, "max": 20000, "default": 300}], [{"id": "f", "type": "filter", "mode": "lowpass", "freq": "$cut", "q": .7}], [["in", "f"], ["f", "out"]])
TREM = dev(3, [], [{"id": "g", "type": "gain", "gain": .5}, {"id": "l", "type": "lfo", "shape": "sine", "rate": 4, "depth": .5}], [["in", "g"], ["l", "g.gain"], ["g", "out"]])
BIG = dev(4, [{"id": "size", "min": .5, "max": 4, "default": 2}, {"id": "drv", "min": 0, "max": 100, "default": 5}],
          [{"id": "c", "type": "comp", "threshold": -24, "ratio": 4}, {"id": "s", "type": "drive", "amount": "$drv"}, {"id": "p", "type": "pan", "pan": -.3},
           {"id": "r", "type": "reverb", "size": "$size"}, {"id": "w", "type": "gain", "gain": .6}],
          [["in", "c"], ["c", "s"], ["s", "p"], ["p", "out"], ["p", "r"], ["r", "w"], ["w", "out"]])
LOUD = dev(5, [], [{"id": "a", "type": "gain", "gain": 4}, {"id": "b", "type": "gain", "gain": 4}, {"id": "c", "type": "gain", "gain": 4}], [["in", "a"], ["a", "b"], ["b", "c"], ["c", "out"]])

def tone(f, a, on, off, total):
    n = int(total * SR); fd = int(.01 * SR); x = [0.0] * n
    for i in range(int(on * SR), int(off * SR)):
        e = min(1, (i - on * SR) / fd, (off * SR - i) / fd); x[i] = a * e * math.sin(2 * math.pi * f * i / SR)
    return x
x = tone(440, .25, 0, .5, 4); write_wav(os.path.join(out, "burst.wav"), x, x)
x = tone(440, .25, 0, .05, 4); write_wav(os.path.join(out, "short.wav"), x, x)
x = tone(5000, .25, 0, 4, 4); write_wav(os.path.join(out, "hi.wav"), x, x)
x = tone(440, .25, 0, 4, 4); write_wav(os.path.join(out, "long.wav"), x, x)

def scene(fx, wav):
    return {"sr": SR, "quantum": 128, "bpm": 60, "master": 1, "masterFx": [],
            "nodes": [{"id": "t1", "kind": "audio", "vol": 1, "pan": 0, "fx": fx, "aclips": [{"file": os.path.join(out, wav), "at": 0, "off": 0, "dur": 4, "gain": 1}]}],
            "inputs": {"@master": [{"from": "t1"}]}}

def rms(x): return math.sqrt(sum(v * v for v in x) / max(1, len(x)))
def peak(x): return max((abs(v) for v in x), default=0)
def nan(x): return any(not math.isfinite(v) for v in x)
def jump(x):
    d = [abs(x[i] - x[i - 1]) for i in range(1, len(x))]
    return max(d) if d else 0
def seg(x, a, b): return x[int(a * SR):int(b * SR)]
def basic(name, L, R, jmax=.1):
    check(not nan(L) and not nan(R), name + ": no NaN")
    check(rms(L + R) > 1e-3, name + ": not silent", round(rms(L + R), 5))
    check(peak(L + R) < 1.0, name + ": sane level", round(peak(L + R), 3))
    check(jump(L) < jmax and jump(R) < jmax, name + ": no click", [round(jump(L), 4), round(jump(R), 4)])

FX = page([["e", ECHO, None], ["e2", ECHO, {"time": 120, "feedback": 48}], ["lp", LP, None], ["tr", TREM, None], ["big", BIG, None], ["loud", LOUD, None]])
if FX:
    E, E2, LPF, TR, BG, LD = FX
    check(E["type"] == "xu" and E["p"]["v"] == [.33, .48] and json.loads(E["p"]["g"])["w"][2] == [1, 0, ""], "the page's entry: type xu, settings worked out (0.33 s, 0.48), wires by index", E)
    D0, _, _ = bounce("dry-burst", scene([], "burst.wav"), [])
    L1, R1, b1 = bounce("echo", scene([E], "burst.wav"), [])
    if D0 is not None and L1 is not None:
        basic("Warm echo", L1, R1)
        check(rms(seg(D0, .6, 1.5)) < 1e-6 and rms(seg(L1, .6, 1.5)) > .02, "Warm echo: it repeats after the burst (the device changes the sound)", round(rms(seg(L1, .6, 1.5)), 4))
        a, b = rms(seg(L1, .34, .5)), rms(seg(L1, 1.0, 1.15))
        check(b < a, "Warm echo: the repeats die away (feedback under 1)", [round(a, 4), round(b, 4)])
        _, _, b2 = bounce("echo-2", scene([E], "burst.wav"), [])
        check(b2 == b1, "byte-identical twice")
        L3, _, _ = bounce("echo-120", scene([E2], "short.wav"), [])
        L3b, _, _ = bounce("echo-330", scene([E], "short.wav"), [])
        if L3 is not None and L3b is not None:
            first = lambda L: next((i for i in range(int(.07 * SR), len(L)) if abs(L[i]) > .01), -1) / SR
            check(abs(first(L3) - .12) < .01 and abs(first(L3b) - .33) < .01, "the Time knob moves the echo (a 50 ms burst repeats at 120 ms, at 330 ms)", [round(first(L3), 3), round(first(L3b), 3)])
    H0, _, _ = bounce("dry-hi", scene([], "hi.wav"), [])
    L4, R4, _ = bounce("lowpass", scene([LPF], "hi.wav"), [])
    if H0 is not None and L4 is not None:
        check(not nan(L4) and peak(L4) < 1, "low-pass: no NaN, sane level")
        r = rms(seg(L4, 1, 3)) / rms(seg(H0, 1, 3))
        check(0 < r < .1, "low-pass at 300 Hz takes a 5 kHz tone down by more than 20 dB", round(20 * math.log10(max(r, 1e-9)), 1))
    L5, R5, _ = bounce("tremolo", scene([TR], "long.wav"), [])
    if L5 is not None:
        basic("tremolo", L5, R5)
        w = [rms(seg(L5, 1 + k * .025, 1.025 + k * .025)) for k in range(40)]
        check(max(w) > 3 * min(w) and min(w) < .02, "an lfo on the gain makes a tremolo (4 Hz)", [round(min(w), 4), round(max(w), 4)])
    L6, R6, _ = bounce("big", scene([BG], "burst.wav"), [])
    if L6 is not None:
        basic("comp + drive + pan + reverb", L6, R6, .2)
        check(rms(seg(L6, 1.0, 2.0)) > 1e-3, "the reverb leaves a tail after the burst", round(rms(seg(L6, 1.0, 2.0)), 5))
        check(rms(seg(L6, 0, .5)) > 1.05 * rms(seg(R6, 0, .5)), "the pan (-0.3) leans left", [round(rms(seg(L6, 0, .5)), 4), round(rms(seg(R6, 0, .5)), 4)])
    L7, R7, _ = bounce("loud", scene([LD], "long.wav"), [])
    if L7 is not None:
        check(not nan(L7) and peak(L7 + R7) <= 10 ** (-1 / 20) + 1e-6, "a 64x device: the safety stage keeps it under -1 dB", round(peak(L7 + R7), 4))
        check(rms(seg(L7, .3, 1.3)) < 1e-3, "and its auto-mute silences it (+30 dB for longer than 50 ms)", round(rms(seg(L7, .3, 1.3)), 6))
if _E:
    try: _E[0].p.kill()
    except Exception: pass
print("np_userdev_check: %d/%d" % (sum(results), len(results)))
if not all(results): print("FAIL np_userdev_check"); sys.exit(1)
