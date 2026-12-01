#!/usr/bin/env python3
"""Task DS H9 (lane A): automation over clips. On-clip automation (envShow) is gone; with a track's lanes closed every
automation of the track is drawn over its clips as hairlines in its own colour (lines only, view only). Each automation
has its own colour (S.acol, click the dot in the lane header to change it).
   python3 tools/design-lab/ds/ds_h9.py index.html"""
import sys,re
F = sys.argv[1]; s = open(F, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)

# 1. drop the on-clip drawing
i = s.index("  if(c.envShow&&G.bh>=16){const pts=(c.env&&c.env[c.envShow])||[],d=ENVDEF[c.envShow]")
j = s.index("  g.restore();\n  if(sel){rr(g,G.x+.75,G.y+.75", i)
s = s[:i] + s[j:]
# 2. no on-clip hit zone
rep("    if(c.envShow&&y>G.by){const pts=(c.env&&c.env[c.envShow])||[];pt=pts.find(q=>Math.hypot(G.x+q.b*V.ppb-x,envY(G,q.v)-y)<7);\n      if(pt)zone='envpt';else if(Math.abs(envY(G,envAt(pts,(x-G.x)/V.ppb,ENVDEF[c.envShow]))-y)<5)zone='envline'}\n","")
# 3. writing no longer turns the on-clip line on
rep("  c.envShow=k;t.lanes=t.lanes||[];if(!t.lanes.includes(k)){","  t.lanes=t.lanes||[];if(!t.lanes.includes(k)){")
# 4. clip menu: the envelope entries toggle the lane
rep("check:c.envShow===k,dot:'#ffe08a',act:()=>{pushUndo();c.env=c.env||{};c.env[k]=c.env[k]||[];c.envShow=c.envShow===k?null:k;changed(false)}})),\n  {label:'Clear shown envelope',dis:!c.envShow||!(c.env[c.envShow]||[]).length,act:()=>{pushUndo();c.env[c.envShow]=[];changed(false)}}]}",
    "check:(tt.lanes||[]).includes(k),dot:dsAutoCol(k),act:()=>{pushUndo();c.env=c.env||{};c.env[k]=c.env[k]||[];tt.lanes=tt.lanes||[];tt.lanes=tt.lanes.includes(k)?tt.lanes.filter(q=>q!==k):[...tt.lanes,k];renderHeaders();changed(false)}}))]}")
# 5. envelope window: no 'show on clip' eye; own colours
rep("""<button data-eo="show" class="evb${c.envShow===q?' on':''}" title="Show on the clip">${SI('M1.5 8s2.5-4.5 6.5-4.5S14.5 8 14.5 8 12 12.5 8 12.5 1.5 8 1.5 8zM8 6a2 2 0 1 0 0 4 2 2 0 0 0 0-4z')}</button>""","")
rep("style=\"--ec:${ENVCOL[q]}\">${EVIC[q]}","style=\"--ec:${dsAutoCol(q)}\">${EVIC[q]}")
rep("if(a==='show')c.envShow=c.envShow===q?null:q;else if(a==='lane')","if(a==='lane')")
# 6. colours
rep("return{name:paLabel(id),col:'#7fd0ff',ic:paIc()","return{name:paLabel(id),col:dsAutoCol(k),ic:paIc()")
rep("return{name:ENVNAME[k],col:ENVCOL[k],ic:EVIC[k]","return{name:ENVNAME[k],col:dsAutoCol(k),ic:EVIC[k]")
rep("ic:`<span style=\"color:${ENVCOL[k]};display:grid\">${EVIC[k]}</span>`,sw:true,check:t.lanes.includes(k)","ic:`<span style=\"color:${dsAutoCol(k)};display:grid\">${EVIC[k]}</span>`,sw:true,check:t.lanes.includes(k)")
rep("ic:`<span style=\"color:#7fd0ff;display:grid\">${paIc()}</span>`,sw:true,check:on","ic:`<span style=\"color:${dsAutoCol('p:'+id)};display:grid\">${paIc()}</span>`,sw:true,check:on")
# 7. the click on the dot in a lane header opens a colour box
rep("  const lh=e.target.closest('.lhd');if(lh){const t=S.tracks.find(q=>q.id===lh.dataset.id),k=lh.dataset.ek,la=(e.target.closest('[data-la]')||{dataset:{}}).dataset.la;",
    "  const lh=e.target.closest('.lhd');if(lh){const t=S.tracks.find(q=>q.id===lh.dataset.id),k=lh.dataset.ek,la=(e.target.closest('[data-la]')||{dataset:{}}).dataset.la;if(e.target.closest('.evd')){dsAutoPick(k);return}")
# 8. code
code = r"""
/* task DS H9: every automation has its own colour (S.acol, saved with the song); lanes closed = hairlines over the clips */
const DSACP=['#ffe08a','#8fe3ff','#b583ff','#ff9a8a','#7fd0ff','#8df0a6','#ff8fd0','#ffb454','#a3b8ff','#d6f06a'];
function dsAutoCol(k){const A=S.acol||(S.acol={});if(A[k])return A[k];if(ENVCOL[k])return ENVCOL[k];let n=0;for(const q in A)if(!ENVCOL[q])n++;return A[k]=DSACP[(4+n)%DSACP.length]}
function dsAutoPick(k){const i=document.createElement('input');i.type='color';i.value=dsAutoCol(k).length===7?dsAutoCol(k):'#ffe08a';i.style.cssText='position:fixed;left:-99px;top:0;opacity:0';document.body.appendChild(i);
  i.addEventListener('input',()=>{(S.acol||(S.acol={}))[k]=i.value;renderHeaders();changed(false)});i.addEventListener('change',()=>i.remove());i.click()}
function dsAutoIds(t){if(t._dsAo&&t._dsAo.n===FRN)return t._dsAo.ids;const ids=[];for(const id in(S.pauto||{})){const p=S.pauto[id];if(!p||!p.length)continue;let o=null;try{o=paOwner(id)}catch(e){}if(o===t)ids.push(id)}t._dsAo={n:FRN,ids};return ids}
function dsAutoOver(g,t,c,G){if((t.lanes&&t.lanes.length)||G.bh<16||G.w<6)return;const ks=[];for(const k of ENVK){const p=c.env&&c.env[k];if(p&&p.length&&!(c.envOff&&c.envOff[k]))ks.push([k,p,0])}
  if(S.pauto)for(const id of dsAutoIds(t)){const p=S.pauto[id];if(p&&p.length)ks.push(['p:'+id,p,1])}
  if(!ks.length)return;g.save();g.beginPath();g.rect(G.x+1,G.by+1,G.w-2,G.y+G.h-G.by-2);g.clip();g.lineJoin='round';
  for(const pass of[0,1])for(const[k,pts,ab] of ks){const d=ab?.5:ENVDEF[k],o=ab?c.start:0,xf=b=>G.x+(b-o)*V.ppb,e0=ab?c.start:0,e1=ab?c.start+c.len:c.len;
    g.beginPath();g.moveTo(G.x,envY(G,envAt(pts,e0,d)));envTrace(g,pts,xf,v=>envY(G,v));g.lineTo(G.x+G.w,envY(G,envAt(pts,e1,d)));
    if(pass===0){g.strokeStyle='rgba(0,0,0,.4)';g.lineWidth=2.4}else{g.strokeStyle=dsAutoCol(k);g.lineWidth=1}g.stroke()}
  g.restore()}
"""
rep("const fadeK=v=>Math.pow(4,-(v||0));", code.strip('\n')+"\nconst fadeK=v=>Math.pow(4,-(v||0));")
# 9. calls from drawClipC (all three exits)
rep("if(G.x<X0+.5||(W+2*P)*d>4096||W<3){drawClip(g,t,c,G,w);return}","if(G.x<X0+.5||(W+2*P)*d>4096||W<3){drawClip(g,t,c,G,w);dsAutoOver(g,t,c,G);return}")
rep("if(e)CLC.delete(c.id);drawClip(g,t,c,G,w);return}","if(e)CLC.delete(c.id);drawClip(g,t,c,G,w);dsAutoOver(g,t,c,G);return}")
rep("g.drawImage(e.cv,Math.round((G.x-P)*d)/d,Math.round((G.y-P)*d)/d,e.cv.width/d,e.cv.height/d)}","g.drawImage(e.cv,Math.round((G.x-P)*d)/d,Math.round((G.y-P)*d)/d,e.cv.width/d,e.cv.height/d);dsAutoOver(g,t,c,G)}")
rep('.evd{width:8px;','.evd{cursor:pointer;width:8px;')

open(F,'w',encoding='utf-8').write(s)
