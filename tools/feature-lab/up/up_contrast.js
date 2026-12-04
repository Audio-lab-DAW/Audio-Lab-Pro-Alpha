/* task UP: lists text under WCAG AA (4.5:1, 3:1 for large text) or cut off, inside the given selectors. [text, id/class, ratio, size, colour, bg, CLIP, x, y] */
(sel)=>{
 const P=s=>{const q=s.match(/color\(srgb ([^)]+)\)/);if(q){const a=q[1].split(/[ \/]+/).filter(Boolean).map(Number);return[a[0]*255,a[1]*255,a[2]*255,a.length>3?a[3]:1]}const m=s.match(/rgba?\(([^)]+)\)/);if(!m)return null;const a=m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);return[a[0],a[1],a[2],a.length>3?a[3]:1]};
 const L=c=>{const f=v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])};
 const mix=(top,bot)=>[0,1,2].map(i=>top[i]*top[3]+bot[i]*(1-top[3])).concat(1);
 const bgOf=e=>{const st=[];for(let n=e;n&&n.nodeType===1;n=n.parentElement){const cs=getComputedStyle(n);let c=P(cs.backgroundColor);if((!c||c[3]===0)&&cs.backgroundImage.includes('gradient'))c=P(cs.backgroundImage);if(c&&c[3]>0){st.push(c);if(c[3]>=.98)break}}let b=[18,18,20,1];if(document.body.classList.length&&getComputedStyle(document.body).backgroundColor)b=P(getComputedStyle(document.body).backgroundColor)||b;if(b[3]<1)b=[18,18,20,1];for(let i=st.length-1;i>=0;i--)b=mix(st[i],b);return b};
 const out=[];
 for(const root of document.querySelectorAll(sel))for(const e of root.querySelectorAll('*')){
  const t=[...e.childNodes].filter(n=>n.nodeType===3&&n.textContent.trim()).map(n=>n.textContent.trim()).join(' ');if(!t)continue;
  const r=e.getBoundingClientRect();if(!r.width||!r.height)continue;const cs=getComputedStyle(e);if(cs.visibility==='hidden')continue;
  let op=1;for(let n=e;n&&n.nodeType===1;n=n.parentElement)op*=+getComputedStyle(n).opacity;
  const fg=P(cs.color);const bg=bgOf(e);const f=mix([fg[0],fg[1],fg[2],fg[3]*op],bg);const l1=L(f),l2=L(bg);const cr=(Math.max(l1,l2)+.05)/(Math.min(l1,l2)+.05);
  const big=parseFloat(cs.fontSize)>=18.66||(parseFloat(cs.fontSize)>=14&&+cs.fontWeight>=700);
  const clip=(e.scrollWidth>e.clientWidth+1||e.scrollHeight>e.clientHeight+2)&&cs.overflow!=='visible';
  if(cr<(big?3:4.5)||clip)out.push([t.slice(0,28),e.id||e.className.baseVal||e.className,cr.toFixed(2),cs.fontSize,cs.color,'bg '+bg.map(Math.round).slice(0,3),clip?'CLIP':'',Math.round(r.left),Math.round(r.top)])}
 return out}
