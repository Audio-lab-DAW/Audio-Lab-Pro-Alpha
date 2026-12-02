#!/usr/bin/env python3
"""Task MD H35 step 2 (lane O, prefix md): the master headroom guard's controls.
A row on the master strip (full and compact mixer), styled like lane J's timing nudge row (H29): a Guard switch (off by default), the
read-out (how many dB it has turned the mix down, units in amber) and a Reset button (one undo step). Right-click the switch for the
threshold. The export dialog says in one line that the whole export uses one fixed gain. Commands mix.guardToggle and mix.guardReset.
Nothing is drawn per frame: the read-out changes only when the worklet reports a move (at most 20 times a second while it lowers).
Re-runnable on a fresh index.html:  python3 tools/engine-lab/md/md_h35b.py [index.html]"""
import sys
F = sys.argv[1] if len(sys.argv) > 1 else 'index.html'
s = open(F, encoding='utf-8').read()
MARK = '/* ==MDH35B== */'
if MARK in s:
    print('md_h35b: already applied'); sys.exit(0)
assert '/* ==MDH35== */' in s, 'run md_h35.py first'
def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, ('anchor count', n, old[:90])
    s = s.replace(old, new)

# the export dialog's line, under the safety limiter's checkbox
rep('<p class="hint" id="exInfo"></p>', '<p class="hint" id="mdHgEx" hidden></p><p class="hint" id="exInfo"></p>')

BLOCK = MARK + r"""
/* task MD H35 step 2 (lane O): the headroom guard's row on the master strip, its threshold menu, the export dialog's line, commands */
{const st=document.createElement('style');st.id='mdHgCss';st.textContent=`#mixWin .mx.master>.mdhg{display:flex;align-items:center;gap:2px;flex:none;height:14px;margin:1px 0 4px;font:var(--fw6,600) var(--fs1,10px)/1 var(--ffu);color:#cfd2da}
#mixWin .mdhg button{flex:none;height:14px;min-height:0;min-width:0;padding:0 4px;border:0;border-radius:3px;background:rgba(255,255,255,.07);color:#aab0bd;font:inherit;line-height:14px;cursor:pointer}
#mixWin .mdhg button:hover{background:rgba(255,255,255,.17);color:#fff}
#mixWin .mdhg .mdhgS[aria-pressed=true]{background:rgba(245,165,76,.2);color:#f5c28a}
#mixWin .mdhg .mdhgR{width:14px;padding:0}#mixWin .mdhg .mdhgR:disabled{opacity:.3;cursor:default;background:rgba(255,255,255,.07)}
#mixWin .mdhg output{flex:1;min-width:0;text-align:center;font-variant-numeric:tabular-nums;color:#8d93a0;white-space:nowrap;overflow:hidden}
#mixWin .mdhg.on output{color:#cfd2da}#mixWin .mdhg.dn output{color:#fff}
#mixWin.mxcmp .mdhg{gap:0}#mixWin.mxcmp .mdhg button{padding:0 2px;font-size:9px}#mixWin.mxcmp .mdhg .mdhgR{width:10px}#mixWin.mxcmp .mdhg output{font-size:9px;letter-spacing:-.3px}#mixWin.mxcmp .mdhg output .lku{display:none}`;document.head.appendChild(st)}
const MDHG_TIP='Headroom guard: when the whole mix gets close to the red, it turns the master down slowly, a plain volume change before the limiter. It never turns it back up by itself: Reset does. Off by default. Right-click for the threshold. An export uses one fixed setting for the whole song: the value it has when the export starts.';
function mdHgTxt(){if(!mdHgOn())return['off',''];const g=mdHgP().g;return[g<-.005?'−'+Math.abs(g).toFixed(1):'0.0','dB']}
function mdHgPaint(){const w=document.getElementById('mixWin');if(w&&!w.hidden){const r=w.querySelector('.mx.master>.mdhg');if(r){const on=mdHgOn(),[v,u]=mdHgTxt(),dn=on&&mdHgP().g<-.005,k=v+'|'+on+'|'+(mdHgP().thr);
   if(r._k!==k){r._k=k;r.classList.toggle('on',on);r.classList.toggle('dn',dn);r.querySelector('output').innerHTML=v+(u?'<span class="lku"> '+u+'</span>':'');r.querySelector('.mdhgS').setAttribute('aria-pressed',String(on));
    const R=r.querySelector('.mdhgR');R.disabled=!dn;r.querySelector('output').title=on?(dn?'The guard has turned the master down by '+Math.abs(mdHgP().g).toFixed(1)+' dB. Reset sets it back to 0 dB (one undo step).':'The guard is on and has not needed to act. Threshold '+mdHgP().thr+' dBTP.'):'The headroom guard is off.'}}}
  mdHgExLine()}
function mdHgExLine(){const e=document.getElementById('mdHgEx');if(!e)return;const on=mdHgOn()&&mdHgP().g<-.005;e.hidden=!on;if(on){const t='Headroom guard: the whole export is turned down by one fixed '+Math.abs(mdHgP().g).toFixed(1)+' dB, its value now.';if(e.textContent!==t)e.textContent=t}}
function mdHgMount(){const w=document.getElementById('mixWin');if(!w||w.hidden)return;const m=w.querySelector('.mx.master');if(!m)return;let r=m.querySelector(':scope>.mdhg');
  if(!r){r=document.createElement('div');r.className='mdhg';r.title=MDHG_TIP;r.innerHTML='<button class="mdhgS" aria-pressed="false">Guard</button><output></output><button class="mdhgR" aria-label="Reset the headroom guard to 0 dB">↺</button>';
   const b=m.querySelector(':scope>.mxmon')||m.querySelector(':scope>.mxb');b?m.insertBefore(r,b):m.appendChild(r)}r._k=null;mdHgPaint();
  if(!w._mdHg){w._mdHg=1;
   w.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('.mdhg button');if(!b)return;e.stopPropagation();if(b.classList.contains('mdhgS'))mdHgSet(!mdHgOn());else mdHgReset();mdHgPaint()},true);
   w.addEventListener('contextmenu',e=>{const b=e.target.closest&&e.target.closest('.mdhg');if(!b)return;e.preventDefault();e.stopPropagation();mdHgMenu(e.clientX,e.clientY)},true);
   w.addEventListener('pointerdown',e=>{if(e.target.closest&&e.target.closest('.mdhg'))e.stopPropagation()},true)}}
function mdHgThr(v){pushUndo();S.hg=Object.assign({on:false,tau:1,g:0},S.hg||{},{thr:v});changed(true);mdHgPaint()}
function mdHgMenu(x,y){const cur=mdHgP().thr,it=[{head:'Headroom guard'},{label:mdHgOn()?'Turn the guard off':'Turn the guard on',act:()=>mdHgSet(!mdHgOn())},{label:'Reset to 0 dB',dis:!(mdHgOn()&&mdHgP().g<0),act:()=>mdHgReset()},'-',{head:'Start turning down at'}];
  for(const v of[-.3,-1,-2,-3,-6])it.push({label:(v===-.3?'−0.3':'−'+Math.abs(v))+' dBTP'+(v===cur?'  ✓':''),act:()=>mdHgThr(v)});openMenu(x,y,it)}
{const _rm=renderMixer;renderMixer=function(){const x=_rm.apply(this,arguments);try{mdHgMount()}catch(e){console.error('AudioLab headroom guard',e)}return x}}
{const _ch=changed;changed=function(){const x=_ch.apply(this,arguments);try{mdHgPaint()}catch(e){}return x}}
{const _eu=exUI;exUI=function(){const x=_eu.apply(this,arguments);try{mdHgExLine()}catch(e){}return x}}
setTimeout(()=>{try{if(typeof SCA==='undefined'||typeof SCM==='undefined'||SCM.has('mix.guardToggle'))return;
  for(const[id,l,d,run] of[['mix.guardToggle','Headroom guard on the master: on or off','turns the master down slowly when the mix gets close to the red',()=>{mdHgSet(!mdHgOn());toast('Headroom guard '+(mdHgOn()?'on':'off'))}],
    ['mix.guardReset','Headroom guard: reset to 0 dB','sets the master back to where it was (one undo step)',()=>{if(!mdHgOn()){toast('The headroom guard is off.');return}mdHgReset();toast('Headroom guard reset to 0 dB')}]]){
   SCA.push({id,g:'edit',l,d,ic:'M4 4v12h12M7 13l3-4 3 2 3-5',run});SCM.set(id,SCA[SCA.length-1])}}catch(e){}},0);
"""
rep("/* task MD H34 (lane O): the Clipper's main-thread side", BLOCK + "/* task MD H34 (lane O): the Clipper's main-thread side")
open(F, 'w', encoding='utf-8').write(s)
print('md_h35b: applied')
