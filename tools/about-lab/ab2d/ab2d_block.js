/* --- v0.XXX (task AB2): About, Design page. The user (28 Nov, 21:09 Brussels): "show off all the logo iterations that we had over the weeks, and also the splash and start screen
   design iterations", "a mix of a contact sheet and a family tree". A tab row (About, Design) top left of the About window. Design: every app icon design of
   rounds 1 to 9 as a dense contact sheet (big designs, then the round's small icons), the user's picks circled in amber pencil, the picked lineage drawn over
   it as one amber line (side branches faded); the same for the splash and start screen rounds 1 to 4, the final set marked under each drawing.
   Pictures: three WebP sprites (AB2b adds the interface sprite) made by tools/about-lab/ab2d/build_design.py (icons 80 px cells, drawings 176 x 90), base64 in <script type="text/plain"
   id="ab2dData"> with the page's data: nothing of it is parsed, decoded or laid out until the Design tab first opens; then two blob URLs, kept for the
   session. No per-frame work: the tree is drawn once per layout (ResizeObserver, coalesced to one frame), and the About picture holds still while Design
   is shown (AB1.hold). Dark by default, Light (chart paper) on its own switch, remembered in localStorage 'audiolab-about-design'.
   Test hook: AB2D.n (counters), AB2D.state(). */
const AB2D=(()=>{let D=null,U=null;const n={build:0,tree:0,decode:0};
  const NS='http://www.w3.org/2000/svg';
  function data(){if(D)return D;const el=document.getElementById('ab2dData');if(!el)return null;const t=el.textContent.split('|');n.decode++;
    const blob=b=>{const s=atob(b.trim()),a=new Uint8Array(s.length);for(let i=0;i<s.length;i++)a[i]=s.charCodeAt(i);return URL.createObjectURL(new Blob([a],{type:'image/webp'}))};
    D=JSON.parse(t[0]);U={ic:blob(t[1]),dr:blob(t[2]),ui:blob(t[3])};return D}
  const hash=s=>{let h=2166136261;for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)}return(h>>>0)/4294967296};
  const unit=(v,u)=>'<b>'+v+'</b><u>'+u+'</u>';
  /* one section: a row per round, the label (round, date, count) then the tiles */
  function sect(key,title,S,dw,ui){let i=0,picks=0,fin=0,tot=0;const rows=S.rounds.map(([r,date,note,L,pline])=>{
      let big='',sm='';for(const it of L){const k=it[0],x=i%S.cols,y=Math.floor(i/S.cols);i++;tot++;
        const pk=dw||ui?it[3]:it[4],fi=dw&&!ui&&it[4],small=!dw&&!ui&&it[3];if(pk)picks++;if(fi)fin++;
        const uw=L.length>=6?94:L.length===5?116:146,uh=Math.round(uw*154/272),st=ui?'background-image:var(--ab2dUi);background-size:'+S.cols*uw+'px auto;background-position:'+(-x*uw)+'px '+(-y*uh)+'px;width:'+uw+'px;height:'+uh+'px':dw?'background-image:var(--ab2dDr);background-size:'+S.cols*88+'px auto;background-position:'+(-x*88)+'px '+(-y*45)+'px'
          :'background-image:var(--ab2dIc);background-size:'+S.cols*40+'px auto;background-position:'+(-x*40)+'px '+(-y*40)+'px';
        const lab=ui?it[2]+(pk?', picked':''):it[1]+', '+it[2]+', round '+r+(pk?', picked':'')+(fi?', in the final set':'');
        const h0='<i class="ab2dT'+(ui?' ui':dw?' dw':'')+(small?' sm':'')+(fi?' fin':'')+'" data-k="'+k+'"'+(pk?' data-pk="1"':'')+' role="img" aria-label="'+esc(lab)+'" title="'+esc(lab)+'" style="'+st+'"></i>',h=ui?'<figure class="ab2dF">'+h0+'<figcaption>'+esc(it[1])+'</figcaption></figure>':h0;
        if(small)sm+=h;else big+=h}
      return'<div class="ab2dR"><div class="ab2dL" title="'+esc(note)+'">'+(ui?'<b>'+esc(r)+'</b>':unit(r,'round'))+'<br>'+esc(date)+'<br>'+unit(L.length,ui?'views':dw?'drawings':'designs')+'</div><div class="ab2dG">'+big+(sm?'<span class="ab2dSep" aria-hidden="true"></span>'+sm:'')+(pline?'<div class="ab2dPl">'+esc(pline)+'</div>':'')+'</div></div>'}).join('');
    const sum=unit(S.rounds.length,'rounds')+' · '+unit(tot,ui?'views':dw?'drawings':'designs')+' · '+unit(picks,'picks')+(dw&&!ui?' · '+unit(fin,'in the final set'):'');
    return{html:'<section class="ab2dS" id="'+key+'" aria-label="'+esc(title)+'"><div class="ab2dSt2"><span>'+esc(title)+'</span><span>'+sum+'</span></div><div class="ab2dSh">'+rows+'<svg class="ab2dSv" aria-hidden="true"></svg></div></section>',tot,picks,fin}}
  function build(P){const d=data();if(!d){P.innerHTML='<div class="ab2dNo">The design pictures are not in this build.</div>';return}n.build++;
    P.style.setProperty('--ab2dIc','url('+U.ic+')');P.style.setProperty('--ab2dDr','url('+U.dr+')');P.style.setProperty('--ab2dUi','url('+U.ui+')');
    const a=sect('ab2dIcons','App icon',d.ic,false),b=sect('ab2dDraws','Splash and start screen drawings',d.dr,true),c=sect('ab2dUi','Interface and splash, build by build',d.ui,true,true),lt=light();
    const pen='<svg width="18" height="12"><ellipse cx="9" cy="6" rx="7.5" ry="4.6" fill="none" stroke="currentColor" stroke-width="1.3"/></svg>';
    P.innerHTML='<div class="ab2dTop"><span class="ab2dH">Design</span><span class="ab2dSt">'+unit(d.ic.rounds.length+d.dr.rounds.length+d.ui.rounds.length,'rounds')+' · '+unit(a.tot+b.tot+c.tot,'designs and views')+' · '+unit(a.picks+b.picks+c.picks,'picks')+' · 27 to 28 Nov 2026</span>'
      +'<span class="ab2dSw" role="group" aria-label="Page colour"><button type="button" id="ab2dDark" aria-pressed="'+!lt+'">Dark</button><button type="button" id="ab2dLight" aria-pressed="'+lt+'">Light</button></span></div>'
      +'<div class="ab2dKey"><span style="color:var(--dam)">'+pen+'<span style="color:var(--ddim)">picked</span></span><span><svg width="22" height="12"><path d="M1 6h20" style="stroke:var(--dam);stroke-width:1.6px"/></svg>picked lineage</span><span><svg width="22" height="12"><path d="M1 6h20" style="stroke:var(--damf);stroke-width:1.2px;stroke-dasharray:1 3.2;stroke-linecap:round"/></svg>side branch</span><span><svg width="22" height="12"><path d="M1 9h20" style="stroke:var(--dam);stroke-width:2px"/></svg>final set</span><span>after the bar: small icons</span></div>'
      +a.html+b.html+c.html+'<div class="ab2dNo">Every design as it was shown on its round\'s pick page. Hover a picture for its name. Interface: real builds from the version tags, and the screenshots each pick page started from, next to today.</div>';
    P.classList.toggle('lt',lt)}
  function light(){try{return localStorage.getItem('audiolab-about-design')==='light'}catch(e){return false}}
  /* the pencil: a loop that overshoots where it closes, and a second faint pass beside it */
  function loop(cx,cy,rx,ry,k){const h=hash(k),a0=h*6.283,N=30,sw=6.283+.55,P=[];for(let j=0;j<=N;j++){const t=a0+sw*j/N,w=1+.05*Math.sin(3*t+h*9)+.03*Math.sin(5*t+h*4)+.04*(j/N);P.push((cx+Math.cos(t)*rx*w).toFixed(1)+' '+(cy+Math.sin(t)*ry*w).toFixed(1))}return'M'+P.join('L')}
  function tree(sh,T){const sv=sh.querySelector('.ab2dSv');if(!sv)return;n.tree++;const W=sh.clientWidth,H=sh.clientHeight;sv.setAttribute('width',W);sv.setAttribute('height',H);sv.setAttribute('viewBox','0 0 '+W+' '+H);
    const at={};for(const el of sh.querySelectorAll('.ab2dT')){let x=el.offsetLeft,y=el.offsetTop;for(let p=el.offsetParent;p&&p!==sh;p=p.offsetParent){x+=p.offsetLeft;y+=p.offsetTop}
      at[el.dataset.k]={x:x+el.offsetWidth/2,y:y+el.offsetHeight/2,rx:el.offsetWidth/2+4,ry:el.offsetHeight/2+4,pk:!!el.dataset.pk}}
    let s='';const stroke=(d,c,w,o,extra)=>'<path d="'+d+'" style="fill:none;stroke:'+c+';stroke-width:'+w+'px;stroke-linecap:round;stroke-linejoin:round;opacity:'+o+'"'+(extra||'')+'/>';
    /* the lines first: from the edge of the parent's circle to the edge of the child's, a soft S between rows */
    for(const[a,b,m]of T){const p=at[a],q=at[b];if(!p||!q)continue;let x1,y1,x2,y2,d;
      if(Math.abs(q.y-p.y)<8){const sg=q.x>p.x?1:-1;x1=p.x+sg*p.rx;x2=q.x-sg*q.rx;y1=p.y;y2=q.y;d='M'+x1+' '+y1+'C'+(x1+x2)/2+' '+(y1-10)+' '+(x1+x2)/2+' '+(y2-10)+' '+x2+' '+y2}
      else{const sg=q.y>p.y?1:-1;x1=p.x;y1=p.y+sg*p.ry;x2=q.x;y2=q.y-sg*q.ry;const dy=(y2-y1)*.55;d='M'+x1+' '+y1+'C'+x1+' '+(y1+dy)+' '+x2+' '+(y2-dy)+' '+x2+' '+y2}
      s+=m?stroke(d,'var(--dam)',1.7,.92)+stroke(d,'var(--dam)',.7,.4,' transform="translate(.8 .5)"'):stroke(d,'var(--damf)',1.1,1,' stroke-dasharray="1 3.2"')}
    for(const k in at){const c=at[k];if(!c.pk)continue;const d=loop(c.x,c.y,c.rx,c.ry,k);s+=stroke(d,'var(--dam)',1.5,.95)+stroke(d,'var(--dam)',.6,.45,' transform="translate(.7 -.6)"')}
    sv.innerHTML=s}
  /* the tab row: made with the window (two buttons); the page itself only on the first click */
  function mount(el){if(!el||el.querySelector('.ab2dTabs'))return;const tabs=document.createElement('div');tabs.className='ab2dTabs';tabs.setAttribute('role','tablist');tabs.setAttribute('aria-label','About pages');
    tabs.innerHTML='<button type="button" role="tab" id="ab2dTabA" aria-selected="true" aria-controls="ab2dP" title="Version, the engine and every feature">About</button><button type="button" role="tab" id="ab2dTabD" aria-selected="false" aria-controls="ab2dP" title="Every app icon, splash and start screen design, round by round, with the picks">Design</button>';
    el.insertBefore(tabs,el.firstChild);const P=document.createElement('section');P.className='ab2dP';P.id='ab2dP';P.setAttribute('role','tabpanel');P.setAttribute('aria-labelledby','ab2dTabD');P.hidden=true;el.appendChild(P);
    const st={el,P,ro:null,raf:0,built:false};
    const draw=()=>{st.raf=0;if(P.hidden||!el.isConnected)return;for(const[id,k]of[['ab2dIcons','ic'],['ab2dDraws','dr'],['ab2dUi','ui']]){const s=P.querySelector('#'+id+' .ab2dSh');if(s)tree(s,D[k].tree)}};
    const soon=()=>{if(!st.raf)st.raf=requestAnimationFrame(draw)};
    const show=on=>{if(on&&!st.built){st.built=true;build(P)}P.hidden=!on;el.classList.toggle('ab2dOn',on);tabs.children[0].setAttribute('aria-selected',String(!on));tabs.children[1].setAttribute('aria-selected',String(on));
      try{AB1.hold(on)}catch(e){}el.scrollTop=0;
      if(on&&D){if(!st.ro&&window.ResizeObserver){st.ro=new ResizeObserver(soon);st.ro.observe(P)}soon()}};
    tabs.addEventListener('click',e=>{const b=e.target.closest('button');if(b)show(b.id==='ab2dTabD')});
    tabs.addEventListener('keydown',e=>{if(e.key!=='ArrowLeft'&&e.key!=='ArrowRight')return;e.preventDefault();const on=e.key==='ArrowRight';show(on);tabs.children[on?1:0].focus()});
    P.addEventListener('click',e=>{const b=e.target.closest('#ab2dDark,#ab2dLight');if(!b)return;const lt=b.id==='ab2dLight';P.classList.toggle('lt',lt);
      P.querySelector('#ab2dDark').setAttribute('aria-pressed',String(!lt));P.querySelector('#ab2dLight').setAttribute('aria-pressed',String(lt));try{localStorage.setItem('audiolab-about-design',lt?'light':'dark')}catch(e){}});
    /* closing: the observer goes with the window */
    const mo=new MutationObserver(()=>{if(!el.isConnected){if(st.ro)st.ro.disconnect();if(st.raf)cancelAnimationFrame(st.raf);mo.disconnect();if(S===st)S=null}});mo.observe(document.body,{childList:true});
    S=st}
  let S=null;
  return{mount,n,state:()=>S,show:on=>{if(S)S.el.querySelector(on?'#ab2dTabD':'#ab2dTabA').click()}}})();
{const _ao=AB1.open;AB1.open=function(){const r=_ao.apply(this,arguments);try{const s=AB1.state();if(s)AB2D.mount(s.el)}catch(e){console.warn('About, Design page (AB2)',e)}return r}}
