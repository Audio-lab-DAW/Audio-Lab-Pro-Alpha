# for: task SND-18c
"""Task SND-18c (18b part 2, B18): the live Growl voice. python3 tools/ui-tests/taskSND_18c.py [index.html]
Checks: the offline render is bit for bit the old one (pins), the worklet plays the same note as the render, knobs act on a sounding note,
a held note sustains and releases, CPU per voice, no NaN."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
args = sys.argv[1:]
SRC = open(next((a for a in args if a.endswith('.html')), os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../index.html')), encoding='utf-8').read()
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info)
    else: FAIL.append(m); print('FAIL ', m, info)
# pins of the render before the voice class (grwRender, 128 bpm, 0.5 s, note 40 or 72 for screech): [length, hash]
PIN = {'init|0': 1545820882, 'init|1': 3217833030, 'yoi|0': 4291670122, 'yoi|1': 1486454551, 'screech|0': 2673357098, 'screech|1': 3632110752, 'chair|0': None, 'neuro|1': None}
JS_PIN = """()=>{const out={};for(const k of Object.keys(GWPRE)){for(const hq of[0,1]){const I=grwParams(k),P=grwPar(I);delete P.gain;const d=grwRender(P,hz(k==='screech'?72:40),.5,48000,128,hq);let h=0;for(const c of d)for(let i=0;i<c.length;i++)h=(Math.imul(h^(Math.round(c[i]*1e6)|0),16777619)>>>0);out[k+'|'+hq]=h}}return out}"""
JS_WK = """async(o)=>{const sr=48000,_ps=pvSend;pvSend=(st,m)=>_ps(st,m&&m.P?{...m,sw:1}:m);
 const I=grwParams(o.pre);Object.assign(I,o.set||{});I.quality=o.hq?'clean':'classic';const note=o.note||40,dur=o.dur||.5;
 const oc=new OfflineAudioContext(2,sr,sr);await wlLoad(oc);grwPlay2(oc,I,{triv:1,dest:oc.destination},note,0,dur,1,0,1);const r=await oc.startRendering();pvSend=_ps;
 const P=grwPar(I);const ref=grwRender(P,hz(note),dur,sr,S.bpm,sqHq(I)),g=(I.gain??.6)*1.25,y=r.getChannelData(0),z=r.getChannelData(1);
 let e=0,n=0,fin=true,rm=0;const M=Math.min(ref[0].length,y.length)-300;for(let i=0;i<M;i++){if(!isFinite(y[i])||!isFinite(z[i]))fin=false;const d=y[i]-ref[0][i]*g;e+=d*d;n+=(ref[0][i]*g)**2;rm+=y[i]*y[i]}
 return{fin,err:Math.sqrt(e/Math.max(n,1e-20)),rms:Math.sqrt(rm/M)}}"""
JS_VOICE = """()=>{const K=sndKitCore(),V=sndGrwMake(K,GWRT,GWVW),sr=48000,o=new Float64Array(2),res={};
 const mk=(pre,hq,dOff)=>{const P=Object.assign({bpm:128},grwPar(grwParams(pre)));return[new V(P,hz(40),8,sr,hq,dOff===undefined?Infinity:dOff),P]};
 const run=(v,n)=>{let s=0,pk=0,fin=true;for(let i=0;i<n;i++){v.next(o);if(!isFinite(o[0])||!isFinite(o[1]))fin=false;s+=o[0]*o[0];pk=Math.max(pk,Math.abs(o[0]))}return{rms:Math.sqrt(s/n),pk,fin}};
 /* knobs live: same voice twice, the second gets Tone turned down after 0.3 s */
 {const[a]=mk('init',0),[b,Pb]=mk('init',0);const A=[],B=[];for(let i=0;i<24000;i++){a.next(o);A.push(o[0]);b.next(o);B.push(o[0])}
  let same=true;for(let i=0;i<14400;i++)if(A[i]!==B[i])same=false;b.setP(Object.assign({},Pb,{tone:500,drive:100}));const A2=[],B2=[];for(let i=0;i<9600;i++){a.next(o);A2.push(o[0]);b.next(o);B2.push(o[0])}
  /* first differences measure the high content */
  const hf=x=>{let s=0;for(let i=1;i<x.length;i++)s+=(x[i]-x[i-1])**2;return s/x.length};
  let diff=0;for(let i=0;i<2400;i++)diff=Math.max(diff,Math.abs(A2[i]-B2[i]));res.live={same,diff,hfA:hf(A2.slice(4800)),hfB:hf(B2.slice(4800)),fin:B2.every(isFinite)}}
 /* held note: sustains, then releases and finishes */
 {const[v]=mk('wub',1);const r1=run(v,48000),r2=run(v,48000);v.rel();let n=0;while(!v.done&&n<48000*4){v.next(o);n++}res.held={r1:r1.rms,r2:r2.rms,fin:r1.fin&&r2.fin,done:v.done,tail:n/sr,rel:Pb0()}}
 function Pb0(){return grwPar(grwParams('wub')).r}
 /* CPU per voice, Hi-Fi on and off, a busy preset */
 for(const hq of[0,1]){const[v]=mk('tear',hq);const t0=performance.now();run(v,48000*2);res['ms'+hq]=(performance.now()-t0)/2}
 return res}"""
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required']); pg = b.new_page(viewport={'width': 1400, 'height': 900}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script("localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))")
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(2000)
    def run(js, arg=None):
        pg.evaluate("()=>{window.__r=null}")
        pg.evaluate("c=>AudioLab.run(c)", "(%s)(%s).then?0:0;Promise.resolve((%s)(%s)).then(r=>{window.__r=JSON.stringify(r)}).catch(e=>{window.__r=JSON.stringify({err:String(e)})})" % (js, json.dumps(arg), js, json.dumps(arg)) if False else "Promise.resolve((%s)(%s)).then(r=>{window.__r=JSON.stringify(r)}).catch(e=>{window.__r=JSON.stringify({err:String(e)})})" % (js, json.dumps(arg)))
        pg.wait_for_function("()=>window.__r", timeout=300000); return json.loads(pg.evaluate("()=>window.__r"))
    h = run(JS_PIN)
    ok(all(h.get(k) == v for k, v in PIN.items() if v), 'the offline render is bit for bit the render before the voice class (6 pins)', {k: h.get(k) for k in PIN if PIN[k]})
    ok(len(h) >= 56, 'every preset renders in both modes', len(h))
    for pre, hq, note in [('init', 0, 40), ('yoi', 1, 40), ('chair', 0, 52), ('neuro', 1, 36)]:
        a = run(JS_WK, {'pre': pre, 'hq': hq, 'note': note, 'dur': .5})
        ok(a['fin'] and a['err'] < .03 and a['rms'] > .01, 'the worklet plays %s (Hi-Fi %d) like the render' % (pre, hq), a)
    v = run(JS_VOICE)
    L = v['live']; ok(L['same'] and L['fin'], 'two voices are the same until a knob is moved', L['same'])
    ok(L['diff'] > .02 and L['hfB'] < L['hfA'] * .8, 'Tone and Drive turned on a sounding note change it within 50 ms and darken it', (round(L['diff'], 3), L['hfA'], L['hfB']))
    H = v['held']; ok(H['fin'] and H['r2'] > .05 and abs(H['r2'] - H['r1']) / H['r1'] < .6, 'a held note keeps sounding (1 s and 2 s, loudness near)', (round(H['r1'], 3), round(H['r2'], 3)))
    ok(H['done'] and H['tail'] < H['rel'] * 3 + .2, 'after the key is up the note fades out and the voice ends', (H['tail'], H['rel']))
    print('cpu ms per second of one voice (Tearout): Hi-Fi off %.2f, on %.2f' % (v['ms0'], v['ms1']))
    ok(v['ms0'] < 90 and v['ms1'] < 300, 'one voice stays under 9 % (off) and 30 % (Hi-Fi) of a core on this slow test machine', (round(v['ms0'], 1), round(v['ms1'], 1)))
    # the page: a Growl track, a held live note, a knob turned while it sounds
    pg.evaluate('r => AudioLab.build(r)', {'tracks': [{'name': 'G', 'preset': 'growl', 'clips': []}]}); pg.wait_for_timeout(500)
    r = run("async()=>{const t=S.tracks.find(x=>x.inst&&x.inst.preset==='growl');ensureCtx();await ctx.resume();const h=voiceOn(t,40,.9);await new Promise(r=>setTimeout(r,900));const m=GRWS.get(ctx),st=m&&[...m.values()][0];const a=!!(st&&st.node),s0=st&&st.sig;t.inst.tone=800;changed(false);await new Promise(r=>setTimeout(r,100));const b=st&&st.sig!==s0;h.off();await new Promise(r=>setTimeout(r,300));return{node:a,pushed:b,pooled:pvAny(t.inst),n:m?m.size:0}}")
    ok(r.get('node') and r.get('pushed') and r.get('pooled'), 'a held live note plays in the worklet and a knob reaches it at once', r)
    ok(not errs, 'no page errors', errs); b.close()
print('%d of %d' % (N[1], N[0])); sys.exit(0 if N[1] == N[0] else 1)
