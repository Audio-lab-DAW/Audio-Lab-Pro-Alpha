"""Task LT-5c part 1 (lane J): render ahead keeps to a memory budget (256 MB of rendered windows) and gets its Settings row.
Over the budget no new track is taken on (tracks already rendered keep being refilled, else they would go back to live in the middle);
the Settings row "Render ahead" sits under the output check (Audio driver), lane B places it for good through LT_HOOKS.audioRows.
Safe to re-run. Run from the repository root: python3 tools/engine-lab/lt/lt_5c.py"""
import os,sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'../../..'))
p=os.path.join(ROOT,'index.html');s=open(p,encoding='utf-8').read()
if 'task LT-5c (lane J)' in s:print('LT-5c already in index.html');sys.exit(0)
def rep(s,a,b):
    n=s.count(a);assert n==1,(n,a[:90]);return s.replace(a,b)
# ltRaPump: a new track only while the windows in hand stay under the budget
s=rep(s,"  if((LTRA.give.get(t.id)||0)>=5||!ltRaOk(t))continue;const s0=",
        "  if((LTRA.give.get(t.id)||0)>=5||!ltRaOk(t)||ltRaMem()>=LTRA_MEM)continue;const s0=")
JS=r"""/* ===== lane J, task LT-5c (lane J): render ahead keeps to a memory budget and gets its Settings row (L9). docs/latency-build.md =====
   The rendered windows waiting to play (2 channels of 32-bit samples each) stay under 256 MB: over it no new track is rendered ahead,
   the tracks already rendered keep being refilled. */
const LTRA_MEM=256*1048576;
function ltRaMem(){let n=0;for(const st of LTRA.T.values())for(const q of st.q){const b=q.src&&q.src.buffer;if(b)n+=b.length*b.numberOfChannels*4}return n}
{const _h=LT_HOOKS.renderAhead;LT_HOOKS.renderAhead=on=>Object.assign(_h(on),{mem:ltRaMem(),memMax:LTRA_MEM})}
{const R={"id":"renderAhead","l":"Render ahead","pg":"audio","b":"Audio driver","sc":"app","k":"UI.ltRa","c":"#ltRaChk","t":"check","d":false,"h":"Tracks nobody plays are rendered a few bars ahead and played back as audio, so a big song needs less of the processor while it plays. Not in a loop yet; the track you play or select stays live. Read when you press Play.","w":"render ahead cpu load processor heavy song buffer"};
 try{LT_ROWS.push(R);if(!STX.has(R.id)){STT.push(R);STX.set(R.id,R)}}catch(e){}
 {const oc=document.getElementById('ltOcChk'),row=oc&&oc.closest('label');if(row&&!document.getElementById('ltRaChk')){const l=document.createElement('label');l.className='chk';l.title=R.h;
   l.innerHTML='<input type="checkbox" id="ltRaChk"> Render ahead (tracks nobody plays are rendered a few bars ahead: lighter on the processor; not in a loop yet)';(document.getElementById('ltFmChk')?.closest('label')||row).after(l);const c=l.querySelector('input');c.checked=UI.ltRa===true;
   c.onchange=()=>{UI.ltRa=c.checked;try{saveUI()}catch(e){}try{toast(c.checked?'Render ahead on: it starts the next time you press Play.':'Render ahead off: it stops the next time you press Play.')}catch(e){}}}}}
/* ===== end of lane J LT-5c ===== */
"""
s=rep(s,"/* ===== end of lane J H14 ===== */\n","/* ===== end of lane J H14 ===== */\n"+JS)
open(p,'w',encoding='utf-8').write(s);print('LT-5c applied')
