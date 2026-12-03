#!/usr/bin/env python3
"""Task AK (the user, 3 Dec 23:32 and 4 Dec 00:30: "yes audio fixes"): no more countdown that switches the output back.
A change to the output, buffer, sample rate or larger playback buffer is kept at once; a quiet line ("Output: Zoom AMS-24. Undo")
goes back only when Undo is clicked and hides after about 8 s. With 421Brain on, the chosen output goes to the engine every time
(the page used to open the engine with no device, so it played through the system default).
Re-runnable: every replacement asserts its anchor once, or sees that it is already done.
  python3 tools/feature-lab/ak/ak_edit.py [index.html]"""
import sys, re
P = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(P, encoding='utf-8').read()
n0 = len(s)

def rep(old, new, tag):
    global s
    if new in s and (old not in s or old in new):
        print('  done already:', tag); return
    c = s.count(old)
    assert c == 1, f'{tag}: anchor found {c} times'
    s = s.replace(old, new); print('  ok:', tag)

def rep_re(pat, new, tag, done_mark):
    global s
    if done_mark in s:
        print('  done already:', tag); return
    m = list(re.finditer(pat, s, flags=re.S))
    assert len(m) == 1, f'{tag}: pattern found {len(m)} times'
    s = s[:m[0].start()] + new + s[m[0].end():]; print('  ok:', tag)

# 1. ST10: 8 s line with Undo, never going back by itself
rep("const ST10={done:false,pend:null,tmr:0,quiet:false,SEC:15,",
    "const ST10={done:false,pend:null,tmr:0,quiet:false,SEC:8,/* task AK: SEC is how long the quiet Undo line stays; nothing goes back by itself */",
    'ST10.SEC 8')

rep_re(r" ask\(kind,prev\)\{if\(ST10\.quiet\|\|!ST10\.open\(\)\)return;.*?\n what\(kind\)\{.*?\n bar\(\)\{.*?\n clear\(\)\{.*?\n keep\(\)\{.*?\n",
 """ ask(kind,prev){/* task AK: the change is kept at once; a quiet line offers Undo for ST10.SEC s and then hides. Never goes back by itself. */
  if(ST10.quiet||!ST10.open())return;const P=ST10.pend||(ST10.pend={k:{}});P.k[kind]=prev;if(prev===ST10.val(kind))delete P.k[kind];/* Undo goes back one step: to the choice right before the last change */
  if(!Object.keys(P.k).length){ST10.clear();return}P.at=Date.now();ST10.bar();clearTimeout(ST10.tmr);clearInterval(ST10.tmr);ST10.tmr=setTimeout(()=>ST10.keep(),ST10.SEC*1000)},
 what(kind){const t=id=>{const e=ST10.$(id),o=e&&e.selectedOptions&&e.selectedOptions[0];return o?(id==='outSel'?o.textContent.replace(/\\s*\\([0-9a-f]{4}:[0-9a-f]{4}\\)/i,''):o.textContent.split(':')[0]).replace(/\\s*\\(recommended\\)/,'').trim():''};
  return kind==='buf'?'Buffer: '+t('bufSel'):kind==='rate'?'Sample rate: '+t('srSel'):kind==='hq'?'Larger playback buffer: '+(UI.hq?'on':'off'):'Output: '+(t('outSel')||'System default')},
 bar(){const k=ST10.$('st10Keep'),P=ST10.pend;if(!k)return;if(!P){k.hidden=true;return}const ks=Object.keys(P.k),s=ks.map(ST10.what).join(' · ');
  k.dataset.mode='ask';k.setAttribute('role','status');k.querySelector('.st10kt').innerHTML=esc(s)+'.';for(const b of k.querySelectorAll('button'))b.hidden=b.dataset.st10k!=='back';
  const u=k.querySelector('[data-st10k="back"]');if(u){u.textContent='Undo';u.title='Goes back to the choice before. Nothing goes back unless you click this.';u.classList.add('akUndo')}k.hidden=false},
 clear(){clearTimeout(ST10.tmr);clearInterval(ST10.tmr);ST10.tmr=0;ST10.pend=null;const k=ST10.$('st10Keep');if(k&&k.dataset.mode!=='done'&&k.dataset.mode!=='fail')k.hidden=true},
 keep(){const P=ST10.pend;if(P&&'dev' in P.k)ST10.seen(UI.sink||'',true);ST10.clear()},
""", 'ST10 ask/what/bar/clear/keep', "task AK: the change is kept at once")

rep(" async back(auto){const P=ST10.pend;if(!P)return;ST10.clear();ST10.quiet=true;const ks=Object.keys(P.k);",
    " async back(auto){/* task AK: only a click on Undo goes back; back(true) (the old countdown's end) only keeps */if(auto){ST10.keep();return}const P=ST10.pend;if(!P)return;ST10.clear();ST10.quiet=true;const ks=Object.keys(P.k);",
    'ST10.back never by itself')

rep("k.querySelector('.st10kt').innerHTML='<b>'+(auto?'No answer, so Fortuan 4:2:1 went back':'Went back')+'</b> to the settings before.';",
    "k.querySelector('.st10kt').innerHTML='<b>Undone:</b> back to the choice before.';",
    'ST10 undone text')

rep(" outChanged(prev,now){/* ST_HOOKS.outChanged: called by the output select after a switch that worked */ST10.sync();if(ST10.quiet||prev===now)return;if(ST10.seen(now))return;ST10.ask('dev',prev)},",
    " outChanged(prev,now){/* ST_HOOKS.outChanged: called by the output select after a switch that worked. Task AK: every change shows the quiet Undo line; 421Brain gets the device too */ST10.sync();try{if(typeof akNbOut==='function')akNbOut()}catch(e){}if(ST10.quiet||prev===now)return;ST10.ask('dev',prev);ST10.seen(now,true)},",
    'ST10.outChanged')

# the bar's buttons: Undo only, quiet role
rep("k.setAttribute('role','alertdialog');k.setAttribute('aria-live','polite');k.setAttribute('aria-label','Keep the new audio settings?');",
    "k.setAttribute('role','status');k.setAttribute('aria-live','polite');k.setAttribute('aria-label','Audio setting changed');",
    'bar role')
rep("""<button type="button" class="pri" data-st10k="keep" title="Keeps the new setting">Keep</button><button type="button" data-st10k="back" title="Goes back to the setting before, at once">Go back</button>""",
    """<button type="button" data-st10k="keep" hidden title="Hides this line; the setting stays">OK</button><button type="button" class="akUndo" data-st10k="back" title="Goes back to the choice before. Nothing goes back unless you click this.">Undo</button>""",
    'bar buttons')

# texts that promised the countdown
rep("""if(hint){hint.textContent='Changes apply at once and restart the audio engine. A new sample rate or buffer, and a device used for the first time, ask "Keep?" and go back by themselves after '+ST10.SEC+' s. The browser""",
    """if(hint){hint.textContent='Changes apply at once, restart the audio engine and stay until you change them; Undo, shown for a few seconds, goes back to the choice before. The browser""",
    'Audio driver hint')
rep("""for(const id of['outDev','buffer','rate','steady']){const r=STX.get(id);if(r&&r.h&&!/Keep\\?/.test(r.h))r.h=r.h.replace(/\\|.*$/,'')+(id==='outDev'?' A device used for the first time asks "Keep?" and goes back by itself after '+ST10.SEC+' s; a device used before switches at once.':' A change asks "Keep?" and goes back by itself after '+ST10.SEC+' s.')}""",
    """for(const id of['outDev','buffer','rate','steady']){const r=STX.get(id);if(r&&r.h&&!/Undo/.test(r.h))r.h=r.h.replace(/\\|.*$/,'')+' A change is kept at once and stays; Undo, shown for a few seconds, goes back to the choice before.'}""",
    'table hints')
rep("""{const r=STX.get('outDev');if(r&&!r.h)r.h='The device Fortuan 4:2:1 plays through. A device used for the first time asks "Keep?" and goes back by itself after '+ST10.SEC+' s; a device used before switches at once.'}""",
    """{const r=STX.get('outDev');if(r&&!r.h)r.h='The device Fortuan 4:2:1 plays through. A change is kept at once and stays; Undo, shown for a few seconds, goes back to the device before.'}""",
    'outDev hint')
rep("""p.textContent='Changes restart the audio engine. A new buffer or sample rate asks “Keep?” and goes back after '+ST10.SEC+' s.';""",
    """p.textContent='Changes restart the audio engine and stay until you change them; Undo, shown for a few seconds, goes back.';""",
    'lfBufUi hint text (behaviour unchanged)')
rep("""o.title='The device you listen through in the setup in use. A device used before switches at once; a new one asks Keep?';""",
    """o.title='The device you listen through in the setup in use. A change is kept at once and stays.';""",
    'ST11 output title')

# CSS: the line is quiet, Undo is a link
rep("#set .st10k[data-mode=done]{background:rgba(255,255,255,.05);border-color:rgba(255,255,255,.14);color:#c4c7d2}",
    "#set .st10k[data-mode=done]{background:rgba(255,255,255,.05);border-color:rgba(255,255,255,.14);color:#c4c7d2}\n"
    "/* task AK: the change line is quiet (no countdown); Undo is a link; a device that did not open is amber with the device before as a button */\n"
    "#set .st10k[data-mode=ask]{background:rgba(255,255,255,.04);border-color:rgba(255,255,255,.12);color:#c4c7d2;padding:5px 8px 5px 12px}\n"
    "#set .st10k button.akUndo{background:none;border:0;padding:0 4px;color:#8fe3ff;text-decoration:underline;cursor:pointer;font:inherit}\n"
    "#set .st10k[data-mode=fail]{background:rgba(245,200,76,.10);border-color:rgba(245,200,76,.38)}",
    'CSS')

# 2. 421Brain: the first open carries the chosen device (small hook in task NB's nbSet)
rep("const o=await A.cmd('open',{rate:ctx.sampleRate});if(!o||!o.ok){toast('421Brain could not open the output: '",
    "const o=await A.cmd('open',Object.assign({rate:ctx.sampleRate},typeof akNbDev==='function'?await akNbDev(A):{}));/* task AK hook: the chosen output, not the system default */if(!o||!o.ok){toast('421Brain could not open the output: '",
    'nbSet open carries the device')

BLOCK = r"""
/* ===== task AK (the user, 3 Dec 23:32): the chosen output goes to 421Brain every time =====
   Before: 421Brain was opened with {cmd:'open',rate} and no device, so it played through the system default (the Mac's speakers)
   while the Zoom AMS-24 was chosen, and an output change in Settings never reached it. Now the page matches its output's name to
   the engine's device list ({cmd:'devices'}: name, uid, outChannels) and sends {cmd:'open',uid,rate} when 421Brain starts (hook in
   nbSet) and after every change (ST10.outChanged, plus a 1 s watch for changes made elsewhere). System default sends no uid.
   If the engine cannot open the device: one sentence and the device before as a button; it never switches by itself. */
const AK={sent:null,busy:false,again:false,n:0,last:null,msgs:[],failSink:null};
function akNorm(t){return String(t||'').toLowerCase().replace(/^default\s*-\s*/,'').replace(/\([0-9a-f]{4}:[0-9a-f]{4}\)/g,' ').replace(/[^a-z0-9]+/g,' ').trim()}
function akSinkName(id){if(!id)return '';try{const o=[...document.getElementById('outSel').options].find(x=>x.value===id);if(o)return o.textContent.replace(/\s*\([0-9a-f]{4}:[0-9a-f]{4}\)/i,'').trim()}catch(e){}return ''}
function akMatch(name,L){const n=akNorm(name);if(!n)return null;const G=new Set(['audio','usb','output','device','driver','the','out','2','in']);
 let hit=L.find(d=>akNorm(d.name)===n);if(hit)return hit;hit=L.find(d=>{const m=akNorm(d.name);return m&&(m.includes(n)||n.includes(m))});if(hit)return hit;
 const tk=new Set(n.split(' ').filter(w=>!G.has(w)&&w.length>1));let best=null,bs=0;
 for(const d of L){const sc=akNorm(d.name).split(' ').filter(w=>tk.has(w)).reduce((a,w)=>a+w.length,0);if(sc>bs){bs=sc;best=d}}return bs>=3?best:null}
async function akNbDev(A){/* {uid} of the chosen output in 421Brain's list, or {} for the system default (or when no name matches) */
 const sink=UI.sink||'',name=akSinkName(sink);AK.last={sink,name,uid:null,match:''};if(!sink)return{};
 let d=null;try{d=await A.cmd('devices')}catch(e){}const L=((d&&d.devices)||[]).filter(x=>x&&x.uid&&(x.outChannels|0)>0);const hit=akMatch(name,L);
 if(hit){AK.last.uid=hit.uid;AK.last.match=hit.name;return{uid:hit.uid}}AK.last.miss=true;console.warn('421Brain: no device named like "'+name+'"; it plays through the system output');return{}}
function akNbOut(){/* after an output change: the same device to 421Brain */
 if(!(typeof NBE==='object'&&NBE.on&&NBE.ready)||typeof nbApi!=='function')return;const A=nbApi();if(!A||!A.cmd)return;if(AK.busy){AK.again=true;return}
 AK.busy=true;const want=UI.sink||'',before=AK.sent;
 nbRun(async()=>{const a=await akNbDev(A),msg=Object.assign({rate:ctx?ctx.sampleRate:undefined},a);const o=await A.cmd('open',msg);AK.n++;AK.msgs.push(Object.assign({cmd:'open'},msg));if(AK.msgs.length>20)AK.msgs.shift();
   if(o&&o.ok!==false){AK.sent=want;AK.failSink=null;if(AK.last&&AK.last.miss)akSay('421Brain did not find '+(AK.last.name||'this device')+' in its list, so it plays through the system output.',null)}
   else{AK.failSink=want;akSay('421Brain could not open '+(akSinkName(want)||'this output')+(o&&o.error?' ('+o.error+')':'')+'.',before)}})
 .finally(()=>{AK.busy=false;if(AK.again){AK.again=false;akNbOut()}})}
function akSay(text,prev){/* one sentence in the Settings line (a notice when Settings is closed), and the device before as a button */
 const k=document.getElementById('st10Keep'),pn=prev===null||prev===undefined?null:(akSinkName(prev)||'System default');
 if(!k||typeof ST10!=='object'||!ST10.open()){try{toast(text+(pn?' Settings, Audio offers '+pn+'.':''),{settings:'audio'})}catch(e){}if(!k)return}
 k.dataset.mode='fail';k.setAttribute('role','status');k.querySelector('.st10kt').textContent=text;for(const b of k.querySelectorAll('button'))b.hidden=true;
 let b=k.querySelector('[data-akprev]');if(!b){b=document.createElement('button');b.type='button';b.dataset.akprev='';k.appendChild(b);
  b.addEventListener('click',()=>{const v=b.dataset.akprev;k.hidden=true;k.dataset.mode='';b.hidden=true;const o=document.getElementById('outSel');if(o){o.value=v;o.dispatchEvent(new Event('change'))}})}
 if(pn!==null){b.dataset.akprev=prev;b.textContent='Play through '+pn;b.title='Goes back to the device before, only when you click';b.hidden=false}else b.hidden=true;k.hidden=false}
setInterval(()=>{try{if(!(typeof NBE==='object'&&NBE.on&&NBE.ready)){AK.sent=null;return}if(NBE.busy||AK.busy)return;
 if(AK.sent===null){AK.sent=AK.last?AK.last.sink:(UI.sink||'');return}const w=UI.sink||'';if(w!==AK.sent&&w!==AK.failSink)akNbOut()}catch(e){}},1000);
/* ===== end of task AK's block ===== */
"""
END = "/* ===== end of task NB's block ===== */\n"
if "task AK (the user, 3 Dec 23:32): the chosen output goes to 421Brain" in s:
    print('  done already: AK block')
else:
    assert s.count(END) == 1, 'NB end marker'
    s = s.replace(END, END + BLOCK.lstrip('\n'), 1); print('  ok: AK block')

open(P, 'w', encoding='utf-8').write(s)
print('index.html', n0, '->', len(s))
