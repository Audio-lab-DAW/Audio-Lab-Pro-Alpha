"""Task LT H26 / LT-5b part 2 (lane J): render ahead with Loop on. A small song (a bass line with a delay, the selected acid track played):
windows rendered on the unrolled time join without a seam across loop passes and equal one long render; a window before the loop end equals
the old renderer; two passes of the loop give the same sound; playing with Loop on and the two buffers: the song track plays from windows
across several loop rounds, with the same level per beat as live; moving the loop while playing gives it back to live; no page errors.
Measured in headless Chromium in the cloud, not on the Mac.
  python3 tools/ui-tests/taskLT_5b2.py [index.html]"""
# for: task LT H26 (lane J)
import sys, os, json
from playwright.sync_api import sync_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
IDX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'index.html')
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info)
    else: FAIL.append(m); print('FAIL ', m, info)
src = open(IDX, encoding='utf-8').read()
SETUP = """(async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms));try{if(play.on)stop()}catch(e){}S.loop=false;S.loopRange=null;S.bpm=128;UI.ltRa=false;UI.ltPlayBuf=null;UI.lat4=1;
 S.tracks.length=0;const mk=(pre,nm,notes)=>{const t=mkTrack('inst',pre,nm);t.clips=[{id:'c'+nm,start:0,len:64,off:0,name:nm,notes}];S.tracks.push(t);return t};
 const n=[];for(let i=0;i<64;i+=.5)n.push({p:36+((i*7+Math.floor(i/4)*5)%12),s:i,l:.3,v:.6+.3*((i*2)%3)/2});const A=mk('acid','Played',[{p:60,s:60,l:1,v:.8}]),B=mk('bass','Song',n);
 const d=mkFx('delay');B.fx.push(d);selT=A.id;UI.kbPiano=true;pos=0;changed(true);ensureCtx();await ctx.resume();syncGraph();ltSoon(10);await w(1500);
 return JSON.stringify({A:A.id,B:B.id,ok:ltRaOk(B),fx:B.fx.map(f=>f.type)})})()"""
SEAM = """(async()=>{ensureCtx();await ctx.resume();const B=S.tracks.find(t=>t.name==='Song'),sr=ctx.sampleRate;
 const cmp=(a,b,ia,ib,n)=>{let d=0,p=0;for(let c=0;c<2;c++){const X=a.getChannelData(c),Y=b.getChannelData(c);for(let i=0;i<n;i++){d=Math.max(d,Math.abs(X[ia+i]-Y[ib+i]));p=Math.max(p,Math.abs(Y[ib+i]))}}return[d,p]};
 const o0=await ltRaRender(B,4,12,sr);
 LTRA.lp={A:16,B:32,L:16,sA:secOf(16),sB:secOf(32),Ls:secOf(32)-secOf(16),R0:0};
 try{const o1=await ltRaRender(B,4,12,sr);const nn=Math.round(ltSecU(12)*sr)-Math.round(ltSecU(4)*sr);const[d0]=cmp(o1.buf,o0.buf,o1.skip,o0.skip,nn);
  const s=28,a=await ltRaRender(B,s,s+32,sr),b=await ltRaRender(B,s+32,s+64,sr),W=await ltRaRender(B,s,s+64,sr);
  const F=u=>Math.round(ltSecU(u)*sr),n1=F(s+32)-F(s),n2=F(s+64)-F(s+32);const[d1,p1]=cmp(a.buf,W.buf,a.skip,W.skip,n1),[d2,p2]=cmp(b.buf,W.buf,b.skip,W.skip+n1,n2);
  const rms=(u0,u1)=>{let q=0,k=0;const X=W.buf.getChannelData(0),i0=W.skip+F(u0)-F(s),i1=W.skip+F(u1)-F(s);for(let i=i0;i<i1;i++){q+=X[i]*X[i];k++}return Math.sqrt(q/k)};
  const r1=rms(48,64),r2=rms(64,80),r0=rms(32,36);
  return JSON.stringify({old_same:d0,seam_db:20*Math.log10(Math.max(d1,d2,1e-12)/Math.max(p1,p2)),peak:Math.max(p1,p2),pass2_vs_3_db:20*Math.log10(r2/r1),pass_start_rms:r0,segs:ltLpSegs(28,60)})}
 finally{LTRA.lp=null}})()"""
LIVE = """(async([on,move])=>{const w=ms=>new Promise(r=>setTimeout(r,ms));const B=S.tracks.find(t=>t.name==='Song');UI.ltRa=on;UI.lat4=on?1:0;await w(2500);/* the engine may restart for the buffer that Stop picked (H26 Auto) */S.loopRange={a:16,b:32};S.loop=true;pos=0;
 const N=NODES.get(B.id),sp=ctx.createScriptProcessor(1024,2,2),z=ctx.createGain();z.gain.value=0;N.vol.connect(sp);sp.connect(z);z.connect(ctx.destination);const E=new Map();
 start();const lp=LTRA.lp;sp.onaudioprocess=e=>{if(!LTRA.lp&&!lp)return;const P=lp,x=e.inputBuffer.getChannelData(0);const t0=e.playbackTime;
  for(let i=0;i<x.length;i+=64){const u=ltBeatUx(P,t0+i/ctx.sampleRate-P.R0),k=Math.floor(u*2);let q=0;for(let j=i;j<i+64;j++)q+=x[j]*x[j];const o=E.get(k)||[0,0];o[0]+=q;o[1]+=64;E.set(k,o)}};
 let tb=null,hb=null,mx=0;for(let i=0;i<46;i++){await w(500);const h=LT_HOOKS.renderAhead();mx=Math.max(mx,h.tracks.length);const st=LTRA.T.get(B.id);if(st&&st.hb!=null&&hb==null)hb=st.hb;if(tb==null&&LT_HOOKS.twoBuf)tb=LT_HOOKS.twoBuf().forced;if(move&&i===36){S.loopRange={a:16,b:28};loopSync()}}
 const h=LT_HOOKS.renderAhead(),L=LT_HOOKS.renderAheadLoop(),u=ltUNow();stop();await w(300);sp.disconnect();N.vol.disconnect(sp);delete UI.ltRa;
 const R={};for(const[k,[q,n]] of E)R[k]=+(10*Math.log10(q/n+1e-20)).toFixed(2);return{busy:LTRA.busy,give:[...LTRA.give],okB:ltRaOk(B),on:LTRA.on,win:h.win,late:h.late,err:h.err,most:mx,hb,u,off:L.off,forced:tb,after:LTRA.T.size,beats:R}})"""
with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
    cx = b.new_context(viewport={"width": 1600, "height": 900})
    pg = cx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    pg.route("https://app.test/**", lambda r: r.fulfill(body=src, content_type="text/html"))
    pg.goto("https://app.test/"); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=60000); pg.wait_for_timeout(3000)
    R = lambda c: pg.evaluate("c=>AudioLab.run(c)", c)
    print('version', R("VERSION"))
    r = json.loads(R(SETUP)); print(r)
    ok(r['ok'], 'the bass line with a delay can be rendered ahead', r)
    R("window.ltBeatUx=(P,x)=>{if(x<P.sB)return beatOf(x);const k=Math.floor((x-P.sB)/P.Ls),r=x-P.sB-k*P.Ls;return P.B+k*P.L+beatOf(P.sA+r)-P.A};0")
    sm = json.loads(R(SEAM)); print(json.dumps(sm))
    ok(sm['old_same'] == 0, 'Loop on: a window before the loop end is the same as the old renderer, sample for sample')
    ok(sm['seam_db'] < -90 or sm['seam_db'] == -240, 'two loop windows back to back (across the loop start twice) equal one long render: %.1f dB below the peak' % sm['seam_db'])
    ok(abs(sm['pass2_vs_3_db']) < 0.05 and sm['pass_start_rms'] > 1e-4, 'pass 2 and pass 3 of the loop sound the same (%.3f dB), the delay rings across the pass start' % sm['pass2_vs_3_db'])
    res = {}
    for on in (False, True):
        res[on] = pg.evaluate("([c,a])=>AudioLab.run('('+c+')('+JSON.stringify(a)+')')", [LIVE, [on, False]])
        x = dict(res[on]); x.pop('beats'); print('render ahead', on, json.dumps(x))
    L1, L0 = res[True], res[False]
    ok(L1['win'] >= 2 and L1['most'] >= 1 and L1['err'] == 0 and L1['hb'] is not None, 'Loop on: the song track plays from windows (windows %d, late %d, hand-over at unrolled beat %s)' % (L1['win'], L1['late'], L1['hb']))
    ok(L1['u'] > 48, 'played past two loop rounds (unrolled beat %.1f)' % L1['u'])
    ok(L1['after'] == 0, 'Stop clears the windows')
    # per half beat after the hand-over: level with windows against live (the same notes, the delay's tail across every pass start)
    ks = [k for k in L1['beats'] if L1['hb'] is not None and int(k) >= int(L1['hb'] * 2) + 1 and int(k) < int(L1['u'] * 2) - 4 and k in L0['beats']]
    diffs = [abs(L1['beats'][k] - L0['beats'][k]) for k in ks if L0['beats'][k] > -60]
    diffs.sort(); med = diffs[len(diffs) // 2] if diffs else 99; worst = diffs[-1] if diffs else 99
    gaps = [k for k in ks if L0['beats'][k] > -40 and L1['beats'][k] < L0['beats'][k] - 20]
    ok(len(diffs) >= 20 and med < 1.0 and not gaps, 'level per half beat with windows equals live (%d half beats, median %.2f dB, worst %.2f dB, gaps %s)' % (len(diffs), med, worst, gaps[:5]))
    mv = pg.evaluate("([c,a])=>AudioLab.run('('+c+')('+JSON.stringify(a)+')')", [LIVE, [True, True]]); mv.pop('beats'); print('move', json.dumps(mv))
    ok(mv['off'] >= 1 and mv['err'] == 0, 'moving the loop while playing gives the rendered track back to live', mv)
    ok(not errs, 'no page errors', errs[:3])
    b.close()
print('%d/%d' % (N[1], N[0]))
sys.exit(1 if FAIL else 0)
