#!/usr/bin/env python3
"""Task MD H33 step 3 (lane O, prefix md): the Transient Shaper's band strip and presets for psytrance and EDM.
Built on steps 1 and 2 (md_h33.py, md_h33b.py). No sound changes to existing settings.
  The band strip under the picture (shown when Split into bands is on, or Detect from is not Full range): Low, Mid and High on a
  20 Hz to 20 kHz scale, the shaped bands filled, the band that drives the detection marked in the envelope's blue, the two
  crossovers draggable, a tap on a band's dot shapes it or leaves it alone (only while Split into bands is on).
  Eight presets in a 'Psytrance and EDM' group.
Re-runnable on a fresh index.html:  python3 tools/engine-lab/md/md_h33c.py [index.html]"""
import sys
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(F, encoding='utf-8').read()
MARK = '/* ==MDH33C== */'
if MARK in s:
    print('md_h33c: already applied'); sys.exit(0)
assert '/* ==MDH33B== */' in s, 'md_h33b.py (step 2) first'
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, ('anchor count', n, old[:90])
    s = s.replace(old, new)

BLOCK = MARK + r"""
/* task MD H33 step 3 (lane O): the band strip under the Transient Shaper's picture, and presets for psytrance and EDM */
const MDTR_BN=[['bl','LOW','low'],['bm','MID','mid'],['bh','HIGH','high']];
function mdTrBx(G,fr){return G.PW*Math.log(clamp(fr,20,20000)/20)/Math.log(1000)}
MDTR.strip=function(g,w,h,p,G,L,hr){const y=G.SY,H=G.SH,on=!!p.bands,ed=[0,mdTrBx(G,p.x1||150),mdTrBx(G,p.x2||2500),G.PW];g.lineWidth=hr;g.font='7px '+L.mono;g.textBaseline='middle';
  for(let b=0;b<3;b++){const[k,nm,fo]=MDTR_BN[b],a=ed[b],z=ed[b+1],sh=on&&p[k]!==false,det=p.focus===fo;
   if(sh){g.fillStyle='rgba(255,154,60,.22)';g.fillRect(a,y,z-a,H)}g.strokeStyle=L.gMaj;g.strokeRect(INS.px(g,a),INS.px(g,y),Math.round(z-a),Math.round(H));
   const tx=on?(a+z)/2+3:a+6;g.fillStyle=det?'#4cc9f0':sh?L.ink:L.mut;g.textAlign='left';if(z-tx>28)g.fillText(nm,tx,y+H/2+.5)}
  g.strokeStyle=L.ink;g.beginPath();for(const x of[ed[1],ed[2]]){const xx=INS.px(g,x);g.moveTo(xx,y-3);g.lineTo(xx,y+H+3)}g.stroke();
  g.textBaseline='bottom';g.textAlign='left';for(const[x,fr]of[[ed[1],p.x1||150],[ed[2],p.x2||2500]]){const[v,u]=INS.parts(fr,'Hz');g.fillStyle=L.ink;g.fillText(v,x+3,y-1);g.fillStyle=L.unit;g.fillText(u,x+5+g.measureText(v).width,y-1)}
  g.textAlign='right';g.textBaseline='top';g.fillStyle=L.mut;g.fillText((on?'BANDS':'')+(p.focus&&p.focus!=='full'?(on?'  ':'')+'DETECT '+String(p.focus).toUpperCase():''),G.PW-2,G.B+3);g.textAlign='left';g.textBaseline='top'};
MDTR.stripH=function(p,w,h,G){const y=G.SY+G.SH/2,F=x=>20*Math.pow(1000,clamp(x/G.PW,0,1)),x1=p.x1||150,x2=p.x2||2500,o=[
  {x:mdTrBx(G,x1),y,c:'#fff',l:'Low / mid',v:fmtHz(x1),sm:1,drag:(x)=>{p.x1=clamp(Math.round(F(x)),40,Math.min(1000,(p.x2||2500)/1.5))}},
  {x:mdTrBx(G,x2),y,c:'#fff',l:'Mid / high',v:fmtHz(x2),sm:1,drag:(x)=>{p.x2=clamp(Math.round(F(x)/10)*10,Math.max(600,(p.x1||150)*1.5),12000)}}];
  if(p.bands){const ed=[0,mdTrBx(G,x1),mdTrBx(G,x2)];MDTR_BN.forEach(([k,nm],b)=>{const sh=p[k]!==false;o.push({x:(ed[b]+[ed[1],ed[2],G.PW][b])/2-6,y,c:sh?'#ff9a3c':'#666',l:'Shape the '+nm.toLowerCase()+' band',v:sh?'on':'off',sm:1,tap:()=>{p[k]=p[k]===false},drag:()=>{}})})}
  return o};
/* presets: amounts, times and bands for psytrance and EDM (the first preset of the device stays 'Punchy drums') */
const mdTrP=(att,sus,o)=>Object.assign(trp(att,sus,1),o||{});
Object.assign(FXPRE.trans,PRS('Psytrance and EDM',[
  ['mdkick','Kick click',mdTrP(45,-35,{atime:8,rtime:90})],
  ['mdroom','Kick tail out',mdTrP(10,-65,{atime:10,rtime:120,bands:true,focus:'low'})],
  ['mdroll','Rolling bass',mdTrP(35,-25,{atime:5,rtime:70,bands:true,bh:false,focus:'low',x1:120})],
  ['mdlead','Lead bite',mdTrP(40,0,{atime:15,rtime:150,bands:true,bl:false,focus:'mid',x1:250,x2:4000})],
  ['mddrum','Drum group punch',mdTrP(40,-15,{atime:10,rtime:120,bands:true,focus:'low'})],
  ['mdhats','Tight hats',mdTrP(30,-45,{atime:4,rtime:60,bands:true,bl:false,bm:false,focus:'high',x2:6000})],
  ['mdclap','Clap and room',mdTrP(20,40,{atime:12,rtime:300})],
  ['mdmast','Master lift',mdTrP(15,-5,{atime:20,rtime:200,mix:60,clip:true})]]));
"""
assert '—' not in BLOCK
rep("\n/* ---------------- De-esser ---------------- */", "\n" + BLOCK + "/* ---------------- De-esser ---------------- */")
open(F, 'w', encoding='utf-8').write(s)
print('md_h33c: applied')
