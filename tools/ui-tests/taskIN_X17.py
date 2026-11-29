"""Task IN-X17 (lane E): band listen on any spectrum.
# for: task IN-X17
  python3 tools/ui-tests/taskIN_X17.py [repo dir]"""
# for: task IN-X17
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'remake'))
from alab import AudioLab
ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
al = AudioLab(os.path.join(ROOT, 'index.html'), 2194, 1139); al.start(); pg = al.page
ERR = []; pg.on('pageerror', lambda e: ERR.append(str(e))); pg.on('console', lambda m: ERR.append(m.text) if m.type == 'error' else None)
N = [0, 0]
def ck(n, ok, i=''):
    N[0] += 1; N[1] += bool(ok); print('  ok  ' if ok else '  FAIL', n, i)
R = al.run
ck('INB and the hook are there', R("typeof INB==='object'&&typeof MX_HOOKS.bandFilter==='function'"))
R("(async()=>{try{await ctx.resume()}catch(e){}})();0"); pg.wait_for_timeout(300)
ck('the drawer is wrapped', R("INB.wrapped===true"))
ck('off by default, no filter', R("!INB.on&&!INB.f"))
R("inbSet(800,200);0")
ck('a band is set, ends swapped into order', R("INB.on&&INB.lo===200&&INB.hi===800&&!!INB.f"))
R("inbSet(1000,1001);0")
ck('a too narrow band is widened', R("INB.hi/INB.lo>1.15"))
# audio: a 100 Hz and a 5 kHz tone through the band 3 kHz to 8 kHz: only 5 kHz survives
v = R("""(async()=>{const oc=new OfflineAudioContext(1,48000,48000),f=MX_HOOKS.bandFilter(oc,3000,8000,4);
 for(const hz of[100,5000]){const o=oc.createOscillator();o.frequency.value=hz;const g=oc.createGain();g.gain.value=.5;o.connect(g);g.connect(f.in);o.start()}
 const lo=oc.createOscillator();f.out.connect(oc.destination);const b=await oc.startRendering();const d=b.getChannelData(0);let s=0;for(let i=24000;i<48000;i++)s+=d[i]*d[i];return Math.sqrt(s/24000)})()""")
ck('the band passes the 5 kHz tone about as it is (RMS .35 +-.08)', abs(v - .354) < .08, v)
R("inbOff();0")
ck('off again, plain path', R("!INB.on&&!INB.f"))
ck('no console errors', not ERR, ERR[:3])
print('%d of %d checks pass' % (N[1], N[0])); sys.exit(0 if N[0] == N[1] else 1)
