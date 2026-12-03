/* task PF (H37) P4: the undo history and the Time Machine's versions saved in the song file (spec sections 6 and 8, Opus review 8).
   history/index.json holds the nodes (a tree: each node has a parent and a root of piece hashes), the undo path (oldest to the saved state),
   the redo path and, per piece, the recordings it uses. Pieces are the same obj/<hash> parts as the song: a version that changed one track adds one piece.
   Each undo step is split and hashed once, in a worker (PF_H.rc caches step -> root), so a Save only works on the steps added since the last one.
   Undone steps thrown away by a new edit (a fork) are kept by PF_HOOKS.forkOnPush and saved as a branch. On open the nodes go into the
   Time Machine (records only: the pieces stay in the file, tmLoad reads them through PF_HOOKS.objFromFile) and Undo / Redo are rebuilt. */
const PF_HOOKS={};window.PF_HOOKS=PF_HOOKS;
const PF_H={rc:new Map(),txt:new Map(),pa:new Map(),grave:new Map(),files:new Map(),w:null,wok:null,n:0,cb:new Map(),last:null,
 kinds:['save','auto','named','daily','before','open','undo','branch'],lab:{save:'Saved',undo:'Undo step',branch:'Undone steps (a branch)',open:'Song opened',before:'Before going back'}};
/* one undo step -> its root (runs in the worker and, as a fallback, on the page: the same code) */
async function pfHOne(s,seen){const i=s.indexOf('|'),at=s[0]==='@',body=at?s.slice(i+1):s,t=at?+s.slice(1,i):0,S0=JSON.parse(body);if(!S0||!Array.isArray(S0.tracks))throw new Error('not a song');
 const P=tmPieces(S0),strs=[P.meta,...P.tr],hs=await Promise.all(strs.map(tmHash)),nw=[];for(let k=0;k<hs.length;k++)if(!seen.has(hs[k])){seen.add(hs[k]);nw.push([hs[k],strs[k]])}
 let cl=0,no=0;for(const x of S0.tracks){const c=(x&&x.clips)||[];cl+=c.length;for(const q of c)no+=q&&q.notes?q.notes.length:0}
 return{t,root:{m:hs[0],t:hs.slice(1)},st:{tr:S0.tracks.length,cl,no,bpm:S0.bpm},nw}}
function pfHWorker(){if(PF_H.wok!==null)return PF_H.wok;try{const src='const window=self;'+tmHash.toString()+';'+tmPieces.toString()+';'+pfHOne.toString()+
  ';const seen=new Set();onmessage=async e=>{const m=e.data;if(m.op==="forget"){for(const h of m.h)seen.delete(h);return}try{postMessage({id:m.id,ok:1,r:m.op==="probe"?await tmHash(m.s):await pfHOne(m.s,seen)})}catch(x){postMessage({id:m.id,ok:0,err:String(x&&x.message||x)})}}';
  const w=new Worker(URL.createObjectURL(new Blob([src],{type:'text/javascript'})));w.onmessage=e=>{const c=PF_H.cb.get(e.data.id);if(!c)return;PF_H.cb.delete(e.data.id);e.data.ok?c.res(e.data.r):c.rej(new Error(e.data.err))};
  w.onerror=e=>{try{e.preventDefault()}catch(_){}PF_H.wok=Promise.resolve(false);for(const c of PF_H.cb.values())c.rej(new Error('the history worker stopped'));PF_H.cb.clear()};PF_H.w=w;
  /* the worker must hash exactly as the page does, or its pieces would not match the song's own */
  PF_H.wok=Promise.all([pfHPost('probe','fortuan 4:2:1'),tmHash('fortuan 4:2:1')]).then(([a,b])=>{if(a===b)return true;w.terminate();return false},()=>false)}catch(e){PF_H.wok=Promise.resolve(false)}return PF_H.wok}
function pfHPost(op,s){return new Promise((res,rej)=>{const id=++PF_H.n;PF_H.cb.set(id,{res,rej});PF_H.w.postMessage({op,s,id})})}
const pfHSeenPage={has:h=>PF_H.txt.has(h),add(){}};
async function pfHRun(s){if(await pfHWorker()){try{return await pfHPost('step',s)}catch(e){}}return pfHOne(s,pfHSeenPage)}
const pfHBufs=str=>{const ids=new Set(),re=/"buf":"([^"\\]{1,160})"/g;let m;while((m=re.exec(str)))ids.add(m[1]);return[...ids]};
/* roots of many steps; each step string is worked on once per session (the cache is dropped when the step leaves every undo list) */
async function pfHRoots(strs){const out=new Map();for(const s of strs){if(typeof s!=='string'||out.has(s))continue;let x=PF_H.rc.get(s);
  if(!x){try{x=await pfHRun(s)}catch(e){continue}for(const[h,str] of x.nw){PF_H.txt.set(h,str);const a=pfHBufs(str);if(a.length)PF_H.pa.set(h,a)}x={t:x.t,root:x.root,st:x.st};PF_H.rc.set(s,x)}out.set(s,x)}return out}
function pfHLive(){const L=new Set(),addA=a=>{if(a)for(const s of a)if(typeof s==='string')L.add(s)};addA(UNDO);addA(REDO);for(const p of PJ.list){addA(p.undo);addA(p.redo)}
 for(const G of PF_H.grave.values())for(const g of G){L.add(g.base);addA(g.steps)}return L}
/* drop cached steps no undo list holds any more, and the piece texts only they used */
function pfHTidy(){const L=pfHLive(),used=new Set();for(const s of [...PF_H.rc.keys()])if(!L.has(s))PF_H.rc.delete(s);for(const x of PF_H.rc.values()){used.add(x.root.m);for(const h of x.root.t)used.add(h)}
 const gone=[];for(const h of [...PF_H.txt.keys()])if(!used.has(h)){PF_H.txt.delete(h);PF_H.pa.delete(h);gone.push(h)}if(gone.length&&PF_H.w)try{PF_H.w.postMessage({op:'forget',h:gone,id:0})}catch(e){}}
/* the fork hook: a new edit after some undos would throw the redo steps away; they are kept as a branch (10 branches of 80 steps at most) */
PF_HOOKS.forkOnPush=function(base,rd){if(!PJ||!rd||!rd.length||typeof base!=='string')return;const L=PF_H.grave.get(PJ.cur)||[];L.push({base,steps:rd.slice(-80).reverse(),t:Date.now()});while(L.length>10)L.shift();PF_H.grave.set(PJ.cur,L)};
{const _pfPu=pushUndo;pushUndo=function(){const rd=REDO.length?REDO:null;const r=_pfPu.apply(this,arguments);if(rd&&REDO!==rd)try{PF_HOOKS.forkOnPush(UNDO[UNDO.length-1],rd)}catch(e){}return r}}
/* history/index.json read from a file: everything checked, bad nodes left out */
function pfHIdx(J){if(!J||J.v!==1||!Array.isArray(J.nodes))throw pfErr('damaged','history damaged','history/index.json');const okId=x=>typeof x==='string'&&x.length<=48&&/^[\w.-]+$/.test(x),okH=x=>typeof x==='string'&&x.length<=96&&/^[a-f0-9]+$/.test(x);
 const nodes=[];for(const n of J.nodes.slice(0,3000)){if(!n||!okId(n.id)||!n.r||!okH(n.r.m)||!Array.isArray(n.r.t)||n.r.t.length>2000||!n.r.t.every(okH))continue;
  nodes.push({id:n.id,p:okId(n.p)?n.p:null,t:+n.t||0,k:PF_H.kinds.includes(n.k)?n.k:'auto',l:typeof n.l==='string'?n.l.slice(0,200):'',fav:n.fav?1:0,st:n.st&&typeof n.st==='object'?{tr:n.st.tr|0,cl:n.st.cl|0,no:n.st.no|0,bpm:+n.st.bpm||0}:null,
   r:{m:n.r.m,t:n.r.t.slice()},...(typeof n.dy==='string'&&n.dy.length<12?{dy:n.dy}:{}),...(n.sv?{sv:+n.sv||0}:{}),...(Array.isArray(n.am)?{am:n.am.filter(x=>typeof x==='string').slice(0,500)}:{})})}
 const has=new Set(nodes.map(n=>n.id)),ids=a=>Array.isArray(a)?a.filter(x=>has.has(x)).slice(-200):[],pa={};
 if(J.pa&&typeof J.pa==='object'){let k=0;for(const h in J.pa){if(++k>20000)break;const a=J.pa[h];if(okH(h)&&Array.isArray(a))pa[h]=a.filter(x=>typeof x==='string'&&x.length<=160).slice(0,500)}}
 return{v:1,head:has.has(J.head)?J.head:null,nodes,undo:ids(J.undo),redo:ids(J.redo),pa}}
function pfHk(s){let h=0x811c9dc5;for(let i=0;i<s.length;i++)h=Math.imul(h^s.charCodeAt(i),16777619);return(h>>>0).toString(36)}
const pfHDay=t=>{const d=new Date(t);return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')};
/* the pruning pass of spec 6.5: thinning by age, the protected nodes, then the size budget (oldest automatic first, named never) */
function pfHPrune(N,o){const now=o.now||Date.now(),L=[...N.values()].sort((a,b)=>b.t-a.t),kids=new Map(),fix=o.fix||new Set();for(const n of L)if(n.p&&N.has(n.p))kids.set(n.p,(kids.get(n.p)||0)+1);
 const strong=n=>fix.has(n.id)||n.k==='named'||n.fav,prot=n=>strong(n)||(kids.get(n.id)||0)>=2||n.k==='branch'||(n.dy&&now-n.t<30*864e5);
 const keep=new Set(),bucket=new Set();let nA=0;
 for(const n of L){if(prot(n)){keep.add(n.id);continue}const age=now-n.t;
  if(n.dy){const d=new Date(n.t),key=age<365*864e5?'w'+Math.floor(n.t/6048e5):'m'+d.getFullYear()+'-'+d.getMonth();if(!bucket.has(key)){bucket.add(key);keep.add(n.id)}continue}
  if(n.k==='auto'&&nA<20){nA++;keep.add(n.id);continue}
  const step=age<36e5?0:age<864e5?6e5:age<6048e5?36e5:864e5;if(!step){keep.add(n.id);continue}const key='b'+Math.floor(n.t/step)+':'+step;if(!bucket.has(key)){bucket.add(key);keep.add(n.id)}}
 /* the budget: pieces only the history uses, plus about 220 bytes of index per node */
 const sz=o.sz||(()=>0),cur=o.cur||new Set(),ref=new Map(),hsOf=n=>new Set([n.r.m,...n.r.t]);let bytes=0;
 for(const id of keep)for(const h of hsOf(N.get(id))){const c=(ref.get(h)||0)+1;ref.set(h,c);if(c===1&&!cur.has(h))bytes+=sz(h)}bytes+=keep.size*220;
 const grp=n=>strong(n)?9:n.k==='undo'?1:n.k==='branch'?(now-n.t>30*864e5?2:9):n.dy?3:0,cand=[...keep].map(id=>N.get(id)).filter(n=>grp(n)<9).sort((a,b)=>grp(a)-grp(b)||a.t-b.t);
 const budget=o.budget||Infinity,max=o.max||3000;let dropped=0;
 for(const n of cand){if(bytes<=budget&&keep.size<=max)break;keep.delete(n.id);dropped++;bytes-=220;for(const h of hsOf(n)){const c=ref.get(h)-1;ref.set(h,c);if(!c&&!cur.has(h))bytes-=sz(h)}}
 return{keep,bytes,dropped,thinned:N.size-keep.size-dropped}}
/* a kept node whose parent was dropped hangs from the nearest kept ancestor */
function pfHUp(N,keep,id){const seen=new Set();let q=id;while(q&&!keep.has(q)&&!seen.has(q)){seen.add(q);const n=N.get(q);q=n?n.p:null}return q&&keep.has(q)?q:null}
/* the open file of a song (for pieces and history-only recordings): the one it was opened from, else its file on disk */
async function pfHZ(p){if(!p||!p.fileId)return null;const k=p.fileId+'|'+(p.saveSeq|0),c=PF_H.files.get(k);if(c)return c;const o=await pfOldOf(p);if(!o)return null;
 const r={Z:o.Z,rows:new Map((o.M.audio||[]).map(x=>[x.id,x]))};PF_H.files.set(k,r);return r}
async function pfHCopy(Z,W,n){const L=await pfZipLoc(Z,n);W.raw(n,await pfRange(Z.src,L.start,L.csize),{method:L.method,crc:L.crc,usize:L.usize});return L.csize}
/* the history part of a Save. Called by pfPack after the song and its recordings are written; writes the pieces the kept versions need,
   their history-only recordings and history/index.json. Returns {head, ...} for the manifest. */
async function pfHistPack(p,PS,root,o){if(typeof UI!=='undefined'&&UI.pfHist===false)return null;const t0=performance.now(),now=Date.now(),W=o.W,seen=o.seen,cur=PJ&&p.id===PJ.cur;
 const U=(cur?UNDO:p.undo)||[],Rd=(cur?REDO:p.redo)||[],keepN=Math.max(0,Math.min(80,(typeof UI!=='undefined'&&UI.pfUndoKeep)|0||40)),Us=keepN?U.slice(-keepN):[],G=PF_H.grave.get(p.id)||[];
 const rk=r=>r.m+','+r.t.join(','),N=new Map(),byR=new Map(),alias=new Map(),add=n=>{N.set(n.id,n);const k=rk(n.r);if(!byR.has(k))byR.set(k,n.id);return n};
 const HZ=o.old?{Z:o.old.Z,rows:new Map((o.old.M.audio||[]).map(x=>[x.id,x]))}:await pfHZ(p).catch(()=>null),Z=HZ&&HZ.Z;
 /* 1. the history already in the file */
 let OI=null;if(Z&&Z.E.has('history/index.json')){try{OI=pfHIdx(pfJSON(await pfZipGet(Z,'history/index.json',PF_LIM.history),PF_LIM.history,'history/index.json'))}catch(e){OI=null}}
 const pa=new Map();if(OI){for(const n of OI.nodes)add({...n,src:'f'});for(const h in OI.pa)pa.set(h,OI.pa[h])}
 /* 2. the Time Machine's versions of this song (nodes imported from the file keep their ids; a plain copy of a kept state is folded into it) */
 let TL=[];try{if(typeof UI==='undefined'||UI.tm!==false)TL=(await tmList(p.id)).sort((a,b)=>a.t-b.t)}catch(e){}
 for(const r of TL){if(!r||!r.root||!Array.isArray(r.root.t))continue;const ex=N.get(r.id);
  if(ex){if(r.kind==='manual')ex.k='named';if(r.label!==r.l0&&r.label)ex.l=r.label;ex.fav=r.fav||r.stars?1:0;continue}
  const k=rk(r.root),same=byR.get(k);if(same&&r.kind!=='manual'&&!r.fav&&!r.stars){alias.set(r.id,same);continue}
  add({id:r.id,p:r.parent||null,t:r.t,k:r.kind==='manual'?'named':r.kind==='before'||r.kind==='open'?r.kind:'auto',l:r.label||'',fav:r.fav||r.stars?1:0,st:r.st||null,r:{m:r.root.m,t:r.root.t.slice()},src:'tm'})}
 for(const n of N.values())if(n.src==='tm'&&alias.has(n.p))n.p=alias.get(n.p);
 /* 3. the undo steps, the redo steps and the undone branches */
 const strs=[...Us,...Rd];for(const g of G)strs.push(g.base,...g.steps);const R=await pfHRoots(strs),tH=performance.now()-t0;
 const near=t=>{let b=null;for(const n of N.values())if(n.t<=t&&(!b||n.t>b.t))b=n;return b?b.id:null};
 const mk=(s,kind,par)=>{const x=R.get(s);if(!x)return null;const e=byR.get(rk(x.root));if(e)return e;const id='u'+(x.t||now).toString(36)+pfHk(rk(x.root));if(N.has(id))return id;
  add({id,p:par===undefined?near(x.t||now):par,t:x.t||now,k:kind,l:'',fav:0,st:x.st,r:x.root,src:'u'});return id};
 const path=[];let prev;for(const s of Us){const id=mk(s,'undo',path.length?path[path.length-1]:undefined);if(id&&id!==path[path.length-1])path.push(id)}
 const hk=rk(root);let head=byR.get(hk),hn;
 if(head){hn=N.get(head);if(hn.k!=='named'&&hn.k!=='branch')hn.k='save'}
 else{let cl=0,no=0;for(const t of PS.tracks||[]){const c=(t&&t.clips)||[];cl+=c.length;for(const q of c)no+=q&&q.notes?q.notes.length:0}
  hn=add({id:'s'+now.toString(36)+pfHk(hk),p:path.length?path[path.length-1]:(OI&&OI.head)||null,t:now,k:'save',l:'',fav:0,st:{tr:(PS.tracks||[]).length,cl,no,bpm:PS.bpm},r:{m:root.m,t:root.t.slice()},src:'s'});head=hn.id}
 hn.sv=now;while(path.length&&path[path.length-1]===head)path.pop();const dk=pfHDay(now);if(![...N.values()].some(n=>n.dy===dk))hn.dy=dk;
 const redo=[];prev=head;for(let i=Rd.length-1;i>=0;i--){const id=mk(Rd[i],'undo',prev);if(id&&id!==prev){redo.push(id);prev=id}}
 for(const g of G){let par=mk(g.base,'undo',undefined),last=null;for(const s of g.steps){const id=mk(s,'undo',par);if(id&&id!==par){par=id;last=id}}const tip=last&&N.get(last);if(tip&&tip.src==='u')tip.k='branch'}
 /* 4. a version whose pieces cannot be found anywhere is left out (its children hang from its parent) */
 let tmKeys=new Set();try{if(TL.length){const db=await tmDB();tmKeys=new Set(await idbReq(tmTx(db,'obj').objectStore('obj').getAllKeys()))}}catch(e){}
 const curH=new Set([...seen]),inZ=h=>!!(Z&&Z.E.has('obj/'+h)),can=h=>curH.has(h)||PF_H.txt.has(h)||inZ(h)||tmKeys.has(h);
 const ok=new Set();for(const n of N.values())if(n.id===head||[n.r.m,...n.r.t].every(can))ok.add(n.id);
 for(const n of N.values())if(ok.has(n.id)&&n.p&&!ok.has(n.p))n.p=pfHUp(N,ok,n.p);for(const id of [...N.keys()])if(!ok.has(id))N.delete(id);
 /* 5. pruning and the budget (15% of the song's audio, at least 32 MB, at most 256 MB; a setting in MB overrides it) */
 const audioB=o.rows.reduce((a,r)=>a+(r.bytes||0),0),budget=(typeof UI!=='undefined'&&UI.pfHistMB>0)?UI.pfHistMB*1048576:Math.min(256*1048576,Math.max(32*1048576,audioB*0.15));
 const fix=new Set([head,...path,...redo].filter(id=>N.has(id))),sz=h=>{if(PF_H.txt.has(h))return PF_H.txt.get(h).length/4+64;const e=Z&&Z.E.get('obj/'+h);return e?e.csize+64:4096};
 const PR=pfHPrune(N,{now,fix,cur:curH,sz,budget,max:3000}),keep=PR.keep;
 for(const id of keep){const n=N.get(id);if(n.p&&!keep.has(n.p))n.p=pfHUp(N,keep,n.p)}
 /* 6. the pieces: copied raw from the file, else from the steps' texts, else from the Time Machine */
 const need=new Set();for(const id of keep){const n=N.get(id);need.add(n.r.m);for(const h of n.r.t)need.add(h)}let np=0,nr=0;const tmT=new Map();
 for(const h of need){if(seen.has(h))continue;const nm='obj/'+h;if(!pfNameOk(nm))continue;
  if(inZ(h)){try{await pfHCopy(Z,W,nm);seen.add(h);nr++;continue}catch(e){}}
  let str=PF_H.txt.get(h);if(str==null&&tmKeys.has(h)){try{const db=await tmDB(),z=await idbReq(tmTx(db,'obj').objectStore('obj').get(h));if(z){str=await tmUnzip(z);if(await tmHash(str)!==h)str=null}}catch(e){str=null}if(str!=null)tmT.set(h,str)}
  if(str==null)continue;await W.add(nm,pfTe.encode(str),{deflate:true});seen.add(h);np++}
 /* recordings each piece uses */
 const paOf=h=>{if(pa.has(h))return pa.get(h);if(PF_H.pa.has(h))return PF_H.pa.get(h);const s=(o.pcs&&o.pcs.get(h))||tmT.get(h);if(s!=null){const a=pfHBufs(s);pa.set(h,a);return a}return[]};
 /* 7. history-only recordings (used by kept versions, not by the song): up to 25% of the song's audio or 512 MB; named and daily versions up to 2 GB */
 const curA=new Set(o.rows.map(r=>r.id)),Lim=[Math.min(audioB*0.25,512*1048576),2*1073741824],used=[0,0],inc=new Map(),hrows=[];
 const order=[...keep].map(id=>N.get(id)).sort((a,b)=>((b.k==='named'||!!b.dy)-(a.k==='named'||!!a.dy))||b.t-a.t);
 for(const n of order){const ids=new Set();for(const h of [n.r.m,...n.r.t])for(const a of paOf(h))if(!curA.has(a))ids.add(a);if(!ids.size){delete n.am;continue}
  const cls=n.k==='named'||n.dy?1:0,miss=[];
  for(const id of ids){if(inc.has(id)){if(!inc.get(id))miss.push(id);continue}const E=typeof BUFS!=='undefined'&&BUFS.get(id),zr=HZ&&HZ.rows.get(id),b=E&&!E.pfMissing&&E.buf;
   const est=zr&&Z&&Z.E.has(zr.part)?zr.bytes||0:b?b.length*b.numberOfChannels*2.4:-1;if(est<0||used[cls]+est>Lim[cls]){inc.set(id,false);miss.push(id);continue}used[cls]+=est;inc.set(id,{b,zr})}
  if(miss.length)n.am=miss;else delete n.am}
 for(const[id,v] of inc){if(!v)continue;let row=null;
  if(v.zr&&Z&&Z.E.has(v.zr.part)&&pfNameOk(v.zr.part)&&!seen.has(v.zr.part)){try{const L=await pfZipLoc(Z,v.zr.part);W.raw(v.zr.part,await pfRange(Z.src,L.start,L.csize),{method:L.method,crc:L.crc,usize:L.usize});
    row={id,sr:v.zr.sr,ch:v.zr.ch,len:v.zr.len,src:'embed',enc:v.zr.enc,part:v.zr.part,bytes:L.csize,crc32:(L.crc>>>0).toString(16).padStart(8,'0'),h:1}}catch(e){row=null}}
  if(!row&&v.b){try{const r=await pfEncBuf(v.b),part=pfAudioPart(id,r.enc);if(pfNameOk(part)){const e=await W.add(part,r.bytes);row={id,sr:v.b.sampleRate,ch:v.b.numberOfChannels,len:v.b.length,src:'embed',enc:r.enc,part,bytes:r.bytes.length,crc32:(e.crc>>>0).toString(16).padStart(8,'0'),h:1}}}catch(e){row=null}}
  if(row){if(v.zr&&v.zr.name)row.name=v.zr.name;else{const E=BUFS.get(id);if(E&&E.name)row.name=String(E.name).slice(0,120)}hrows.push(row);o.rows.push(row)}
  else for(const id2 of keep){const n=N.get(id2);if(n.am)continue;for(const h of [n.r.m,...n.r.t])if(paOf(h).includes(id)){n.am=[id];break}}}
 /* 8. the index */
 const nodes=[],paOut={};for(const id of keep){const n=N.get(id),x={id:n.id,p:n.p&&keep.has(n.p)?n.p:null,t:n.t,k:n.k,l:n.l||'',fav:n.fav?1:0,st:n.st||null,r:{m:n.r.m,t:n.r.t}};
  if(n.dy)x.dy=n.dy;if(n.sv)x.sv=n.sv;if(n.am&&n.am.length)x.am=n.am;nodes.push(x);for(const h of [n.r.m,...n.r.t]){const a=paOf(h);if(a&&a.length)paOut[h]=a}}
 const I={v:1,head,nodes,undo:[...path.filter(id=>keep.has(id)),head],redo:redo.filter(id=>keep.has(id)),pa:paOut},js=pfTe.encode(JSON.stringify(I));await W.add('history/index.json',js,{deflate:true});
 setTimeout(pfHTidy,0);const out={head,nodes:nodes.length,undo:I.undo.length,redo:I.redo.length,pieces:np,raw:nr,audio:hrows.length,thinned:PR.thinned,dropped:PR.dropped,ms:Math.round(performance.now()-t0),msRoots:Math.round(tH),index:js.length};PF_H.last=out;return out}
/* a song's state of one node, read from the file: the settings piece and the tracks, joined as the undo list keeps them */
async function pfHText(Z,r,cache){const get=async h=>{if(cache&&cache.has(h))return cache.get(h);const u=await pfZipGet(Z,'obj/'+h,PF_LIM.json),s=new TextDecoder().decode(u);if(await tmHash(s)!==h)throw pfErr('damaged','checksum does not match','obj/'+h);if(cache)cache.set(h,s);return s};
 const m=await get(r.m),tr=[];for(const h of r.t)tr.push(await get(h));return m.slice(0,-1)+(m.length>2?',':'')+'"tracks":['+tr.join(',')+']}'}
PF_HOOKS.objFromFile=async function(h,fileId){for(const[k,v] of PF_H.files){if(fileId&&!k.startsWith(fileId+'|'))continue;if(!v.Z.E.has('obj/'+h))continue;try{const s=new TextDecoder().decode(await pfZipGet(v.Z,'obj/'+h,PF_LIM.json));if(await tmHash(s)===h)return s}catch(e){}}
 if(fileId){for(const p of PJ.list)if(p.fileId===fileId){const r=await pfHZ(p).catch(()=>null);if(r&&r.Z.E.has('obj/'+h)){try{const s=new TextDecoder().decode(await pfZipGet(r.Z,'obj/'+h,PF_LIM.json));if(await tmHash(s)===h)return s}catch(e){}}}}return null};
/* the Time Machine reads a version's pieces from its own store, and for versions that came from a song file, from that file */
{const _pfTl=tmLoad;tmLoad=async function(id){try{return await _pfTl.apply(this,arguments)}catch(e0){const db=await tmDB(),rec=await idbReq(tmTx(db,'snap').objectStore('snap').get(id));if(!rec||!rec.fileId)throw e0;
  const hs=[...new Set([rec.root.m,...rec.root.t])],txt={};
  for(const h of hs){let s=null;const z=await idbReq(tmTx(db,'obj').objectStore('obj').get(h)).catch(()=>null);if(z){s=await tmUnzip(z);if(await tmHash(s)!==h)s=null}if(s==null)s=await PF_HOOKS.objFromFile(h,rec.fileId);if(s==null)throw e0;txt[h]=s}
  if(rec.am&&rec.am.length)setTimeout(()=>{try{toast('This version needs recordings that are no longer stored; they play silent.')}catch(e){}},300);
  return{rec,S:{...JSON.parse(txt[rec.root.m]),tracks:rec.root.t.map(h=>JSON.parse(txt[h]))}}}}}
/* after Undo, Redo or going back to a version: recordings that only the history uses are decoded from the song file when first needed */
async function pfHNeed(){const ids=[...pfJBufIds(S)].filter(id=>!(BUFS.has(id)&&BUFS.get(id).buf));if(!ids.length)return 0;let n=0;ensureCtx();
 for(const id of ids)for(const v of PF_H.files.values()){const r=v.rows&&v.rows.get(id);if(!r||!v.Z.E.has(r.part))continue;
  try{const{F}=await pfDecPart(v.Z,r),b=ctx.createBuffer(r.ch,r.len,r.sr);for(let c=0;c<r.ch;c++)b.copyToChannel(F[c],c);BUFS.set(id,{buf:b,peaks:peaks(b),...(r.name?{name:r.name}:{})});bufStore(id,b);n++;break}catch(e){}}
 if(n){dirty=true;try{sgSoon()}catch(e){}}return n}
{const _pfRs=restore;restore=function(){const r=_pfRs.apply(this,arguments);if(PF_H.files.size)pfHNeed().catch(()=>{});return r}}
/* after a .421 opens: its versions go into the Time Machine (records only) and Undo / Redo come back as they were at the Save */
async function pfHistOpened(id,J){const Z=J&&J.pfZ,M=J&&J.manifest;if(!Z||!M||!M.fileId)return null;
 PF_H.files.set(M.fileId+'|'+(M.saveSeq|0),{Z,rows:new Map((M.audio||[]).map(r=>[r.id,r]))});if(!Z.E.has('history/index.json')||(typeof UI!=='undefined'&&UI.pfHist===false))return null;
 let I;try{I=pfHIdx(pfJSON(await pfZipGet(Z,'history/index.json',PF_LIM.history),PF_LIM.history,'history/index.json'))}catch(e){return null}
 const p=PJ.list.find(q=>q.id===id);if(!p)return null;const byId=new Map(I.nodes.map(n=>[n.id,n]));
 try{const db=await tmDB(),tx=tmTx(db,['snap','head'],'readwrite'),s=tx.objectStore('snap');for(const n of I.nodes){const kind=n.k==='named'?'manual':n.k==='before'||n.k==='open'?n.k:'auto',l=n.l||PF_H.lab[n.k]||'';
   s.put({id:n.id,pid:id,pname:p.name,parent:n.p,t:n.t,kind,fk:n.k,label:l,l0:l,fav:n.fav?1:0,root:{m:n.r.m,t:n.r.t.slice()},bytes:0,st:n.st||{},fileId:M.fileId,...(n.am?{am:n.am}:{})})}
  if(I.head)tx.objectStore('head').put({snap:I.head},id);await tmDone(tx);if(typeof TM!=='undefined'){TM.snapped.set(id,p.chg||0);TM.cur.set(id,p.chg||0)}p.tmAt=p.tmAt||Date.now()}catch(e){}
 const cache=new Map(),one=async nid=>{const n=byId.get(nid);if(!n)return null;try{return'@'+n.t+'|'+await pfHText(Z,n.r,cache)}catch(e){return null}};
 const us=[];for(const nid of I.undo.slice(0,-1)){const s=await one(nid);if(s)us.push(s)}const rs=[];for(const nid of I.redo){const s=await one(nid);if(s)rs.push(s)}rs.reverse();
 const cap=typeof xtV==='function'?xtV('edit.undoSteps',80):80;/* the redo steps come back only while nothing was done in the song since it opened */
 if(PJ.cur===id){const fresh=!UNDO.length;UNDO.unshift(...us);while(UNDO.length>cap)UNDO.shift();if(fresh&&!REDO.length)REDO=rs}
 else{const fresh=!(p.undo&&p.undo.length);p.undo=[...us,...(p.undo||[])];while(p.undo.length>cap)p.undo.shift();if(fresh&&!(p.redo&&p.redo.length))p.redo=rs}
 return{undo:us.length,redo:rs.length,nodes:I.nodes.length}}
/* settings of this part (Project file page): save the history in the file, how many undo steps */
function pfP4UI(){const c=$('#pfHist');if(c){c.checked=UI.pfHist!==false;c.onchange=e=>{UI.pfHist=e.target.checked;saveUI()}}const s=$('#pfUndoKeep');if(s){s.value=String(UI.pfUndoKeep||40);s.onchange=e=>{UI.pfUndoKeep=+e.target.value;saveUI()}}}
setTimeout(()=>{try{pfP4UI()}catch(e){}},450);
