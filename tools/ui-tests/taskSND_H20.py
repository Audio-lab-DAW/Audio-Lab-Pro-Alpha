#!/usr/bin/env python3
# for: task SND H20
"""Knob change -> change in the rendered output, for the pooled voice engine (Plant). An offline render holds one note; at 0.5 s a knob is turned
(through the same live pass the app runs on every change). Prints the time until the output differs (ms) and checks the change is smooth (no click).
Usage: python3 taskSND_H20.py [index.html] [--measure]   (no live pass in the file = the old behaviour: the held note never changes)"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
SRC = open(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../index.html')), encoding='utf-8').read()
JS = """async()=>{const sr=44100,T0=.5,out={};
 const cases={morph:[{morph:.05},{morph:.95}],sub:[{sub:0},{sub:90}],noise:[{noise:0},{noise:90}],cut:[{cut:6000},{cut:500}],res:[{res:1},{res:12}],det:[{det:2},{det:40}],width:[{width:10},{width:100}],gain:[{gain:.5},{gain:.1}],fm:[{fm:0},{fm:80}],lamt:[{lamt:0},{lamt:80}]};
 const render=async(a,b,live)=>{const I={preset:'plant',...plantParams('psybass'),w1:'sawtooth',w2:'square',uni:3,det:15,width:60,sub:0,noise:0,space:0,lamt:0,fm:0,morph:.5,cut:6000,res:1,fenv:0,a:.001,d:.3,s:1,r:.1,gain:.5,...a};
  const oc=new OfflineAudioContext(2,sr*2,sr);await wlLoad(oc);const ch={triv:1,dest:oc.destination};pvPlay(oc,I,ch,52,0,1.7,1,0);
  oc.suspend(T0).then(()=>{Object.assign(I,b);if(live&&typeof sndLvAll==='function')sndLvAll(oc);oc.resume()});
  const r=await oc.startRendering();return[r.getChannelData(0).slice(),r.getChannelData(1).slice()]};
 for(const[k,[a,b]] of Object.entries(cases)){const x=await render(a,a,0),y=await render(a,b,1),z=await render(a,b,0);
  const n=Math.floor(sr*T0),first=(u,w)=>{for(let i=n;i<u[0].length;i++)if(Math.abs(u[0][i]-w[0][i])>1e-4)return(i-n)/sr*1000;return null};
  let mx=0,m0=0;for(let i=n;i<n+Math.floor(sr*.2);i++){mx=Math.max(mx,Math.abs(y[0][i]-y[0][i-1]));m0=Math.max(m0,Math.abs(x[0][i]-x[0][i-1]))}
  const rmsd=(u,w)=>{let s=0;for(let i=n+sr*.1|0;i<n+sr*.3;i++)s+=(u[0][i]-w[0][i])**2;return Math.sqrt(s/(sr*.2))};
  out[k]={ms:first(y,x),held_old:first(z,x),diffRms:+rmsd(y,x).toFixed(4),maxStep:+mx.toFixed(4),baseStep:+m0.toFixed(4)}}
 return out}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"]); pg = b.new_page(viewport={'width': 1200, 'height': 800}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script("localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))")
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(2000)
    res = pg.evaluate("c=>AudioLab.run(c)", "(" + JS + ")().then(r=>{window.__r=JSON.stringify(r)})")
    pg.wait_for_function("()=>window.__r", timeout=240000); R = json.loads(pg.evaluate("()=>window.__r"))
    live = 'sndLvAll' in SRC
    bad = []
    for k, v in R.items():
        print(f"{k:6s} change heard after {v['ms']} ms   (held note without live pass: {v['held_old']})   diff rms {v['diffRms']}  biggest sample step {v['maxStep']} (unchanged note {v['baseStep']})")
        if live and (v['ms'] is None or v['ms'] > 25): bad.append(k + ' late')
        if live and v['maxStep'] > v['baseStep'] * 1.6 + .02: bad.append(k + ' click')
    print('page errors', errs[:3]); b.close()
    if live and (bad or errs): print('FAIL', bad); sys.exit(1)
    print('PASS' if live else 'old build (measure only)')
