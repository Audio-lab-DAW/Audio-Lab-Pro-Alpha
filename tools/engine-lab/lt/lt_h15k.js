/* task LT H15 K (lane J): the long frames after a click on the arrangement. Choosing another track rebuilds the device panel,
   and duFit (lane I's knob fit) measured and wrote each device in turn, twice per device (duDev, then dsDev): about ten forced
   style and layout passes a click. Its result depends only on the device's own markup and the window, so it is kept per
   signature: a device built the same way again gets the same writes without measuring. Every new result is checked once more
   in idle time (the real fit runs then and corrects the cache if anything differed), so the look stays exactly what duFit makes.
   Switch: UI.ltH15={du:false}. Counts: LTDU (hit, miss, chk, diff). */
const LTDU={m:new Map(),hit:0,miss:0,chk:0,diff:0,q:[],busy:false};
function ltDuOn(){const o=typeof UI!=='undefined'&&UI.ltH15;return!(o&&o.du===false)}
function ltDuHash(s){let h=2166136261>>>0;for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)}return(h>>>0).toString(36)+':'+s.length}
function ltDuKey(D,S){const f=document.getElementById('fxin'),p=f&&f.parentElement;
  return D.className+'|'+ltDuHash(S.outerHTML)+'|'+innerWidth+'x'+innerHeight+'|'+(typeof ZOOM!=='undefined'?ZOOM:1)+'|'+devicePixelRatio+'|'+document.body.className+'|'+document.documentElement.style.cssText.length+'|'+(f?f.style.cssText:'')+'|'+(p?p.className+p.style.cssText:'')}
function ltDuParts(D){const S=D.querySelector(':scope>.devb>.dfs'),dfc=S&&S.querySelector(':scope>.dfc');if(!dfc)return null;
  return{S,tb:S.querySelector(':scope>.ndtb'),kn:dfc.querySelector('.pgrid>.pg-kn'),hb:dfc.querySelector('.pgrid>.pg-hb')}}
function ltDuRead(P){const o={mw:P.S.style.minWidth};if(P.hb){o.duc=P.hb.classList.contains('duc');o.du2=P.hb.classList.contains('du2');o.hr=P.hb.style.gridTemplateRows}
  if(P.kn){o.kr=P.kn.style.gridTemplateRows;o.kf=P.kn.style.gridAutoFlow;o.kc=P.kn.style.gridTemplateColumns}return o}
function ltDuPut(P,o){if(P.S.style.minWidth!==o.mw)P.S.style.minWidth=o.mw;
  if(P.hb){P.hb.classList.toggle('duc',!!o.duc);P.hb.classList.toggle('du2',!!o.du2);if(P.hb.style.gridTemplateRows!==(o.hr||''))P.hb.style.gridTemplateRows=o.hr||''}
  if(P.kn){if(P.kn.style.gridTemplateRows!==o.kr)P.kn.style.gridTemplateRows=o.kr;if(P.kn.style.gridAutoFlow!==o.kf)P.kn.style.gridAutoFlow=o.kf;if(P.kn.style.gridTemplateColumns!==o.kc)P.kn.style.gridTemplateColumns=o.kc}}
function ltDuSame(a,b){return JSON.stringify(a)===JSON.stringify(b)}
/* idle check: the real fit runs on the device as it is now; when its result differs, the page keeps the real one and the cache learns it */
function ltDuIdle(){if(LTDU.busy||!LTDU.q.length)return;LTDU.busy=true;const go=dl=>{LTDU.busy=false;
    while(LTDU.q.length){const it=LTDU.q.shift();const D=it.D;if(!D.isConnected||D.classList.contains('dushut')||D._ltDuK!==it.k)continue;const P=ltDuParts(D);if(!P)continue;
      const e=LTDU.m.get(it.k);if(!e)continue;const before=ltDuRead(P);try{LTDU.orig(D)}catch(er){continue}const real=ltDuRead(P);LTDU.chk++;e.ok++;
      if(!ltDuSame(real,e.o)){LTDU.diff++;e.o=real;e.ok=0}else if(!ltDuSame(real,before))ltDuPut(P,before);
      if(dl&&dl.timeRemaining&&dl.timeRemaining()<4)break}
    if(LTDU.q.length)ltDuIdle()};
  if(window.requestIdleCallback)requestIdleCallback(go,{timeout:800});else setTimeout(()=>go(null),200)}
LTDU.orig=duFit;
duFit=function(D){if(!ltDuOn()||!D||D.classList.contains('dushut'))return LTDU.orig.apply(this,arguments);
  const P=ltDuParts(D);if(!P)return LTDU.orig.apply(this,arguments);
  /* the signature is taken before duFit's own writes of this call (minWidth is reset first, as duFit does) */
  if(!D.classList.contains('pbx'))P.S.style.minWidth='';
  const k=ltDuKey(D,P.S),e=LTDU.m.get(k);D._ltDuK=k;
  if(e){LTDU.hit++;ltDuPut(P,e.o);if(e.ok<2){LTDU.q.push({D,k});ltDuIdle()}return}
  LTDU.miss++;const r=LTDU.orig.apply(this,arguments);
  if(LTDU.m.size>400)LTDU.m.delete(LTDU.m.keys().next().value);
  LTDU.m.set(k,{o:ltDuRead(P),ok:0});return r};
/* ===== end of lane J H15 K ===== */
