#!/usr/bin/env python3
"""Task AS: the Assistant on the Claude API in the desktop app (index.html side). Re-run on a fresh index.html after git pull --rebase."""
import sys, re
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
if 'task AS:' in s and 'asRun' in s:
    print('already applied'); sys.exit(0)

def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        sys.exit('anchor found %d times (want %d): %r' % (n, count, old[:90]))
    s = s.replace(old, new)

# 1) aiSend picks window.claude > the desktop API path > aiLocal
OLD_SEND_START = "async function aiSend(text){text=(text||'').trim();if(!text||AI.busy)return;"
i = s.index(OLD_SEND_START); j = s.index('\nfunction aiOpen(', i)
old_send = s[i:j]
assert 'aiGetSample' in old_send and old_send.count('\n') <= 8, 'aiSend changed shape'
NEW_SEND = r"""async function aiSend(text){text=(text||'').trim();if(!text||AI.busy)return;AI.msgs.push({r:'u',t:text});const m={r:'a',t:'',acts:[]};AI.msgs.push(m);AI.busy=true;AI.turnPushed=false;AI.acts=[];aiRender();
  /* task AS: window.claude (inside claude.ai) > the desktop app's Claude API path (key in the Mac's Keychain, unlocked) > aiLocal */
  const smp=await aiGetSample();const asOn=!smp&&await asReady();
  try{if(smp){AI.ctl=new AbortController();const hist=AI.msgs.slice(0,-1).slice(-12).map(x=>({role:x.r==='u'?'user':'assistant',content:x.t||'(done)'}));if(hist.length&&hist[0].role==='assistant')hist.shift();
      hist[hist.length-1].content=AISYS()+'\n\nUser request: '+hist[hist.length-1].content;
      const tools=AITOOLS.map(t=>({name:t.name,description:t.description,inputSchema:t.inputSchema,execute:async inp=>{const r=AIT[t.name](inp||{});m.acts=AI.acts.slice();aiRender();return r}}));
      const r=await smp(hist,{tools,cache:false,modelTier:'default',signal:AI.ctl.signal,onText:({text:t})=>{m.t=t;aiRender()}});m.t=(r&&r.text)||m.t||(AI.acts.length?'Done.':'')}
    else if(asOn){AI.ctl=new AbortController();const r=await asRun(m,AI.ctl.signal);if(!r.ok)m.t=asFail(r,text,m)}
    else{await new Promise(r=>setTimeout(r,350));m.t=aiLocal(text)}
  }catch(e){if(e&&e.name==='AbortError'){m.t=m.t||'Stopped.'}else if(e&&e.code==='not_granted'){AI.sample=null;m.t=aiLocal(text)}else if(e&&e.code==='rate_limited'){m.t='The assistant is busy right now. Try again in a moment.'}else{m.t=(e&&e.message)?('Something went wrong: '+e.message):'Something went wrong.'}}
  m.acts=AI.acts.slice();AI.busy=false;AI.ctl=null;aiRender()}"""
s = s[:i] + NEW_SEND + s[j:]

# 2) aiRender: tokens and cost under each API answer
rep("""<button data-aiundo="${i}">Undo</button></div>`:''}</div>`).join('')""",
    """<button data-aiundo="${i}">Undo</button></div>`:''}${m.as?asTokLine(m.as):''}</div>`).join('')""")

# 3) aiOpen: a settings button in the header, the settings pane, its clicks
rep("""<span class="ibsp"></span><button class="aix" data-aiclr title="Clear the conversation">Clear</button>""",
    """<span class="ibsp"></span><button class="aix" data-asset title="Assistant settings: Claude API key, model, monthly stop" aria-label="Assistant settings">⚙</button><button class="aix" data-aiclr title="Clear the conversation">Clear</button>""")
rep("""</div><div class="aim"></div><div class="aiq">""", """</div><div class="asset" hidden></div><div class="aim"></div><div class="aiq">""")
rep("""w.addEventListener('click',e=>{if(e.target.closest('[data-aiclose]'))aiOpen(false);""",
    """w.addEventListener('click',e=>{if(asClick(e))return;if(e.target.closest('[data-aiclose]'))aiOpen(false);""")

# 4) the AS block, right before aiOpen
AS_BLOCK = r"""
/* ---------- task AS: the Assistant on the Claude API, only in the desktop app on the owner's Mac ----------
   The key stays in the main process (desktop/as-assistant.js, macOS Keychain); this page only gets text, tool calls, token counts
   and errors. audiolabAssistant.claim() hands the calls out once, here at start-up, so later scripts get null. Settings live in
   the main process too (model, Monthly stop in $, Touch ID); nothing of this goes into UI, localStorage or a project. */
const AS={api:(()=>{try{return window.audiolabAssistant&&audiolabAssistant.claim?audiolabAssistant.claim():null}catch(e){return null}})(),st:null,seq:0,cur:'',creditOut:'',msg:''};
function asMonth(){const d=new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')}
async function asStatus(){if(!AS.api)return null;try{const r=await AS.api.status();AS.st=r&&r.ok!==false?r:null}catch(e){AS.st=null}return AS.st}
async function asReady(){if(!AS.api||AS.creditOut===asMonth())return false;const st=await asStatus();return!!(st&&st.supported&&st.hasKey)}
const asTools=()=>AITOOLS.map(t=>({name:t.name,description:t.description,input_schema:t.inputSchema||{type:'object',properties:{}}}));
function asTokLine(a){const f=n=>Math.round(n).toLocaleString('en-US'),d=x=>'$'+(x<0.01?x.toFixed(4):x.toFixed(2));return`<div class="astok" title="This app's own estimate from the token counts; the Claude Console shows the real amount.">${f(a.in)} in · ${f(a.out)} out tokens · ≈${d(a.usd)}${a.month!=null?` · this month ${d(a.month)}${a.stop!=null?` of $${a.stop}`:''}`:''}</div>`}
/* one answer: model turns until it stops asking for tools (at most 8); tool calls run here in the page with AIT */
async function asRun(m,signal){const api=AS.api,id='as'+(++AS.seq)+'-'+Date.now();AS.cur=id;
  const hist=AI.msgs.slice(0,-1).slice(-12).map(x=>({role:x.r==='u'?'user':'assistant',content:x.t||'(done)'}));while(hist.length&&hist[0].role==='assistant')hist.shift();
  const msgs=[];for(const h of hist){const l=msgs[msgs.length-1];if(l&&l.role===h.role)l.content+='\n\n'+h.content;else msgs.push({role:h.role,content:h.content})}
  const tot={in:0,out:0,usd:0,month:null,stop:AS.st?AS.st.stopUsd:null};let before='',turnT='';
  const off=api.onChunk(d=>{if(d&&d.id===id){turnT+=d.text||'';m.t=before+turnT;aiRender()}});const onAb=()=>{try{api.stop(id)}catch(e){}};signal.addEventListener('abort',onAb);
  try{for(let k=0;k<8;k++){if(signal.aborted)return{ok:false,code:'stopped'};turnT='';
      const r=await api.send({id,system:AISYS(),messages:msgs,tools:asTools()});
      if(r&&r.usage){tot.in+=r.usage.in||0;tot.out+=r.usage.out||0;tot.usd+=r.usd||0}if(r&&r.month){tot.month=r.month.usd}if(tot.in||tot.out)m.as=Object.assign({},tot);
      if(!r||!r.ok)return r||{ok:false,code:'error'};
      const txt=(r.content||[]).filter(b=>b.type==='text').map(b=>b.text).join('');if(txt){before=(before?before+' ':'')+txt.trim();m.t=before}
      const uses=(r.content||[]).filter(b=>b.type==='tool_use');if(r.stopReason!=='tool_use'||!uses.length)break;
      msgs.push({role:'assistant',content:r.content});
      msgs.push({role:'user',content:uses.map(u=>{let c,err=false;try{const f=Object.prototype.hasOwnProperty.call(AIT,u.name)&&AIT[u.name];if(!f)throw new Error('Unknown tool '+u.name);c=f(u.input||{})}catch(e){c='Error: '+(e&&e.message||e);err=true}m.acts=AI.acts.slice();aiRender();
        const b={type:'tool_result',tool_use_id:u.id,content:typeof c==='string'?c:JSON.stringify(c==null?'done':c)};if(err)b.is_error=true;return b})})}
    m.t=m.t||(AI.acts.length?'Done.':'');return{ok:true}}
  finally{off&&off();signal.removeEventListener('abort',onAb)}}
function asFail(r,text,m){const c=r&&r.code;
  if(c==='stopped')return m.t||'Stopped.';
  if(c==='credit'){AS.creditOut=asMonth();return'Your monthly Claude API credit is used up; the Assistant uses its built-in rules until it renews. '+aiLocal(text)}
  if(c==='stop')return'The Assistant reached your Monthly stop'+(AS.st?' of $'+AS.st.stopUsd:'')+'; it uses its built-in rules until next month or until you raise the stop in its settings (⚙). '+aiLocal(text);
  if(c==='locked')return'Touch ID or your password was not given, so I used the built-in rules. '+aiLocal(text);
  if(c==='nokey')return aiLocal(text);
  if(c==='auth')return'The Claude API key was refused. Check it in the Assistant settings (⚙).';
  if(c==='rate'||c==='busy')return'The Claude API is busy right now. Try again in a moment.';
  return(m.t?m.t+' ':'')+'Something went wrong: '+((r&&r.error)||'no answer')}
async function asSetRender(){const w=document.getElementById('aip'),p=w&&w.querySelector('.asset');if(!p||p.hidden)return;
  const help='<p class="ashelp">In the Claude Console: make a separate key named “Fortuan Assistant” (you can delete it any time), keep the paid balance at $0 with auto-reload off, and set a workspace spend limit. Then the API can never charge more than your monthly credit.</p>';
  if(!AS.api){p.innerHTML=window.audiolabDesktop?'<b>Claude API key</b><p>This needs the newer desktop app. Update the app, then the Assistant can use your own Claude API key.</p>':'<b>Claude API key</b><p>In the desktop app on your Mac, the Assistant can use your own Claude API key. Here it uses Claude inside claude.ai, or its built-in rules.</p>';return}
  const st=await asStatus();if(!st){p.innerHTML='<b>Claude API key</b><p>The desktop app did not answer. Restart it and try again.</p>';return}
  if(!st.supported){p.innerHTML='<b>Claude API key</b><p>The Claude API key works only on a Mac for now (Windows comes later). The Assistant uses its built-in rules here.</p>';return}
  const d=x=>'$'+(+x||0).toFixed(2),mo=st.month||{};
  p.innerHTML=`<b>Claude API key</b><div class="asrow"><span class="askey ${st.hasKey?'on':''}">${st.hasKey?'Saved in '+esc(st.where):'Not set'}</span><button class="aix" data-as="key">${st.hasKey?'Replace…':'Set key…'}</button>${st.hasKey?'<button class="aix" data-as="rm">Remove</button><button class="aix" data-as="test">Test</button>':''}</div>${AS.msg?`<div class="asmsg">${esc(AS.msg)}</div>`:''}
   <label class="asrow">Model <input data-asf="model" list="asmodels" value="${esc(st.model)}" spellcheck="false"><datalist id="asmodels">${(st.models||[]).map(x=>`<option value="${esc(x)}">`).join('')}</datalist></label>
   <label class="asrow">Monthly stop $ <input data-asf="stopUsd" type="number" min="0" step="1" value="${+st.stopUsd}"></label>
   <label class="asrow ascb"><input data-asf="touchId" type="checkbox" ${st.touchId?'checked':''}> Ask for Touch ID or my Mac password before the Assistant's first use after each start</label>
   <div class="asmo">This month: ${d(mo.usd)} of $${+st.stopUsd} · ${(mo.in||0).toLocaleString('en-US')} in / ${(mo.out||0).toLocaleString('en-US')} out tokens · ${mo.calls||0} calls (this app's estimate)${st.over?' · <b>stop reached</b>':''}</div>${help}`;
  for(const i of p.querySelectorAll('[data-asf]'))i.onchange=async()=>{const k=i.dataset.asf,v=i.type==='checkbox'?i.checked:i.value;try{await AS.api.set({[k]:v})}catch(e){}AS.msg='';asSetRender()};
  for(const i of p.querySelectorAll('input'))i.addEventListener('keydown',e=>e.stopPropagation())}
function asClick(e){const t=e.target.closest('[data-asset],[data-as]');if(!t)return false;const w=document.getElementById('aip'),p=w&&w.querySelector('.asset');
  if(t.hasAttribute('data-asset')){if(p){p.hidden=!p.hidden;AS.msg='';asSetRender()}return true}
  const a=t.dataset.as,go=async()=>{if(!AS.api)return;let r=null;try{
      if(a==='key'){AS.msg='';r=await AS.api.keyWindow();AS.msg=r&&r.ok?'Key saved.':''}
      else if(a==='rm'){r=await AS.api.remove();AS.msg=r&&r.ok?'Key removed from the Keychain.':'The key could not be removed.'}
      else if(a==='test'){AS.msg='Testing…';asSetRender();r=await AS.api.test();AS.msg=r&&r.ok?'The key works.':(r&&r.code==='credit'?'The key works, but the credit is used up.':'Test failed: '+((r&&r.error)||'no answer'))}}catch(x){AS.msg='Something went wrong.'}asSetRender()};go();return true}
{const st=document.createElement('style');st.textContent='#aip .asset{padding:10px 12px;border-bottom:1px solid rgba(255,255,255,.1);font-size:var(--fs1);display:flex;flex-direction:column;gap:7px;max-height:60%;overflow-y:auto}#aip .asset[hidden]{display:none}#aip .asset p{margin:0;opacity:.75;line-height:1.4}#aip .asrow{display:flex;align-items:center;gap:6px;flex-wrap:wrap}#aip .asrow input:not([type=checkbox]){flex:1;min-width:90px;background:rgba(0,0,0,.3);border:1px solid rgba(255,255,255,.14);border-radius:6px;color:inherit;padding:3px 6px;font:inherit}#aip .ascb{align-items:flex-start}#aip .askey{flex:1;opacity:.7}#aip .askey.on{opacity:1;color:#7be0b0}#aip .asmsg{color:#ffd27a}#aip .asmo{opacity:.85}#aip .astok{margin-top:6px;font-size:var(--fs1);opacity:.6;font-variant-numeric:tabular-nums}';document.head.appendChild(st)}"""
k = s.index('\nfunction aiOpen(')
s = s[:k] + AS_BLOCK + s[k:]
open(P, 'w', encoding='utf-8').write(s)
print('applied')
