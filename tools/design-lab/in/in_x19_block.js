/* ===== lane E (task IN-X19): low-band correlation on the master's Stereo box =====
   The master's Stereo box (IN-O) shows the whole signal's correlation. Under 120 Hz what matters is that left and right agree (a bass that
   is not mono loses power on a mono speaker and on vinyl-style playback). This adds "LOW" beside it: the correlation of the same 1024 samples
   after two one-pole low-passes at 120 Hz (the first 256 samples skipped while the filters settle), smoothed like the box's own value.
   Green from +0.7 up, amber below, red below 0. A reading only; no audio node is made. The Bass mono switch (MX-4) is lane K's. */
const INX={lp:120,sm:null,
  low(a,b,n,sr){const k=1-Math.exp(-2*Math.PI*INX.lp/(sr||48000));let l1=0,l2=0,r1=0,r2=0,sl=0,sr2=0,sc=0;
    for(let i=0;i<n;i++){l1+=k*(a[i]-l1);l2+=k*(l1-l2);r1+=k*(b[i]-r1);r2+=k*(r1-r2);if(i>=256){sl+=l2*l2;sr2+=r2*r2;sc+=l2*r2}}
    return sl+sr2>1e-12?(sl*sr2>1e-24?sc/Math.sqrt(sl*sr2):0):null},
  show(me,a,b,n){const h=me.querySelector('.mxmh');if(!h)return;let e=h.querySelector('.inlo');if(!e){e=document.createElement('span');e.className='inlo';
      e.title='Stereo correlation below 120 Hz. Bass is safest in mono: near +1 the low end stays full on a mono speaker; low or negative values mean the bass loses power when summed.';h.appendChild(e)}
    const c=INX.low(a,b,n,ctx&&ctx.sampleRate);INX.sm=c===null?null:INX.sm===null?c:INX.sm*.85+c*.15;const v=INX.sm,t=v===null?'':'LOW '+INS.num(v,2,true),cl=v===null?'':v<0?'r':v<.7?'a':'g';
    if(e._t!==t){e._t=t;e.textContent=t}if(e._c!==cl){e._c=cl;e.className='inlo'+(cl?' '+cl:'')}}};
