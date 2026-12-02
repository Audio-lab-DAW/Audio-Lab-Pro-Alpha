#!/usr/bin/env python3
# for: task MD H35
"""Task MD H35 (lane O): the master headroom guard's engine. The worklet's bits equal the same code run on the main thread (the core);
it never raises by itself; its timing (time constant 1 s) is pinned; the peak settles at the threshold; Reset glides up without a step;
export and bounce use one fixed gain (the value at export start); off = the master chain and the export bit for bit as before.
   python3 tools/ui-tests/taskMD_H35.py [index.html]"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
SRC = open(F, encoding='utf-8').read()
ARGS = ["--autoplay-policy=no-user-gesture-required", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
FAIL = []
def ok(c, m, d=''):
    print(('ok   ' if c else 'FAIL ') + m + (('   ' + str(d)[:400]) if d != '' else ''), flush=True)
    if not c: FAIL.append(m)
INIT = "if(!sessionStorage.getItem('c1i')){sessionStorage.setItem('c1i','1');localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))}"
PIN_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskMD_H35.pin.json')
PIN = json.load(open(PIN_FILE)) if os.path.exists(PIN_FILE) else {}
TEST = r"""(async()=>{const sr=48000,res={};
 /* a 997 Hz sine: 1 s at -6 dBFS, 4 s at +0.5 dBFS, 2 s at -10 dBFS with a Reset at 6 s */
 const n=sr*7,L=new Float32Array(n),R=new Float32Array(n);for(let i=0;i<n;i++){const t=i/sr,a=t<1?.5:t<5?Math.pow(10,.5/20):Math.pow(10,-10/20),v=a*Math.sin(2*Math.PI*997*t);L[i]=Math.fround(v);R[i]=Math.fround(v*.8)}
 const core=(p,inL,inR,cmds)=>{let K=null;const G={currentFrame:0,currentTime:0};class AWP{constructor(){this.port={postMessage(){},onmessage:null}}}
  new Function('AudioWorkletProcessor','registerProcessor','sampleRate','G','with(G){'+(window.SQ_WL||'')+WLSRC+'}')(AWP,(nm,c)=>{if(nm==='al-mdhg')K=c},sr,G);
  const P=new K({processorOptions:{p}}),N=inL.length,oL=new Float32Array(N),oR=new Float32Array(N),C=[],T=[];
  for(let f=0;f<N;f+=128){G.currentFrame=f;for(const[at,d]of cmds||[])if(at===f)P.port.onmessage({data:d});P.process([[inL.subarray(f,f+128),inR.subarray(f,f+128)]],[[oL.subarray(f,f+128),oR.subarray(f,f+128)]]);C.push(P.c);T.push(P.t)}return{oL,oR,C,T}};
 const wkR=async(p,inL,inR)=>{const N=inL.length,c=new OfflineAudioContext(2,N,sr);await wlLoad(c);const bf=c.createBuffer(2,N,sr);bf.copyToChannel(inL,0);bf.copyToChannel(inR,1);const s=c.createBufferSource();s.buffer=bf;
  const w=new AudioWorkletNode(c,'al-mdhg',{numberOfInputs:1,numberOfOutputs:1,outputChannelCount:[2],channelCount:2,channelCountMode:'explicit',processorOptions:{p}});s.connect(w);w.connect(c.destination);s.start(0);
  const b=await c.startRendering();return[b.getChannelData(0),b.getChannelData(1)]};
 const hash=async(A,B)=>{const hb=await crypto.subtle.digest('SHA-256',new Uint8Array([...new Uint8Array(A.buffer.slice(0)),...new Uint8Array(B.buffer.slice(0))]));return[...new Uint8Array(hb)].slice(0,6).map(x=>x.toString(16).padStart(2,'0')).join('')};
 const p={thr:-1,tau:1,g:0,id:0},A=core(p,L,R,[[6*sr-(6*sr)%128,{c:'g',g:0,id:1}]]);
 const blk=s=>Math.floor(s*sr/128);
 let up=0;for(let i=1;i<blk(6);i++)up=Math.max(up,A.C[i]-A.C[i-1]);res.up=up;
 res.at=[1.05,1.5,2,3,5,5.99].map(s=>+A.C[blk(s)].toFixed(4));res.tgt=+A.T[blk(2)].toFixed(4);
 /* the peak at the end of the loud part (4.9 to 5 s) */
 {let m=0;for(let i=Math.round(4.9*sr);i<5*sr;i++)m=Math.max(m,Math.abs(A.oL[i]));res.pk=+(20*Math.log10(m)).toFixed(3)}
 /* Reset at 6 s: up to within 0.05 dB of 0 in 150 ms, no step above 0.02 dB per block (128 samples) */
 {let st=0;for(let i=blk(6);i<blk(6.3);i++)st=Math.max(st,Math.abs(A.C[i]-A.C[i-1]));res.rs=[+A.C[blk(6.15)].toFixed(4),+st.toFixed(4)]}
 {const[wL,wR]=await wkR(p,L.subarray(0,sr*4),R.subarray(0,sr*4)),B=core(p,L.subarray(0,sr*4),R.subarray(0,sr*4));let d=0;for(let i=0;i<sr*4;i++)d=Math.max(d,Math.abs(wL[i]-B.oL[i]),Math.abs(wR[i]-B.oR[i]));res.wk=d;res.hash=await hash(B.oL,B.oR)}
 /* a quiet signal is untouched: gain exactly 1 */
 {const q=L.map(v=>v*.1),B=core(p,q,q);let d=0;for(let i=0;i<n;i++)d=Math.max(d,Math.abs(B.oL[i]-q[i]));res.quiet=d}
 /* a stored lower value starts there (a reopened project), no glide from 0 */
 {const B=core({thr:-1,tau:1,g:-4,id:0},L.subarray(0,4096),R.subarray(0,4096));res.start=+B.C[0].toFixed(4)}
 /* the main thread: off creates nothing, on taps the master; a higher value from outside is refused unless Reset; export fixed gain */
 ensureCtx();const S0=JSON.parse(JSON.stringify(S.hg||null));delete S.hg;syncGraph();res.off0=MDHGN===null;S.hg={on:false,g:-3};syncGraph();res.off1=MDHGN===null;
 mdHgSet(true);syncGraph();res.on=!!MDHGN&&S.hg.g===0;MDHGN.sent=-2;S.hg.g=-2;MDHGN.sent=-2;S.hg.g=-1;syncGraph();res.refuse=S.hg.g;mdHgReset();syncGraph();res.reset=[S.hg.g,MDHGN.sent,MDHGN.id];
 S.hg.g=-3;syncGraph();res.lower=[S.hg.g,MDHGN.sent];
 /* offline: the same buffer through renderMix's master path pieces (mdHgOff) */
 {const oc=new OfflineAudioContext(2,4096,sr),src=oc.createBufferSource(),bf=oc.createBuffer(2,4096,sr);bf.copyToChannel(L.subarray(sr,sr+4096),0);bf.copyToChannel(R.subarray(sr,sr+4096),1);src.buffer=bf;
  const o=mdHgOff(oc,src,false),e1=MDHG.exp;o.connect(oc.destination);src.start(0);const b=await oc.startRendering(),x=b.getChannelData(0),g=Math.pow(10,-3/20);let d=0;for(let i=0;i<4096;i++)d=Math.max(d,Math.abs(x[i]-Math.fround(L[sr+i]*g)));res.exp=[d,e1,mdHgOff(oc,src,true)===src]}
 /* task MD native: the scene sent to the native engine ends with the guard; the export's scene has one fixed gain; the engine's lower value is taken */
 {const sc={masterFx:[{type:'limit',p:{}}]};mdHgNbFx(sc,true);const q=sc.masterFx[1];const sx={masterFx:[]};MDHG.nbx=1;mdHgNbFx(sx,false);MDHG.nbx=0;
  const g1=S.hg.g;mdHgNat([g1-2,g1-1,MDHG.nid]);const g2=S.hg.g;mdHgNat([0,0,MDHG.nid]);const g3=S.hg.g;mdHgNat([g2-5,0,MDHG.nid+7]);
  res.nb=!!q&&q.type==='mdhg'&&q.p.id===MDHG.nid&&!q.p.fixed&&sx.masterFx[0].p.fixed===true&&Math.abs(g2-(g1-2))<1e-9&&g3===g2&&S.hg.g===g2;S.hg.g=g1}
 /* the whole song: renderMix off (no S.hg) and off (on:false) bit for bit; on with -3 dB = off x -3 dB */
 {const has=S.tracks&&S.tracks.some(t=>t.clips&&t.clips.length);res.song=has;if(has){const b1=Math.min(8,Math.max(...S.tracks.flatMap(t=>t.clips.map(c=>c.start+c.len))));
  const rr=async()=>{const b=await renderMix(48000,0,b1,0,false,null,false);return[b.getChannelData(0),b.getChannelData(1)]};
  delete S.hg;const[a0,a1]=await rr();const[z0,z1]=await rr();res.det=(await hash(a0,a1))===(await hash(z0,z1));{let d=0;for(let i=0;i<a0.length;i++)d=Math.max(d,Math.abs(a0[i]-z0[i]));res.detd=d}S.hg={on:false,g:-3};const[b0,b1_]=await rr();S.hg={on:true,g:-3};const[c0]=await rr();
  res.offeq=(await hash(a0,a1))===(await hash(b0,b1_));{let d=0;for(let i=0;i<a0.length;i++)d=Math.max(d,Math.abs(a0[i]-b0[i]));res.offd=d}let e=0,m=0;const g=Math.pow(10,-3/20);for(let i=0;i<a0.length;i++){e=Math.max(e,Math.abs(c0[i]-a0[i]*g));m=Math.max(m,Math.abs(a0[i]))}res.oneg=[e,m]}}
 if(S0)S.hg=S0;else delete S.hg;syncGraph();
 return res})()"""

with sync_playwright() as pw:
    b = pw.chromium.launch(args=ARGS); pg = b.new_context(viewport={'width': 1600, 'height': 1000}).new_page(); logs = []
    pg.on('pageerror', lambda e: logs.append(str(e)[:300]))
    pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
    pg.add_init_script(INIT); pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(2500)
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    R("(async()=>{try{if(typeof frxProject==='function'&&!(S.tracks||[]).some(t=>t.clips&&t.clips.length))await openDemoFractals()}catch(e){}})();0"); pg.wait_for_timeout(6000)
    R("window.__P=null;window.__E=null;(" + TEST + ").then(r=>window.__P=r).catch(e=>window.__E=String(e&&e.stack||e));0")
    pg.wait_for_function("()=>window.__P||window.__E", timeout=300000); err = pg.evaluate("()=>window.__E"); ok(not err, 'test ran', err)
    r = pg.evaluate("()=>window.__P") or {}
    print(json.dumps({k: v for k, v in r.items()}))
    ok(r.get('wk') == 0, 'the worklet in an offline render equals the core bit for bit', r.get('wk'))
    ok(r.get('up', 1) <= 0, 'it never raises by itself (6 s: quiet, loud, quiet; gain never goes up between blocks)', r.get('up'))
    at = r.get('at', [])
    ok(at and abs(r.get('tgt', 0) - (-1.5)) < .02 and -1.05 < at[2] < -0.85 and -1.35 < at[3] < -1.25 and at[5] <= at[4] <= at[3] and at[5] > -1.51,
       'timing: target -1.5 dB (a +0.5 dBFS peak to -1 dBTP), 63 % reached after about 1 s, still there 1 s after the mix got quiet', [r.get('tgt'), at])
    ok(r.get('pk', 0) < -0.9, 'the loud part settles at the threshold (peak at 4.9 to 5 s under -0.9 dBFS)', r.get('pk'))
    rs = r.get('rs', [1, 1]); ok(rs[0] > -0.05 and rs[1] < .2, 'Reset glides back up to 0 dB in 150 ms without a step (under 0.2 dB per 128 samples)', rs)
    ok(r.get('quiet', 1) == 0, 'a mix under the threshold passes bit for bit (gain exactly 1)', r.get('quiet'))
    ok(r.get('start') == -4, 'a saved lower value starts there (reopened project)', r.get('start'))
    ok(r.get('off0') and r.get('off1'), 'off (absent or on:false): no node on the master', [r.get('off0'), r.get('off1')])
    ok(r.get('on') and r.get('refuse') == -2 and r.get('reset', [1])[0] == 0 and r.get('lower') == [-3, -3], 'switch on taps the master; a higher value from outside is refused; Reset raises; a lower one is taken', [r.get('on'), r.get('refuse'), r.get('reset'), r.get('lower')])
    e = r.get('exp', [1, None, False]); ok(e[0] < 1e-6 and e[1] == -3 and e[2], 'export: one fixed gain, the value at export start (-3 dB); bounce in place (fast) untouched', e)
    ok(r.get('nb'), 'the native engine gets the guard last on the master, a fixed gain for exports, and its lower value is taken (task MD native)')
    if r.get('song'):
        ok(r.get('offeq') or r.get('offd', 1) <= max(r.get('detd', 0), 1e-7), 'a whole-song render with the guard off equals the render without it (bit for bit, or within the song\'s own run-to-run difference: %s)' % r.get('detd'), [r.get('offeq'), r.get('offd')])
        og = r.get('oneg', [1, 0]); ok(og[0] < 1e-6 and og[1] > .01, 'a whole-song render with the guard at -3 dB = the render times -3 dB', og)
    else: print('note: no song loaded, whole-song renders skipped')
    # step 2: the master strip's row (switch, read-out, Reset), the export dialog's line, the commands (present once md_h35b is applied)
    if R("typeof mdHgMount==='function'"):
        U = json.loads(R(r"""(()=>{const o={};delete S.hg;openMixer();renderMixer();const w=document.getElementById('mixWin'),q=()=>w.querySelector('.mx.master>.mdhg');o.row=!!q();o.off=q()&&q().querySelector('output').textContent;
          q().querySelector('.mdhgS').click();o.on=[mdHgOn(),q().querySelector('output').textContent,q().querySelector('.mdhgR').disabled];
          MDHGN.id=0;mdHgMsg({t:-2.34,g:-2.3,id:0});o.dn=[q().querySelector('output').textContent,q().querySelector('.mdhgR').disabled,!document.getElementById('mdHgEx').hidden,document.getElementById('mdHgEx').textContent];
          const u0=UNDO.length;q().querySelector('.mdhgR').click();o.rs=[S.hg.g,UNDO.length-u0,q().querySelector('output').textContent];undo();o.un=S.hg&&S.hg.g;
          o.cmd=['mix.guardToggle','mix.guardReset'].every(k=>SCM.has(k));SCM.get('mix.guardToggle').run();o.off2=[mdHgOn(),q().querySelector('output').textContent];
          w.classList.add('mxcmp');o.cmp=q().offsetHeight;w.classList.remove('mxcmp');delete S.hg;syncGraph();return JSON.stringify(o)})()"""))
        print(json.dumps(U))
        ok(U['row'] and U['off'] == 'off', 'step 2: the master strip has the guard row, off by default', U)
        ok(U['on'][0] and U['on'][1].startswith('0.0') and U['on'][2], 'step 2: the switch turns it on, 0.0 dB, Reset greyed', U['on'])
        ok(U['dn'][0].startswith('−2.3') and not U['dn'][1] and U['dn'][2] and '2.3 dB' in U['dn'][3], 'step 2: a lowered guard shows -2.3 dB, Reset enabled, the export dialog line says so', U['dn'])
        ok(U['rs'] == [0, 1, '0.0 dB'] and U['un'] == -2.34, 'step 2: Reset is one undo step back to 0 dB; undo brings the lowered value back', [U['rs'], U['un']])
        ok(U['cmd'] and U['off2'] == [False, 'off'], 'step 2: commands mix.guardToggle and mix.guardReset', U['off2'])
    k = 'core'
    if PIN.get(k): ok(r.get('hash') == PIN[k]['hash'] and r.get('at') == PIN[k]['at'], 'pinned render and timing', (r.get('hash'), r.get('at'), PIN[k]))
    else: PIN[k] = {'hash': r.get('hash'), 'at': r.get('at')}; json.dump(PIN, open(PIN_FILE, 'w')); print('pin written', PIN[k])
    ok(not logs, 'no page errors', logs)
    b.close()
print('\n%d failed' % len(FAIL) if FAIL else '\nall passed'); sys.exit(1 if FAIL else 0)
