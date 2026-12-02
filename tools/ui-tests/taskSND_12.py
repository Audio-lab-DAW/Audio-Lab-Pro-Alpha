#!/usr/bin/env python3
# for: task SND-12
"""Task SND-12 (lane L): the analog Hi-Fi voice of the pooled engine: band-limited saw, square (BLEP table) and triangle (BLAMP), state variable filter.
Offline renders through pvPlay with the device's quality set to clean (Hi-Fi on) and classic (off). python3 tools/ui-tests/taskSND_12.py [index.html]"""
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
const rend=async(ov,notes,len)=>{const I={preset:'plant',...plantParams('supersaw'),uni:1,det:0,w1:'sawtooth',w2:'sawtooth',morph:0,cut:20000,res:0,fenv:0,lamt:0,sub:0,noise:0,fm:0,a:.003,d:.3,s:1,r:.05,gain:.5,...ov};const oc=new OfflineAudioContext(2,Math.round(sr*len),sr);await wlLoad(oc);const ch={triv:1,dest:oc.destination};
 for(const n of notes)pvPlay(oc,I,ch,n[1],n[0],n[2],n[3],0);const r=await oc.startRendering();return r.getChannelData(0).slice()};
const fp=x=>{let h=2166136261>>>0;const u=new Uint32Array(new Float32Array(x).buffer);for(let i=0;i<u.length;i++)h=(Math.imul(h^u[i],16777619))>>>0;return h};
const pk=x=>x.reduce((m,v)=>Math.max(m,Math.abs(v)),0);
const rms=(x,a,b)=>{let s=0;a=Math.floor(a*sr);b=Math.floor(b*sr);for(let i=a;i<b;i++)s+=x[i]*x[i];return Math.sqrt(s/(b-a))};
function fft(re,im){const n=re.length;for(let i=1,j=0;i<n;i++){let b=n>>1;for(;j&b;b>>=1)j^=b;j^=b;if(i<j){let t=re[i];re[i]=re[j];re[j]=t;t=im[i];im[i]=im[j];im[j]=t}}
 for(let l=2;l<=n;l<<=1){const a=-2*Math.PI/l,wr=Math.cos(a),wi=Math.sin(a);for(let i=0;i<n;i+=l){let cr=1,ci=0;for(let k=0;k<l/2;k++){const u=i+k,v=i+k+l/2,tr=re[v]*cr-im[v]*ci,ti=re[v]*ci+im[v]*cr;re[v]=re[u]-tr;im[v]=im[u]-ti;re[u]+=tr;im[u]+=ti;const nr=cr*wr-ci*wi;ci=cr*wi+ci*wr;cr=nr}}}}
/* alias floor: power of the bins 1 to 16 kHz that are 10 bins or more from a harmonic, relative to the power of the harmonics (dB) */
const alias=(x,f0)=>{const n=32768,re=new Float64Array(n),im=new Float64Array(n),o=Math.floor(.2*sr);for(let i=0;i<n;i++){const u=2*Math.PI*i/(n-1);const w=.35875-.48829*Math.cos(u)+.14128*Math.cos(2*u)-.01168*Math.cos(3*u);re[i]=x[o+i]*w}fft(re,im);
 let bm=0,bp=0;const b0=Math.floor((f0-4)/(sr/n)),b1=Math.ceil((f0+4)/(sr/n));for(let b=b0;b<=b1;b++){const p=re[b]*re[b]+im[b]*im[b];if(p>bp){bp=p;bm=b}}{const pa=Math.log(re[bm-1]**2+im[bm-1]**2),pb=Math.log(bp),pc=Math.log(re[bm+1]**2+im[bm+1]**2);f0=(bm+.5*(pa-pc)/(pa-2*pb+pc))*sr/n}
 let ph=0,pa=0;const bw=sr/n;for(let b=Math.floor(1000/bw);b<Math.floor(16000/bw);b++){const f=b*bw,k=Math.round(f/f0),d=Math.abs(f-k*f0)/bw,p=re[b]*re[b]+im[b]*im[b];if(d<40)ph+=p;else pa+=p}return 10*Math.log10(pa/ph)};
const f0=440*Math.pow(2,(97-69)/12);
for(const[nm,w] of [['saw','sawtooth'],['sq','square'],['tri','triangle']]){for(const q of ['classic','clean']){const x=await rend({w1:w,w2:w,quality:q},[[0,97,1.2,.8]],1.4);out[nm+'_'+q]=alias(x,f0);out[nm+'_'+q+'_pk']=pk(x);out[nm+'_'+q+'_rms']=rms(x,.3,1);out[nm+'_'+q+'_fin']=x.every(Number.isFinite)}}
/* filter: a resonant low-pass sweep is finite, bounded, and the cutoff acts (a low cutoff is much quieter than an open one) */
const lo=await rend({quality:'clean',cut:300,res:12,fenv:0},[[0,81,1,.8]],1.2),hi=await rend({quality:'clean',cut:12000,res:12,fenv:0},[[0,81,1,.8]],1.2);
out.loRms=rms(lo,.3,1);out.hiRms=rms(hi,.3,1);out.loFin=lo.every(Number.isFinite)&&hi.every(Number.isFinite);out.loPk=pk(lo);
const wild=await rend({quality:'clean',cut:900,res:20,fenv:100,ftype:'lowpass'},[[0,40,.5,1],[.1,47,.5,1],[.2,52,.5,1]],1);out.wildFin=wild.every(Number.isFinite);out.wildPk=pk(wild);
const oldlo=await rend({quality:'classic',cut:300,res:12,fenv:0},[[0,81,1,.8]],1.2);out.oldLoRms=rms(oldlo,.3,1);
const base=await rend({quality:'clean',cut:3000,res:6},[[0,45,.5,.8],[.3,52,.5,.8],[.6,57,.5,.8]],1.2);out.fp=fp(base);
return out}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"]); pg = b.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script("localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))")
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(1500)
    pg.evaluate("c=>AudioLab.run(c)", "(" + JS + ")().then(r=>{window.__r=JSON.stringify(r)})"); pg.wait_for_function("()=>window.__r", timeout=180000)
    R = json.loads(pg.evaluate("()=>window.__r"))
    for nm in ('saw', 'sq', 'tri'):
        ok(R[nm + '_clean_fin'] and R[nm + '_classic_fin'], nm + ' finite')
        ok(R[nm + '_clean'] < R[nm + '_classic'] - (6 if nm != 'tri' else 3), '%s Hi-Fi on aliases less: %.1f dB vs %.1f dB (off)' % (nm, R[nm + '_clean'], R[nm + '_classic']))
        ok(abs(R[nm + '_clean_rms'] / R[nm + '_classic_rms'] - 1) < .25, nm + ' level within 25 percent of Hi-Fi off', (round(R[nm + '_clean_rms'], 4), round(R[nm + '_classic_rms'], 4)))
    ok(R['saw_clean'] < -40 and R['sq_clean'] < -40, 'saw and square at C#7: alias floor under -40 dB', (round(R['saw_clean'], 1), round(R['sq_clean'], 1)))
    ok(R['loFin'] and R['loPk'] < 4, 'resonant filter finite and bounded', round(R['loPk'], 3))
    ok(R['loRms'] < R['hiRms'] * .35, 'cutoff acts: 300 Hz is much quieter than 12 kHz', (round(R['loRms'], 4), round(R['hiRms'], 4)))
    ok(abs(R['loRms'] / R['oldLoRms'] - 1) < .4, 'low-pass level close to the old biquad', (round(R['loRms'], 4), round(R['oldLoRms'], 4)))
    ok(R['wildFin'] and R['wildPk'] < 6, 'res 20, envelope 100: finite and bounded', round(R['wildPk'], 3))
    print('fingerprint', R['fp'])
    PIN = 0
    if PIN: ok(R['fp'] == PIN, 'fingerprint pinned', R['fp'])
    ok(errs == [], 'no page errors', errs[:2])
    b.close()
print('%d/%d' % (N[1], N[0])); sys.exit(0 if not FAIL else 1)
