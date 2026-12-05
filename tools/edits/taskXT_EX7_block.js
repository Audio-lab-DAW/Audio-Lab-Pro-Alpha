/* ===================== WORKSHOP: MAKE TAB (v0.693, task XT-EX7) =====================
   A Workshop tab "Make": the text of a theme file, a device file or a script on the left, what the checkers say on the right. Three kinds, one tab each:
   Theme (xtThCheck), Device (xtDvRead), Script (xtScGet, steps, test run). Nothing in the text is run here: the same checkers and the same safety
   stage as a file opened from disk decide. Drafts are kept per kind in UI.xtMk. The right side is drawn only when the text changes (250 ms after typing). */
const XTMK={kind:'theme',t:null,sel:null,busy:0,last:null,KINDS:[['theme','Theme','.audiolabtheme,.json'],['device','Device','.audiolabdevice,.json'],['script','Script','.alscript,.txt']],
  START:{script:'name My soft clip\nparam drive 0..30 = 12 dB\nparam mix 0..100 = 100 %\n\nblock:\n  g = db(drive);\n  m = mix / 100;\n\nsample:\n  a = tanh(in0 * g) / max(1, g * 0.35);\n  b = tanh(in1 * g) / max(1, g * 0.35);\n  out0 = in0 + m * (a - in0);\n  out1 = in1 + m * (b - in1);\n'}};
function xtMkGet(k){const o=UI.xtMk&&typeof UI.xtMk==='object'?UI.xtMk:{};return typeof o[k]==='string'?o[k]:null}
function xtMkPut(k,v){if(!UI.xtMk||typeof UI.xtMk!=='object')UI.xtMk={};UI.xtMk[k]=String(v).slice(0,40000);saveUI()}
function xtMkStart(k){if(k==='theme'){try{return JSON.stringify(xtThLook(),null,2)+'\n'}catch(e){return'{\n}\n'}}if(k==='device')return JSON.stringify(XTU_STARTER,null,2)+'\n';return XTMK.START.script}
function xtMkText(){const p=XT_WS.el&&XT_WS.el.querySelector('.xtmk');const ta=p&&p.querySelector('.xtmkta');return ta?ta.value:''}
/* what the checkers say about the text: {errs,warns,info:[…],acts:[…]} (no side effects) */
function xtMkCheck(kind,txt){const R={errs:[],warns:[],info:[],acts:[],kind};
  if(!txt.trim()){R.info.push('Empty. Write or open a file on the left.');return R}
  if(kind==='theme'){let o;try{o=JSON.parse(txt)}catch(e){R.errs.push('The text is not valid JSON: '+e.message+'.');return R}
    const r=xtThCheck(o);R.errs=r.errs.slice();R.warns=r.warns.slice();if(r.t){R.theme=r.t;R.info.push('Text '+r.t.ct+':1 and accent '+r.t.ca+':1 on the panels (needs 4.5 and 3).');R.acts.push(['apply','Apply'],['add','Add to My themes'])}return R}
  if(kind==='device'){const r=XT_HOOKS.devices.read(txt);R.errs=r.errs.slice();R.warns=r.warns.slice();
    if(r.d){const d=r.d;R.dev=d;R.info.push(d.script?'A script device with '+d.params.length+' knob'+(d.params.length===1?'':'s')+'.':d.params.length+' knobs, '+d.blocks.length+' blocks, '+d.wires.length+' wires.');
      if(!R.errs.length)R.acts.push(['dev','Add to My devices'])}return R}
  const r=xtScGet(txt);R.errs=r.errs.slice();R.sc=r;
  if(r.ok){R.info.push('"'+r.name+'": '+r.params.length+' knob'+(r.params.length===1?'':'s')+', '+(r.opsTotal||0)+' of '+XT_SC.MAXOPS+' steps per sample.');R.acts.push(['test','Test run'],['dev','Add to My devices'])}return R}
function xtMkHtml(R,bench){const L=a=>a.map(x=>'<li>'+esc(x)+'</li>').join('');let h='';
  h+='<div class="xtmks '+(R.errs.length?'no':R.info.length&&R.acts.length?'ok':'')+'" role="status">'+(R.errs.length?R.errs.length+' problem'+(R.errs.length===1?'':'s')+' to fix':R.acts.length?'It reads. Nothing is added until you press a button.':'Waiting for text')+'</div>';
  if(R.errs.length)h+='<ul class="xtmke">'+L(R.errs.slice(0,12))+(R.errs.length>12?'<li>and '+(R.errs.length-12)+' more.</li>':'')+'</ul>';
  if(R.theme)h+='<div class="xtmksw">'+R.theme.colors.tracks.map(c=>'<i style="background:'+esc(c)+'"></i>').join('')+'</div>';
  if(R.dev&&R.dev.params.length)h+='<div class="xtmkp">'+R.dev.params.map(p=>'<span><b>'+esc(p.name||p.id)+'</b> '+esc(String(p.min))+'..'+esc(String(p.max))+' '+esc(p.unit||'')+'</span>').join('')+'</div>';
  if(R.sc&&R.sc.params&&R.sc.params.length)h+='<div class="xtmkp">'+R.sc.params.map(p=>'<span><b>'+esc(p.name)+'</b> '+esc(String(p.min))+'..'+esc(String(p.max))+' '+esc(p.unit||'')+'</span>').join('')+'</div>';
  if(R.sc&&R.sc.ok){const f=clamp((R.sc.opsTotal||0)/XT_SC.MAXOPS,0,1);h+='<div class="xtmkc" title="Work per sample, known before it runs. Above the limit the script is refused"><span>Steps</span><i><u style="width:'+Math.round(f*100)+'%;background:'+(f>.5?'#ffc857':'#b583ff')+'"></u></i><b>'+(R.sc.opsTotal||0)+'</b></div>'}
  if(bench)h+='<div class="xtmkb">'+esc(bench)+'</div>';
  if(R.info.length)h+='<p class="xtmki">'+R.info.map(esc).join(' ')+'</p>';
  if(R.warns.length)h+='<p class="xtmki"><b>Changed while reading:</b></p><ul class="xtmkw">'+L(R.warns.slice(0,8))+(R.warns.length>8?'<li>and '+(R.warns.length-8)+' more.</li>':'')+'</ul>';
  h+='<div class="xtmkact">'+R.acts.map(a=>'<button type="button" data-xk2="'+a[0]+'">'+esc(a[1])+'</button>').join('')+'</div>';return h}
function xtMkDraw(bench){const w=XT_WS.el,p=w&&w.querySelector('.xtmk');if(!p||w.hidden)return null;const R=xtMkCheck(XTMK.kind,xtMkText());XTMK.last=R;p.querySelector('.xtmkr').innerHTML=xtMkHtml(R,bench||'');return R}
function xtMkKind(k){if(!XTMK.KINDS.some(x=>x[0]===k))return;const w=XT_WS.el,p=w&&w.querySelector('.xtmk');if(!p)return;
  const ta=p.querySelector('.xtmkta');if(ta.dataset.k)xtMkPut(ta.dataset.k,ta.value);XTMK.kind=k;ta.dataset.k=k;let v=xtMkGet(k);if(v===null)v=xtMkStart(k);ta.value=v;
  for(const b of p.querySelectorAll('.xtmkt [data-xk]')){const on=b.dataset.xk===k;b.classList.toggle('on',on);b.setAttribute('aria-selected',on)}xtMkDraw()}
const XTMK_CSS='#xtWs .xtmk{display:none}#xtWs .xtwb.xtmkon>.xtfirst,#xtWs .xtwb.xtmkon>.xtbar,#xtWs .xtwb.xtmkon>.xtmain,#xtWs .xtwb.xtmkon>.xtchg,#xtWs .xtwb.xtmkon>.xtctl,#xtWs .xtwb.xtmkon>.xtmc{display:none!important}\n#xtWs .xtwb.xtmkon>.xtmk{display:flex;flex:1;min-height:0;gap:12px;flex-wrap:wrap;overflow:auto;padding:4px 0}\n#xtWs .xtmkl{flex:1 1 320px;min-width:0;display:flex;flex-direction:column;gap:8px;min-height:260px}#xtWs .xtmkr{flex:1 1 260px;min-width:0;display:flex;flex-direction:column;gap:8px;padding:10px;border-radius:10px;border:1px solid var(--tm-line,rgba(255,255,255,.12));background:var(--tm-card,rgba(255,255,255,.04))}\n#xtWs .xtmkt{display:flex;gap:4px}#xtWs .xtmkt button,#xtWs .xtmkbar button,#xtWs .xtmkact button{font:var(--fw6) var(--fs2) var(--ffu);padding:5px 12px;border-radius:8px;border:1px solid var(--tm-line,rgba(255,255,255,.14));background:var(--tm-card,rgba(255,255,255,.06));color:var(--ink)}\n#xtWs .xtmkt button.on{background:var(--tm-acc,#b583ff);color:var(--tm-onacc,#14101c);border-color:transparent}#xtWs .xtmkt button:focus-visible,#xtWs .xtmkbar button:focus-visible,#xtWs .xtmkact button:focus-visible{outline:2px solid var(--tm-acc,#b583ff);outline-offset:1px}\n#xtWs .xtmkta{flex:1;min-height:200px;resize:none;font:var(--fs2) var(--ffm,monospace);background:rgba(0,0,0,.25);color:var(--ink);border:1px solid var(--tm-line,rgba(255,255,255,.12));border-radius:8px;padding:8px;white-space:pre;tab-size:2}\n#xtWs .xtmkbar,#xtWs .xtmkact{display:flex;gap:6px;flex-wrap:wrap}#xtWs .xtmks{font:var(--fw6) var(--fs2) var(--ffu);color:var(--mut)}#xtWs .xtmks.ok{color:#3ecf8e}#xtWs .xtmks.no{color:#ff8a7a}\n#xtWs .xtmke,#xtWs .xtmkw{margin:0;padding-left:18px;font-size:var(--fs2);color:#ff8a7a}#xtWs .xtmkw{color:var(--mut)}#xtWs .xtmki,#xtWs .xtmkb{margin:0;font-size:var(--fs2);color:var(--mut)}#xtWs .xtmkb{color:var(--ink)}\n#xtWs .xtmksw{display:flex;gap:4px}#xtWs .xtmksw i{width:26px;height:18px;border-radius:5px;border:1px solid rgba(127,127,127,.4)}\n#xtWs .xtmkp{display:flex;flex-wrap:wrap;gap:4px}#xtWs .xtmkp span{font-size:var(--fs1);padding:2px 7px;border-radius:999px;background:rgba(255,255,255,.06);color:var(--mut)}#xtWs .xtmkp b{color:var(--ink)}\n#xtWs .xtmkc{display:flex;align-items:center;gap:8px;font-size:var(--fs2);color:var(--mut)}#xtWs .xtmkc i{flex:1;height:5px;border-radius:3px;background:rgba(181,131,255,.15);overflow:hidden}#xtWs .xtmkc u{display:block;height:100%}';
function xtMkMount(){const w=XT_WS.el;if(!w||w.querySelector('.xtmk'))return;xtChgMount();if(!document.getElementById('xtMkCss')){const st=document.createElement('style');st.id='xtMkCss';st.textContent=XTMK_CSS;document.head.appendChild(st)}const tabs=w.querySelector('.xttabs');
  const b=document.createElement('button');b.setAttribute('role','tab');b.setAttribute('aria-selected','false');b.dataset.xt='mk';b.textContent='Make';
  b.title='Write a theme, a device or a script as text; see what the checker says; add it when it reads';b.addEventListener('click',()=>xtChgTab('mk'));tabs.appendChild(b);
  const p=document.createElement('div');p.className='xtmk';p.setAttribute('role','tabpanel');p.setAttribute('aria-label','Make');
  p.innerHTML='<div class="xtmkl"><div class="xtmkt" role="tablist" aria-label="Kind of file">'+XTMK.KINDS.map(k=>'<button type="button" role="tab" aria-selected="false" data-xk="'+k[0]+'" title="'+(k[0]==='theme'?'A look: background, clips, glass and track colours':k[0]==='device'?'A device built from the app\'s own blocks':'A device written as a small script')+'">'+k[1]+'</button>').join('')+'</div>'+
    '<textarea class="xtmkta" spellcheck="false" aria-label="File text" placeholder="Write or paste a file here"></textarea>'+
    '<div class="xtmkbar"><button type="button" data-xk2="open" title="Read a file from your computer into the box">Open file…</button><button type="button" data-xk2="save" title="Save the text as a file">Save file</button><button type="button" data-xk2="new" title="Start again from a small example">Start over</button></div></div>'+
    '<div class="xtmkr" aria-live="polite"></div>';
  w.querySelector('.xtwb').appendChild(p);let tm=0;
  p.querySelector('.xtmkta').addEventListener('input',e=>{clearTimeout(tm);tm=setTimeout(()=>{xtMkPut(XTMK.kind,e.target.value);xtMkDraw()},250)});
  p.addEventListener('click',e=>{const k=e.target.closest('[data-xk]');if(k)return xtMkKind(k.dataset.xk);const a=e.target.closest('[data-xk2]');if(a)xtMkAct(a.dataset.xk2)})}
async function xtMkAct(a){const kind=XTMK.kind,txt=xtMkText(),w=XT_WS.el,p=w&&w.querySelector('.xtmk');if(!p)return;const R=xtMkCheck(kind,txt);
  if(a==='new'){p.querySelector('.xtmkta').value=xtMkStart(kind);xtMkPut(kind,p.querySelector('.xtmkta').value);return xtMkDraw()}
  if(a==='open'){const i=document.createElement('input');i.type='file';i.accept=XTMK.KINDS.find(x=>x[0]===kind)[2];i.onchange=async()=>{const f=i.files&&i.files[0];if(!f)return;if(f.size>200000){xtMkDraw('That file is over 200 KB: too big for a file of this kind.');return}
      p.querySelector('.xtmkta').value=await f.text();xtMkPut(kind,p.querySelector('.xtmkta').value);xtMkDraw()};i.click();return}
  if(a==='save'){const nm=(R.theme&&R.theme.name)||(R.dev&&R.dev.name)||(R.sc&&R.sc.name)||'my-file',ext=kind==='theme'?'.audiolabtheme':kind==='device'?'.audiolabdevice':'.alscript';
    pfDownload(new Blob([txt],{type:'text/plain'}),String(nm).replace(/[^\p{L}\p{N} ._-]/gu,'').trim().replace(/ +/g,'-')+ext);return}
  if(R.errs.length)return;
  if(a==='apply'&&R.theme){xtThApply(R.theme);return xtMkDraw('Applied. Your tracks keep their own colours.')}
  if(a==='add'&&R.theme){xtThAdd(R.theme);toast('"'+R.theme.name+'" added to My themes.');return xtMkDraw('Added to My themes.')}
  if(a==='dev'){const ty=xtuAdd(kind==='script'?xtScWrap(txt,'script'):txt);return xtMkDraw(ty?'Added to My devices. Find it in the device list.':'It was not added.')}
  if(a==='test'&&R.sc){xtMkDraw('Test run…');const r=await xtScBench(txt,null);const m=r.err?'The test run could not start: '+r.err:r.timeout?'The test run took over 4 seconds and was stopped. The script is too slow.':r.nan?'The test run made numbers that are not real (NaN). Fix the script.':'Test run: '+(r.pct<.1?'under 0.1':r.pct.toFixed(1))+'% of one core (limit '+XT_SC.MAXPRE+'%), loudest peak '+(r.peak!=null?r.peak.toFixed(2):'?')+'.';
    if(XTMK.kind===kind&&xtMkText()===txt)xtMkDraw(m)}}
{const _t=xtChgTab;xtChgTab=function(t){const w=XT_WS.el;if(t!=='mk'){const wb=w&&w.querySelector('.xtwb');if(wb)wb.classList.remove('xtmkon');return _t.apply(this,arguments)}
  if(!w)return;xtMkMount();XT_SFM.tab='mk';const wb=w.querySelector('.xtwb');wb.classList.remove('xtchgon','xtctlon','xtmcon');wb.classList.add('xtmkon');if(typeof XT_PK==='object'&&XT_PK.on)xtPkStop();
  for(const b of w.querySelectorAll('.xttabs [data-xt]')){const on=b.dataset.xt==='mk';b.classList.toggle('on',on);b.setAttribute('aria-selected',on)}xtMkKind(XTMK.kind)}}
function xtMkOpen(){const w=xtWsOpen();xtChgTab('mk');return w}
XT_CMD_EXTRA.push({id:'view.makeTab',g:'view',l:'Workshop: make a theme, device or script from text',run:()=>xtMkOpen()});
XT_HOOKS.make={open:xtMkOpen,check:xtMkCheck,kinds:()=>XTMK.KINDS.map(k=>k[0])};
