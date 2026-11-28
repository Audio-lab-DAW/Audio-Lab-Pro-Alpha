/* ===== task TM1 (lane S): themes, the semantic tokens on top of LOOK, the eight theme files, tmApply, the Theme block in Settings =====
   docs/themes-build.md. The user's round 2 picks (28 Nov 2026, 18:31 Brussels): A1 B1 C2 D2 E2 G2 H1 J2, default A1; C2 made a little darker
   and more NASA in feel (C2N, tools/design-lab/tm/c2_nasa.py). TM_THEMES is written by tools/design-lab/tm/tm1_edit.py from
   tools/design-lab/tm/themes.json (the same values as themes/<id>.tokens.json), never typed by hand.
   How it works: tmApply(id) runs once per change: it writes the --tm-* variables on :root, the old variables (--bg --pn --pn2 --ln --ink --mut
   --blue --blf --gtr ...) for themes other than Orbit night, LOOK.tm and the LOOK fields the drawers read, TH (lanes, ruler, grid), clears the colour
   caches and asks for one redraw. Nothing runs per frame and draw() never reads UI.tmTheme. Themes never touch audio.
   Orbit night (A1) keeps today's surfaces and the hue sliders exactly; only A1's repairs apply (quiet and label greys, ruler numbers, filled buttons).
   Light themes (Chart paper, Patent drawing, Blueprint's whiteprint): until the lanes adopt the tokens (TM5's guide) most of the chrome draws
   light text with literal colours, so a light theme paints the arrangement (lanes, ruler, grid, sections, hints) and keeps the chrome in Orbit
   night's dark glass, the way the studio looks' light arrangements do (TH.under keeps the glass over the arrangement at least 90 % solid).
   The class tm-light on <html> and the --tm-* tokens are there for each lane to turn its own area light. */
const TM_THEMES=/*TM_THEMES*/{};
const TM_ORDER=['orbit','chart','space','chalk','blueprint','cutaway','rutherford','patent'];
const TMS={box:null,tok:null,own:false,sub:[],set:new Set(),mq:null,clamped:false,lk0:null};
const TM_SURF=['bg','chrome','ruler','lane0','lane1','laneSel','panel','panel2','strip','glass','tip'];
/* the in-page check (the round 2 rules without the glass and clip-title rules, which the gate measures): WCAG 2.2 and APCA 0.1.9, as
   tools/design-lab/th1/colour.py; [id, token(s), surfaces, kind, Lc, ratio] */
const TM_RULES=/*TM_RULES*/[];
function tmRGB(h){h=String(h).replace('#','');if(h.length===3)h=h.replace(/./g,c=>c+c);return[0,2,4].map(i=>parseInt(h.slice(i,i+2),16))}
function tmHex(a){return'#'+a.map(v=>Math.max(0,Math.min(255,Math.round(v))).toString(16).padStart(2,'0')).join('').toUpperCase()}
function tmMix(a,b,t){const A=tmRGB(a),B=tmRGB(b);return tmHex(A.map((v,i)=>v*t+B[i]*(1-t)))}
function tmLum(h){const l=v=>(v/=255)<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4),c=tmRGB(h);return .2126*l(c[0])+.7152*l(c[1])+.0722*l(c[2])}
function tmWcag(a,b){let x=tmLum(a),y=tmLum(b);if(x<y)[x,y]=[y,x];return(x+.05)/(y+.05)}
function tmApca(txt,bg){const Y=h=>{const c=tmRGB(h);return .2126729*Math.pow(c[0]/255,2.4)+.7151522*Math.pow(c[1]/255,2.4)+.072175*Math.pow(c[2]/255,2.4)};
  let t=Y(txt),b=Y(bg);const thr=.022,cl=1.414;if(t<=thr)t+=Math.pow(thr-t,cl);if(b<=thr)b+=Math.pow(thr-b,cl);if(Math.abs(b-t)<.0005)return 0;
  let s;if(b>t){s=(Math.pow(b,.56)-Math.pow(t,.57))*1.14;return(s<.1?0:s-.027)*100}s=(Math.pow(b,.65)-Math.pow(t,.62))*1.14;return(s>-.1?0:s+.027)*100}
/* every pair of a token set against the rules; returns {n, fails:[{rule,tok,surf,wc,lc}], rows} (under a millisecond) */
function tmContrast(t){const rows=[],fails=[];
  for(const[id,tk,surfs,kind,lc,wc]of TM_RULES){const toks=tk==='@pal'?t.pal.map((c,i)=>'pal'+i):Array.isArray(tk)?tk:[tk];
    for(const k of toks)for(const s of surfs){const bg=t[s];if(!bg)continue;let w,l=null;
      if(k==='@focus')w=Math.max(tmWcag(t.focusIn,bg),tmWcag(t.focusOut,bg));else{const fg=k.startsWith('pal')?t.pal[+k.slice(3)]:t[k];w=tmWcag(fg,bg);l=tmApca(fg,bg)}
      const ok=kind==='text'?Math.abs(l)>=lc&&w>=wc:kind==='spot'?Math.abs(l)>=lc:w>=3,r={rule:id,tok:k,surf:s,wc:+w.toFixed(2),lc:l==null?null:+l.toFixed(1),ok};rows.push(r);if(!ok)fails.push(r)}}
  return{n:rows.length,fails,rows}}
function tmSets(id){return(TM_THEMES[id]||TM_THEMES.orbit).sets}
function tmMode(id){const T=TM_THEMES[id]||TM_THEMES.orbit,s=T.sets;if(s.dark&&s.light&&UI.tmFollow!==false&&TMS.mq)return TMS.mq.matches?'dark':'light';return T.mode}
function tmTokens(id,mode){const S=tmSets(id)[mode||tmMode(id)]||tmSets(id)[(TM_THEMES[id]||TM_THEMES.orbit).mode];
  return Object.assign({id:TM_THEMES[id]?id:'orbit',ver:S.v,mode:S.mode,name:S.name,pal:S.pal.slice(),style:Object.assign({},S.style),icons:S.icons.slice(),glassFloor:S.floor},S.t)}
/* Adjust: the Background, Tint and Tint amount sliders move the chosen theme's surfaces (not Orbit night's: there they drive applyTheme as always);
   a value that would break a rule that passed is halved until it passes (TMS.clamped tells the Settings note) */
function tmAdjust(t){const bgD=((UI.bgL??40)-40)/100,tA=Math.max(0,((UI.tintA??25)-25)/75),hue=UI.tintH??215;TMS.clamped=false;if(!bgD&&!tA)return t;
  const base=tmContrast(t).fails.length,tint=tmHex(hsl2rgb(hue,60,t.mode==='light'?80:22).split(',').map(Number));
  for(let k=1;k>.01;k/=2){const u=Object.assign({},t);for(const s of TM_SURF){let c=u[s];if(tA)c=tmMix(tint,c,tA*.35*k);if(bgD)c=tmMix(bgD>0?'#FFFFFF':'#000000',c,Math.abs(bgD)*.5*k);u[s]=c}
    if(tmContrast(u).fails.length<=base){if(k<1)TMS.clamped=true;return u}}
  TMS.clamped=true;return t}
function tmLk0(){const L=lkT();if(!TMS.lk0)TMS.lk0={ink:L.ink,mut:L.mut,lab:L.lab,unit:L.unit,meas:L.meas,sel:L.sel,sel3:L.sel3,warn:L.warn,over:L.over,ok:L.ok,tick:L.tick,tickHi:L.tickHi};return TMS.lk0}
function tmProp(k,v){const R=document.documentElement.style;R.setProperty(k,v);TMS.set.add(k)}
/* the theme's paint, after applyTheme and the studio looks' thPaint (so a studio look other than AudioLab wins over a theme, as the studio looks own TH then) */
function tmPaint(){const id=TM_THEMES[UI.tmTheme]?UI.tmTheme:'orbit',own=id!=='orbit'&&(!UI.dawLook||UI.dawLook==='audiolab'),R=document.documentElement.style,H=document.documentElement;
  let t=tmTokens(id);if(own)t=tmAdjust(t);TMS.tok=t;TMS.own=own;
  for(const k of TMS.set)if(!/^--tm-/.test(k))R.removeProperty(k);TMS.set.clear();
  for(const k in t){const v=t[k];if(typeof v==='string'&&v[0]==='#')tmProp('--tm-'+k,v)}
  const F={mono:'"JetBrains Mono",ui-monospace,Menlo,monospace',plex:'"IBM Plex Mono","JetBrains Mono",ui-monospace,Menlo,monospace',ui:'Inter,system-ui,sans-serif',serif:'"Source Serif 4",Georgia,"Times New Roman",serif',italic:'"Source Serif 4",Georgia,serif'};
  tmProp('--tm-glassA',String(t.glassA));tmProp('--tm-glassFloor',String(t.glassFloor||0));tmProp('--tm-clipA',String(t.clipA));tmProp('--tm-grid',t.grid);tmProp('--tm-gridK',String(t.gridK));
  tmProp('--tm-edgeW',(t.style.edgeW||1)+'px');tmProp('--tm-fNum',F[t.style.fNum]||F.mono);tmProp('--tm-fTitle',F[t.style.fTitle]||F.ui);t.pal.forEach((c,i)=>tmProp('--tm-pal'+i,c));
  H.classList.toggle('tm-light',own&&t.mode==='light');H.classList.toggle('tm-caps',own&&!!t.style.caps);if(H.dataset.tm!==id)H.dataset.tm=id;
  const L=lkT(),k0=tmLk0(),r3=h=>tmRGB(h).join(',');
  /* A1's repairs apply in Orbit night too: quiet and label greys, ruler numbers, filled buttons (today's surfaces stay to the digit) */
  if(!own){const a=tmTokens('orbit');Object.assign(L,k0,{mut:a.mut,lab:a.lab});tmProp('--mut',a.mut);if(!UI.dawLook||UI.dawLook==='audiolab'){tmProp('--blf',a.accentFill);TH.rulerTxt=a.rulerTxt}}
  else{const dk=t.mode==='dark',a=tmTokens('orbit');
    if(!dk){Object.assign(L,k0,{mut:a.mut,lab:a.lab,sel:t.sel,sel3:r3(t.sel)});tmProp('--mut',a.mut);tmProp('--blf',a.accentFill);
      const g=v=>tmMix(tmHex(t.grid.split(',').map(Number)),t.lane0,Math.min(1,v*t.gridK));
      Object.assign(TH,{bg:t.bg,lane0:t.lane0,lane1:t.lane1,laneSel:t.laneSel,sep:t.line,g16:g(.30),g4:g(.18),g1:g(.09),ruler:t.ruler,rulerLine:tmMix(t.ink,t.ruler,.5),rulerTxt:t.rulerTxt,
        mapBg:tmMix('#000000',t.bg,.06),mapIn:t.bg,gr:t.grid,grk:t.gridK*1.6,hint:t.mut,secBg:t.lab,under:'rgba('+r3(a.panel)+',.84)'})}
    else{for(const[k,v]of[['--bg',t.bg],['--pn',t.panel],['--pn2',t.panel2],['--ln',t.line],['--ink',t.ink],['--mut',t.mut],['--blue',t.accent],['--bl3',r3(t.accent)],['--blf',t.accentFill],['--blu1',t.accentFill],['--blu2',tmMix('#000000',t.accentFill,.25)],
      ['--gtr',r3(t.glass)],['--gtr2',r3(t.panel)],['--sel',t.sel],['--sel3',r3(t.sel)],['--meas',t.unit],['--unit',t.unit],['--lim-warn',t.warn],['--lim-over',t.over]])tmProp(k,v);
    /* LOOK: the arrangement's selection takes the theme's; values drawn inside the device displays (dark wells in every theme) take the display tokens */
    Object.assign(L,k0,{ink:t.inkD,unit:t.unitD,meas:t.unitD,sel:t.sel,sel3:r3(t.sel),warn:t.warn,over:t.overD,ok:t.ok,mut:t.mut,lab:t.lab});
    const g=(a)=>tmMix(tmHex(t.grid.split(',').map(Number)),t.bg,Math.min(1,a*t.gridK));
    Object.assign(TH,{bg:t.bg,lane0:t.lane0,lane1:t.lane1,laneSel:t.laneSel,sep:t.line,g16:g(.30),g4:g(.18),g1:g(.09),ruler:t.ruler,rulerLine:tmMix(t.ink,t.ruler,.22),rulerTxt:t.rulerTxt,mapBg:tmMix('#000000',t.bg,.35),mapIn:t.bg,gr:t.grid,grk:t.gridK,hint:t.mut})}}
  L.tm=t;try{if(typeof INS==='object')INS._lk=null}catch(e){}
  tmGlass();try{thGlass()}catch(e){}try{THMX.clear()}catch(e){}try{CLC.clear()}catch(e){}try{if(typeof UV_HOOKS==='object'&&UV_HOOKS.flush)UV_HOOKS.flush()}catch(e){}
  dirty=true;for(const f of TMS.sub)try{f(t)}catch(e){console.error('AudioLab theme subscriber',e)}}
/* the glass engine draws all glass; a theme only keeps its tint at or above the measured floor (never backdrop-filter) */
function tmGlass(){if(!TMS.own||!TMS.tok)return;const R=document.documentElement.style,g=parseFloat(R.getPropertyValue('--ga')),f=TMS.tok.glassFloor||0;if(f&&!(g>=f))R.setProperty('--ga',f.toFixed(3))}
{const _tmAT=applyTheme;applyTheme=function(){const r=_tmAT.apply(this,arguments);try{tmPaint()}catch(e){console.error('AudioLab theme (TM)',e)}return r}}
{const _tmTr=applyTrans;applyTrans=function(){const r=_tmTr.apply(this,arguments);try{tmGlass()}catch(e){}return r}}
/* live switching: no reload; the theme is an app setting (UI.tmTheme), not part of the project */
function tmApply(id,o){o=o||{};if(!TM_THEMES[id])id='orbit';const was=UI.tmTheme||'orbit';UI.tmTheme=id;
  if(id!=='orbit'&&UI.dawLook&&UI.dawLook!=='audiolab'){try{thPick('audiolab')}catch(e){}}
  applyTheme();try{applyTrans()}catch(e){}if(!o.quiet)saveUI();tmSync();
  if(id!==was){try{if(typeof TM_HOOKS.iconFor==='function')TM_HOOKS.iconFor(id)}catch(e){}}
  return TMS.tok}
const TM_HOOKS=window.TM_HOOKS=window.TM_HOOKS||{};
Object.assign(TM_HOOKS,{
  /* lanes subscribe instead of polling: fn(tokens) runs after every theme change (once, never per frame); returns an unsubscribe function */
  applied(fn){TMS.sub.push(fn);return()=>{const i=TMS.sub.indexOf(fn);if(i>=0)TMS.sub.splice(i,1)}},
  tokens:()=>TMS.tok,mode:()=>TMS.tok?TMS.tok.mode:'dark',id:()=>TMS.tok?TMS.tok.id:'orbit',own:()=>TMS.own,list:()=>TM_ORDER.map(k=>({id:k,name:TM_THEMES[k].name,modes:Object.keys(TM_THEMES[k].sets)})),
  apply:tmApply,contrast:tmContrast,tokensOf:tmTokens,
  /* TM3 fills this: the icon picker's link (Icon follows theme) */
  iconFor:null});
/* ---- the Theme block in Settings (Appearance, above the studio looks), registered in lane B's table ---- */
const TM_ROWS=[
 {"id":"theme","l":"Theme","pg":"appearance","b":"Theme","sc":"app","k":"UI.tmTheme","c":"#tmCards","t":"cards","d":"orbit","h":"The colours of the whole app: Orbit night is the classic look. Every theme passes the same readability rules; device displays stay dark wells in every theme.","w":"theme colour color scheme dark light orbit chart paper space race nasa chalkboard blueprint cutaway rutherford patent look appearance"},
 {"id":"themeFollow","l":"Follow system appearance","pg":"appearance","b":"Theme","sc":"app","k":"UI.tmFollow","c":"#tmFollow","t":"check","d":true,"h":"For themes with a light and a dark half (Blueprint, Patent drawing): switch with the computer's light or dark setting.","w":"follow system appearance dark light mode automatic night day"},
 {"id":"iconFollow","l":"Icon follows theme","pg":"appearance","b":"Theme","sc":"app","k":"UI.tmIcon","c":"#tmIcon","t":"check","d":true,"h":"Choosing a theme also sets the app icon to the theme's own. Picking an icon by hand turns this off.","w":"icon app icon follows theme dock"}];
try{for(const r of TM_ROWS)if(!STX.has(r.id)){STT.push(r);STX.set(r.id,r)}}catch(e){}
try{Object.assign(XT_SET_NS,{theme:'appearance.theme',themeFollow:'appearance.themeFollow',iconFollow:'appearance.iconFollow'})}catch(e){}
/* the card picture: the theme in six strokes, as the round 2 page's Settings-row thumbnail (tools/design-lab/th2/page.src.html), drawn once per change */
function tmThumb(cv,t){const P=t.pal,S=t.style,x=cv.getContext('2d'),s=cv.width/168,isL=t.mode==='light',rr=(X,Y,w,h,r)=>{x.beginPath();x.roundRect?x.roundRect(X,Y,w,h,r):x.rect(X,Y,w,h)},
  ra=(h,a)=>'rgba('+tmRGB(h).join(',')+','+a+')',shade=(c,k)=>tmMix('#000000',c,k);x.setTransform(s,0,0,s,0,0);
 x.fillStyle=t.bg;x.fillRect(0,0,168,96);x.fillStyle=t.chrome;x.fillRect(0,0,168,10);
 for(let i=0;i<3;i++){x.fillStyle=i===1?t.accentFill:ra(t.lab,.55);rr(134+i*10,3,7,4,2);x.fill()}
 x.fillStyle=t.ink;x.fillRect(6,4,22,2);x.fillStyle=t.ruler;x.fillRect(0,10,168,6);
 for(let i=0;i<4;i++){const Y=16+i*13,lane=i===1?t.laneSel:i%2?t.lane1:t.lane0;x.fillStyle=lane;x.fillRect(30,Y,138,13);x.fillStyle=t.panel;x.fillRect(0,Y,30,13);x.fillStyle=P[[0,1,3,6][i]];x.fillRect(0,Y+1,2,11);
  x.fillStyle=i===1?t.ink:t.lab;x.fillRect(5,Y+4,14,1.6);x.fillStyle=t.mut;x.fillRect(5,Y+8,8,1.2);x.fillStyle=t.line;x.fillRect(0,Y+12.5,168,.5)}
 for(let b=0;b<=12;b++){x.fillStyle=`rgba(${t.grid},${Math.min(1,(b%4===0?.32:.12*S.gridMinor)*t.gridK)})`;x.fillRect(30+b*11.5,16,.5,52)}
 [[0,0,3],[0,4,3],[0,8,4],[1,1,5],[1,7,4],[2,2,2],[2,5,3],[2,9,3],[3,0,4],[3,6,5]].forEach(([i,a,w],n)=>{const c=P[[0,1,3,6][i]],lane=i===1?t.laneSel:i%2?t.lane1:t.lane0,X=30+a*11.5+.5,Y=16+i*13+1.5,ww=w*11.5-1.5;
  x.fillStyle=tmMix(c,lane,t.clipA);rr(X,Y,ww,10,1.5);x.fill();x.strokeStyle=c;x.lineWidth=Math.max(.7,S.edgeW*.6);x.stroke();
  x.fillStyle=t.clipA>=.6?'rgba(255,255,255,.6)':isL?c:shade(c,.3);for(let k=2;k<ww-2;k+=1.6){const a2=1+2.6*Math.abs(Math.sin(k*.5+n));x.fillRect(X+k,Y+5-a2/2,.7,a2)}
  if(n===6){x.strokeStyle=t.sel;x.lineWidth=1.3;rr(X-.5,Y-.5,ww+1,11,2);x.stroke()}});
 x.fillStyle=t.ph;x.fillRect(112,10,.9,58);x.fillStyle=t.panel;x.fillRect(0,69,168,27);x.fillStyle=t.line;x.fillRect(0,68.5,168,.5);
 x.fillStyle=t.display;rr(6,73,58,19,2.5);x.fill();x.strokeStyle=t.accentD;x.lineWidth=1.2;x.beginPath();for(let k=0;k<=54;k+=2){const y=83-5*Math.exp(-(((k-16)/8)**2))+4*Math.exp(-(((k-38)/9)**2));k?x.lineTo(8+k,y):x.moveTo(8+k,y)}x.stroke();
 x.fillStyle=t.selD;x.beginPath();x.arc(24,78,1.6,0,6.3);x.fill();
 [0,1].forEach(k=>{x.fillStyle=t.display;x.fillRect(68+k*5,73,4,19);const g=x.createLinearGradient(0,92,0,73);g.addColorStop(0,t.m0);g.addColorStop(.5,t.m1);g.addColorStop(.8,t.m2);g.addColorStop(1,t.m3);x.fillStyle=g;x.fillRect(69+k*5,k?78:75,2,k?13:16)});
 x.lineCap='round';x.lineWidth=1.8;x.strokeStyle=tmMix(t.ink,t.panel,.22);x.beginPath();x.arc(90,82.5,6,Math.PI*.75,Math.PI*2.25);x.stroke();x.strokeStyle=t.accent;x.beginPath();x.arc(90,82.5,6,Math.PI*.75,Math.PI*1.7);x.stroke();x.lineCap='butt';
 x.fillStyle=t.ink;x.font='600 9px Inter,system-ui,sans-serif';x.textBaseline='middle';x.textAlign='left';x.fillText('Aa',103,79);x.fillStyle=t.unit;x.font='600 6.5px Inter,system-ui,sans-serif';x.fillText('dB',117,79.5);x.fillStyle=t.mut;x.fillRect(103,87,22,1.4);
 x.fillStyle=t.accentFill;rr(134,75,28,9,2.5);x.fill();x.fillStyle=t.onAccent;x.fillRect(141,79,14,1.4);x.fillStyle=t.rec;x.beginPath();x.arc(138,89.5,2.2,0,6.3);x.fill();x.fillStyle=t.okS;x.beginPath();x.moveTo(145,87);x.lineTo(149.5,89.5);x.lineTo(145,92);x.fill()}
function tmBox(){let b=TMS.box;if(b)return b;
  b=TMS.box=document.createElement('div');b.className='sbox tmbox';b.id='tmBox';
  b.innerHTML='<h4>Theme</h4><div id="tmCards" class="tmcards" role="radiogroup" aria-label="Theme">'+TM_ORDER.map(k=>{const T=TM_THEMES[k],two=Object.keys(T.sets).length>1;
    return`<button type="button" class="tmcard" data-tm="${k}" data-al="settings.theme.card" role="radio" aria-pressed="false" title="${T.name}${two?': light and dark halves':''}"><canvas width="336" height="192" aria-hidden="true"></canvas><span class="tmcap"><b>${T.name}</b><small>${two?'dark · light':T.mode}</small></span></button>`}).join('')+'</div>'+
    '<label class="chk" title="For themes with a light and a dark half: switch with the computer\'s light or dark setting"><input type="checkbox" id="tmFollow" data-al="settings.theme.follow"> Follow system appearance <small id="tmFollowN" class="tmnote"></small></label>'+
    '<label class="chk" title="Choosing a theme also sets the app icon to the theme\'s own; picking an icon by hand turns this off"><input type="checkbox" id="tmIcon" data-al="settings.theme.icon"> Icon follows theme <small id="tmIconN" class="tmnote"></small></label>'+
    '<p class="hint" id="tmAdj">Adjust: the Background, Tint and Tint amount sliders below shift the chosen theme; a value that would make text hard to read is held back.</p>';
  b.querySelector('#tmCards').onclick=e=>{const c=e.target.closest('[data-tm]');if(c)tmApply(c.dataset.tm)};
  b.querySelector('#tmFollow').onchange=e=>{UI.tmFollow=e.target.checked;saveUI();tmApply(UI.tmTheme||'orbit')};
  b.querySelector('#tmIcon').onchange=e=>{UI.tmIcon=e.target.checked;saveUI();tmSync();try{if(UI.tmIcon&&typeof TM_HOOKS.iconFor==='function')TM_HOOKS.iconFor(UI.tmTheme||'orbit')}catch(err){}};
  tmPlace();return b}
/* lane B's Appearance page is built by ST5.build (it moves the Colours page into it); the Theme block then goes to the top of that page */
function tmPlace(last){const b=TMS.box,app=document.querySelector('#setBody section[data-page="appearance"]');if(!b)return;if(app){if(app.firstElementChild!==b)app.prepend(b);return}
  const co=document.querySelector('#setBody section[data-page="colors"]');if(last&&co&&!b.isConnected)co.appendChild(b)}
function tmSync(){const b=tmBox();if(!b)return;tmPlace();const id=TM_THEMES[UI.tmTheme]?UI.tmTheme:'orbit',two=Object.keys(TM_THEMES[id].sets).length>1;
  for(const c of b.querySelectorAll('[data-tm]')){const on=c.dataset.tm===id;c.classList.toggle('on',on);c.setAttribute('aria-pressed',String(on));
    const k=c.dataset.tm+'|'+(on&&TMS.tok?TMS.tok.mode:'');if(c._tmk!==k){c._tmk=k;try{tmThumb(c.querySelector('canvas'),on&&TMS.tok&&!TMS.clamped?tmTokens(c.dataset.tm,TMS.tok.mode):tmTokens(c.dataset.tm,TM_THEMES[c.dataset.tm].mode))}catch(e){}}}
  const f=b.querySelector('#tmFollow'),fi=b.querySelector('#tmIcon');f.checked=UI.tmFollow!==false;f.disabled=!two;b.querySelector('#tmFollowN').textContent=two?'':'(Blueprint and Patent drawing have both halves)';
  fi.checked=UI.tmIcon!==false;fi.disabled=typeof TM_HOOKS.iconFor!=='function';b.querySelector('#tmIconN').textContent=fi.disabled?'(comes in the next themes step)':'';
  const a=b.querySelector('#tmAdj');a.classList.toggle('tmwarn',!!TMS.clamped);a.textContent=id==='orbit'?'Adjust: the Background, Tint and Tint amount sliders below change Orbit night as always.':TMS.clamped?'Adjust: held back so text stays readable in this theme.':'Adjust: the Background, Tint and Tint amount sliders below shift the chosen theme; a value that would make text hard to read is held back.'}
{const _tmOS=openSettings;openSettings=function(){const r=_tmOS.apply(this,arguments);try{tmSync()}catch(e){}return r}}
/* a studio look other than AudioLab sets the theme back to Orbit night (the studio looks own the arrangement's colours) */
{const d=document.getElementById('dawPres');if(d)d.addEventListener('click',()=>setTimeout(()=>{if(UI.dawLook&&UI.dawLook!=='audiolab'&&UI.tmTheme&&UI.tmTheme!=='orbit'){UI.tmTheme='orbit';saveUI();applyTheme();tmSync()}},0))}
/* Follow system appearance: one listener, only acts for themes with both halves */
try{TMS.mq=matchMedia('(prefers-color-scheme: dark)');TMS.mq.addEventListener('change',()=>{const id=UI.tmTheme||'orbit';if(UI.tmFollow!==false&&Object.keys(tmSets(id)).length>1)tmApply(id,{quiet:true})})}catch(e){}
/* commands (docs/commands.md) */
function tmNext(){const i=TM_ORDER.indexOf(UI.tmTheme||'orbit'),id=TM_ORDER[(i+1)%TM_ORDER.length];tmApply(id);try{toast('Theme: '+TM_THEMES[id].name)}catch(e){}}
function tmPickOpen(){openSettings('appearance');setTimeout(()=>{const b=tmBox();if(b){tmPlace();b.scrollIntoView({block:'nearest'})}},60)}
try{XT_CMD_EXTRA.push({id:'view.themeNext',g:'view',l:'Next theme',run:tmNext},{id:'view.themePick',g:'view',l:'Choose a theme…',run:tmPickOpen});XT_CMD.map=null}catch(e){}
/* start-up: once, before the first frame, so there is no flash of the old colours */
try{tmBox();applyTheme();tmSync()}catch(e){console.error('AudioLab theme (TM) start',e)}
setTimeout(()=>{try{tmPlace(1);tmSync()}catch(e){}},1700);
/* ===================== end of task TM1 (lane S) ===================== */
