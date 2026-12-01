# task OV live-session checks (2 Dec): tooltip bar stays readable without backdrop blur (Light mode / no effects).  re-run on a fresh file
p='index.html';s=open(p,encoding='utf-8').read()
a="html body #ovLead{display:none!important}';document.head.appendChild(st)}"
assert s.count(a)==1
s=s.replace(a,"html body #ovLead{display:none!important}html body.lite #tip::before,html body.fxzero #tip::before{background:rgba(14,15,20,.92)}';document.head.appendChild(st)}")
open(p,'w',encoding='utf-8').write(s);print('ok')
