/* ===== v0.315 (task ST-S12, lane B): settings step S12, the signal path read-out with the light ===== */
const STS12={v:'0.315'};
/* One card on Settings > Audio: a light with one sentence, then the boxes from the engine to the device. What the browser can see is read live;
   what it cannot see (the system mixer, the device's rate, bit depth and volume) is marked "not visible", never guessed. */
const ST12={done:false,key:'',why:'',
 $:id=>document.getElementById(id),
 esc:s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;'),
 state(){const c=typeof ctx!=='undefined'&&ctx?ctx:null,bp=!!UI.bitPerfect,bal=+UI.bal||0,proc=[];
  if(!bp){if(UI.monoChk)proc.push('mono sum');if(UI.swapChk)proc.push('left and right swapped');if(bal)proc.push('balance '+(bal<0?'left ':'right ')+Math.abs(bal));if(UI.dcBlock)proc.push('DC blocker');try{if(MONDIM)proc.push('dim')}catch(e){}}
  const conv=!!(c&&UI.sr&&Math.abs(c.sampleRate-UI.sr)>1);
  const light=conv?'conv':proc.length?'proc':'ok';
  const say=!c?'The audio engine has not started yet; the path shows when it runs.':conv?'Converted: you fixed '+(UI.sr/1000)+' kHz but the engine runs at '+(c.sampleRate/1000)+' kHz, so the system changes the rate before the device.':proc.length?'Processed: '+proc.join(', ')+'. That is what you asked for; bit-perfect mode on DAC and audio interface switches it off.':bp?'Clean as far as the browser can see: bit-perfect mode is on, so nothing of AudioLab\'s is in the way.':'Clean as far as the browser can see: one rate from the engine to the system, nothing added except the safety limiter.';
  const m=Number(S.master)||0,lim=!bp&&UI.limiter!==false;
  const B=[
   {k:'eng',t:'Engine',v:c?(c.sampleRate/1000)+' kHz, 32-bit float':'not started',m:'seen',w:'The audio engine mixes in 32-bit floating point at the rate shown. Nothing is rounded to fewer bits until the device.'},
   {k:'mas',t:'Master',v:bp?'no trim':(m<=-60?'off':m.toFixed(1)+' dB')+', headroom '+(UI.headroom??-6)+' dB',m:'seen',w:bp?'Bit-perfect mode: no headroom trim and no master trim.':'The master fader and the internal headroom. Headroom is changed on Audio, in Advanced.',go:bp?'dac':''},
   {k:'prc',t:'Monitor',v:proc.length?proc.join(', '):'nothing added',m:'seen',w:'Mono check, balance, left and right swap, the DC blocker and dim change the sound on its way out. They live on DAC and audio interface.',go:'dac'},
   {k:'lim',t:'Safety limiter',v:lim?(UI.ceil??-1)+' dBFS ceiling':'off',m:'seen',w:lim?'The limiter only acts above the ceiling, to protect your ears and the device.':'The limiter is off (bit-perfect mode or switched off).',go:'dac'},
   {k:'sys',t:'System mixer',v:'not visible',m:'unseen',w:'The browser cannot see what the system does after AudioLab: its own mixing, rate changes or sound effects. '+(typeof ST10HELP==='function'?ST10HELP():'')},
   {k:'dev',t:'Device',v:(typeof ST10==='object'&&ST10.outName?ST10.outName():'')||'system output',m:'seen',w:'The output device AudioLab plays through now.'},
   {k:'dfmt',t:'Device rate and bit depth',v:'not visible',m:'unseen',w:'The browser does not report the device\'s own rate or bit depth. The desktop helper will read them; until then the system\'s sound settings are the place to look.'},
   {k:'dvol',t:'Device volume',v:'not visible',m:'unseen',w:'The device\'s own volume is not visible to the browser. The desktop helper will read it (the safe-volume step).'}];
  return{light,say,B}},
 html(s){return '<div class="st12l" data-l="'+s.light+'"><i class="st12dot" aria-hidden="true"></i><span>'+ST12.esc(s.say)+'</span></div><div class="st12b" role="list">'+s.B.map(b=>'<button type="button" class="st12x" role="listitem" data-m="'+b.m+'" data-st12="'+b.k+'" title="'+ST12.esc(b.w)+'"><small>'+ST12.esc(b.t)+'</small><b>'+ST12.esc(b.v)+'</b></button>').join('')+'</div><p class="hint st12w" id="st12Why"></p><p class="hint">A filled dot is something AudioLab reads; a dashed box is something the browser cannot see. Click a box to see what it means. Buffer, delay and dropouts are in Running now.</p>'},
 build(){if(ST12.done)return;const n=ST12.$('st10Now');if(!n||typeof ST10!=='object'||!ST10.done)return;ST12.done=true;
  const d=ST10.card('st12Path','Signal path','');n.after(d);d.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('[data-st12]');if(!b)return;const s=ST12.state(),x=s.B.find(y=>y.k===b.dataset.st12);if(!x)return;
   if(x.go&&ST12.why===x.k){try{ST5.go(x.go)}catch(er){}return}ST12.why=ST12.why===x.k?'':x.k;ST12.paint(true)});
  {const r=typeof STX==='object'&&STX.get('outDev');if(r&&!/signal path/.test(r.w||''))r.w=((r.w||'')+' signal path clean converted processed light resampling bit depth system mixer').trim()}
  ST12.paint(true)},
 paint(force){const d=ST12.$('st12Path');if(!d||!ST10.open())return;const s=ST12.state(),k=ST12.html(s)+'|'+ST12.why;if(!force&&k===ST12.key)return;ST12.key=k;
  let h=d.querySelector('.st12h');if(!h){h=document.createElement('div');h.className='st12h';d.appendChild(h)}h.innerHTML=ST12.html(s);
  const w=h.querySelector('#st12Why'),x=s.B.find(y=>y.k===ST12.why);if(w){w.textContent=x?x.w+(x.go?' Click again to open it.':''):'';w.hidden=!x}
  h.querySelectorAll('.st12x').forEach(b=>b.classList.toggle('on',b.dataset.st12===ST12.why))}};
{const _o12=openSettings;openSettings=function(){const x=_o12.apply(this,arguments);try{ST12.build();ST12.paint()}catch(e){console.warn('settings signal path (ST-S12)',e)}return x}}
{const _t12=ST5.tick;ST5.tick=function(){const x=_t12.apply(this,arguments);try{if(ST12.done&&ST5.cur==='audio')ST12.paint()}catch(e){}return x}}
