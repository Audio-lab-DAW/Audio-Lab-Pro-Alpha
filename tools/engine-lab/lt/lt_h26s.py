"""Task LT H26 settings (lane J): the Audio card of the v0.455 live fix keeps its rows (Song buffer, Dual buffer, Live buffer, Dual Path
Latency); H26's own "Playback buffer (arrangement)" row (#ltPkSel) goes (it was the same setting as Song buffer), and the delay line
(#ltTwoLine) moves into the card under the Live buffer row, worded "Live 6 ms · Song 46 ms". Safe to re-run.
Run from the repository root: python3 tools/engine-lab/lt/lt_h26s.py"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(H, '../../..'))
p = os.path.join(ROOT, 'index.html'); s = open(p, encoding='utf-8').read()
if 'task LT H26 settings' in s: print('H26 settings already in index.html'); sys.exit(0)
def rep(a, b):
    global s
    assert s.count(a) == 1, ('anchor', a[:90], s.count(a))
    s = s.replace(a, b)
# 1. the line, in the card's words
a0 = s.index("function ltTwoLine(){"); a1 = s.index("function ltTwoPaint(){")
s = s[:a0] + """function ltTwoLine(){/* task LT H26 settings: the card's own words, Live and Song */const s=LT_HOOKS.twoBuf(),f=x=>Math.round(x)+' ms';let a;
 if(!s.playBuf)a='Song '+f(s.playback_ms)+' for everything (Dual buffer is off)';
 else{a='Live '+f(s.live_ms)+' · Song '+f(s.playback_ms);
  if(s.cur!=='play')a+=' · Live starts when a track is armed, the keyboard is on or a MIDI input is connected';
  else if(s.playing)a+=s.loop?' · the song plays live too (Loop is on)':' · '+s.rendered+(s.rendered===1?' track':' tracks')+' rendered ahead'}
 const n=[];if(s.liveRuns)n.push('Live ran out '+s.liveRuns+(s.liveRuns===1?' time':' times')+(s.playing?'':' in the last Play'));if(s.late)n.push(s.late+' rendered '+(s.late===1?'window was':'windows were')+' late (played live)');
 return a+(n.length?' — '+n.join(', '):'')}
""" + s[a1:]
rep(""" const k=document.getElementById('ltPkMs');if(k){const v=UI.buf===-1?(UI.abuf||256):(UI.buf||0);k.textContent=v?Math.round(ltMs(v)*10)/10+' ms':'browser'}}""", "}")
# 2. no second Playback buffer row: Song buffer (#bufSel) is that setting
rep(""" const R={"id":"playbackBuf","l":"Playback buffer (arrangement)","pg":"audio","b":"Audio driver","sc":"app","k":"UI.buf","c":"#ltPkSel","t":"select","d":"-1","h":W,"w":"playback buffer arrangement mixing buffer two buffers dual latency"};
 try{LT_ROWS.push(R);for(const x of[r0,R])if(x){""", """ try{for(const x of[r0])if(x){""")
rep("""  if(bs&&row){const b=document.createElement('div');b.className='cprow';b.title=W;b.innerHTML='<span>Playback buffer (arrangement)</span><select id="ltPkSel"></select><small id="ltPkMs" style="opacity:.7;margin-left:6px;white-space:nowrap"></small>';
   const k=b.querySelector('select');k.innerHTML=bs.innerHTML;k.value=bs.value;k.onchange=()=>{bs.value=k.value;bs.dispatchEvent(new Event('change'));ltTwoPaint()};bs.addEventListener('change',()=>{k.value=bs.value;ltTwoPaint()});
   const brow=bs.closest('.cprow');if(brow)brow.title=W;
   const ln=document.createElement('div');ln.id='ltTwoLine';ln.className='cprow';ln.style.cssText='opacity:.8;font-size:.92em';row.after(b,ln)}}""",
"""  if(row){if(bs){bs.addEventListener('change',()=>ltTwoPaint());const brow=bs.closest('.cprow');if(brow)brow.title=W}
   const ln=document.createElement('div');ln.id='ltTwoLine';ln.className='lftwo';row.after(ln)}}/* lfBufUi (live fix) moves the line under the Live buffer row */""")
rep("""{const W='Buffer size and Playback buffer are one setting: the buffer the arrangement uses when nobody plays. While you play (a track armed, the keyboard on, a MIDI input connected) the Playing buffer wins for your notes and the arrangement is rendered ahead.';""",
"""{const W='Song buffer: the buffer the song uses when nobody plays. With Dual buffer on, while you play (a track armed, the keyboard on, a MIDI input connected) the Live buffer wins for your notes and the song is rendered ahead.';""")
rep("""const r0=LT_ROWS.find(r=>r.id==='playBuf');if(r0){r0.l='Playing buffer (keyboard and MIDI)';r0.d='-1';r0.h='The small buffer for the notes you play.""",
    """const r0=LT_ROWS.find(r=>r.id==='playBuf');if(r0){r0.l='Live buffer';r0.d='-1';r0.h='Live buffer: the small buffer for the notes you play.""")
rep("""const row=ps.closest('.cprow'),sp=row&&row.querySelector('span');if(sp)sp.textContent='Playing buffer (keyboard and MIDI)';""",
    """const row=ps.closest('.cprow'),sp=row&&row.querySelector('span');if(sp)sp.textContent='Live buffer';""")
# 3. the live fix's card places the line under the Live buffer row (each tick: cheap, moves only when out of place)
rep("""  if(+pb.value)LFBUF.size=+pb.value;const on=!!+pb.value,c=$('lfDualChk');""",
    """  {const ln=$('ltTwoLine');if(ln&&ln.previousElementSibling!==pr){pr.after(ln);try{ltTwoPaint()}catch(e){}}}/* task LT H26 settings: the delay line under Live buffer */
  if(+pb.value)LFBUF.size=+pb.value;const on=!!+pb.value,c=$('lfDualChk');""")
rep("""#set .lfbuf p.lfbn{margin:0}""", """#set .lfbuf p.lfbn{margin:0}
#set #ltTwoLine{margin:0 0 4px 106px;font-size:10.5px;line-height:13px;opacity:.75;font-variant-numeric:tabular-nums}/* task LT H26 settings: the delay line under Live buffer */""")
open(p, 'w', encoding='utf-8').write(s); print('H26 settings applied')
