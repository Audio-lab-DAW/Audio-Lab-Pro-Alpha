"""Task ST-S19 (settings step S19): numbers in the rows (value, unit, what it costs or gives). python3 tools/edits/taskST_S19.py [index.html] [version]"""
import sys,re
P=sys.argv[1] if len(sys.argv)>1 else 'index.html';V=sys.argv[2] if len(sys.argv)>2 else '0.443'
s=open(P,encoding='utf-8').read()
assert 'const ST19=' not in s and 'const ST18=' in s
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]);s=s.replace(a,b)
BLOCK=r'''/* ===== settings step S19 (task ST-S19, lane B), v@V@: numbers in the rows =====
   A small grey line after a control with what the chosen value costs or gives, only where a real number follows from it (delay in ms at the engine's rate,
   highest frequency kept, headroom as a level, file size per minute). Computed from the control's value; nothing is stored. Rows are the table's (STT) ids. */
const STS19={v:'@V@'};
const ST19={done:false,
 sr(){let r=0;try{r=+(UI.sr||0)}catch(e){}if(!r)try{r=ctx&&ctx.sampleRate||0}catch(e){}return r||48000},
 ms(n){const m=n/ST19.sr()*1000;return (m<10?m.toFixed(1):Math.round(m))+' ms'},
 khz(r){return +(r/1000).toFixed(2)+' kHz'},
 NN:['C','C♯','D','D♯','E','F','F♯','G','G♯','A','A♯','B'],
 bufT(v){const n=+v;if(v==='-1')return 'The size is chosen while you play';if(!n)return '';return ST19.ms(n)+' of delay per buffer at '+ST19.khz(ST19.sr())+' (the output adds its own)'},
 rqT(v){let n=v==='0'?128:0;if(v==='auto'){const b=+(UI.buf||0);n=b>0?b/2:0}return n?n+' samples = '+ST19.ms(n)+' a block':''},
 srT(v){const r=+v;return r?'Keeps frequencies up to '+ST19.khz(r/2)+(r<44100?' (below hearing range)':''):'Now '+ST19.khz(ST19.sr())+': keeps up to '+ST19.khz(ST19.sr()/2)},
 hdT(v){const d=+v;return isFinite(d)?'The master peaks at '+(Math.pow(10,d/20)).toFixed(2)+' of full scale ('+d+' dB)':''},
 tfT(v){const f=+v;if(!(f>0))return '';const m=12*Math.log2(f/440)+69,n=Math.round(m),c=Math.round((m-n)*100);return ST19.NN[((n%12)+12)%12]+Math.floor(n/12-1)+(c?' '+(c>0?'+':'−')+Math.abs(c)+' cents':'')+', wavelength '+(343/f).toFixed(2)+' m'},
 tvT(v){const d=+v;return isFinite(d)?(Math.pow(10,d/20)*100).toFixed(d<-20?1:0)+' % of full scale ('+d+' dB)':''},
 bitT(v){const b=+v,r=+(((UI.exOpt||{}).exSr)||0)||ST19.sr();if(!(b>0))return '';const mb=r*2*(b/8)*60/1e6;return (b===32?'Float: no clipping inside the file':'Dynamic range about '+Math.round(6.02*b)+' dB')+'; stereo WAV about '+(mb<10?mb.toFixed(1):Math.round(mb))+' MB a minute'},
 kbT(v){const k=+v;return k>0?'About '+(k*60/8/1000).toFixed(1)+' MB a minute, '+(k*3600/8/1000).toFixed(0)+' MB an hour':''},
 exsT(v){const r=+v;return r?'Keeps up to '+ST19.khz(r/2):'The project’s rate'},
 MAP:{buffer:'bufT',dacBuffer:'bufT',renderBlocks:'rqT',rate:'srT',dacRate:'srT',dacRate2:'srT',headroom:'hdT',ttFreq:'tfT',ttVol:'tvT',exBit:'bitT',exKbps:'kbT',exSr:'exsT'},
 paint(){if(!document.getElementById('st19Css')){const c=document.createElement('style');c.id='st19Css';c.textContent='#setBody .st19n{display:block;margin:2px 0 0;font-size:11px;line-height:1.35;opacity:.7;font-variant-numeric:tabular-nums}#setBody .st19n:empty{display:none}';document.head.appendChild(c)}
  for(const id in ST19.MAP){let el=null;try{el=SETT.ctl(id)}catch(e){}if(!el||!el.isConnected)continue;let n=el.parentNode.querySelector(':scope>.st19n[data-st19="'+id+'"]');
   if(!n){n=document.createElement('small');n.className='st19n';n.dataset.st19=id;el.after(n)}let t='';try{t=ST19[ST19.MAP[id]](el.value)}catch(e){}if(n.textContent!==t)n.textContent=t}}};
document.addEventListener('change',e=>{const t=e.target;if(t&&t.id&&document.getElementById('set')&&!document.getElementById('set').hidden)setTimeout(()=>{try{ST19.paint()}catch(x){}},0)});
document.addEventListener('input',e=>{const t=e.target;if(t&&t.id&&(t.id==='ttF'||t.id==='ttV'))try{ST19.paint()}catch(x){}});
{const _o19=openSettings;openSettings=function(){const x=_o19.apply(this,arguments);try{ST19.paint()}catch(e){console.warn('Numbers in the rows (ST-S19)',e)}return x}}
{const _t19=ST5.tick;ST5.tick=function(){const x=_t19.apply(this,arguments);try{if(!ST19.done&&document.getElementById('set')&&!document.getElementById('set').hidden){ST19.paint();ST19.done=true}}catch(e){}return x}}
'''.replace('@V@',V)
rep("/* ===== lane E (task IN-X17): band listen on any spectrum.",BLOCK+"/* ===== lane E (task IN-X17): band listen on any spectrum.")
m=re.findall(r"const VERSION='([0-9.]+)'",s);assert len(m)==1
rep("const VERSION='"+m[0]+"'","const VERSION='"+V+"'")
open(P,'w',encoding='utf-8').write(s);print('ok',m[0],'->',V)
