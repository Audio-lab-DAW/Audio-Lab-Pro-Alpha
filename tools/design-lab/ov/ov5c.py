# OV5 rest: the stem split card (Keep working) becomes a notify card (node); keep cards are not evicted by newer ones
import sys
p='index.html';s=open(p,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]);s=s.replace(a,b)
rep('''function sgCard(j){let c=document.getElementById('sgCard');if(c)c.remove();mdJobEnd('stem');c=document.createElement('div');c.id='sgCard';''','''function sgCard(j){let c=document.getElementById('sgCard');if(c){c.remove()}if(j.nc)ovnDrop(j.nc);mdJobEnd('stem');c=document.createElement('div');c.id='sgCard';''')
rep('''<button class="sgCx" data-al="stem.card.close" title="Close this card; the split goes on" aria-label="Close">✕</button></div>''','''</div>''')
rep('''  document.body.appendChild(c);sgStrips(c.querySelector('.sgCs'),j);''','''  j.nc=notify({id:'sgJob',kind:'info',text:'',node:c,keep:true});sgStrips(c.querySelector('.sgCs'),j);''')
rep('''c.querySelector('.sgCx').onclick=()=>sgCardClose(j);st.onclick''','''st.onclick''')
rep('''function sgCardClose(j){const c=j.card;j.card=null;if(c){''','''function sgCardClose(j){const c=j.card;j.card=null;if(j.nc){try{ovnDrop(j.nc)}catch(e){}j.nc=null}if(c){''')
rep('''while(OVN.list.length>(ovLook().cards||3))ovnDrop(OVN.list[0]);''','''while(OVN.list.length>(ovLook().cards||3))ovnDrop(OVN.list.find(x=>x!==c&&!x.keep)||OVN.list.find(x=>x!==c)||OVN.list[0]);''')
rep('''.ovn.done{border-left-color:#4cc98a}''','''.ovn .ovnT:empty{display:none}.ovn #sgCard{position:static;transform:none;width:min(300px,78vw);flex:1;background:none;border:0;box-shadow:none;padding:0;z-index:auto}
.ovn.done{border-left-color:#4cc98a}''')
open(p,'w',encoding='utf-8').write(s)
