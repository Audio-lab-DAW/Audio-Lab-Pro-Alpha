"""Task ST-S14 (settings step S14): Mixer and meters. Level meters live once (Settings, Mixer and meters); the gear popover links to them and Settings links back.
  python3 tools/edits/taskST_S14.py [index.html] [version]"""
import sys,re
P=sys.argv[1] if len(sys.argv)>1 else 'index.html';V=sys.argv[2] if len(sys.argv)>2 else '0.379'
s=open(P,encoding='utf-8').read()
assert 'data-mxsmtr' not in s and 'const STS13=' in s
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
# 1. the popover: the Level meters list becomes one link row (the list is in Settings, Mixer and meters)
i=s.index("${adv?'':`<h5>Level meters</h5>");j=s.index("\n",i)
s=s[:i]+"""${adv?'':`<h5>Level meters</h5><button type="button" class="mxsmore" data-mxsmtr="1" title="Level meters are set once, in Settings, Mixer and meters: speed, reading, peak hold and colours for every meter in AudioLab">Level meters: speed, reading, colours…</button>`}"""+s[j:]
# 2. the click: both links go to the Mixer and meters page and flash their block
rep("if(t.closest('[data-mxsmore]')){mxsPop();openSettings('mixer');","if(t.closest('[data-mxsmtr]')){mxsPop();openSettings('mixer');setTimeout(()=>{try{ST5.go('mixer','#mtrSet')}catch(e){}},80);return}\n  if(t.closest('[data-mxsmore]')){mxsPop();openSettings('mixer');")
rep('title="Open Settings, Layout, where the mixer has more settings"','title="Open Settings, Mixer and meters, where the mixer has more settings"')
# 3. Settings links back to the gear popover
rep('<button type="button" id="st5ShowMix" title="Close Settings and show the mixer">Show the mixer</button></div>','<button type="button" id="st5ShowMix" title="Close Settings and show the mixer">Show the mixer</button><button type="button" id="st5MixGear" title="Close Settings and open the settings button of the mixer: the same channel and master options as the list below">Mixer settings button</button></div>')
rep("if(e.target.closest&&e.target.closest('#st5Mset'))","if(e.target.closest&&e.target.closest('#st5MixGear')){ST5.close();try{openMixer()}catch(err){}setTimeout(()=>{try{const p=document.getElementById('mxsPop');if(!p||p.hidden)mxsPop()}catch(err){}},350);return}\n   if(e.target.closest&&e.target.closest('#st5Mset'))")
rep('<p class="hint">Cables, Mono, Dim and the loudness target are on the mixer itself.','<p class="hint">Cables, Mono, Dim and the loudness target are on the mixer itself.')
m=re.findall(r"const VERSION='([0-9.]+)'",s);assert len(m)==1
rep("const VERSION='"+m[0]+"'","const VERSION='"+V+"'")
open(P,'w',encoding='utf-8').write(s);print('ok',m[0],'->',V)
