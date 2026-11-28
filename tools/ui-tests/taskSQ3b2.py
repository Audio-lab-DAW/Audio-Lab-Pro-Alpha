# for: task SQ3b part b (lane N) and the user's decision R1
"""The Hi-Fi read in the grain worklets (al-grain, al-emit, al-vgrain), and R1 (a song without its own setting is Hi-Fi on).
- the worklet read SQRD (from window.SQ_WL) against the linear read, on a 0.5 sine read at +7 semitones (1, 5, 10 kHz), the research
  doc's analyser (alias_report): linear like the research doc, SQRD under -60 dB; the level kept; a constant stays the constant;
- the three instruments in a render (renderMix, 48 kHz, notes 67 to 84): Hi-Fi on differs from Hi-Fi off (the hook reaches the
  worklet), no NaN, level within 1 dB of Hi-Fi off, two renders the same bits;
- R1: a song without S.sq is Hi-Fi on, its devices follow it; the old-song note is gone; no console errors.
  python3 tools/ui-tests/taskSQ3b2.py [repo dir]"""
import sys, os, json, base64, hashlib
import numpy as np
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
sys.path.insert(0, os.path.join(ROOT, 'tools', 'engine-lab', 'ae1')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'remake'))
from anal import alias_report
from alab import AudioLab
N = [0, 0]; FAIL = []
def ck(name, ok, info=''):
    N[0] += 1
    if ok: N[1] += 1
    else: FAIL.append(name); print('  FAIL', name, str(info)[:400])
al = AudioLab(os.path.join(ROOT, 'index.html')); al.start()
ck('R1: a song without its own setting is Hi-Fi on', al.run("JSON.stringify([sqProj({}),sqProj({sq:'classic'}),sqOf({preset:'sampler'},{})])") == '["clean","classic","clean"]')
ck('R1: the old-song note is gone', al.run("JSON.stringify(typeof sqOldNote==='undefined'&&!SQL.old)") == 'true')
ck('the read is in the worklet bundle and the three hooks are in place', al.run("JSON.stringify(typeof SQ_WL==='string'&&GWL.includes('SQRD(c0')&&EWL.includes('SQRD(c,ps0')&&VGWL.includes('SQRD(c,pos,inc,1)')&&typeof SQ_WL==='string'&&SQ_WL.includes('SQR4'))") == 'true')
RD = """(([f,inc,lin,dc])=>{const sr=48000,n=sr*3,c=new Float32Array(Math.ceil(n*inc)+64);for(let i=0;i<c.length;i++)c[i]=dc?.5:.5*Math.sin(2*Math.PI*f*i/sr);
 const SQRD=new Function(SQ_WL+';return SQRD')(),o=new Float32Array(sr);for(let i=0;i<sr;i++){const pos=(i+sr/2)*inc,pi=pos|0;o[i]=lin?c[pi]+(c[pi+1]-c[pi])*(pos-pi):SQRD(c,pos,inc,0)}
 const u8=new Uint8Array(o.buffer);let s='';for(let i=0;i<u8.length;i+=32768)s+=String.fromCharCode.apply(null,u8.subarray(i,i+32768));return btoa(s)})(%s)"""
dec = lambda x: np.frombuffer(base64.b64decode(x), np.float32).astype(np.float64)
r7 = 2 ** (7 / 12)
print('  the worklet read at +7 semitones (linear / Hi-Fi):')
for f in (1000, 5000, 10000):
    lin = dec(al.run(RD % json.dumps([f, r7, True, False]))); hi = dec(al.run(RD % json.dumps([f, r7, False, False])))
    rl = alias_report(lin, 48000, f * r7, harmonics=1); rh = alias_report(hi, 48000, f * r7, harmonics=1)
    lv = 20 * np.log10(np.sqrt(2 * np.mean(hi ** 2)) / .5)
    print(f'   {f} Hz -> {f*r7:.0f} Hz: linear {rl["alias_db"]:.1f} dB, Hi-Fi {rh["alias_db"]:.1f} dB, level {lv:+.3f} dB')
    ck(f'{f} Hz: linear reads like the research doc', abs(rl['alias_db'] - {1000: -63.9, 5000: -35.5, 10000: -22.2}[f]) < 1.5, rl['alias_db'])
    ck(f'{f} Hz: the Hi-Fi read under -60 dB, the level within 0.1 dB', rh['alias_db'] < -60 and abs(lv) < .1, (rh['alias_db'], lv))
x = dec(al.run(RD % json.dumps([0, r7, False, True])))
ck('a constant stays the constant', np.max(np.abs(x - .5)) < 1e-6, np.max(np.abs(x - .5)))
notes = [{'p': p, 's': i, 'l': .9, 'v': .8} for i, p in enumerate((67, 72, 76, 79, 84, 79, 76, 72))]
rms = lambda x: float(np.sqrt(np.mean(x.astype(np.float64) ** 2)))
print('  the instruments in a render (48 kHz):')
for name, pre, ov in (('Sampler grains', 'sampler', {'mode': 'grain'}), ('Emit', 'emit', {}), ('Vector Grain', 'vgrain', {})):
    res = {}
    for q in ('classic', 'clean', 'clean2'):
        al.build({'bpm': 120, 'tracks': [{'name': name, 'preset': pre, 'clips': [{'start': 0, 'len': 8, 'notes': notes}], **({'inst': ov} if ov else {})}]})
        al.run("S.tracks[0].inst.quality=%s;0" % json.dumps(q.rstrip("2")))
        x, sr = al.render(b0=0, b1=8, sr=48000, tail=1)
        res[q] = (20 * np.log10(max(rms(x), 1e-12)), hashlib.md5(x.tobytes()).hexdigest()[:12], int(np.isnan(x).sum()))
    print(f'   {name}: Hi-Fi off {res["classic"][0]:.3f} dB, on {res["clean"][0]:.3f} dB')
    ck(f'{name}: Hi-Fi on reaches the worklet (the render differs from Hi-Fi off), no NaN', res['clean'][1] != res['classic'][1] and res['clean'][2] == 0 and res['clean'][0] > -80, res)
    ck(f'{name}: level within 1 dB of Hi-Fi off', abs(res['clean'][0] - res['classic'][0]) < 1, res)
    ck(f'{name}: two renders with Hi-Fi on give the same bits', res['clean'][1] == res['clean2'][1], res)
ck('no console errors', not al.errors, al.errors)
al.stop()
print(f'taskSQ3b2: {N[1]}/{N[0]} passed' + ('' if not FAIL else '; failed: ' + '; '.join(FAIL)))
sys.exit(0 if not FAIL else 1)
