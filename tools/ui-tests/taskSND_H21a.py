#!/usr/bin/env python3
# for: task SND H21a
"""Knob change -> change in the rendered output, for the Sampler's grain engine. An offline render holds one note; at 0.5 s a knob is turned
(through the same live pass the app runs on every change). Prints the time until the output differs (ms) and checks the change is smooth (no click).
Also: a note that is still waiting (starts at 1.0 s) is rendered with the knob turned before it starts.
Usage: python3 taskSND_H21a.py [index.html]"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
SRC = open(next((a for a in sys.argv[1:] if not a.startswith('--')), os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../index.html')), encoding='utf-8').read()
JS = """async()=>{const sr=44100,T0=.5,out={};
 const base={preset:'sampler',...sampParams('cloud'),mode:'grain',gain:.6,cut:12000,res:.7,ftype:'lowpass',spray:20,lfoa:0,s:1,a:.01,r:.3};
 const cases={size:[{size:.05},{size:.3}],dens:[{dens:10},{dens:50}],pos:[{pos:.1},{pos:.8}],spray:[{spray:0},{spray:80}],prand:[{prand:0},{prand:90}],cut:[{cut:12000},{cut:500}],res:[{res:.7},{res:12}],
  gain:[{gain:.6},{gain:.15}],tune:[{tune:0},{tune:7}],lfoa:[{lfoa:0,cut:1500},{lfoa:90,cut:1500}],sus:[{s:1},{s:.2}],ftoff:[{ftype:'off'},{ftype:'lowpass',cut:600}]};
 const render=async(a,b,live,wait)=>{const I={...base,...a};
  const oc=new OfflineAudioContext(2,sr*2,sr);await wlLoad(oc);const ch={triv:1,dest:oc.destination};gvPlay(oc,I,ch,60,wait?1:0,wait?.6:1.7,1,0);
  oc.suspend(T0).then(()=>{Object.assign(I,b);if(live&&typeof sndLvAll==='function')sndLvAll(oc);oc.resume()});
  const r=await oc.startRendering();return[r.getChannelData(0).slice(),r.getChannelData(1).slice()]};
 for(const[k,[a,b]] of Object.entries(cases)){const x=await render(a,a,0),y=await render(a,b,1),z=await render(a,b,0);
  const n=Math.floor(sr*T0),first=(u,w)=>{for(let i=n;i<u[0].length;i++)if(Math.abs(u[0][i]-w[0][i])>1e-4)return(i-n)/sr*1000;return null};
  let mx=0,m0=0;for(let i=n;i<n+Math.floor(sr*.2);i++){mx=Math.max(mx,Math.abs(y[0][i]-y[0][i-1]));m0=Math.max(m0,Math.abs(x[0][i]-x[0][i-1]))}
  const rmsd=(u,w)=>{let s=0;for(let i=n+sr*.1|0;i<n+sr*.3;i++)s+=(u[0][i]-w[0][i])**2;return Math.sqrt(s/(sr*.2))};
  const wx=await render(a,a,0,1),wy=await render(a,b,1,1);let wd=0;for(let i=sr*1.05|0;i<sr*1.4;i++)wd=Math.max(wd,Math.abs(wy[0][i]-wx[0][i]));
  out[k]={ms:first(y,x),held_old:first(z,x),diffRms:+rmsd(y,x).toFixed(4),maxStep:+mx.toFixed(4),baseStep:+m0.toFixed(4),waitDiff:+wd.toFixed(4)}}
 return out}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"]); pg = b.new_page(viewport={'width': 1200, 'height': 800}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script("localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))")
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(2000)
    res = pg.evaluate("c=>AudioLab.run(c)", "(" + JS + ")().then(r=>{window.__r=JSON.stringify(r)})")
    pg.wait_for_function("()=>window.__r", timeout=240000); R = json.loads(pg.evaluate("()=>window.__r"))
    live = 'sndLvG' in SRC
    bad = []
    for k, v in R.items():
        print(f"{k:6s} change heard after {v['ms']} ms (held note without live pass: {v['held_old']})  diff rms {v['diffRms']}  biggest step {v['maxStep']} (unchanged {v['baseStep']})  waiting-note diff {v['waitDiff']}")
        if live and (v['ms'] is None or v['ms'] > (40 if k in ('size','pos','spray','prand') else 25)): bad.append(k + ' late')
        if live and v['maxStep'] > v['baseStep'] * 1.6 + .02: bad.append(k + ' click')
        if live and v['waitDiff'] < 1e-4: bad.append(k + ' waiting note unchanged')
    print('page errors', errs[:3]); b.close()
    if live and (bad or errs): print('FAIL', bad); sys.exit(1)
    print('PASS' if live else 'old build (measure only)')
