/* ---- task TM3 (lane S): the app icon follows the theme. Uses lane A's APIC_HOOKS (pick, list, current, picked); never edits the picker ---- */
function tmIconFor(id){if(UI.tmIcon===false)return Promise.resolve(null);const T=TM_THEMES[id]||TM_THEMES.orbit,S=T.sets[tmMode(id)]||T.sets[T.mode];
  return APIC_HOOKS.list().then(ids=>{const want=(S.icons||[]).find(i=>ids.includes(i));
    if(!want){if(ids.length)console.log('tm: the icon picker has none of '+(S.icons||[]).join(', ')+' for '+id);return null}
    TMS.iconWant=want;if(APIC_HOOKS.current()===want)return want;return APIC_HOOKS.pick(want,'theme').then(()=>want)}).catch(()=>null)}
TM_HOOKS.iconFor=tmIconFor;
APIC_HOOKS.picked.push((id,by)=>{if(by==='hand'&&UI.tmIcon!==false){UI.tmIcon=false;saveUI();try{tmSync()}catch(e){}}});
try{tmSync()}catch(e){}
