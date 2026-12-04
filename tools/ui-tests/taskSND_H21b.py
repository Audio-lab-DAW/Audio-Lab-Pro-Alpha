#!/usr/bin/env python3
# for: task SND H21b
"""Knob change -> change in the sound that is really playing, for the instruments made of browser nodes (Kick designer, Drums, Percussion, Grid, SFX) and Plant's
per-note path (UI.poly off), plus Emit, Vector Grain, Vector FM and Orbit. A song note plays in the real audio context; once it sounds, its Level knob is turned down to
5 % through the same calls a knob makes (value set, the engine's own push where the instrument has one, changed(false)). A recorder in the audio thread (a worklet; 128-frame blocks) logs the
master's level. Prints the time from the change to the first 3 blocks that are below 30 % of the level in the 30 ms before the change.
Usage: python3 taskSND_H21b.py [index.html] [key ...]   (keys: kick drums perc grid sfx plantnote emit vgrain vfm orb heldgrid heldkick; the last two are keys held on the keyboard)"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
args = [a for a in sys.argv[1:] if not os.path.isdir(a)]  # task QA 3: not the gate's out dir
SRC = open(next((a for a in args if a.endswith('.html')), os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../index.html')), encoding='utf-8').read()
KEYS = [a for a in args if not a.endswith('.html')] or ['kick', 'drums', 'perc', 'grid', 'sfx', 'plantnote', 'emit', 'vgrain', 'vfm', 'orb', 'heldgrid', 'heldkick']
LV = 't.inst.gain*=.05;'
# key: [preset, midi note, ms after the note is heard when the knob is turned, setup (after the track exists), the knob, the engine's own push, sound lasts (settled check)]
CASES = {'kick': ['kick', 36, 12, '', LV, '', 0], 'drums': ['drums', 36, 6, '', LV, '', 0], 'perc': ['perc', 60, 60, '', LV, '', 0],
         'grid': ['grid', 60, 500, '', "const o=t.inst.g.mods.find(m=>m.type==='out');o.p.lvl*=.05;", '', 1], 'sfx': ['sfx', 60, 500, 't.inst.kind="sweep";t.inst.space=0;', LV, '', 1],
         'plantnote': ['plant', 60, 500, 'UI.poly=false;t.inst.space=0;', LV, '', 1], 'emit': ['emit', 60, 500, '', LV, 'emPush(t.inst);', 1], 'vgrain': ['vgrain', 60, 500, '', LV, 'vgPush(t.inst);', 1],
         'vfm': ['vfm', 60, 500, '', LV, 'vfmPush(t.inst);', 1], 'orb': ['orb', 60, 500, '', LV, 'orbPush(t.inst);', 1],
         'heldgrid': ['grid', 60, 500, '', "const o=t.inst.g.mods.find(m=>m.type==='out');o.p.lvl*=.05;", '', 1, 1], 'heldkick': ['kick', 36, 12, '', LV, '', 0, 1]}
JS = """async(pr,note,ms,setup,knob,push,long,held)=>{ensureCtx();if(ctx.state!=='running')await ctx.resume();
 const t=mkTrack('inst',pr,'T','#8af');S.tracks=[t];S.bpm=120;t.clips.push(mkClip({start:0,len:16,name:'c',notes:[{p:note,v:.9,s:0,l:8}]}));selT=t.id;eval(setup);changed(true);syncGraph();
 if(!ctx.__rec){const src='registerProcessor("al-h21rec",class extends AudioWorkletProcessor{constructor(){super();this.b=[]}process(i){const x=i[0];if(x&&x[0]){let s=0;const a=x[0],c=x[1]||x[0];for(let k=0;k<a.length;k++)s+=a[k]*a[k]+c[k]*c[k];this.b.push([currentFrame/sampleRate,Math.sqrt(s/(2*a.length))]);if(this.b.length>=16){this.port.postMessage(this.b);this.b=[]}}return true}})';
  await ctx.audioWorklet.addModule(URL.createObjectURL(new Blob([src],{type:'text/javascript'})));ctx.__rec=1}
 const blk=[],sp=new AudioWorkletNode(ctx,'al-h21rec',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[1]});sp.port.onmessage=e=>{for(const q of e.data)blk.push(q)};const z=ctx.createGain();z.gain.value=0;sp.connect(z);z.connect(ctx.destination);
 master.connect(sp);pos=0;const t0=ctx.currentTime;let hk=null;if(held)hk=voiceOn(t,note,.9);else start();
 for(let k=0;k<400&&!blk.some(q=>q[0]>t0&&q[1]>2e-4);k++)await new Promise(r=>setTimeout(r,5));await new Promise(r=>setTimeout(r,ms));
 const T=ctx.currentTime;eval(knob);eval(push);changed(false);await new Promise(r=>setTimeout(r,900));if(hk)hk.off(1);else stop();try{master.disconnect(sp)}catch(e){}
 const B=128/ctx.sampleRate,mean=(a,b)=>{let s=0,n=0;for(const[r,v] of blk)if(r>=a&&r<b){s+=v;n++}return n?s/n:null};
 const L0=mean(T-.03,T);let first=null;
 for(const[r] of blk){if(r<T-B)continue;const m=mean(r,r+3*B);if(m!=null&&L0>1e-4&&m<L0*.3){first=(r+B-T)*1000;break}}
 const late=mean(T+.2,T+.45);
 return{ms:first,before:+(L0||0).toFixed(4),settled:late==null||!L0?null:+(late/L0).toFixed(3),tab:[-30,-15,0,15,30,60,100,200].map(q=>[q,+(mean(T+q/1000,T+q/1000+.015)||0).toFixed(4)])}}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"]); pg = b.new_page(viewport={'width': 1200, 'height': 800}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script("localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))")
    bad = []
    for k in KEYS:
        pre, note, ms, setup, knob, push, long, *hh = CASES[k]; held = hh[0] if hh else 0
        pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(1500)
        pg.evaluate("c=>AudioLab.run(c)", "(%s)(%s,%s,%s,%s,%s,%s,%s,%s).then(r=>{window.__r=JSON.stringify(r)}).catch(e=>{window.__r=JSON.stringify({err:String(e)})})" % (JS, json.dumps(pre), note, ms, json.dumps(setup), json.dumps(knob), json.dumps(push), long, held))
        pg.wait_for_function("()=>window.__r", timeout=60000); r = json.loads(pg.evaluate("()=>window.__r"))
        print(f"{k:10s} Level turned to 5 %: heard after {r.get('ms') if r.get('ms') is None else round(r['ms'],1)} ms   (level before {r.get('before')}; at +200..450 ms: {r.get('settled')} of it) {r.get('err','')}")
        if os.environ.get('TAB'): print('   ms after the change, level:', r.get('tab'))
        if r.get('ms') is None or r['ms'] > 40 or (long and (r.get('settled') is None or r['settled'] > .3)): bad.append(k)
    print('page errors', errs[:3]); b.close()
    if bad or errs: print('LATE or not heard:', bad); sys.exit(1)
    print('PASS')
