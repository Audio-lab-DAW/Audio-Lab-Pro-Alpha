import re,sys
p='index.html';s=open(p).read()
def rep(a,b):
    global s
    assert s.count(a)==1,a[:60]
    s=s.replace(a,b)
# liteNotice -> notify
i=s.index("let LNT=0;function liteNotice(why){");j=s.index("\n",i)
s=s[:i]+"function liteNotice(why){notify({id:'ovLite',kind:'info',text:'Light mode is on: '+why+'. Lighter graphics keep AudioLab smooth.',action:{label:'Turn off',run:()=>{UI.lite=false;UI.liteMan=false;saveUI();applyLite();document.dispatchEvent(new Event('ovLiteOff'))}}})}"+s[j:]
i=s.index("document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('#liteNote [data-ln]')");j=s.index("\n",i)
s=s[:i]+s[j+1:]
rep("""document.addEventListener('click',e=>{const b=e.target.closest&&e.target.closest('#liteNote [data-ln=off]');if(b&&prev){UI.fx=prev;prev=null;saveUI();applyTrans()}},true)}""","""document.addEventListener('ovLiteOff',()=>{if(prev){UI.fx=prev;prev=null;saveUI();applyTrans()}})}""")
# updCard -> notify
i=s.index("function updCard(v,notes){");j=s.index("\n",s.index("c.onclick=e=>",i))
s=s[:i]+"""function updCard(v,notes){notify({id:'ovUpd',kind:'done',keep:true,text:'AudioLab '+String(v)+' is ready. '+(notes?String(notes)+' ':'')+'Restarting takes a second and keeps your open projects.',action:{label:'Restart now',run:()=>{if(window.audiolabDesktop&&window.audiolabDesktop.applyUpdate)window.audiolabDesktop.applyUpdate()}}})}"""+s[j:]
open(p,'w').write(s)
