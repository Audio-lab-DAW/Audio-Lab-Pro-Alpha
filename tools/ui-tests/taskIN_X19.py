"""Task IN-X19 (lane E): low-band correlation (LOW) beside the master's Stereo value.
# for: task IN-X19
  python3 tools/ui-tests/taskIN_X19.py [repo dir]"""
# for: task IN-X19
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
ck('INX is there', R("typeof INX==='object'"))
# 60 Hz in phase plus 3 kHz out of phase: whole signal near 0, low band near +1
v = R("""(()=>{const n=1024,a=new Float32Array(n),b=new Float32Array(n),b2=new Float32Array(n),sr=48000;for(let i=0;i<n;i++){const lo=Math.sin(2*Math.PI*60*i/sr)*.5,hi=Math.sin(2*Math.PI*3000*i/sr)*.5;a[i]=lo+hi;b[i]=lo-hi;b2[i]=-lo}
 return JSON.stringify([INX.low(a,b,n,sr),INX.low(a,b2,n,sr),INX.low(a,a,n,sr),INX.low(new Float32Array(n),new Float32Array(n),n,sr)])})()""")
import json; r = json.loads(v)
ck('low band in phase under out-of-phase highs reads about +1', r[0] > .9, r[0])
ck('low band in anti-phase reads about -1', r[1] < -.9, r[1])
ck('identical channels read +1', r[2] > .99, r[2])
ck('silence reads nothing', r[3] is None, r[3])
R("openMixer();0"); pg.wait_for_timeout(500)
t0 = R("(()=>{const w=document.getElementById('mixWin');const me=w.querySelector('.mxme .mxco');const a=new Float32Array(1024),b=new Float32Array(1024);for(let i=0;i<1024;i++){a[i]=b[i]=Math.sin(2*Math.PI*60*i/48000)*.5}for(let k=0;k<30;k++)INX.show(me,a,b,1024);const e=me.querySelector('.inlo');return e?e.textContent+'|'+e.className:null})()")
# task QA 1: read in the same call as the 30 readings; the live meter now feeds the box every frame (silence clears it, as designed), so a read one frame later saw the idle app's empty value
t = t0
ck('the LOW read-out is shown in green', t and t.startswith('LOW +1.00') and t.endswith('g'), t)
ck('no console errors', not ERR, ERR[:3])
print('%d of %d checks pass' % (N[1], N[0])); sys.exit(0 if N[0] == N[1] else 1)
