#!/usr/bin/env python3
# for: task SND-10b
"""Task SND-10b (lane L): own wavetables, import and editor (Wavetable, Venom). python3 tools/ui-tests/taskSND_10.py [index.html] [old.html]"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../test-songs')); from alsong import alsong
from playwright.sync_api import sync_playwright
A = [a for a in sys.argv[1:] if not a.startswith('--')]
NEW = A[0] if A else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../index.html'); OLD = A[1] if len(A) > 1 else None
N = [0, 0]; FAIL = []
def ok(c, m, info=''):
    N[0] += 1
    if c: N[1] += 1; print('ok   ', m, info)
    else: FAIL.append(m); print('FAIL ', m, info)
JS = """async()=>{const sr=44100,out={};
const rendV=async(ov,note,len)=>{const I={preset:'venom',...vnParams({}),...ov};const oc=new OfflineAudioContext(2,Math.round(sr*len),sr);await wlLoad(oc);PVCH=null;vnPlay(oc,I,oc.destination,note,0,len-.3,.9);const r=await oc.startRendering();return r.getChannelData(0)};
const rendW=async(ov,note,len)=>{const I={...PRESETS.wtab,...ov,preset:'wtab'};const oc=new OfflineAudioContext(2,Math.round(sr*len),sr);await wlLoad(oc);const ch={triv:true,dest:oc.destination,in:oc.destination,end:len};PVCH=ch;synth0(oc,I,oc.destination,note,0,len-.3,.9);const r=await oc.startRendering();PVCH=null;return r.getChannelData(0)};
const db=x=>20*Math.log10(Math.max(1e-9,x));
const fp=x=>{let h=2166136261>>>0;const u=new Uint32Array(new Float32Array(x).buffer);for(let i=0;i<u.length;i++)h=(Math.imul(h^u[i],16777619))>>>0;return h};
const rms=(x,a,b)=>{let s=0;a=Math.floor(a*sr);b=Math.floor(b*sr);for(let i=a;i<b;i++)s+=x[i]*x[i];return Math.sqrt(s/(b-a))};
const dft=(x,fr)=>{const N=44100,a=Math.floor(.3*sr),o=2*Math.PI*fr/sr;let re=0,im=0;for(let i=0;i<N;i++){const w=.5-.5*Math.cos(2*Math.PI*i/N);re+=x[a+i]*w*Math.cos(o*i);im-=x[a+i]*w*Math.sin(o*i)}return Math.sqrt(re*re+im*im)};
const hdb=(x,f0,n)=>db(dft(x,f0*n)/dft(x,f0));
/* built-in sounds stay bit for bit */
out.pin={w:fp(await rendW({wt:'basic',pos:.85,uni:1,cut:18000,res:.1,lamt:0,penv:0,sub:0,noise:0,a:.003,s:1,gain:.5},45,1.3)),v:fp(await rendV({aw:9,ap:.6,aun:1,al:.8,fo:0,dt:0,s1:1,a1:.003,fc:20000,fr:0,vol:.5,cm:0,mono:0},48,1.3))};
/* slicing */
const mk=(n,f)=>{const x=new Float32Array(n);for(let i=0;i<n;i++)x[i]=f(i);return x};
out.sl={a:wtuSlice(mk(2048*4,i=>Math.sin(2*Math.PI*i/2048))).length,b:wtuSlice(mk(1024*40,i=>Math.sin(2*Math.PI*i/1024))).length,c:wtuSlice(mk(2000,i=>Math.sin(2*Math.PI*i/2000))).length,d:wtuSlice(mk(44100,i=>{const t=(i*220/44100)%1;return 2*t-1})).length};
/* the snapshots find the period: a 220 Hz saw cut into 16 cycles has harmonic 2 at -6 dB */
{const cy=wtuSlice(mk(44100,i=>{const t=(i*220/44100)%1;return 2*t-1}));const r=wtuAnalyse(cy[5]);out.sl.h2=db(Math.hypot(r.a[2],r.b[2])/Math.hypot(r.a[1],r.b[1]));out.sl.h3=db(Math.hypot(r.a[3],r.b[3])/Math.hypot(r.a[1],r.b[1]))}
/* one saw cycle becomes a table; both devices play it like the saw */
S.wtu=[];const saw=mk(2048,i=>2*(i/2048)-1),R=wtuAdd(wtuMake('Test saw',[saw]));
out.tab={frames:R.a.length,h2:db(Math.hypot(R.a[0][2],R.b[0][2])/Math.hypot(R.a[0][1],R.b[0][1])),h3:db(Math.hypot(R.a[0][3],R.b[0][3])/Math.hypot(R.a[0][1],R.b[0][1])),json:JSON.stringify(S.wtu).length};
const w=await rendW({wt:'u'+R.k,pos:.3,uni:1,cut:18000,res:.1,lamt:0,penv:0,sub:0,noise:0,a:.003,s:1,gain:.5},45,1.3);
out.w={fin:w.every(Number.isFinite),rms:db(rms(w,.3,1)),h2:hdb(w,110,2),h3:hdb(w,110,3),h50:hdb(w,110,50)};
const v=await rendV({aw:16+R.k,ap:.3,aun:1,al:.8,fo:0,dt:0,s1:1,a1:.003,fc:20000,fr:0,vol:.5,cm:0,mono:0},45,1.3);
out.v={fin:v.every(Number.isFinite),rms:db(rms(v,.3,1)),h2:hdb(v,110,2),h3:hdb(v,110,3),h50:hdb(v,110,50)};
/* an edit changes k, repoints the instrument and survives a save */
S.tracks[0].inst={preset:'wtab',wt:'u'+R.k};const k0=R.k,C=JSON.parse(JSON.stringify(R));C.a[0][2]=0;C.b[0][2]=0;wtuCommit(Object.assign(C,{k:k0}));
out.ed={newk:C.k!==k0,point:S.tracks[0].inst.wt==='u'+C.k,gone:!wtuFind(k0),h2:S.wtu[0].a[0][2]};
const S2=JSON.parse(JSON.stringify(S));out.ed.rt=S2.wtu.length===1&&S2.wtu[0].k===C.k;
/* a copy of a built-in table */
S.tracks[0].inst={preset:'wtab',wt:'vowel'};const cp=wtuCopyOf(S.tracks[0]);out.cp={frames:cp.a.length,ok:cp.a[3][5]!==0||cp.a[3][6]!==0};
/* the editor window opens and draws */
S.wtu=[];S.tracks[0].inst={preset:'wtab',wt:'basic'};wtuAdd(wtuCopyOf(S.tracks[0]));wtuEOpen(S.tracks[0]);out.win={open:!!document.querySelector('#wtuWin canvas[data-wtu=wave]'),btn:!!document.querySelector('#wtuWin [data-wtu=imp]')};
return out}"""
def run(path):
    SRC = open(path, encoding='utf-8').read()
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"]); pg = b.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.route('https://app.test/**', alsong(lambda r: r.fulfill(status=200, content_type='text/html', body=SRC) if r.request.url.endswith('.html') else r.fulfill(status=404, body='')))
        pg.add_init_script("localStorage.setItem('audiolab-ui',JSON.stringify({splash:false,lat3:1}))")
        pg.goto('https://app.test/index.html'); pg.wait_for_function("()=>window.AudioLab&&window.AudioLab.version", timeout=120000); pg.wait_for_timeout(1500)
        pg.evaluate("c=>AudioLab.run(c)", "(" + JS + ")().then(r=>{window.__r=JSON.stringify(r)}).catch(e=>{window.__r=JSON.stringify({err:String(e)})})"); pg.wait_for_function("()=>window.__r", timeout=300000)
        R = json.loads(pg.evaluate("()=>window.__r")); b.close(); return R, errs
R, errs = run(NEW); print(json.dumps(R)[:2500])
ok('err' not in R, 'ran', R.get('err', ''))
if 'err' not in R:
    ok(R['sl']['a'] == 4 and R['sl']['b'] == 16 and R['sl']['c'] == 1 and R['sl']['d'] == 16, 'slicing: cycles of 2048, 40 cycles of 1024 picked to 16, a short file is one cycle, a sound gives 16 snapshots', str(R['sl']))
    ok(abs(R['sl']['h2'] + 6.0) < 1.5 and abs(R['sl']['h3'] + 9.5) < 1.5, 'snapshots find the period (saw: harmonic 2 at -6 dB, 3 at -9.5 dB)', '%.1f %.1f' % (R['sl']['h2'], R['sl']['h3']))
    ok(R['tab']['frames'] == 1 and abs(R['tab']['h2'] + 6.0) < .5 and abs(R['tab']['h3'] + 9.5) < .5, 'a saw cycle analyses to a saw spectrum', '%.2f %.2f' % (R['tab']['h2'], R['tab']['h3']))
    ok(R['tab']['json'] < 12000, 'a one-frame table is small in the project', str(R['tab']['json']))
    for d in ('w', 'v'):
        ok(R[d]['fin'] and -40 < R[d]['rms'] < 0, d + ': plays finite at a sane level', '%.1f dB' % R[d]['rms'])
        ok(abs(R[d]['h2'] + 6.0) < 1.5 and abs(R[d]['h3'] + 9.5) < 1.5 and R[d]['h50'] < -30, d + ': the saw table sounds like a saw (h2 -6, h3 -9.5, h50 low)', '%.1f %.1f %.1f' % (R[d]['h2'], R[d]['h3'], R[d]['h50']))
    ok(R['ed']['newk'] and R['ed']['point'] and R['ed']['gone'] and R['ed']['h2'] == 0 and R['ed']['rt'], 'an edit gets a new id, repoints the device, the old table is gone, and it survives a save', str(R['ed']))
    ok(R['cp']['frames'] == 8 and R['cp']['ok'], 'a copy of a built-in table has its 8 frames', str(R['cp']))
    ok(R['win']['open'] and R['win']['btn'], 'the editor window opens with its canvases and import button', str(R['win']))
    ok(R['pin']['w'] == 3024827386 and R['pin']['v'] == 1940006830, 'built-in Wavetable and Venom renders are bit for bit what v0.512 rendered (pinned)', str(R['pin']))
ok(not errs, 'no page errors', str(errs[:2]))
print('%d/%d' % (N[1], N[0])); sys.exit(0 if not FAIL else 1)
