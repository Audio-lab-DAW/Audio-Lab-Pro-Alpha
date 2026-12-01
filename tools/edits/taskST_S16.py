"""Task ST-S16 (settings step S16): quick routes (D6, eight routes, each on or off). python3 tools/edits/taskST_S16.py [index.html] [version]"""
import sys,re
P=sys.argv[1] if len(sys.argv)>1 else 'index.html';V=sys.argv[2] if len(sys.argv)>2 else '0.419'
s=open(P,encoding='utf-8').read()
assert 'const STS16=' not in s and 'const STS15=' in s
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
BLOCK=r'''
/* ===== settings step S16 (task ST-S16, lane B), v@V@: quick routes (D6) =====
   Read-outs become doors to their setting; each lands on its block and flashes it once (ST5.go). Eight routes, each on or off in General > Quick routes (UI.stRt).
   1 click the CPU read-out: its panel gets links; 2 right-click it: Performance; 3 click the latency read-out: Audio; 4 right-click the metronome (S15's door, switched here);
   5 right-click a level meter (transport meter, and a link in the mixer meter's menu via a wrap of mxMenuItems); 6 right-click the clock (a plain click still types a bar);
   7 right-click the empty transport bar: Layout; 8 right-click Capture: its card. Hook: ST16.R[key].sel is the card a route lands on (S17 points 'clk' at the clock format). */
const STS16={v:'@V@'};
const ST16={done:false,
 R:{cpu:['Click the CPU read-out','A click opens its panel, now with links to Performance and Audio','perf',null],
  cpuR:['Right-click the CPU read-out','Opens Performance','perf',null],
  lat:['Click the latency read-out','Opens Audio at the buffer and device','audio','#st10Now'],
  met:['Right-click the metronome','Opens the Metronome setup','recording','#st5Met'],
  mtr:['Right-click a level meter','Opens Mixer and meters','mixer','#mtrSet'],
  clk:['Right-click the clock','Opens Navigation','nav',null],
  bar:['Right-click the empty transport bar','Opens Layout','layout',null],
  cap:['Right-click Capture','Opens its card in Recording and metronome','recording','#st5Cap']},
 on(k){const u=UI.stRt;return !(u&&u[k]===false)},
 go(k){const r=ST16.R[k];if(!r)return;try{const p=document.getElementById('cpuPop');if(p)p.hidden=true}catch(e){}openSettings();setTimeout(()=>{try{ST5.go(r[2],r[3]||undefined)}catch(e){console.warn('quick route (ST-S16)',e)}},80)},
 rc(el,k,pre){if(!el)return;el.addEventListener('contextmenu',e=>{if(!ST16.on(k))return;if(pre&&!pre(e))return;e.preventDefault();e.stopPropagation();ST16.go(k)},true)},
 card(){if(ST16.done)return;const g=ST5.sec('general');if(!g)return;ST16.done=true;
  g.appendChild(ST5.card('st16Rt','Quick routes','<p class="hint">Read-outs and buttons that open the setting behind them. Switch a route off here if you click or right-click them by habit.</p>'
   +Object.keys(ST16.R).map(k=>'<label class="chk"><input type="checkbox" data-st16rt="'+k+'"> '+ST16.R[k][0]+' <small>· '+ST16.R[k][1]+'</small></label>').join('')));
  ST16.paint()},
 paint(){for(const e of document.querySelectorAll('input[data-st16rt]')){const v=ST16.on(e.dataset.st16rt);if(e.checked!==v)e.checked=v}}};
document.addEventListener('change',e=>{const t=e.target;if(t&&t.dataset&&t.dataset.st16rt){UI.stRt=Object.assign({},UI.stRt||{},{[t.dataset.st16rt]:t.checked});try{saveUI()}catch(x){}}});
/* 1 and 3: clicks in the capture phase, before the CPU button's own handler */
document.addEventListener('click',e=>{const t=e.target;if(!t||!t.closest)return;if(t.closest('#latV')&&ST16.on('lat')){e.stopPropagation();e.preventDefault();ST16.go('lat');return}
 const a=t.closest('[data-st16go]');if(a){e.stopPropagation();ST16.go(a.dataset.st16go)}},true);
{const _f16=cpuPopFill;cpuPopFill=function(){const r=_f16.apply(this,arguments);try{const P=document.getElementById('cpuPop');if(P&&ST16.on('cpu')&&!P.querySelector('.st16l')){const d=document.createElement('div');d.className='st16l';
  d.innerHTML='<a href="#" data-st16go="cpuR">Performance settings…</a> <a href="#" data-st16go="lat">Audio settings…</a>';P.appendChild(d)}}catch(e){}return r}}
document.addEventListener('click',e=>{const a=e.target&&e.target.closest&&e.target.closest('.st16l a');if(a)e.preventDefault()},true);
/* 2 right-click the CPU read-out; 4 the metronome (S15's door); 5 the meters; 6 the clock; 7 the empty bar; 8 Capture */
ST16.rc(document.getElementById('cpu'),'cpuR');
{const _s15=ST15.setup;ST15.setup=function(){if(ST16.on('met'))return _s15.apply(this,arguments)}}
for(const id of['mtr','peakBox'])ST16.rc(document.getElementById(id),'mtr');
{const _m16=mxMenuItems;mxMenuItems=function(){const it=_m16.apply(this,arguments);try{if(ST16.on('mtr')&&Array.isArray(it))it.push('-',{label:'Meter settings…',act:()=>ST16.go('mtr')})}catch(e){}return it}}
for(const id of['posBars','posTime']){const e=document.getElementById(id);ST16.rc(e&&e.closest('.lcd'),'clk')}
ST16.rc(document.getElementById('tr'),'bar',e=>{const t=e.target;return t===document.getElementById('tr')||(t.classList&&/^(sp|spacer|flex)$/.test(t.className))});
ST16.rc(document.getElementById('bCap'),'cap');
{const _o16=openSettings;openSettings=function(){const x=_o16.apply(this,arguments);try{ST16.card();ST16.paint()}catch(e){console.warn('quick routes (ST-S16)',e)}return x}}
{const _t16=ST5.tick;ST5.tick=function(){const x=_t16.apply(this,arguments);try{if(!ST16.done)ST16.card()}catch(e){}return x}}
{const st=document.createElement('style');st.textContent='.st16l{margin-top:8px;display:flex;gap:14px;font-size:var(--fs1,12px)}.st16l a{color:var(--accent,#4c8dff);text-decoration:none}.st16l a:hover{text-decoration:underline}#st16Rt small{opacity:.6}';document.head.appendChild(st)}
'''.replace('@V@',V)
rep("/* ===== lane E (task IN-X17): band listen on any spectrum.",BLOCK.lstrip('\n')+"/* ===== lane E (task IN-X17): band listen on any spectrum.")
m=re.findall(r"const VERSION='([0-9.]+)'",s);assert len(m)==1
rep("const VERSION='"+m[0]+"'","const VERSION='"+V+"'")
open(P,'w',encoding='utf-8').write(s);print('ok',m[0],'->',V)
