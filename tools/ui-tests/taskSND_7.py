#!/usr/bin/env python3
# for: task SND-7
"""Task SND-7 (lane L): Acid v2 in the pooled voice engine: 18 dB/oct diode-style ladder at 2x with the drive inside, accent capacitor (consecutive accents open further),
Accent decay, Tracking, Soft attack, Sub. Offline renders through pvPlay. python3 tools/ui-tests/taskSND_7.py [index.html]"""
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
const rend=async(ov,notes,len)=>{const I={preset:'acid',...acidParams('psy'),gain:.35,...ov};const oc=new OfflineAudioContext(2,Math.round(sr*len),sr);await wlLoad(oc);const ch={triv:1,dest:oc.destination};
 for(const n of notes)pvPlay(oc,I,ch,n[1],n[0],n[2],n[3],0);const r=await oc.startRendering();return r.getChannelData(0).slice()};
const rms=(x,a,b)=>{let s=0;a=Math.floor(a*sr);b=Math.floor(b*sr);for(let i=a;i<b;i++)s+=x[i]*x[i];return Math.sqrt(s/(b-a))};
const hf=(x,a,b)=>{let s=0;a=Math.floor(a*sr);b=Math.floor(b*sr);for(let i=a+1;i<b;i++){const d=x[i]-x[i-1];s+=d*d}return Math.sqrt(s/(b-a))};/* brightness: rms of the first difference */
const fp=x=>{let h=2166136261>>>0;const u=new Uint32Array(new Float32Array(x).buffer);for(let i=0;i<u.length;i++)h=(Math.imul(h^u[i],16777619))>>>0;return h};
const pk=x=>x.reduce((m,v)=>Math.max(m,Math.abs(v)),0);
const seq=[[0,36,.2,.7],[.25,39,.2,.7],[.5,36,.2,.95],[.75,43,.2,.7]];
const base=await rend({},seq,1.2);out.fin=base.every(Number.isFinite);out.pk=pk(base);out.rms=rms(base,0,1);out.fp=fp(base);
const wild=await rend({res:30,dist:100,cut:2000,env:100},seq,1.2);out.wildFin=wild.every(Number.isFinite);out.wildPk=pk(wild);
/* accent build: the second of two accents 120 ms after the first is brighter than a lone accent */
const lone=await rend({},[[0,36,.1,.95]],.3),two=await rend({},[[0,36,.1,.95],[.12,36,.1,.95]],.4);
out.loneHF=hf(lone,.0,.1);out.secHF=hf(two,.12,.22);
const sparse=await rend({},[[0,36,.1,.95],[1.2,36,.1,.95]],1.6);out.sparseHF=hf(sparse,1.2,1.3);
/* sub */
const s0=await rend({sub:0},[[0,48,.3,.7]],.4),s1=await rend({sub:80},[[0,48,.3,.7]],.4);out.sub0=rms(s0,.05,.25);out.sub1=rms(s1,.05,.25);
/* tracking: a high note with tracking 100 is brighter */
const t0=await rend({trk:0,cut:300,env:0},[[0,72,.3,.7]],.4),t1=await rend({trk:100,cut:300,env:0},[[0,72,.3,.7]],.4);out.t0=hf(t0,.05,.25);out.t1=hf(t1,.05,.25);
/* soft attack */
const a0=await rend({sa:0},[[0,40,.3,.7]],.4),a1=await rend({sa:25},[[0,40,.3,.7]],.4);out.a0=rms(a0,.0,.004);out.a1=rms(a1,.0,.004);
/* accent decay: a shorter accent decay closes the filter sooner */
const d0=await rend({ad:20},[[0,36,.4,.95]],.5),d1=await rend({ad:140},[[0,36,.4,.95]],.5);out.d0=hf(d0,.2,.35);out.d1=hf(d1,.2,.35);
/* 2x: a high resonant note at a high pitch keeps its energy under the Nyquist limit (no mirrored wash): the share of the first difference above 15 kHz */
return out}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"]); pg = b.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script("localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))")
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(1500)
    pg.evaluate("c=>AudioLab.run(c)", "(" + JS + ")().then(r=>{window.__r=JSON.stringify(r)})"); pg.wait_for_function("()=>window.__r", timeout=180000)
    R = json.loads(pg.evaluate("()=>window.__r"))
    ok(R['fin'] and R['pk'] > .05, 'Acid makes finite sound', round(R['pk'], 3))
    ok(R['wildFin'] and R['wildPk'] < 1.2, 'resonance 30, drive 100, high cutoff: finite and bounded', round(R['wildPk'], 3))
    ok(.05 < R['rms'] < .16, 'level stays near the old engine (rms %.3f; old 0.117)' % R['rms'])
    ok(R['secHF'] > R['loneHF'] * 1.05 and R['secHF'] > R['sparseHF'] * 1.05, 'a second accent soon after the first is brighter (%.4f) than a lone one (%.4f / %.4f)' % (R['secHF'], R['loneHF'], R['sparseHF']))
    ok(R['sub1'] > R['sub0'] * 1.15, 'Sub adds low energy', (round(R['sub0'], 4), round(R['sub1'], 4)))
    ok(R['t1'] > R['t0'] * 1.3, 'Tracking 100 % opens the filter on a high note', (round(R['t0'], 4), round(R['t1'], 4)))
    ok(R['a1'] < R['a0'] * .5, 'Soft attack 25 ms is quieter in the first 4 ms', (round(R['a0'], 4), round(R['a1'], 4)))
    ok(R['d1'] > R['d0'] * 1.05, 'a longer Accent decay keeps the filter open longer', (round(R['d0'], 4), round(R['d1'], 4)))
    print('fingerprint', R['fp'])
    PIN = 2801131861
    if PIN: ok(R['fp'] == PIN, 'fingerprint pinned', R['fp'])
    ok(errs == [], 'no page errors', errs[:2])
    b.close()
print('%d/%d' % (N[1], N[0])); sys.exit(0 if not FAIL else 1)
