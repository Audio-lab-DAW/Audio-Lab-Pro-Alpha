"""Task FT-F18b (lane C): Kick and bass lab, part 2: the Phase Rotate effect and the lab's one-click fixes (rotate, shorten, lock).
Checks: Phase Rotate keeps the level and lags the phase by Shift at the Reference (offline renders of a sine); the lab's search filter equals
the device's output; the fixes in the lab (each one undo step) and what they change.  python3 tools/ui-tests/taskFT_F18b.py [repo dir]"""
# for: task FT-F18b (lane C)
import sys, os, json, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'remake'))
from alab import AudioLab
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
N = [0, 0]; FAIL = []
def ck(name, ok, info=''):
    N[0] += 1
    if ok: N[1] += 1; print('  ok  ', name, info if info != '' else '')
    else: FAIL.append(name); print('  FAIL', name, info)
al = AudioLab(os.path.join(ROOT, 'index.html')); al.start(); pg = al.page; R = al.run
errs = []
pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
pg.on('pageerror', lambda e: errs.append(str(e)))
print('version', al.version)
# 1. the device on a sine, offline
for deg, hz, f in ((40, 50, 50), (120, 46.2, 46.2), (300, 60, 60), (0, 50, 50)):
    m = json.loads(R("""(async()=>{const sr=48000,n=sr*2,c=new OfflineAudioContext(1,n,sr),o=c.createOscillator();o.frequency.value=%s;const X=NDN.ftrot(c);X.set({deg:%s,hz:%s});
       o.connect(X.in);X.out.connect(c.destination);o.start();const y=(await c.startRendering()).getChannelData(0);let s=0,co=0,e=0;
       for(let i=sr;i<n;i++){const t=i/sr,w=2*Math.PI*%s*t;s+=y[i]*Math.sin(w);co+=y[i]*Math.cos(w);e+=y[i]*y[i]}const amp=Math.sqrt(2*e/(n-sr));
       return JSON.stringify({lag:((-Math.atan2(co,s)*180/Math.PI)%%360+360)%%360,db:20*Math.log10(amp)})})()""" % (f, deg, hz, f)))
    lag = m['lag'] if m['lag'] < 359.5 else m['lag'] - 360
    ck('Phase Rotate %d° at %g Hz: lag %.2f°, level %+.3f dB' % (deg, hz, lag, m['db']), abs(lag - deg) < 1.5 and abs(m['db']) < .02)
d = R("""(async()=>{const sr=48000,n=sr,c=new OfflineAudioContext(1,n,sr),b=c.createBuffer(1,n,sr),x=b.getChannelData(0);let s=1;for(let i=0;i<n;i++){s=(s*16807)%2147483647;x[i]=s/2147483647-.5}
   const src=c.createBufferSource();src.buffer=b;const X=NDN.ftrot(c);X.set({deg:140,hz:48});src.connect(X.in);X.out.connect(c.destination);src.start();const y=(await c.startRendering()).getChannelData(0);
   const z=FT_HOOKS.kickBassLab.rotRun(x,FT_HOOKS.kickBassLab.rotF0(140,48,sr),sr);let m=0;for(let i=0;i<n;i++)m=Math.max(m,Math.abs(y[i]-z[i]));return m})()""")
ck('the lab\'s search filter equals the device (noise, worst %.2e)' % d, d < 1e-4)
ck('Phase Rotate is in the effects list with tooltips for its knobs', R("!!FXDEF.ftrot&&FXDEF.ftrot.dial.length===2&&FBG.some(g=>g[2].includes('ftrot'))"))
# 2. the lab
BPM = 120
tr = [{'name': 'Kick', 'preset': 'kick', 'vol': 1.0, 'inst': {'tune': 30}, 'clips': [{'start': 0, 'len': 16, 'notes': [{'p': 36, 's': b, 'l': .25, 'v': .9} for b in range(16)]}]},
      {'name': 'Bass', 'preset': 'saw', 'vol': .8, 'clips': [{'start': 0, 'len': 16, 'notes': [{'p': 30, 's': b + q, 'l': 0.2, 'v': 0.8} for b in range(16) for q in (.25, .5, .75)]}]}]
al.build({'bpm': BPM, 'tracks': tr}); R("PR.root=6;PR.scale='minor';pos=9;0")
def wait():
    pg.wait_for_function("""()=>{const W=document.getElementById('niKB');if(!W||W.hidden||!NI.kbv.r)return false;const l=FT_HOOKS.kickBassLab.last();return !!(l&&l.r===NI.kbv.r&&l.c&&'best' in l)}""", timeout=40000); pg.wait_for_timeout(150)
def fixes(): return R("[...document.querySelectorAll('#niKB .ftkbfx button')].filter(b=>!b.hidden).map(b=>b.textContent+'|'+(b.title.length>20))")
R("SCM.get('ni.kickBass').run();0"); wait(); fx = fixes(); print('   ', fx)
best = json.loads(R("JSON.stringify(FT_HOOKS.kickBassLab.last().best)")); print('    best', best)
ck('the fixes show with tooltips: shorten the kick to 115 ms, lock', 'Shorten the kick to 115 ms|true' in fx and 'Lock the bass to the kick|true' in fx, fx)
u0 = R("UNDO.length")
if any(x.startswith('Rotate the bass') for x in fx):
    pg.click('#niKB [data-fk="rot"]'); pg.wait_for_timeout(200); wait()
    dv = json.loads(R("JSON.stringify(S.tracks.find(t=>t.name==='Bass').fx.filter(f=>f.type==='ftrot').map(f=>f.p))"))
    after = R("FT_HOOKS.kickBassLab.last().c.life.r")
    ck('rotate: one Phase Rotate on the bass, %d° at the kick note' % best['deg'], len(dv) == 1 and dv[0]['deg'] == best['deg'] and abs(dv[0]['hz'] - 46.2) < .1, dv)
    ck('rotate: the measured low band is what the search promised (%+.3f, promised %+.3f)' % (after, best['r']), abs(after - best['r']) < .05)
    ck('rotate: one undo step', R("UNDO.length") == u0 + 1); R("undo();0"); pg.wait_for_timeout(100)
    ck('undo removes it', R("!S.tracks.find(t=>t.name==='Bass').fx.some(f=>f.type==='ftrot')"))
else:
    ck('a rotate suggestion only when it gains 0.15 or more', best['r'] - best['r0'] < .15 or best['r0'] >= .3, best)
R("NI_HOOKS.kickBassView.refresh();0"); wait(); u0 = R("UNDO.length")
pg.click('#niKB [data-fk="tail"]'); pg.wait_for_timeout(200); wait()
ck('shorten: the Kick designer Length is 0.115 s, one undo step', abs(R("S.tracks.find(t=>t.name==='Kick').inst.len") - .115) < 1e-9 and R("UNDO.length") == u0 + 1)
ov = json.loads(R("JSON.stringify(FT_HOOKS.kickBassLab.last().ov)"))
ck('shorten: the kick now ends before the next bass note (cut 0)', ov['cut'] == 0, ov)
R("undo();0"); pg.wait_for_timeout(100); R("NI_HOOKS.kickBassView.refresh();0"); wait(); u0 = R("UNDO.length")
LOWS = """(async()=>{const b=await renderMixChunked(48000,8,10,0,false,S.tracks.find(t=>t.name==='Bass').id,null,false),x=b.getChannelData(0),L=FT_HOOKS.kickBassLab.low(x,null,48000,120);
   const e=(a,z)=>{let s=0;for(let i=a;i<z;i++)s+=L[i]*L[i];return s};return JSON.stringify([e(6000+1200,6000+4800),e(18000+1200,18000+4800)])})()"""
g0 = json.loads(R(LOWS))
pg.click('#niKB [data-fk="lock"]'); pg.wait_for_timeout(200); wait()
vs = json.loads(R("JSON.stringify(S.tracks.find(t=>t.name==='Bass').fx.filter(f=>f.type==='ftvs').map(f=>f.p))"))
kid = R("S.tracks.find(t=>t.name==='Kick').id")
ck('lock: a Volume Shaper on the bass, started by the kick notes, lows under 120 Hz only, duck for the kick life',
   len(vs) == 1 and vs[0]['trig'] == 'note' and vs[0]['src'] == kid and vs[0]['bnd'] == 2 and vs[0]['x1'] == 120 and vs[0]['bs'] == '10' and abs(vs[0]['pts'][1]['x'] - .6) < 1e-6, vs)
ck('lock: one undo step and the button goes', R("UNDO.length") == u0 + 1 and 'Lock the bass to the kick|true' not in fixes())
g = json.loads(R(LOWS))
ck('lock: in an export the bass lows ring less inside the kick life than after it (ratio %.3f, was %.3f)' % (g[0] / g[1], g0[0] / g0[1]), g[0] / g[1] < .8 * g0[0] / g0[1])
ck('no console errors', not [e for e in errs if 'coi-serviceworker' not in e and 'favicon' not in e], errs[:5])
al.stop(); print('%d of %d' % (N[1], N[0]))
if FAIL: print('FAILED:', FAIL); sys.exit(1)
