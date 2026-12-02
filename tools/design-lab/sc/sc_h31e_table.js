/* task SC H31 e: contrast table of the Fortuan splash and the icon tile for the ten colour sets. node tools/design-lab/sc/sc_h31e_table.js */
const fs=require('fs'),src=fs.readFileSync(__dirname+'/../../../index.html','utf8');
const m=src.match(/const TM_THEMES=(\{.*?\});\n/s);const TH=JSON.parse(m[1]);
const hx=h=>{h=h.replace('#','');return[0,2,4].map(i=>parseInt(h.substr(i,2),16))};
const mix=(a,b,t)=>hx(a).map((v,i)=>Math.round(v*t+hx(b)[i]*(1-t)));
const hex=a=>'#'+a.map(v=>v.toString(16).padStart(2,'0')).join('');
const L=a=>{const c=(Array.isArray(a)?a:hx(a)).map(v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*c[0]+.7152*c[1]+.0722*c[2]};
const cr=(a,b)=>{const x=L(a),y=L(b);return(Math.max(x,y)+.05)/(Math.min(x,y)+.05)};
const sat=h=>{const c=hx(h),M=Math.max(...c),n=Math.min(...c);return M?(M-n)/M:0};
let o='| Theme set | Splash ground | ink / ground | sel / ground | accent / ground | unit / ground | Icon tile | ink / tile | sel / tile | accent / tile |\n|---|---|---|---|---|---|---|---|---|---|\n',bad=[];
for(const k in TH)for(const s in TH[k].sets){const t=TH[k].sets[s].t,bg=t.bg;
 let tile=bg,note='';if(L(bg)<.01){const tint=sat(t.accent)>.25?t.accent:t.sel;tile=hex(mix(tint,bg,.28));note=' (lifted)'}
 const r=[cr(t.ink,bg),cr(t.sel,bg),cr(t.accent,bg),cr(t.unit,bg),cr(t.ink,tile),cr(t.sel,tile),cr(t.accent,tile)];
 r.forEach((v,i)=>{if(v<3&&i!==3)bad.push(k+'/'+s+' #'+i+' '+v.toFixed(2))});
 o+='| '+TH[k].name+' ('+s+') | '+bg+' | '+r.slice(0,4).map(v=>v.toFixed(1)).join(' | ')+' | '+tile+note+' | '+r.slice(4).map(v=>v.toFixed(1)).join(' | ')+' |\n'}
console.log(o);console.error('below 3:1:',bad.join('; ')||'none');
