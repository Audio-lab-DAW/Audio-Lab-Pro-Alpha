"""Task ST-S17 (settings step S17): Navigation and Editing pages, the arrangement snap select, the clock format. python3 tools/edits/taskST_S17.py [index.html] [version]"""
import sys,re
P=sys.argv[1] if len(sys.argv)>1 else 'index.html';V=sys.argv[2] if len(sys.argv)>2 else '0.435'
s=open(P,encoding='utf-8').read()
assert 'const STS17=' not in s and 'const STS16=' in s
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
BLOCK=r'''/* ===== settings step S17 (task ST-S17, lane B), v@V@: Navigation and Editing pages =====
   Editing gets the Snap card (arrangement snap: automatic with zoom as before, bar, beat, 1/2, 1/4 beat, off; Alt while dragging still places freely; UI.arSnap).
   Navigation gets the Clock card (format of the time clock in the transport bar; UI.clkF: hms as before, minutes and seconds, timecode at 30 frames; right-click the clock lands here).
   Two one-line hooks in other lanes' code, no other change: snapA (arrangement, lane A/O) calls stSnapA; the clock write in the transport loop (lane J/A) calls stClk. */
const STS17={v:'@V@'};
function stSnapA(v){const m=UI.arSnap;if(m==='off')return v;if(m==='bar')return Math.round(v/4)*4;if(m==='beat')return Math.round(v);if(m==='half')return Math.round(v*2)/2;if(m==='quarter')return Math.round(v*4)/4;return V.ppb<10?Math.round(v/4)*4:V.ppb>120?Math.round(v*4)/4:Math.round(v)}
function stClk(sec){const t=Math.max(0,sec),h=Math.floor(t/3600),m=Math.floor(t/60)%60,p2=n=>String(n).padStart(2,'0'),f=UI.clkF;
 if(f==='ms')return Math.floor(t/60)+':'+(Math.floor(t%60*1000)/1000).toFixed(3).padStart(6,'0');
 if(f==='tc')return p2(h)+':'+p2(m)+':'+p2(Math.floor(t%60))+':'+p2(Math.min(29,Math.floor((t%1)*30)));
 return (DST1.on?p2(h):h)+':'+p2(m)+':'+(Math.floor(t%60*1000)/1000).toFixed(3).padStart(6,'0')}
const ST17={done:false,
 SN:[['auto','Automatic: follows the zoom (as before)'],['bar','Bar'],['beat','Beat'],['half','1/2 beat'],['quarter','1/4 beat (a sixteenth)'],['off','Off: place freely']],
 CK:[['hms','Hours, minutes, seconds.milliseconds'],['ms','Minutes and seconds.milliseconds'],['tc','Timecode, 30 frames a second']],
 opts:a=>a.map(([v,t])=>'<option value="'+v+'">'+t+'</option>').join(''),
 build(){if(ST17.done)return;const ed=ST5.sec('editing'),nv=ST5.sec('nav');if(!ed||!nv)return;ST17.done=true;
  ed.prepend(ST5.card('st17SnapC','Snap','<div class="cprow"><span>Arrangement snap</span><select id="st17Snap" title="The grid that clips, loop edges and the playhead lock to in the arrangement">'+ST17.opts(ST17.SN)+'</select></div><p class="hint">Hold Alt while you drag to place freely. The piano roll has its own snap in its header. The look of the grid lines is in Appearance.</p><div class="st5btns"><button type="button" data-pmgo="appearance" title="Open Appearance">Grid look…</button></div>'));
  nv.prepend(ST5.card('st17ClkC','Clock','<div class="cprow"><span>Time clock shows</span><select id="st17Clk" title="How the time clock in the transport bar is written">'+ST17.opts(ST17.CK)+'</select></div><p class="hint">The bars display next to it is always bar . beat . sixteenth. Right-click the clock to come here.</p>'));
  ST17.paint()},
 paint(){const a=document.getElementById('st17Snap'),b=document.getElementById('st17Clk');if(a)a.value=UI.arSnap||'auto';if(b)b.value=UI.clkF||'hms'}};
ST16.R.clk[1]='Opens the clock format';ST16.R.clk[3]='#st17ClkC';
document.addEventListener('change',e=>{const t=e.target;if(!t||!t.id)return;if(t.id==='st17Snap'){UI.arSnap=t.value==='auto'?undefined:t.value;try{saveUI()}catch(x){}dirty=true}else if(t.id==='st17Clk'){UI.clkF=t.value==='hms'?undefined:t.value;try{saveUI()}catch(x){}}});
{const _o17=openSettings;openSettings=function(){const x=_o17.apply(this,arguments);try{ST17.build();ST17.paint()}catch(e){console.warn('Navigation and Editing (ST-S17)',e)}return x}}
{const _t17=ST5.tick;ST5.tick=function(){const x=_t17.apply(this,arguments);try{if(!ST17.done)ST17.build()}catch(e){}return x}}
'''.replace('@V@',V)
rep("/* ===== lane E (task IN-X17): band listen on any spectrum.",BLOCK+"/* ===== lane E (task IN-X17): band listen on any spectrum.")
rep("const snapA=(v,alt)=>alt?v:V.ppb<10?Math.round(v/4)*4:V.ppb>120?Math.round(v*4)/4:Math.round(v);","const snapA=(v,alt)=>alt?v:stSnapA(v);")
rep("ltTx($('#posTime'),`${DST1.on?String(Math.floor(sec/3600)).padStart(2,'0'):Math.floor(sec/3600)}:${String(Math.floor(sec/60)%60).padStart(2,'0')}:${(Math.floor(sec%60*1000)/1000).toFixed(3).padStart(6,'0')}`)","ltTx($('#posTime'),stClk(sec))")
rep("'Zoom and playhead zoom scroll keys follow playhead look'","'Zoom and playhead zoom scroll keys follow playhead look clock format time code timecode'")
rep("'editing playback chase pick up notes piano roll snap'","'editing playback chase pick up notes piano roll snap grid bar beat quantize arrangement snap'")
m=re.findall(r"const VERSION='([0-9.]+)'",s);assert len(m)==1
rep("const VERSION='"+m[0]+"'","const VERSION='"+V+"'")
open(P,'w',encoding='utf-8').write(s);print('ok',m[0],'->',V)
