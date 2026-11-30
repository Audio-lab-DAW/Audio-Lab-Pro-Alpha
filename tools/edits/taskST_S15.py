"""Task ST-S15 (settings step S15): Recording and metronome page. Metronome and count-in switches, the capture options as rows (same list in the Capture panel under More),
right-click on the metronome and count-in buttons opens the Metronome setup.  python3 tools/edits/taskST_S15.py [index.html] [version]"""
import sys,re
P=sys.argv[1] if len(sys.argv)>1 else 'index.html';V=sys.argv[2] if len(sys.argv)>2 else '0.397'
s=open(P,encoding='utf-8').read()
assert 'const STS15=' not in s and 'const STS13=' in s
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
BLOCK=r'''
/* ===== settings step S15 (task ST-S15, lane B), v@V@: Recording and metronome page =====
   Count-in and metronome: switches for the metronome, the count-in (and its bars), and where the click sounds; the setup window stays one button away.
   Capture: the four options and the sound buffer length as rows. The Capture panel (transport bar) gets the same rows under More; both read and write
   UI.capGap, capMax, capQ, capPlace and the buffer (capSetSec), so there is one setting with two doors. Right-click on the metronome or count-in button opens the setup. */
const STS15={v:'@V@'};
const ST15={done:false,
 $:id=>document.getElementById(id),
 CAP:[['capGap','A phrase ends after a silence of',[[4,'4 seconds'],[10,'10 seconds'],[30,'30 seconds']],10],
  ['capMax','Look back at most',[[1,'1 minute'],[5,'5 minutes'],[30,'30 minutes']],5],
  ['capQ','Quantize the capture',[[0,'Off: keep my timing'],[.25,'1/16 notes'],[.5,'1/8 notes'],[1,'1/4 notes']],0],
  ['capPlace','Place it',[['played','Where I played it'],['playhead','At the playhead']],'played'],
  ['buf','Sound buffer keeps',[[30,'30 seconds'],[60,'60 seconds'],[120,'120 seconds']],60]],
 val(k){if(k==='buf')return String(RBUF.sec);if(k==='capPlace')return UI.capPlace==='playhead'?'playhead':'played';const d=ST15.CAP.find(r=>r[0]===k)[3],v=UI[k];return String(v==null?d:v)},
 rows(){return ST15.CAP.map(([k,l,o])=>'<div class="cprow"><span>'+l+'</span><select data-st15cap="'+k+'">'+o.map(([v,t])=>'<option value="'+v+'">'+t+'</option>').join('')+'</select></div>').join('')},
 set(k,v){if(k==='buf'){capSetSec(+v);return}UI[k]=k==='capPlace'?v:+v;try{saveUI()}catch(e){}try{capPaint()}catch(e){}},
 paint(){for(const e of document.querySelectorAll('select[data-st15cap]')){const v=ST15.val(e.dataset.st15cap);if(e.value!==v)e.value=v}
  const g=(id,v)=>{const e=ST15.$(id);if(e&&e!==document.activeElement&&e.checked!==v)e.checked=v};
  g('st15On',!!S.click);g('st15CI',!!UI.countIn);g('st15Pl',UI.clickPlay!==false);g('st15Rc',UI.clickRec!==false);g('st15Cn',UI.clickCount!==false);
  const b=ST15.$('st15Bars');if(b){const v=String(UI.countBars||1);if(b.value!==v)b.value=v}},
 chk(id,t){return '<label class="chk"><input type="checkbox" id="'+id+'"> '+t+'</label>'},
 setup(){const m=ST15.$('mset');if(!m)return;m.hidden=false;try{renderMset()}catch(e){}},
 build(){if(ST15.done)return;const met=ST15.$('st5Met'),cap=ST15.$('st5Cap');if(!met||!cap)return;ST15.done=true;
  const mh=met.querySelector('.hint');if(mh)mh.textContent='Switch the click and the count-in on here or in the transport bar; the sound, levels and patterns are in the Metronome setup (also on a right-click of the metronome button).';
  met.querySelector('.st5btns').insertAdjacentHTML('beforebegin',ST15.chk('st15On','Metronome on')+ST15.chk('st15CI','Count-in before playing and recording')
   +'<div class="cprow"><span>Count-in length</span><select id="st15Bars"><option value="1">1 bar</option><option value="2">2 bars</option><option value="3">3 bars</option><option value="4">4 bars</option></select></div>'
   +ST15.chk('st15Pl','Click while the song plays')+ST15.chk('st15Rc','Click while recording')+ST15.chk('st15Cn','Click during the count-in'));
  const ch=cap.querySelector('.hint');if(ch)ch.textContent='Capture keeps what you played while nothing was recording. The same options are in the Capture panel under More.';
  cap.querySelector('.st5btns').insertAdjacentHTML('beforebegin',ST15.rows());
  const on=(id,f)=>{const e=ST15.$(id);if(e)e.onchange=()=>{f(e);try{syncTransportUI()}catch(x){}};};
  on('st15On',e=>{S.click=e.checked;try{changed(false)}catch(x){}});on('st15CI',e=>{UI.countIn=e.checked;saveUI()});
  on('st15Pl',e=>{UI.clickPlay=e.checked;saveUI()});on('st15Rc',e=>{UI.clickRec=e.checked;saveUI()});on('st15Cn',e=>{UI.clickCount=e.checked;saveUI()});
  on('st15Bars',e=>{UI.countBars=clamp(+e.value||1,1,4);saveUI()});
  ST15.paint()}};
document.addEventListener('change',e=>{const t=e.target;if(t&&t.dataset&&t.dataset.st15cap){try{ST15.set(t.dataset.st15cap,t.value)}catch(x){console.warn('settings capture (ST-S15)',x)}}});
{const _o15=openSettings;openSettings=function(){const x=_o15.apply(this,arguments);try{ST15.build();ST15.paint()}catch(e){console.warn('settings recording (ST-S15)',e)}return x}}
{const _t15=ST5.tick;ST5.tick=function(){const x=_t15.apply(this,arguments);try{if(ST15.done&&ST5.cur==='recording')ST15.paint()}catch(e){}return x}}
/* the Capture panel: the same rows under More */
{const _c15=capOpen;capOpen=function(){const was=!!CAPP,x=_c15.apply(this,arguments);try{if(!was&&CAPP&&!CAPP.querySelector('#st15More')){const d=document.createElement('details');d.id='st15More';d.className='cps';d.innerHTML='<summary class="cph">More options</summary>'+ST15.rows();CAPP.appendChild(d);ST15.paint()}}catch(e){}return x}}
/* right-click on the metronome and count-in buttons: the Metronome setup */
for(const id of['bClick','bCount']){const b=document.getElementById(id);if(b){b.addEventListener('contextmenu',e=>{e.preventDefault();ST15.setup()});b.title+=' Right-click for the Metronome setup.'}}
'''.replace('@V@',V)
rep("/* ===== lane E (task IN-X17): band listen on any spectrum.",BLOCK.lstrip('\n')+"/* ===== lane E (task IN-X17): band listen on any spectrum.")
m=re.findall(r"const VERSION='([0-9.]+)'",s);assert len(m)==1
rep("const VERSION='"+m[0]+"'","const VERSION='"+V+"'")
open(P,'w',encoding='utf-8').write(s);print('ok',m[0],'->',V)
