/* task SC-L1 (lane G, science look): X15 settling read-out with plus-minus on the integrated loudness.
   The plus-minus is the standard error of the integrated value: the spread of the gated 400 ms block energies (the Meter keeps one
   reading every 100 ms, a 400 ms block spans four of them, so only a quarter of them count as independent), as LU, 10/ln(10)*sd/(mean*sqrt(n)).
   It is an estimate of how far the number could still move, not a guarantee. It turns green below 0.1 LU: "settled".
   Tempo detection and pitch are one-shot results with no growing measurement, so they get none. Setting UI.scPm. Computed at most twice a second. */
function scsOn(){return typeof UI!=='object'||UI.scPm!==false}
function scsPm(X){if(!scsOn()||!X||!(X.I>-69)||X.hn<20)return null;const now=performance.now();if(X._pmT&&now-X._pmT<500&&X._pmN<=X.n)return X._pm||null;X._pmT=now;X._pmN=X.n;
  const gate=Math.max(-70,X.I-10);let n=0,s=0,s2=0;for(let i=0;i<X.hn;i++){const m=X.hM[i];if(m>gate){const e=Math.pow(10,m/10);n++;s+=e;s2+=e*e}}
  if(n<20){X._pm=null;return null}const mean=s/n,sd=Math.sqrt(Math.max(0,s2/n-mean*mean)),ne=Math.max(1,n/4),pm=4.3429*sd/(mean*Math.sqrt(ne));
  return X._pm={pm,ok:pm<0.1}}
function scsDraw(g,x,y,sz,tw,unit,P){if(!P)return;g.font='9px Inter,system-ui,sans-serif';const ux=x+tw+4+g.measureText(unit).width+6;g.font='600 9px ui-monospace,Menlo,monospace';g.fillStyle=P.ok?MSUC.on:MSUC.dim;g.fillText('±'+(P.pm<10?P.pm.toFixed(P.pm<1?2:1):'9+')+' LU'+(P.ok?' settled':''),ux,y+sz+1)}
const SCS_ROWS=[{"id":"scpm","l":"Settling plus-minus on loudness","pg":"layout","ap":"appearance","b":"Density and motion","sc":"app","k":"UI.scPm","c":"#scPmChk","t":"check","d":true,"h":"The Meter's integrated loudness shows a plus-minus: how far the number could still move. It shrinks as more of the song is measured and turns green below 0.1 LU, settled. It is an estimate from the spread of the 400 ms blocks.","w":"settling plus minus uncertainty integrated loudness lufs measure interface"}];
{const m=document.getElementById('scLfoChk'),row=m&&m.closest('.row');if(row&&!document.getElementById('scPmChk')){const r=document.createElement('div');r.className='row';r.title=SCS_ROWS[0].h;r.innerHTML='<label class="chk" style="margin:0"><input type="checkbox" id="scPmChk"> Settling plus-minus on loudness</label>';row.after(r);
  const c=r.querySelector('input');c.checked=UI.scPm!==false;c.onchange=()=>{UI.scPm=c.checked;saveUI();dirty=true}}}
try{for(const r of SCS_ROWS)if(!STX.has(r.id)){STT.push(r);STX.set(r.id,r)}}catch(e){}
