#!/usr/bin/env python3
"""task SND-11 (lane L): Venom modulation: 16 matrix slots (was 8), sources Env 1, Env 3, Env 4 (own ADSR), MSEG (up to 16 points, curves, loop, tempo sync),
targets A FM and B FM (audio-rate phase modulation between the two oscillators, also two knobs), and the window: matrix of 16, Env 3 and 4, an MSEG editor.
Re-runnable: python3 tools/engine-lab/snd/snd11_edit.py index.html"""
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
if 'SND11' in s: print('already in'); sys.exit(0)
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:90], s.count(a)); s = s.replace(a, b)
Z16 = '[0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0]'
NEWP = 'a3:.003,d3:.3,s3:0,r3:.2,a4:.003,d4:.3,s4:0,r4:.2,mg:[0,0,0,.08,1,0,.5,.35,0,1,0,0],mgt:1,mgl:0,mgs:0,mgy:0,mgi:2,fma:0,fmb:0'
# ---- both parameter tables (worklet D and the page's VND)
rep("ms:[0,0,0,0,0,0,0,0],mt:[0,0,0,0,0,0,0,0],ma:[0,0,0,0,0,0,0,0]};", "ms:%s,mt:%s,ma:%s,%s};" % (Z16, Z16, Z16, NEWP), 2)
rep("const ms=[0,0,0,0,0,0,0,0],mt=[0,0,0,0,0,0,0,0],ma=[0,0,0,0,0,0,0,0];", "const ms=%s,mt=%s,ma=%s;" % (Z16, Z16, Z16), 2)
# ---- worklet (inside the JS string: single quotes only, no backslashes)
rep("this.sv=new Float32Array(10);this.mo=new Float32Array(20);", "this.sv=new Float32Array(16);this.mo=new Float32Array(24);this.us=0;/*SND11*/")
rep("for(let k=0;k<8;k++)if(this.P.ms[k]&&this.P.mt[k]&&this.P.ma[k])this.mx.push([this.P.ms[k],this.P.mt[k],this.P.ma[k]])}",
    "for(let k=0;k<16;k++)if(this.P.ms[k]&&this.P.mt[k]&&this.P.ma[k])this.mx.push([this.P.ms[k],this.P.mt[k],this.P.ma[k]]);let u=0;for(const q of this.mx){if(q[0]===11)u|=1;else if(q[0]===12)u|=2;else if(q[0]===13)u|=4}this.us=u}")
rep("es1:0,e1:0,es2:0,e2:0,fq:", "es1:0,e1:0,es2:0,e2:0,es3:0,e3:0,es4:0,e4:0,mgi:0,ac:0,fma:0,fmb:0,fq:")
rep("cfast=1-Math.exp(-3/(.006*sr));", "cfast=1-Math.exp(-3/(.006*sr)),us=this.us|0,ca3=1/(Math.max(.0005,P.a3)*sr),cd3=1-Math.exp(-3/(Math.max(.001,P.d3)*sr)),cr3=1-Math.exp(-3/(Math.max(.001,P.r3)*sr)),ca4=1/(Math.max(.0005,P.a4)*sr),cd4=1-Math.exp(-3/(Math.max(.001,P.d4)*sr)),cr4=1-Math.exp(-3/(Math.max(.001,P.r4)*sr));")
rep("if(v.e1<2e-4){v.dead=1;break}}",
    "if(v.e1<2e-4){v.dead=1;break}}if(us&1){if(!v.rel){if(v.es3===0){v.e3+=ca3;if(v.e3>=1){v.e3=1;v.es3=1}}else v.e3+=(P.s3-v.e3)*cd3}else v.e3-=v.e3*cr3}if(us&2){if(!v.rel){if(v.es4===0){v.e4+=ca4;if(v.e4>=1){v.e4=1;v.es4=1}}else v.e4+=(P.s4-v.e4)*cd4}else v.e4-=v.e4*cr4}")
rep("sv[9]=P.m4;", "sv[9]=P.m4;sv[10]=v.e1;sv[11]=v.e3;sv[12]=v.e4;if(us&4)sv[13]=this.mgv(v,P,sr);")
rep("for(let k=1;k<20;k++)mo[k]=0;", "for(let k=1;k<24;k++)mo[k]=0;")
rep("v.wa=Math.max(0,Math.min(1,P.awa+mo[6]));v.wb=Math.max(0,Math.min(1,P.bwa+mo[7]));",
    "v.wa=Math.max(0,Math.min(1,P.awa+mo[6]));v.wb=Math.max(0,Math.min(1,P.bwa+mo[7]));v.fma=P.fma+mo[19]>0?Math.min(1,P.fma+mo[19])*3:0;v.fmb=P.fmb+mo[20]>0?Math.min(1,P.fmb+mo[20])*3:0;")
rep("if(tB&&(v.lvB>0||wA===1)){", "if(tB&&(v.lvB>0||wA===1||v.fma>0)){")
rep("let q=this.warp(wB,wa,ph,0),fl=(wB===7&&ph>1-wa)?-1:1;q-=Math.floor(q);", "let q=this.warp(wB,wa,ph,0),fl=(wB===7&&ph>1-wa)?-1:1;if(v.fmb>0)q+=v.ac*v.fmb;q-=Math.floor(q);")
rep("if(tA&&v.lvA>0){", "if(tA&&(v.lvA>0||v.fmb>0)){")
rep("let q=this.warp(wA,wa,ph,bc),fl=(wA===7&&ph>1-wa)?-1:1;q-=Math.floor(q);", "let q=this.warp(wA,wa,ph,bc),fl=(wA===7&&ph>1-wa)?-1:1;if(v.fma>0)q+=bc*v.fma;q-=Math.floor(q);")
rep("aL+=s*v.ga[k*2];aR+=s*v.ga[k*2+1]}}", "aL+=s*v.ga[k*2];aR+=s*v.ga[k*2+1];if(k===0)v.ac=s}}")
rep(" lfo(sh,p,s){", " mgv(v,P,sr){const g=P.mg,n=Math.floor(g.length/3);if(n<2)return 0;const len=P.mgy?60/(Math.max(20,P.bpm)*(SYN[Math.min(SYN.length-1,Math.max(0,P.mgi|0))]||1)):Math.max(.01,P.mgt);let t=v.age/sr/len;if(t>=1){if(P.mgl){const s0=g[Math.min(n-2,Math.max(0,P.mgs|0))*3],sp=1-s0;if(sp>.001){const w=(t-s0)/sp;t=s0+(w-Math.floor(w))*sp}else t=1}else t=1}let i=v.mgi;if(i>n-2||g[i*3]>t)i=0;while(i<n-2&&g[(i+1)*3]<=t)i++;v.mgi=i;const t0=g[i*3],t1=g[i*3+3],y0=g[i*3+1],y1=g[i*3+4],c=g[i*3+2],d=t1-t0;let u=d>1e-9?(t-t0)/d:1;if(u>1)u=1;if(u<0)u=0;u=u*(1+c*(1-u));return y0+(y1-y0)*u}\\n lfo(sh,p,s){")
# ---- page: names, knobs
rep("const VNSRC=['—','LFO 1','LFO 2','Env 2','Velocity','Key','Macro 1','Macro 2','Macro 3','Macro 4'];", "const VNSRC=['—','LFO 1','LFO 2','Env 2','Velocity','Key','Macro 1','Macro 2','Macro 3','Macro 4','Env 1','Env 3','Env 4','MSEG'];/*SND11*/")
rep("'Sub','Noise','Blend'];", "'Sub','Noise','Blend','A FM','B FM'];")
rep("m4:[0,1,0,'x%']};", "m4:[0,1,0,'x%'],a3:[.001,6,.003,'s',1],d3:[.01,8,.3,'s',1],s3:[0,1,0,'x%'],r3:[.005,8,.2,'s',1],a4:[.001,6,.003,'s',1],d4:[.01,8,.3,'s',1],s4:[0,1,0,'x%'],r4:[.005,8,.2,'s',1],mgt:[.05,16,1,'s',1],mgs:[0,14,0,'n'],fma:[0,1,0,'x%'],fmb:[0,1,0,'x%']};")
rep("m4:'Macro 4'};", "m4:'Macro 4',a3:'Atk',d3:'Decay',s3:'Sustain',r3:'Rel',a4:'Atk',d4:'Decay',s4:'Sustain',r4:'Rel',mgt:'Length',mgs:'Loop from',fma:'FM from B',fmb:'FM from A'};")
rep("'maxv','afi','bfi']);", "'maxv','afi','bfi','mgs']);")
rep("for(let i=0;i<8;i++)if(ms[i]===5+n&&mt[i])", "for(let i=0;i<16;i++)if(ms[i]===5+n&&mt[i])")
rep("const mx=[...Array(8)].map((_,i)=>", "const mx=[...Array(16)].map((_,i)=>")
rep("${row([s+'ud'],VNCOL[s])}", "${row([s+'ud',s==='a'?'fma':'fmb'],VNCOL[s])}")
rep("${row(['wd','mb'])}</section></div></div>",
    "${row(['wd','mb'])}</section>"
    "<section class=\"vp\"><h4 style=\"color:#ff7aa8\">ENVELOPES 3 · 4</h4><canvas class=\"vnz\" data-vk=\"env3\" style=\"width:100%;height:104px\" title=\"Drag the dots: attack · decay/sustain · release. A source for the mod matrix.\"></canvas>${row(['a3','d3','s3','r3'],'#ff7aa8')}<canvas class=\"vnz\" data-vk=\"env4\" style=\"width:100%;height:104px;margin-top:6px\" title=\"Drag the dots: attack · decay/sustain · release. A source for the mod matrix.\"></canvas>${row(['a4','d4','s4','r4'],'#7affc8')}</section>"
    "<section class=\"vp\"><h4 style=\"color:#ffd23c\">MSEG</h4><canvas class=\"vnz\" data-vk=\"mseg\" style=\"width:100%;height:150px\" title=\"Drag a dot to move it. Click in empty space to add a dot, Shift-click a dot to remove it, drag a small diamond to bend that part. A source for the mod matrix.\"></canvas><div class=\"vnrw\">${vnTgl(I,'mgl','Loop')}${vnTgl(I,'mgy','Sync')}${vnSel(I,'mgi',VNDIV)}</div>${row(['mgt','mgs'],'#ffd23c')}</section></div></div>")
# ---- page: drawing and dragging
rep("col=n===1?VNCOL.e1:VNCOL.e2;", "col=n===1?VNCOL.e1:n===2?VNCOL.e2:n===3?'#ff7aa8':'#7affc8';")
rep("txt(g,'ENV '+n+(n===2?'  (mod)':'  (amp)')", "txt(g,'ENV '+n+(n===1?'  (amp)':'  (mod)')")
rep("if(tel){const v=tel[n===1?7:6];", "if(tel&&n<3){const v=tel[n===1?7:6];")
rep("else if(k==='env2')vnEnv(g,W,H,I,2,tel);", "else if(k==='env2')vnEnv(g,W,H,I,2,tel);else if(k==='env3')vnEnv(g,W,H,I,3,tel);else if(k==='env4')vnEnv(g,W,H,I,4,tel);else if(k==='mseg')vnMseg(g,W,H,I);")
rep("/* --- interaction --- */",
r"""/* --- MSEG (SND-11): points are [time 0..1, value 0..1, curve -1..1] in one flat list --- */
function vnMg(I){return I.mg||(I.mg=VND.mg.slice())}
const vnMgY=(y0,y1,c,u)=>y0+(y1-y0)*(u*(1+c*(1-u)));
function vnMgPts(I,w,h){const g=vnMg(I),o=[],pad=8;for(let i=0;i+2<g.length;i+=3)o.push({i:i/3,x:pad+(w-2*pad)*g[i],y:h-pad-8-(h-2*pad-8)*g[i+1],c:g[i+2]});return o}
function vnMseg(g,w,h,I){const P=vnMgPts(I,w,h),col='#ffd23c';g.fillStyle='#07080b';g.fillRect(0,0,w,h);if(P.length<2)return;g.strokeStyle='rgba(255,255,255,.06)';g.beginPath();for(let k=1;k<4;k++){g.moveTo(w*k/4,0);g.lineTo(w*k/4,h)}g.stroke();
 if(vnV(I,'mgl')){const s=P[Math.min(P.length-2,Math.max(0,vnV(I,'mgs')|0))];g.fillStyle='rgba(255,210,60,.08)';g.fillRect(s.x,0,P[P.length-1].x-s.x,h)}
 const path=()=>{g.moveTo(P[0].x,P[0].y);for(let a=0;a<P.length-1;a++){const A=P[a],B=P[a+1];for(let k=1;k<=24;k++){const u=k/24;g.lineTo(A.x+(B.x-A.x)*u,vnMgY(A.y,B.y,A.c,u))}}};
 g.beginPath();path();g.lineTo(P[P.length-1].x,h-8);g.lineTo(P[0].x,h-8);g.closePath();const gr=g.createLinearGradient(0,0,0,h);gr.addColorStop(0,col+'66');gr.addColorStop(1,col+'05');g.fillStyle=gr;g.fill();
 g.beginPath();path();g.strokeStyle=col;g.lineWidth=2;g.stroke();
 for(let a=0;a<P.length-1;a++){const A=P[a],B=P[a+1];if(Math.abs(A.y-B.y)<6)continue;const mx=(A.x+B.x)/2,my=vnMgY(A.y,B.y,A.c,.5);g.fillStyle='rgba(255,210,60,.55)';g.beginPath();g.moveTo(mx,my-4);g.lineTo(mx+4,my);g.lineTo(mx,my+4);g.lineTo(mx-4,my);g.closePath();g.fill()}
 for(const q of P){g.fillStyle='#fff';g.shadowColor=col;g.shadowBlur=8;g.beginPath();g.arc(q.x,q.y,4.5,0,7);g.fill();g.shadowBlur=0}
 const sy=vnV(I,'mgy');txt(g,'MSEG · '+(sy?VNDIV[clamp(vnV(I,'mgi')|0,0,11)]:fmt(vnV(I,'mgt'),'s'))+(vnV(I,'mgl')?' · loop':' · one shot'),5,10,'rgba(255,255,255,.55)',9)}
function vnMsegMove(I,x,y,w,h,D){const g=vnMg(I),P=vnMgPts(I,w,h),pad=8,Y=v=>clamp((h-pad-8-v)/(h-2*pad-8),0,1);
 if(D.pt==null&&D.seg==null){let b=13,pt=-1,seg=-1;for(const q of P){const d=Math.hypot(q.x-x,q.y-y);if(d<b){b=d;pt=q.i;seg=-1}}
  if(pt<0)for(let a=0;a<P.length-1;a++){const A=P[a],B=P[a+1];if(Math.abs(A.y-B.y)<6)continue;const d=Math.hypot((A.x+B.x)/2-x,vnMgY(A.y,B.y,A.c,.5)-y);if(d<b){b=d;seg=a}}
  if(pt>=0&&D.sh){if(pt>0&&pt<P.length-1&&P.length>2)g.splice(pt*3,3);D.pt=-2;return}
  if(pt>=0)D.pt=pt;else if(seg>=0)D.seg=seg;
  else if(P.length<16){const t=clamp((x-pad)/(w-2*pad),.004,.996);let a=0;while(a<P.length-2&&g[(a+1)*3]<t)a++;g.splice((a+1)*3,0,Math.round(t*1000)/1000,Math.round(Y(y)*100)/100,0);D.pt=a+1;return}
  else{D.pt=-2;return}}
 if(D.pt>=0){const i=D.pt,n=g.length/3;g[i*3+1]=Math.round(Y(y)*100)/100;if(i>0&&i<n-1){const lo=g[(i-1)*3]+.004,hi=g[(i+1)*3]-.004;g[i*3]=Math.round(clamp((x-pad)/(w-2*pad),lo,hi)*1000)/1000}}
 else if(D.seg>=0){const a=D.seg,y0=g[a*3+1],y1=g[a*3+4];if(Math.abs(y1-y0)>.02){const r=(Y(y)-y0)/(y1-y0);g[a*3+2]=Math.round(clamp(4*r-2,-1,1)*100)/100}}}
/* --- interaction --- */""")
rep("else if(kd==='env1'||kd==='env2'){const n=kd==='env1'?1:2,P=vnEnvPts", "else if(kd==='mseg')vnMsegMove(I,x,y,w,h,D);else if(/^env[1-4]$/.test(kd)){const n=+kd.slice(3),P=vnEnvPts")
rep("/^(osc2|oscA|oscB|flt|env1|env2)$/", "/^(osc2|oscA|oscB|flt|env1|env2|env3|env4|mseg)$/")
rep("pushUndo();D={cv,kd};", "pushUndo();D={cv,kd,sh:e.shiftKey};")
open(p, 'w', encoding='utf-8').write(s); print('ok')
