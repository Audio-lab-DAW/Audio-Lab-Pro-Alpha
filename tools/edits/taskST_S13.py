"""Task ST-S13 (settings rebuild, step S13): safe volume and the unplug behaviour (browser part), plus the Bluetooth fallback fix of S11.
taskST_S13_block.js before askChoice, taskST_S13_css.txt before .dacv, the version line. Every replacement asserted unique.
  python3 tools/edits/taskST_S13.py [index.html] [version]"""
import sys,os,re
H=os.path.dirname(os.path.abspath(__file__));P=sys.argv[1] if len(sys.argv)>1 else 'index.html';V=sys.argv[2] if len(sys.argv)>2 else '0.363'
B=open(os.path.join(H,'taskST_S13_block.js'),encoding='utf-8').read().replace("0.363",V)
C=open(os.path.join(H,'taskST_S13_css.txt'),encoding='utf-8').read()
s=open(P,encoding='utf-8').read()
assert 'const STS13=' not in s and 'const STS12=' in s
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
rep('function askChoice(title,text,btns,icon){',B.rstrip('\n')+'\nfunction askChoice(title,text,btns,icon){')
rep('.dacv{display:flex;',C.rstrip('\n')+'\n.dacv{display:flex;')
# the engine's devicechange handler asks the settings first (one line)
rep("wdLog('Output device disconnected');if(ctx.setSinkId)","wdLog('Output device disconnected');if(typeof ST_HOOKS==='object'&&ST_HOOKS.unplug&&ST_HOOKS.unplug())return;if(ctx.setSinkId)")
# Signal path: Device volume shows the helper's number when it exists
rep("{k:'dvol',t:'Device volume',v:'not visible',m:'unseen',","{k:'dvol',t:'Device volume',v:(typeof ST13==='object'&&ST13.vol()!=null?Math.round(ST13.vol()*100)+' %':'not visible'),m:(typeof ST13==='object'&&ST13.vol()!=null?'seen':'unseen'),")
# S11: never open a Bluetooth input (call mode) as the Recording fallback when a wired one exists
rep("return b?b.id:null},\n /* the Recording setup as it is now","return b?b.id:null},\n noBt(){const L=ST11.ins(),d=L.find(x=>x.def);if(!d||d.type!=='bt')return '';const w=L.find(x=>ST11.real(x.id)&&!['bt','virtual'].includes(x.type));return w?w.id:''},\n /* the Recording setup as it is now")
rep("i=b!=null?b:(s.L.i||'')}","i=b!=null?b:(s.L.i||ST11.noBt())}")
m=re.findall(r"const VERSION='([0-9.]+)'",s);assert len(m)==1
rep("const VERSION='"+m[0]+"'","const VERSION='"+V+"'")
open(P,'w',encoding='utf-8').write(s);print('ok',m[0],'->',V)
