#!/usr/bin/env python3
# for: task SND-8b
"""Task SND-8b (lane L): free-drawn pitch and level curves of the Kick designer. python3 tools/ui-tests/taskSND_8b.py [index.html]"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
SRC = open(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../index.html')), encoding='utf-8').read()
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info)
    else: FAIL.append(m); print('FAIL ', m, info)
JS = """async()=>{const sr=44100,out={};
const fp=x=>{let h=2166136261>>>0;const u=new Uint32Array(new Float32Array(x).buffer);for(let i=0;i<u.length;i++)h=(Math.imul(h^u[i],16777619))>>>0;return h};
const kb=(ov,tr)=>kickRender({...kickParams('psyzap'),...ov},sr,tr||0).getChannelData(0).slice();
/* zero-crossing frequency of a window */
const zf=(x,a,b)=>{a=Math.floor(a*sr);b=Math.floor(b*sr);let z=0,f=-1,l=-1;for(let i=a+1;i<b;i++)if(x[i-1]<=0&&x[i]>0){const fr=i-1+(-x[i-1])/(x[i]-x[i-1]);if(f<0)f=fr;l=fr;z++}return z>1?(z-1)*sr/(l-f):0};
const rms=(x,a,b)=>{let s=0;a=Math.floor(a*sr);b=Math.min(x.length,Math.floor(b*sr));for(let i=a;i<b;i++)s+=x[i]*x[i];return Math.sqrt(s/Math.max(1,b-a))};
const k0=kb({});out.kfp=fp(k0);out.kfpNull=fp(kb({pc:null,ac:null}));out.kfpOne=fp(kb({pc:[[0,0]],ac:[[0,1]]}));
const tune=kickParams('psyzap').tune,fE=hz(tune);out.fE=fE;
/* flat pitch curve at +12 st for 0.2 s then to 0 */
const P=[[0,12],[.2,12],[.21,0],[.4,0]];const kp=kb({pc:P,drive:0,click:0,len:.4});out.fHigh=zf(kp,.05,.15);out.fLow=zf(kp,.3,.38);out.pcDiff=fp(kp)!==fp(kb({drive:0,click:0,len:.4}));
out.pcKey=[zf(kb({pc:P,drive:0,click:0,len:.4},12),.05,.15),zf(kp,.05,.15)];
/* level curve: constant 0.5 against the default */
const ka=kb({ac:[[0,.2],[1,.2]],drive:0,click:0}),kd=kb({drive:0,click:0});out.acLow=[rms(ka,.05,.25),rms(kd,.05,.25)];out.acFin=ka.every(Number.isFinite);
/* a rising level curve: the late part louder than the early part */
const kr=kb({ac:[[0,0],[1,1]],drive:0,click:0});out.acRise=[rms(kr,.02,.08),rms(kr,.2,.26)];
/* drawing in the real UI */
const t=T('inst','kick','Kick','#ff6b6b',{...kickParams('psyzap')},.9);out.hasT=!!t;
return out}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"]); pg = b.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script("localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))")
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(1500)
    pg.evaluate("c=>AudioLab.run(c)", "(" + JS.replace("const t=T('inst','kick','Kick','#ff6b6b',{...kickParams('psyzap')},.9);out.hasT=!!t;", "") + ")().then(r=>{window.__r=JSON.stringify(r)})"); pg.wait_for_function("()=>window.__r", timeout=120000)
    R = json.loads(pg.evaluate("()=>window.__r")); print(json.dumps(R)[:1200])
    ok(R['kfp'] == R['kfpNull'] == R['kfpOne'], 'no curve (or a one-point curve): the kick is bit for bit the old one', R['kfp'])
    ok(abs(R['fLow'] / R['fE'] - 1) < .03, 'pitch curve: the end holds the set note (%.1f Hz vs %.1f)' % (R['fLow'], R['fE']))
    ok(abs(R['fHigh'] / (R['fE'] * 2) - 1) < .03, 'pitch curve: +12 st plateau is one octave up (%.1f Hz)' % R['fHigh'])
    ok(R['pcDiff'], 'pitch curve changes the sound')
    ok(abs(R['pcKey'][0] / R['pcKey'][1] - 2) < .06, 'pitch curve follows key tracking (+12 st doubles it)', [round(x, 1) for x in R['pcKey']])
    ok(R['acFin'] and .95 < R['acLow'][0] / R['acLow'][1] < 2.2, 'flat level curve: finite, normalised like any kick (the peak is set after the curve)', [round(x, 3) for x in R['acLow']])
    ok(R['acRise'][1] > R['acRise'][0] * 3, 'rising level curve: the late part is louder', [round(x, 3) for x in R['acRise']])
    # UI: select a Kick track, switch Draw on, draw a stroke in the graph
    def run(code):
        pg.evaluate("c=>{window.__k=null;return AudioLab.run(c)}", code); pg.wait_for_function("()=>window.__k!==null", timeout=20000); return pg.evaluate("()=>window.__k")
    run("(()=>{const t=S.tracks.find(t=>t.inst&&t.inst.preset==='kick');if(!t)throw new Error('no kick track');selT=t.id;renderFx();window.__k='ok'})()")
    pg.wait_for_timeout(500)
    cv = pg.query_selector('canvas.kviz')
    ok(cv is not None, 'the Kick graph is on screen')
    if cv:
        pg.click('[data-kk=draw]'); bx = cv.bounding_box()
        pg.mouse.move(bx['x'] + 10, bx['y'] + 20); pg.mouse.down()
        for i in range(1, 40): pg.mouse.move(bx['x'] + 10 + i * 4, bx['y'] + 20 + i * 2)
        pg.mouse.up(); pg.wait_for_timeout(300)
        st = run("(()=>{const I=curKick();window.__k=JSON.stringify({pc:I.pc,tune:I.tune})})()")
        k = json.loads(st); print(json.dumps(k)[:300])
        ok(k['pc'] and len(k['pc']) >= 5 and k['pc'][-1][1] == 0 and float(k['tune']).is_integer(), 'drawing stores a pitch curve ending on a whole note', k['tune'])
        ok(k['pc'][0][1] > k['pc'][-1][1], 'drawn curve starts high and falls')
        pg.click('[data-km=amp]'); bx = cv.bounding_box()
        pg.mouse.move(bx['x'] + 10, bx['y'] + 30); pg.mouse.down()
        for i in range(1, 30): pg.mouse.move(bx['x'] + 10 + i * 5, bx['y'] + 30 + i * 2)
        pg.mouse.up(); pg.wait_for_timeout(300)
        st = run("(()=>{const I=curKick();window.__k=JSON.stringify({ac:I.ac})})()")
        k2 = json.loads(st); ok(k2['ac'] and len(k2['ac']) >= 5 and all(0 <= a[1] <= 1 for a in k2['ac']), 'drawing in Amp stores a level curve')
        pg.click('[data-kk=clr]'); pg.wait_for_timeout(200)
        st = run("(()=>{const I=curKick();window.__k=JSON.stringify({ac:!!I.ac,pc:!!I.pc})})()")
        k3 = json.loads(st); ok(k3 == {'ac': False, 'pc': True}, 'Reset removes the curve of the current view only', k3)
    ok(errs == [], 'no page errors', errs[:2])
    b.close()
print('%d/%d' % (N[1], N[0])); sys.exit(0 if not FAIL else 1)
