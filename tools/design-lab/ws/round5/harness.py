# task WS-2: looks at the new PH4 in the band (1020 x 172) and as the card (577 x 427), Dark and Light, at chosen times, and times it.
# usage: python3 harness.py <out dir> [times,comma separated]
import sys,os,json
from playwright.sync_api import sync_playwright
H=os.path.dirname(os.path.abspath(__file__));R=os.path.join(os.path.dirname(H),'round4')
js='\n'.join(open(os.path.join(R,n)).read() for n in ('r4a_base.js','r4b_dipole.js','r4c_phase.js','r4d_fourier.js','r4e_new.js'))+'\n'+open(os.path.join(H,'r5_frac.js')).read()
out=sys.argv[1];T=[float(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else [0,2.2,5,9,13,17,18.5,19.5,21]
LP="{L:'40,48,60',T:'60,70,90',O:'176,112,0'}"
html='''<!doctype html><body style="margin:0;background:#0b0f16"><canvas id=b style="width:1020px;height:172px;display:block"></canvas><canvas id=c style="width:577px;height:427px;display:block"></canvas>
<script>'''+js+'''
const LPAL='''+LP+''';
function draw(id,t,light,warm){const cv=document.getElementById(id),band=id==='b',w=band?1020:577,h=band?172:427;cv.width=w*2;cv.height=h*2;cv.style.background=light?'#f4f5f7':'#0b0f16';
 const c=cv.getContext('2d');c.setTransform(2,0,0,2,0,0);const s=band?R4.BAND.phFrac:1,ox=band?w/2-288.5*s:0,oy=band?h*.5-147*s:0;
 const P=light?Object.assign({},R4.PAL.phFrac,LPAL):R4.PAL.phFrac;window._d=window._d||{};const key=id+light;const d=_d[key]=_d[key]||{ext:band?w/2/s:288.5};
 if(warm&&!d.warm){R4.FN.phFrac(c,577,427,0,P,d);const Z=d.Z;for(let l=-1;l<=7;l++){if(!Z.lv[l]||!Z.lv[l].done){/*full*/}}for(let k=0;k<4000;k++){R4.FN.phFrac(c,577,427,k*0.004,P,d)}d.warm=1}
 c.clearRect(0,0,w,h);c.save();c.translate(ox,oy);c.scale(s,s);const a=performance.now();R4.FN.phFrac(c,577,427,t,P,d);const b=performance.now();c.restore();return b-a}
</script>'''
open(os.path.join(H,'harness.html'),'w').write(html)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1100,'height':640});errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
    pg.goto('file://'+os.path.join(H,'harness.html'))
    # first-call cost (cold) at a few times
    print('cold',pg.evaluate("[1,1,1,9,17].map(t=>{_d={};return draw('b',t,false,false).toFixed(1)})"))
    # progressive: run like the host (30 a second) from t=0 for 25 s, measure ms per call
    print('run',pg.evaluate("""(()=>{_d={};let mx=0,sum=0,n=0;for(let i=0;i<750;i++){const m=draw('b',i/30,false,false);mx=Math.max(mx,m);sum+=m;n++}
      const Z=_d['bfalse'].Z;return {max:mx.toFixed(2),mean:(sum/n).toFixed(2),levels:Object.keys(Z.lv).filter(k=>Z.lv[k].done).join(' ')}})()"""))
    print('steady',pg.evaluate("(()=>{let s=0;for(let i=0;i<240;i++)s+=draw('b',30+i/30,false,false);return (s/240).toFixed(3)})()"))
    for light in (False,True):
        for t in T:
            pg.evaluate(f"draw('b',{t},{str(light).lower()},true);draw('c',{t},{str(light).lower()},true)")
            pg.locator('#b').screenshot(path=f'{out}/b_{"L" if light else "D"}_{t}.png')
            if t in (2.2,9,17): pg.locator('#c').screenshot(path=f'{out}/c_{"L" if light else "D"}_{t}.png')
    print('errors',errs)
