/* ===================== THEME FILES (v0.664, task XT-EX2) =====================
   A theme file (.audiolabtheme, JSON, values only, docs/extensions-plan.md stage 1) is read as DATA by xtThCheck: every number is clamped, every colour is
   moved until it reads on the panels (3:1 accent, 4.5:1 text), unknown keys are ignored and listed, nothing in the file is ever run.
   Mapping: background -> UI.bgL, UI.tintH, UI.tintA; clips -> UI.clipA, UI.gridB; glass -> UI.trans, UI.blur, UI.edge; colors.tracks -> PAL (dawPal).
   mode, colors.accent, colors.second and layout are checked and kept in the file, not applied: the app's accents and light looks come from the Theme cards
   (lane S) and layout belongs to the rules (DL5). Saved themes live in UI.xtThemes (at most 12), the applied one in UI.xtThCur.
   Entry points: Settings > Appearance > Theme (Save look as a theme file, Open theme file, My themes), dropping a .audiolabtheme on the arrangement or
   the page, commands theme.saveFile and theme.openFile, XT_HOOKS.themes. Nothing runs per frame. */
const XTTH={card:null};
function xtThHex(v){if(typeof v!=='string')return null;let h=v.trim().replace('#','');if(/^[0-9a-f]{3}$/i.test(h))h=h.replace(/./g,c=>c+c);return/^[0-9a-f]{6}$/i.test(h)?'#'+h.toUpperCase():null}
function xtThHsl(hex){const[r,g,b]=tmRGB(hex).map(v=>v/255),mx=Math.max(r,g,b),mn=Math.min(r,g,b),l=(mx+mn)/2;let h=0,s=0;if(mx!==mn){const d=mx-mn;s=l>.5?d/(2-mx-mn):d/(mx+mn);h=mx===r?(g-b)/d+(g<b?6:0):mx===g?(b-r)/d+2:(r-g)/d+4;h*=60}return[h,s,l]}
function xtThRgb(h,s,l){h=((h%360)+360)%360;const f=n=>{const k=(n+h/30)%12,a=s*Math.min(l,1-l);return l-a*Math.max(-1,Math.min(k-3,9-k,1))};return tmHex([f(0)*255,f(8)*255,f(4)*255])}
function xtThCheck(o){const W=[],E=[];
  if(!o||typeof o!=='object'||Array.isArray(o))return{errs:['The file must be one object in curly brackets.'],warns:[],t:null};
  if(o.format!=='audiolab.theme')E.push('"format" must be "audiolab.theme".');
  if(o.formatVersion!==1)E.push(typeof o.formatVersion==='number'&&o.formatVersion>1?'This theme was made for a newer version (formatVersion '+o.formatVersion+'); this build reads version 1.':'"formatVersion" must be 1.');
  if(E.length)return{errs:E,warns:W,t:null};
  const known={format:1,formatVersion:1,id:1,name:1,author:1,mode:1,colors:1,background:1,glass:1,clips:1,layout:1};
  for(const k of Object.keys(o))if(!known[k])W.push('"'+k+'" is not part of a theme and was ignored.');
  const num=(ob,k,d,lo,hi,p)=>{let v=ob&&ob[k];if(typeof v!=='number'||!isFinite(v)){if(v!==undefined)W.push(p+'.'+k+' must be a number; used '+d+'.');return d}if(v<lo||v>hi){const c=Math.max(lo,Math.min(hi,v));W.push(p+'.'+k+' '+v+' is outside '+lo+' to '+hi+'; used '+c+'.');v=c}return v};
  const en=(ob,k,d,list,p)=>{const v=ob&&ob[k];if(list.includes(v))return v;if(v!==undefined)W.push(p+'.'+k+' "'+v+'" is not one of '+list.join(', ')+'; used '+d+'.');return d};
  const str=(v,d,n)=>typeof v==='string'&&v.trim()?v.trim().replace(/[<>]/g,'').slice(0,n):d;
  const t={format:'audiolab.theme',formatVersion:1,id:str(o.id,'user.theme',60).replace(/[^a-z0-9._-]/gi,'-').toLowerCase(),name:str(o.name,'My theme',48),author:str(o.author,'',48)};
  t.mode=en(o,'mode','dark',['dark','bright'],'theme');
  const bg=o.background||{};t.background={brightness:num(bg,'brightness',35,0,100,'background'),tintHue:num(bg,'tintHue',215,0,360,'background'),tintAmount:num(bg,'tintAmount',25,0,100,'background')};
  const B=t.background,dark=t.mode==='dark',L=dark?.03+B.brightness*.001:.84+B.brightness*.0012,Sa=B.tintAmount/100*(dark?.5:.35),pn=xtThRgb(B.tintHue,Sa,dark?L+.04:Math.min(.99,L+.07));
  const fix=(v,d,p)=>{let h=xtThHex(v);if(!h){W.push(p+' "'+v+'" is not a colour like #3ecf8e; used '+d+'.');h=d}let[hu,s,l]=xtThHsl(h);const l0=l;l=dark?Math.max(.5,Math.min(.78,l)):Math.max(.28,Math.min(.46,l));let out=xtThRgb(hu,s,l),n=0;
    while(tmWcag(out,pn)<3&&n++<20){l+=dark?.02:-.02;out=xtThRgb(hu,s,Math.max(0,Math.min(1,l)))}
    if(Math.abs(l-l0)>.012)W.push(p+' '+v+' was nudged to '+out+' so it stays readable on the panels.');return out};
  const c=o.colors||{};t.colors={accent:fix(c.accent===undefined?'#3ecf8e':c.accent,'#3ECF8E','colors.accent'),second:fix(c.second===undefined?'#4c8dff':c.second,'#4C8DFF','colors.second')};
  if(c.tracks!==undefined&&!Array.isArray(c.tracks))W.push('colors.tracks must be a list of colours.');
  t.colors.tracks=(Array.isArray(c.tracks)?c.tracks.slice(0,12):[]).map((v,i)=>fix(v,'#4C8DFF','colors.tracks['+i+']'));if(!t.colors.tracks.length)t.colors.tracks=PAL.slice();
  const g=o.glass||{};t.glass={level:en(g,'level','engine',['engine','blur','solid'],'glass'),blur:en(g,'blur','regular',['light','regular','heavy'],'glass'),transparency:num(g,'transparency',50,0,100,'glass'),edge:num(g,'edge',60,0,100,'glass')};
  const cl=o.clips||{};t.clips={opacity:num(cl,'opacity',60,10,100,'clips'),grid:num(cl,'grid',30,0,100,'clips')};
  const ly=o.layout||{},sh=ly.show||{};t.layout={devicePanel:en(ly,'devicePanel','tall',['tall','small','hidden'],'layout'),mixer:en(ly,'mixer','right',['right','hidden'],'layout'),trackHeight:en(ly,'trackHeight','normal',['compact','normal','tall'],'layout'),show:{}};
  for(const k of['sections','visualizer','assistant','meters'])t.layout.show[k]=sh[k]===undefined?true:!!sh[k];
  for(const k of Object.keys(sh))if(!(k in t.layout.show))W.push('layout.show.'+k+' is not a part that can be hidden; ignored.');
  const ink=dark?'#ECECF1':'#16161B';t.ct=+tmWcag(ink,pn).toFixed(1);t.ca=+tmWcag(t.colors.accent,pn).toFixed(1);
  return{t,warns:W,errs:E}}
function xtThClean(t){const o=JSON.parse(JSON.stringify(t));delete o.ct;delete o.ca;return o}
function xtThLook(){const dl=UI.dawLook&&UI.dawLook!=='audiolab'?UI.dawLook:'',cur=UI.xtThCur,tr=PAL.slice(0,12),bl=UI.blur??18;
  return xtThClean(xtThCheck({format:'audiolab.theme',formatVersion:1,id:'user.my-look',name:(cur&&cur.name)||'My look',author:(cur&&cur.author)||'',mode:'dark',
    colors:{accent:(cur&&cur.colors&&cur.colors.accent)||'#3ecf8e',second:(cur&&cur.colors&&cur.colors.second)||'#4c8dff',tracks:tr},
    background:{brightness:UI.bgL??35,tintHue:UI.tintH??215,tintAmount:UI.tintA??25},
    glass:{level:(UI.trans??100)<=0?'solid':'engine',blur:bl<14?'light':bl<23?'regular':'heavy',transparency:UI.trans??100,edge:UI.edge??0},
    clips:{opacity:UI.clipA??60,grid:UI.gridB??30},layout:cur&&cur.layout}).t)}
function xtThApply(t,silent){const o=xtThCheck(t);if(!o.t)return false;t=o.t;
  UI.bgL=t.background.brightness;UI.tintH=t.background.tintHue;UI.tintA=t.background.tintAmount;UI.clipA=Math.max(8,t.clips.opacity);UI.gridB=t.clips.grid;
  UI.trans=t.glass.level==='solid'?0:t.glass.transparency;UI.blur=t.glass.level==='solid'?0:{light:10,regular:18,heavy:28}[t.glass.blur];UI.edge=t.glass.edge;
  UI.dawLook='audiolab';UI.dawTint=0;PAL.splice(0,PAL.length,...t.colors.tracks);UI.xtThCur=xtThClean(t);
  saveUI();try{applyTheme()}catch(e){}try{applyTrans()}catch(e){}try{syncLook()}catch(e){}try{dawLookRender()}catch(e){}dirty=true;try{rfAll()}catch(e){}try{renderHeaders()}catch(e){}
  if(!silent)toast('Theme "'+t.name+'" applied. Your tracks keep their own colours.');xtThUi();return true}
function xtThList(){return Array.isArray(UI.xtThemes)?UI.xtThemes:[]}
function xtThAdd(t){const L=xtThList().filter(x=>x.id!==t.id);L.push(xtThClean(t));UI.xtThemes=L.slice(-12);saveUI();xtThUi()}
function xtThSave(){const t=xtThLook(),txt=JSON.stringify(t,null,2)+'\n';pfDownload(new Blob([txt],{type:'application/json'}),(t.name||'my-look').replace(/[^\p{L}\p{N} ._-]/gu,'').trim().replace(/ +/g,'-')+'.audiolabtheme');toast('Your look was saved as a theme file.');return t}
function xtThOpen(){const i=document.createElement('input');i.type='file';i.accept='.audiolabtheme,.json,application/json';i.onchange=()=>{const f=i.files&&i.files[0];if(f)xtThFile(f)};i.click()}
async function xtThFile(f){let o;try{if(f.size>200000)throw 0;o=JSON.parse(await f.text())}catch(e){xtThCardOpen({errs:['This file is not a theme file Fortuan 4:2:1 can read (it must be plain JSON, under 200 KB).'],warns:[],t:null},f.name);return}xtThCardOpen(xtThCheck(o),f.name)}
function xtThCardClose(){if(XTTH.card){XTTH.card.remove();XTTH.card=null}document.removeEventListener('keydown',xtThKey,true)}
function xtThKey(e){if(e.key==='Escape'){e.stopPropagation();e.preventDefault();xtThCardClose()}}
function xtThEsc(s){return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))}
function xtThCardOpen(r,fn){xtThCardClose();const t=r.t,d=document.createElement('div');d.id='xtThCard';d.setAttribute('role','dialog');d.setAttribute('aria-label','Theme file');
  d.innerHTML='<div class="xtthb"><h4>'+(t?xtThEsc(t.name):'Theme file')+'</h4><p class="xtths">'+xtThEsc(fn||'')+(t&&t.author?' · by '+xtThEsc(t.author):'')+'</p>'+
    (t?'<div class="xtthsw">'+t.colors.tracks.map(c=>'<i style="background:'+c+'"></i>').join('')+'</div><p class="xtthn">Text '+t.ct+':1 and accent '+t.ca+':1 on the panels (needs 4.5 and 3). Sets background, tint, clips, glass and track colours. Nothing in the file is run.</p>':'')+
    (r.errs.length?'<ul class="xtther">'+r.errs.map(x=>'<li>'+xtThEsc(x)+'</li>').join('')+'</ul>':'')+
    (r.warns.length?'<p class="xtthn"><b>Changed while reading:</b></p><ul class="xtthw">'+r.warns.slice(0,12).map(x=>'<li>'+xtThEsc(x)+'</li>').join('')+(r.warns.length>12?'<li>and '+(r.warns.length-12)+' more.</li>':'')+'</ul>':'')+
    '<div class="xtthbt">'+(t?'<button type="button" data-xth="apply">Apply</button><button type="button" data-xth="add">Add to My themes</button>':'')+'<button type="button" data-xth="x">'+(t?'Cancel':'Close')+'</button></div></div>';
  d.onclick=e=>{if(e.target===d){xtThCardClose();return}const b=e.target.closest('[data-xth]');if(!b)return;const a=b.dataset.xth;if(a==='apply'&&t)xtThApply(t);else if(a==='add'&&t){xtThAdd(t);toast('"'+t.name+'" added to My themes.')}xtThCardClose()};
  document.body.appendChild(d);XTTH.card=d;document.addEventListener('keydown',xtThKey,true);const f=d.querySelector('button');if(f)f.focus()}
function xtThUi(){const b=typeof TMS==='object'&&TMS.box;if(!b)return;let r=b.querySelector('#xtThRow');if(!r){r=document.createElement('div');r.id='xtThRow';r.className='xtthrow';const a=b.querySelector('#tmAdj');a?a.before(r):b.appendChild(r);
    r.addEventListener('click',e=>{const x=e.target.closest('[data-xtt]');if(!x)return;const k=x.dataset.xtt;if(k==='save')xtThSave();else if(k==='open')xtThOpen();else if(k==='del'){UI.xtThemes=xtThList().filter(q=>q.id!==x.dataset.id);saveUI();xtThUi()}else if(k==='use'){const t=xtThList().find(q=>q.id===x.dataset.id);if(t)xtThApply(t)}})}
  r.innerHTML='<div class="xtthbt"><button type="button" data-xtt="save" data-al="settings.theme.saveFile" title="Save the sliders, clip look, glass and track colours as a .audiolabtheme file">Save look as a theme file</button><button type="button" data-xtt="open" data-al="settings.theme.openFile" title="Read a .audiolabtheme file; you see what it changes before anything is applied">Open theme file</button></div>'+
    (xtThList().length?'<div class="xtthmy" aria-label="My themes"><small>My themes</small>'+xtThList().map(q=>'<span class="xtthch'+(UI.xtThCur&&UI.xtThCur.id===q.id?' on':'')+'"><button type="button" data-xtt="use" data-id="'+xtThEsc(q.id)+'" title="Apply this theme">'+xtThEsc(q.name)+'</button><button type="button" data-xtt="del" data-id="'+xtThEsc(q.id)+'" aria-label="Remove '+xtThEsc(q.name)+' from My themes" title="Remove">×</button></span>').join('')+'</div>':'')}
{const _x=tmSync;tmSync=function(){const r=_x.apply(this,arguments);try{xtThUi()}catch(e){console.warn('theme files',e)}return r}}
{const _x=importFiles;importFiles=async function(files){try{const th=[...files].filter(f=>/\.audiolabtheme$/i.test(f.name));if(th.length){files=[...files].filter(f=>!/\.audiolabtheme$/i.test(f.name));await xtThFile(th[0]);if(!files.length)return;arguments[0]=files}}catch(e){console.warn('theme drop',e)}return _x.apply(this,arguments)}}
document.addEventListener('dragover',e=>{if(e.defaultPrevented||!e.dataTransfer||![...e.dataTransfer.types].includes('Files'))return;e.preventDefault()});
document.addEventListener('drop',e=>{if(e.defaultPrevented)return;const f=e.dataTransfer&&[...e.dataTransfer.files].find(x=>/\.audiolabtheme$/i.test(x.name));if(f){e.preventDefault();xtThFile(f)}});
try{SCA.push({id:'theme.saveFile',g:'view',l:'Save my look as a theme file',d:'',ic:'M4 3h9l3 3v11H4zM7 3v4h5V3',run:()=>{xtThSave();return true}});SCM.set('theme.saveFile',SCA[SCA.length-1]);
  SCA.push({id:'theme.openFile',g:'view',l:'Open a theme file',d:'',ic:'M3 6h5l2 2h7v8H3z',run:()=>{xtThOpen();return true}});SCM.set('theme.openFile',SCA[SCA.length-1])}catch(e){}
try{if(UI.xtThCur&&Array.isArray(UI.xtThCur.colors&&UI.xtThCur.colors.tracks)&&(!UI.dawLook||UI.dawLook==='audiolab'))PAL.splice(0,PAL.length,...UI.xtThCur.colors.tracks)}catch(e){}
XT_HOOKS.themes={check:xtThCheck,look:xtThLook,apply:xtThApply,save:xtThSave,open:xtThOpen,file:xtThFile,list:xtThList};
