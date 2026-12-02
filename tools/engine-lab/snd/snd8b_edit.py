#!/usr/bin/env python3
"""task SND-8b (lane L): B4, free-drawn pitch and level curves in the Kick designer's graph (own canvas code only).
I.pc = [[seconds, semitones above the end note]], I.ac = [[fraction of the length, level 0..1]]; linear between points.
When a curve is absent the kick is bit for bit what SND-8a made. Pitch end note snaps to a key. Re-runnable: python3 tools/engine-lab/snd/snd8b_edit.py index.html"""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
if 'SND8B' in s: print('already in'); sys.exit(0)
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:90], s.count(a)); s = s.replace(a, b)
# render
rep("/*SND8*/let SND8_K=null;", "/*SND8*/let SND8_K=null;\n/*SND8B*/function snd8Ip(a,x){const n=a.length;if(x<=a[0][0])return a[0][1];if(x>=a[n-1][0])return a[n-1][1];let lo=0,hi=n-1;while(hi-lo>1){const m=(lo+hi)>>1;if(a[m][0]>x)hi=m;else lo=m}return a[lo][1]+(a[hi][1]-a[lo][1])*(x-a[lo][0])/Math.max(1e-9,a[hi][0]-a[lo][0])}\nconst snd8Ok=a=>Array.isArray(a)&&a.length>=2;")
rep("I.drive,I.ctype,'c4'].join('|')", "I.drive,I.ctype,'c4',snd8Ok(I.pc)?JSON.stringify(I.pc):'',snd8Ok(I.ac)?JSON.stringify(I.ac):''].join('|')")
rep("  let ph=0;\n  for(let i=0;i<n;i++){const t=i/S,x=Math.min(1,t/I.sweep),f=Math.exp(lE+(lS-lE)*Math.pow(1-x,cp));ph+=",
    "  let ph=0;const PC=snd8Ok(I.pc)?I.pc:null,AC=snd8Ok(I.ac)?I.ac:null;\n  for(let i=0;i<n;i++){const t=i/S,x=Math.min(1,t/I.sweep),f=PC?fE*Math.pow(2,snd8Ip(PC,t)/12):Math.exp(lE+(lS-lE)*Math.pow(1-x,cp));ph+=")
rep("a*=Math.pow(1-y,tp);if(t>I.len-fade)a*=Math.max(0,(I.len-t)/fade);\n    d[i]=Math.sin(ph)*a}",
    "a*=AC?Math.max(0,snd8Ip(AC,t/I.len)):Math.pow(1-y,tp);if(t>I.len-fade)a*=Math.max(0,(I.len-t)/fade);\n    d[i]=Math.sin(ph)*a}")
# graph model
rep("function kFreq(I,t){const fE", "function kFreq(I,t){if(snd8Ok(I.pc))return hz(I.tune)*Math.pow(2,snd8Ip(I.pc,t)/12);const fE")
rep("function kAmp(I,t){const hold", "function kAmp(I,t){if(snd8Ok(I.ac))return Math.max(0,snd8Ip(I.ac,t/I.len));const hold")
rep("function kNodes(I,G){if(KV.mode==='pitch'){", "function kNodes(I,G){if(KV.mode==='pitch'&&snd8Ok(I.pc))return[];if(KV.mode==='pitch'){")
rep("return[{k:'D',x:G.X(tb),y:G.A(kAmp(I,tb))},{k:'L',x:G.X(I.len),y:G.A(0)}]}", "const ND=[{k:'D',x:G.X(tb),y:G.A(kAmp(I,tb))},{k:'L',x:G.X(I.len),y:G.A(0)}];return snd8Ok(I.ac)?ND.slice(1):ND}")
rep("if(KV.mode==='pitch'){const B=kNodes(I,G)[2];g.fillText(nname(Math.round(I.tune))+' · '+Math.round(hz(I.tune))+' Hz',Math.min(G.pw-80,B.x+8),B.y-7);const A=kNodes(I,G)[0];g.fillText(fmt(Math.max(hz(I.tune)*1.02,I.start),'Hz'),A.x+8,Math.max(24,A.y+4))}",
    "if(KV.mode==='pitch'){const B=kNodes(I,G)[2]||{x:G.X(snd8Ok(I.pc)?I.pc[I.pc.length-1][0]:0),y:G.Y(hz(I.tune))};g.fillText(nname(Math.round(I.tune))+' · '+Math.round(hz(I.tune))+' Hz',Math.min(G.pw-80,B.x+8),B.y-7);const A=kNodes(I,G)[0];if(A)g.fillText(fmt(Math.max(hz(I.tune)*1.02,I.start),'Hz'),A.x+8,Math.max(24,A.y+4))}")
# drawing code
rep("const kUp=()=>{if(KV.drag){KV.drag=null;kHear()}};", r"""/*SND8B*/function snd8Cols(I,G){const pit=KV.mode==='pitch',n=Math.ceil(G.X(I.len))+1,c=new Float32Array(n);for(let i=0;i<n;i++){const s=G.xT(i);c[i]=pit?G.Y(kFreq(I,s)):G.A(kAmp(I,s))}return c}
function snd8Stroke(I,G,x,y){const S=KV.stk,c=S.c,n=c.length,xi=Math.round(clamp(x,0,n-1)),y1=clamp(y,KG.top,G.A(0));
  if(S.x==null)c[xi]=y1;else{const a=S.x,ya=S.y,d=xi-a;if(d===0)c[xi]=y1;else{const sg=d>0?1:-1;for(let i=a;i!==xi+sg;i+=sg)c[i]=ya+(y1-ya)*(i-a)/d}}
  S.x=xi;S.y=y1;const pts=[];for(let i=0;i<n;i+=4)pts.push(i);if(pts[pts.length-1]!==n-1)pts.push(n-1);
  if(S.pit){const b=hz(I.tune);I.pc=pts.map(i=>[+G.xT(i).toFixed(5),+(12*Math.log2(G.fY(c[i])/b)).toFixed(3)])}
  else I.ac=pts.map(i=>[+Math.min(1,G.xT(i)/I.len).toFixed(4),+clamp((G.A(0)-c[i])/(G.A(0)-G.A(1)),0,1).toFixed(4)])}
function snd8End(I){const S=KV.stk;KV.stk=null;if(!I||!S||!S.pit||!snd8Ok(I.pc))return;const pc=I.pc,nt=clamp(Math.round(I.tune+pc[pc.length-1][1]),21,45),sh=I.tune-nt;I.tune=nt;I.pc=pc.map(q=>[q[0],+(q[1]+sh).toFixed(3)]);I.pc[I.pc.length-1][1]=0;changed(false);for(const el of fxin.querySelectorAll('[data-c^="fx:k:"]'))paintCtl(el)}
const kUp=()=>{if(KV.drag){if(KV.drag.k==='S')snd8End(curKick());KV.drag=null;kHear()}};""")
rep("  let best=null,bd=12;for(const n of kNodes(I,G)){", "  if(KV.draw){pushUndo();cv.setPointerCapture(e.pointerId);KV.T=G.T;KV.stk={c:snd8Cols(I,G),x:null,pit:KV.mode==='pitch'};KV.drag={k:'S',cv,y0:y,p0:{...I}};snd8Stroke(I,G,x,y);changed(false);return}\n  let best=null,bd=12;for(const n of kNodes(I,G)){")
rep("c2.style.cursor=hv?(hv==='L'?'ew-resize':hv==='C'||hv==='D'?'ns-resize':'move'):'pointer';return}", "c2.style.cursor=KV.draw?'crosshair':hv?(hv==='L'?'ew-resize':hv==='C'||hv==='D'?'ns-resize':'move'):'pointer';return}")
rep("  const D=KV.drag,p0=D.p0;\n", "  const D=KV.drag,p0=D.p0;\n  if(D.k==='S'){snd8Stroke(I,G,x,y);changed(false);return}\n")
# buttons
rep("""<button data-km="amp"${KV.mode==='amp'?' class="on"':''}>Amp</button></div>
""", """<button data-km="amp"${KV.mode==='amp'?' class="on"':''}>Amp</button></div>
<button data-kk="draw" class="kdw${KV.draw?' on':''}" title="Draw the curve">✎ Draw</button><button data-kk="clr" class="kdw" title="Reset the curve">Reset</button>
""")
rep("if(kk&&KI){const a=kk.dataset.kk;if(a==='play'){kHear();return}", "if(kk&&KI){const a=kk.dataset.kk;if(a==='play'){kHear();return}if(a==='draw'){KV.draw=!KV.draw;kk.classList.toggle('on',KV.draw);return}if(a==='clr'){const q=KV.mode==='pitch'?'pc':'ac';if(KI[q]){pushUndo();delete KI[q];changed(false);renderFx();kHear()}return}")
rep("function kickApply(I,k){pushUndo();Object.assign(I,kickParams(k));", "function kickApply(I,k){pushUndo();delete I.pc;delete I.ac;Object.assign(I,kickParams(k));")
rep(" '[data-km=pitch]':'Pitch view|Shows the pitch drop of the kick over time.',", " '[data-km=pitch]':'Pitch view|Shows the pitch drop of the kick over time.',\n '[data-kk=draw]':'Draw|Switch on, then draw the pitch or the loudness curve of the kick with the mouse in the graph. Drawing over a part changes just that part. The end of a pitch curve snaps to the nearest note.',\n '[data-kk=clr]':'Reset curve|Removes the curve you drew in this view and brings the dots back.',")
rep(".kseg button{min-height:22px;padding:0 9px;font-size:var(--fs1)}", ".kseg button{min-height:22px;padding:0 9px;font-size:var(--fs1)}\n.devh .kdw.on{color:#ffb454;border-color:#ffb454}")
open(p, 'w', encoding='utf-8').write(s); print('SND-8b applied')
