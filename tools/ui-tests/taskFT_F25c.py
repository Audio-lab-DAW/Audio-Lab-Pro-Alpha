#!/usr/bin/env python3
"""Task FT-F25c (lane I2): the rest of X21 in the Reference panel: the low-end punch needle and Loop the loudest 8 bars.
   python3 tools/ui-tests/taskFT_F25c.py [index.html] [out dir]"""
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'taskFT_F25a.py'), encoding='utf-8').read()
head = src[:src.index('# for: task FT-F25a')]
exec(compile(head, 'taskFT_F25a_head', 'exec'))
# for: task FT-F25c
OUTD = sys.argv[2] if len(sys.argv) > 2 else '.'
JS_BUF = """(sec,sr,f)=>{const n=Math.round(sec*sr),b=new AudioBuffer({length:n,numberOfChannels:2,sampleRate:sr});for(let c=0;c<2;c++){const x=b.getChannelData(c);for(let i=0;i<n;i++)x[i]=f(i/sr,c)}return b}"""
with sync_playwright() as p:
    b, pg, logs, R = boot(p, dsf=1.75)
    pg.set_viewport_size({'width': 2194, 'height': 1139}); pg.wait_for_timeout(500)
    ok(R("typeof FT_HOOKS.reference.punch==='function'&&typeof FT_HOOKS.reference.loopLoudest==='function'&&SCA.some(a=>a.id==='ref.loopLoud')"), 'hooks and command ref.loopLoud')
    R("window.mk=" + JS_BUF)
    # crest: a steady 60 Hz sine against a kick-like decaying 55 Hz hit every 0.4 s; the same signal against itself reads 0
    c = R("""(()=>{const sr=48000,N=8192,sn=new Float32Array(N),kk=new Float32Array(N);for(let i=0;i<N;i++){const t=i/sr;sn[i]=.5*Math.sin(2*Math.PI*60*t);const u=(t+.05)%.4;kk[i]=.9*Math.exp(-u*14)*Math.sin(2*Math.PI*55*u)}
      const a=FT_HOOKS.reference.crest(sn,sr),k=FT_HOOKS.reference.crest(kk,sr),cr=h=>20*Math.log10(h.pk/Math.sqrt(h.ms));
      FTF25C.hm=Array(8).fill(a);FTF25C.hr=Array(8).fill(a);const same=FT_HOOKS.reference.punch().d;FTF25C.hm=Array(8).fill(k);const harder=FT_HOOKS.reference.punch().d;
      const hi=new Float32Array(N);for(let i=0;i<N;i++)hi[i]=.5*Math.sin(2*Math.PI*3000*i/sr);FTF25C.hm=[];FTF25C.hr=[];return{sine:cr(a),kick:cr(k),same,harder,hi:FT_HOOKS.reference.crest(hi,sr)}})()""")
    ok(abs(c['sine'] - 3.01) < .5, 'a sine reads a crest of about 3 dB', c['sine'])
    ok(c['same'] == 0, 'the same low end against itself reads 0 dB', c['same'])
    ok(c['harder'] > 3, 'a kick-like hit reads harder than a steady sine', c['harder'])
    ok(c['hi'] is None, 'no low end (3 kHz only): no reading', c['hi'])
    # loudest 8 bars: 16 bars of song, bars 9 to 16 ten times louder in the loudness map
    lo = R("""(()=>{const A=mkTrack('inst','orb','Lead','#4c8dff');A.clips=[mkClip({start:0,len:64,name:'x',notes:[{p:60,s:0,l:1,v:.8}]})];S.tracks=[A];S.loop=false;S.loopRange=null;changed(true);
      const D=mapNewD(256,64,S.bpm);D.st.fill(2);D.ms.fill(.01);for(let q=128;q<256;q++)D.ms[q]=.1;MAP.d=D;return FT_HOOKS.reference.loudest(8)})()""")
    ok(lo == {'a': 32, 'b': 64}, 'the loudest 8 bars are bars 9 to 16', lo)
    rl = R("FT_HOOKS.reference.refLoudest(mk(20,44100,t=>(t>=12&&t<16?.8:.05)*Math.sin(2*Math.PI*200*t)),4)")
    ok(abs(rl - 12) < .15, "a reference's loudest 4 s are found at 12 s", rl)
    R("FT_HOOKS.reference.addBuf(mk(40,44100,t=>(t>=20&&t<34?.8:.05)*Math.sin(2*Math.PI*200*t)),'Ref drop')"); pg.wait_for_timeout(300)
    R("FT_HOOKS.reference.open()"); pg.wait_for_timeout(300)
    R("(()=>{const D=mapNewD(256,64,S.bpm);D.st.fill(2);D.ms.fill(.01);for(let q=128;q<256;q++)D.ms[q]=.1;MAP.d=D;document.querySelector('[data-ftp25=\"loop\"]').click()})()"); pg.wait_for_timeout(300)
    st = R("({loop:S.loop,a:S.loopRange&&S.loopRange.a,b:S.loopRange&&S.loopRange.b,at:FTR.slots[0].at,cue:FTR.slots[0].cue,sec:(64-32)*60/S.bpm})")
    ok(st['loop'] and st['a'] == 32 and st['b'] == 64, 'the button loops bars 9 to 16', st)
    ok(st['at'] == 'cue' and abs(st['cue'] - 20) < .5, 'the reference cues at its own loudest part', st)
    rt = R("""(async()=>{const{blob}=await pfPack(curP());const P=(await unpackProject(new File([blob],'x.421'))).project;return{loop:!!P.loop,r:P.loopRange}})()""")
    ok(rt['loop'] and rt['r'] and rt['r']['a'] == 32 and rt['r']['b'] == 64, 'the loop saves and reopens', rt)
    R("(()=>{const el=FTR.el.querySelector('.ftp25n');FTF25C.hm=Array(8).fill({pk:.9,ms:.04});FTF25C.hr=Array(8).fill({pk:.6,ms:.04});play.on=true;ftF25cDraw();play.on=false})()"); pg.wait_for_timeout(200)
    ok(R("FTR.el.querySelector('.ftp25n').style.display!=='none'&&/harder/.test(FTR.el.querySelector('.ftp25t').textContent)"), 'the needle shows and says the mix hits harder', R("FTR.el.querySelector('.ftp25t').textContent"))
    pg.screenshot(path=os.path.join(OUTD, 'ftF25c_dark.png'))
    pg.emulate_media(color_scheme='light'); R("(()=>{UI.tmFollow=true;try{tmApply('blueprint')}catch(e){}ftrPaint();play.on=true;ftF25cDraw();play.on=false})()"); pg.wait_for_timeout(1200)
    pg.screenshot(path=os.path.join(OUTD, 'ftF25c_light.png'))
    errs = [l for l in logs if 'ftF25c' in str(l) or 'ftr2' in str(l)]
    ok(not errs, 'no errors logged', errs)
    b.close()
print('%d/%d' % (N[0] - len(FAIL), N[0]))
sys.exit(1 if FAIL else 0)
