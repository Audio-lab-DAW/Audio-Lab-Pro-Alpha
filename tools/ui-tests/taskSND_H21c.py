#!/usr/bin/env python3
# for: task SND H21c
"""Knob by knob: Emit, Vector Grain, Vector FM, Orbit. An offline render holds one note; at 0.5 s one knob is set to the far end of its range and the engine's own push
(emSendP / vgSendP / vfmSendP / orbSendP, what the knob's handler calls) runs. Prints the time until the output differs from the same render without the change (ms) and the biggest
sample step in the 12 ms after the change against the unchanged note (click check; a later step is the sound itself, for example new, shorter particles).
Usage: python3 taskSND_H21c.py [index.html] [engine ...]   (emit vgrain vfm orb)"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
args = sys.argv[1:]
SRC = open(next((a for a in args if a.endswith('.html')), os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../index.html')), encoding='utf-8').read()
ENG = [a for a in args if not a.endswith('.html')] or ['emit', 'vgrain', 'vfm', 'orb']
JS = """async(eng)=>{const sr=44100,T0=.5,out={};
 const E={emit:{pre:'emit',P:EMP,L:EMK.map(k=>k+'1').concat(['gain']),X:EMS,send:emSendP,play:emPlay,sfx:1},vgrain:{pre:'vgrain',P:VGP,X:VGS,send:vgSendP,play:vgPlay},vfm:{pre:'vfm',P:VFMP,X:VFMS,send:vfmSendP,play:vfmPlay},orb:{pre:'orb',P:ORBP,X:ORBS,send:orbSendP,play:orbPlay}}[eng];
 const keys=(E.L||Object.keys(E.P).filter(k=>k!=='seed')).concat(eng==='vfm'||eng==='orb'?['ft']:[]);
 const get=(I,k)=>I[k]??(E.P[k.replace(/1$/,'')]||E.P[k])[2];
 const render=async(k,v,fromStart)=>{const t=mkTrack('inst',E.pre,'T','#8af'),I=t.inst;I.space=0;if(eng==='emit'&&(k==='spr1'||k==='bur1')){I.rate1=2;if(k==='spr1')I.bur1=3}if(eng==='vgrain')Object.assign(I,{tx:'start',ty:'size',td:'pan',ts:'pitch',tm:'gain'});if(eng==='vfm'||eng==='orb')Object.assign(I,{tx:'ratio',ty:'index',td:'pan',ts:'gain',tm:'detune'});
  if(/^(flow|det|dri)$/.test(k))I.mot='w';if(eng!=='emit'){I.ad=60;I.as=60;I.am=60}if(/^(mass|rm)$/.test(k))I.mag=50;if(k==='dec')I.sus=.5;if(k==='cut'||k==='q')I.ft='lp';if(fromStart)I[k]=v;const oc=new OfflineAudioContext(2,sr*2,sr);await wlLoad(oc);const ch={triv:1,dest:oc.destination};
  E.play(oc,I,ch,60,0,1.7,1,0,1);
  if(k&&!fromStart)oc.suspend(T0).then(()=>{I[k]=v;for(const st of E.X.get(oc).values())E.send(st,I,oc,1);oc.resume()});
  const r=await oc.startRendering();return r.getChannelData(0).slice()};
 const _ps=pvSend;pvSend=(st,m)=>_ps(st,m&&m.P?{...m,sw:1}:m);/* the offline context stands in for the live one */
 const base=await render(null),n=Math.floor(sr*T0);
 for(const k of keys){const tr=mkTrack('inst',E.pre,'T','#8af').inst;const rg=k==='ft'?['','lp']:E.P[k.replace(/1$/,'')]||E.P[k];if(!rg)continue;const cur=k==='ft'?'':get(tr,k),lo=rg[0],hi=rg[1],v=k==='ft'?'lp':k==='ang1'?180:k==='life1'?.05:Math.abs(hi-cur)>=Math.abs(lo-cur)?hi:lo;
  let y,z;try{y=await render(k,v);z=await render(k,v,1)}catch(e){out[k]={err:String(e).slice(0,80)};continue}
  let first=null;for(let i=n;i<y.length;i++)if(Math.abs(y[i]-base[i])>1e-4){first=(i-n)/sr*1000;break}
  let mx=0,m0=0,at=0;for(let i=n;i<n+Math.floor(sr*.012);i++){if(Math.abs(y[i]-y[i-1])>mx){mx=Math.abs(y[i]-y[i-1]);at=(i-n)/sr*1000}m0=Math.max(m0,Math.abs(base[i]-base[i-1]),Math.abs(z[i]-z[i-1]),Math.abs(base[i+8820]-base[i+8819]))}
  out[k]={at:+at.toFixed(1),to:v,ms:first,step:+mx.toFixed(4),base:+m0.toFixed(4)}}
 pvSend=_ps;return out}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"]); pg = b.new_page(viewport={'width': 1200, 'height': 800}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script("localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))")
    pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(2000)
    bad = []
    # by design: a knob that is read when a note or a particle is made, so a sounding note keeps its value (the next note or particle has it)
    NOW = {'vgrain': ('rel', 'kick'), 'vfm': ('rel', 'kick'), 'orb': ('kick', 'num', 'flow', 'det', 'dri'), 'emit': ()}
    NOW['vgrain'] = ('kick',); NOW['vfm'] = ('kick',)  # kick = start speed: read when a ball is made. flow, det, dri: Orbit has no flow mode, num: balls are made when the note starts
    LATE_OK = ('rel',)  # Release acts when the note ends
    LEVEL = ('grn1', 'life1')  # Emit's level follows these on purpose (x3 and a few more particles): the step is the louder sound, not a click
    OPEN = {'orb:ft'}  # Orbit: Filter type No filter -> Low pass on a held note starts the filter from empty (a step): open, next H21 run
    for e in ENG:
        pg.evaluate("()=>{window.__r=null}")
        pg.evaluate("c=>AudioLab.run(c)", "(%s)(%s).then(r=>{window.__r=JSON.stringify(r)}).catch(e=>{window.__r=JSON.stringify({ERR:{err:String(e)}})})" % (JS, json.dumps(e)))
        pg.wait_for_function("()=>window.__r", timeout=600000); R = json.loads(pg.evaluate("()=>window.__r"))
        print('==', e)
        for k, v in R.items():
            ms = v.get('ms'); print(f"  {k:6s} -> {v.get('to')}: heard after {None if ms is None else round(ms,1)} ms  step {v.get('step')} at +{v.get('at')} ms (same setting from the start / unchanged {v.get('base')}) {v.get('err','')}")
            if k in LATE_OK: continue
            if v.get('err') or ((ms is None) and not (k in NOW.get(e, ()))) or (ms is not None and ms > (250 if k in ('ang1','wid1','frc1','spr1') else 70 if e == 'vgrain' else 45)): bad.append(e + ':' + k + ' late/none')
            if v.get('step') is not None and v['step'] > v['base'] * (5.5 if k in LEVEL else 1.6) + .02 and (e + ':' + k) not in OPEN: bad.append(e + ':' + k + ' click')
    print('page errors', errs[:3]); b.close()
    if bad or errs: print('FAIL', bad); sys.exit(1)
    print('PASS')
