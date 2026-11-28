/* task OV5 (lane F, overlays, pick N1): one notification centre. notify({kind,text,action,keep,node,id,mute}) -> the card.
   kind: 'info' | 'done' | 'warn' | 'error' (the left edge colour); action: {label,run} (a button; the card stays until used or closed
   when keep:true); node: an element put inside the card (lane R: SG_HOOKS.card(job)); id: the same id again updates that card;
   mute: true shows "Do not show again" (kept in UI.ovMuted by id). At most LOOK.ov.cards on screen (the oldest goes to the log),
   the drain is LOOK.ov.ms.drain, paused while the pointer or the keyboard focus is on a card. Every notice goes to the log
   (the last 50, the bell chip opens it as a menu). toast(m) is notify({text:m}). */
const OVN={list:[],log:[],el:null,bell:null};
function ovnEl(){if(OVN.el)return OVN.el;const e=document.createElement('div');e.id='ovNt';e.setAttribute('role','status');e.setAttribute('aria-live','polite');document.body.appendChild(e);
  const b=document.createElement('button');b.type='button';b.id='ovNtBell';b.hidden=true;b.setAttribute('aria-label','Recent notifications');b.setAttribute('data-tip','Recent notifications|The last things AudioLab told you.');
  b.innerHTML='<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 14V9a5 5 0 0 1 10 0v5l1.5 2h-13zM8.5 17.5h3"/></svg><b></b>';
  b.addEventListener('click',()=>ovnLog());document.body.appendChild(b);OVN.el=e;OVN.bell=b;return e}
function ovnTime(t){const d=new Date(t);return String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')}
function ovnLog(){const b=OVN.bell,r=b.getBoundingClientRect(),z=ZOOM||1,L=OVN.log.slice(-12).reverse();
  const items=[{head:'Recent notifications'}].concat(L.length?L.map(o=>({label:o.text.slice(0,90),sub:ovnTime(o.t)})):[{label:'Nothing yet',dis:true}]);
  if(L.length)items.push('-',{label:'Clear the list',act:()=>{OVN.log.length=0;ovnBell()}});
  openMenu(r.left/z,Math.max(0,(r.top-8)/z-34*Math.min(items.length,14)),items)}
function ovnBell(){if(!OVN.bell)return;OVN.bell.hidden=!OVN.log.length;const n=OVN.bell.querySelector('b');if(n)n.textContent=OVN.log.length>9?'9+':String(OVN.log.length)}
function ovnDrop(c,toLog){const i=OVN.list.indexOf(c);if(i<0)return;OVN.list.splice(i,1);clearTimeout(c.tm);const el=c.el;c.el=null;
  if(el){el.classList.add('out');const ms=ovMs('out');if(ms>0)setTimeout(()=>el.remove(),ms);else el.remove()}}
function ovnArm(c){clearTimeout(c.tm);if(c.keep||c.hold)return;c.tm=setTimeout(()=>ovnDrop(c),ovLook().ms.drain)}
function notify(o){if(typeof o==='string')o={text:o};if(!o||!o.text&&!o.node)return null;
  try{if(o.id&&UI.ovMuted&&UI.ovMuted[o.id])return null}catch(e){}
  const root=ovnEl(),text=String(o.text||'');let c=o.id?OVN.list.find(x=>x.id===o.id):null;
  if(!c)c=OVN.list.find(x=>x.text===text&&!o.node&&!x.node);
  if(!c){c={id:o.id||null,text,keep:!!o.keep,hold:false,tm:0,el:document.createElement('div')};OVN.list.push(c);
    while(OVN.list.length>(ovLook().cards||3))ovnDrop(OVN.list[0]);root.appendChild(c.el)}
  c.text=text;c.keep=!!o.keep;const k=['info','done','warn','error'].includes(o.kind)?o.kind:'info',el=c.el;el.className='ovn '+k;el.setAttribute('role',k==='error'?'alert':'status');
  el.textContent='';const t=document.createElement('span');t.className='ovnT';t.textContent=text;el.appendChild(t);
  if(o.node&&o.node.nodeType===1)el.appendChild(o.node);
  const row=document.createElement('span');row.className='ovnA';
  if(o.action&&o.action.label){const a=document.createElement('button');a.type='button';a.textContent=o.action.label;a.addEventListener('click',()=>{ovnDrop(c);try{o.action.run&&o.action.run()}catch(e){}});row.appendChild(a)}
  if(o.mute&&o.id){const m=document.createElement('button');m.type='button';m.className='q';m.textContent='Do not show again';m.addEventListener('click',()=>{try{UI.ovMuted=UI.ovMuted||{};UI.ovMuted[o.id]=1;saveUI()}catch(e){}ovnDrop(c)});row.appendChild(m)}
  const x=document.createElement('button');x.type='button';x.className='x';x.setAttribute('aria-label','Dismiss');x.textContent='✕';x.addEventListener('click',()=>ovnDrop(c));row.appendChild(x);el.appendChild(row);
  el.onpointerenter=()=>{c.hold=true;clearTimeout(c.tm)};el.onpointerleave=()=>{c.hold=false;ovnArm(c)};
  el.onfocusin=el.onpointerenter;el.onfocusout=el.onpointerleave;
  if(text){OVN.log.push({t:Date.now(),text,kind:k});if(OVN.log.length>50)OVN.log.shift();ovnBell()}
  ovnArm(c);return c}
window.OV_HOOKS=window.OV_HOOKS||{};OV_HOOKS.notify=notify;OV_HOOKS.notifyLog=()=>{ovnEl();ovnLog()};
