/* ---- task TM4 (lane S): the Settings gear and the theme's small marks. Drawn from the tokens, the same gear shape everywhere; lane F places TM_HOOKS.mark(name) in its menu and palette rows ---- */
const TM_GEAR='M10 7a3 3 0 1 0 0 6 3 3 0 0 0 0-6zM10 2v2M10 16v2M2 10h2M16 10h2M4.2 4.2l1.4 1.4M14.4 14.4l1.4 1.4M15.8 4.2l-1.4 1.4M5.6 14.4l-1.4 1.4';
/* mark: [colour tokens in order of preference, surfaces it must reach 3:1 on] */
const TM_MARKS={gear:[['accent','lab','ink'],['panel','panel2','strip']],focus:[['focusIn','focusOut'],['panel','panel2','strip','lane0']],corner:[['sel','accent','ink'],['lane0','lane1','laneSel']],
  toggle:[['accent','lab','ink'],['panel','panel2','strip']],check:[['ok','accent','ink'],['panel','panel2','strip']],cap:[['ph','accent','ink'],['ruler','lane0']]};
function tmMarkInfo(name,t){t=t||TMS.tok||tmTokens('orbit');const M=TM_MARKS[name];if(!M)return null;let best=null;
  for(const k of M[0]){const c=t[k];if(!c||c[0]!=='#')continue;const r=Math.min(...M[1].map(s=>tmWcag(c,t[s])));if(!best||r>best.ratio)best={tok:k,color:c,ratio:+r.toFixed(2)};if(r>=3)return{tok:k,color:c,ratio:+r.toFixed(2)}}
  return best}
function tmMark(name,o){o=o||{};const t=o.tokens||TMS.tok||tmTokens('orbit'),i=tmMarkInfo(name,t);if(!i)return'';const w=Math.max(1.4,(t.style.edgeW||1)*1.5),s=o.size||20,c=i.color,
  a='xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" width="'+s+'" height="'+s+'" class="tmmk tmmk-'+name+'" data-tm-mark="'+name+'" aria-hidden="true"',st='fill="none" stroke="'+c+'" stroke-width="'+w+'" stroke-linecap="round" stroke-linejoin="round"';
  if(name==='gear')return'<svg '+a+'><path d="'+TM_GEAR+'" '+st+'/></svg>';
  if(name==='focus')return'<svg '+a+'><rect x="2" y="5" width="16" height="10" rx="2.5" fill="none" stroke="'+t.focusOut+'" stroke-width="'+(w+1.6)+'"/><rect x="2" y="5" width="16" height="10" rx="2.5" fill="none" stroke="'+t.focusIn+'" stroke-width="'+w+'"/></svg>';
  if(name==='corner')return'<svg '+a+'><path d="M3 3h6M3 3v6M17 3h-6M17 3v6M3 17h6M3 17v-6M17 17h-6M17 17v-6" '+st+'/></svg>';
  if(name==='toggle')return'<svg '+a+'><rect x="2" y="6" width="16" height="8" rx="4" '+st+'/><circle cx="14" cy="10" r="2.2" fill="'+c+'"/></svg>';
  if(name==='check')return'<svg '+a+'><path d="M4 10.5l4 4 8-9" '+st+'/></svg>';
  if(name==='cap')return'<svg '+a+'><path d="M4 3h12v6l-6 8-6-8z" fill="'+c+'" stroke="'+c+'" stroke-width="'+(w*.5)+'" stroke-linejoin="round"/></svg>';
  return''}
/* the Settings window's title strip carries the gear; it is redrawn once per theme change */
function tmMarkStrip(){try{const b=document.querySelector('#set .sh>b');if(!b)return;let g=b.querySelector('.tmgear');if(!g){g=document.createElement('span');g.className='tmgear';g.style.cssText='display:inline-flex;vertical-align:-4px;margin-right:7px';b.insertBefore(g,b.firstChild)}g.innerHTML=tmMark('gear',{size:18})}catch(e){}}
Object.assign(TM_HOOKS,{mark:tmMark,markInfo:tmMarkInfo,marks:()=>Object.keys(TM_MARKS)});
TMS.sub.push(tmMarkStrip);try{if(TMS.tok)tmMarkStrip()}catch(e){}
