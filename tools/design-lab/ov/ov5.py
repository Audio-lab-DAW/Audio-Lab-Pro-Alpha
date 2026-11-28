# task OV5 (lane F): notification centre. Re-run on a fresh index.html.
p='index.html';s=open(p,encoding='utf-8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]);s=s.replace(a,b)
js=open('tools/design-lab/ov/ov5_block.js',encoding='utf-8').read();css=open('tools/design-lab/ov/ov5_css.txt',encoding='utf-8').read()
rep("function toast(m){const t=$('#toast');t.textContent=m;t.classList.add('show');clearTimeout(toast.t);toast.t=setTimeout(()=>t.classList.remove('show'),4200)}",
    "function toast(m){if(typeof notify==='function'){notify({text:String(m)});return}const t=$('#toast');t.textContent=m;t.classList.add('show');clearTimeout(toast.t);toast.t=setTimeout(()=>t.classList.remove('show'),4200)}")
rep("#toast.show{opacity:1;transform:translate(-50%,0)}\n","#toast.show{opacity:1;transform:translate(-50%,0)}\n"+css)
i=s.index("function askChoice(");s=s[:i]+js+s[i:]
open(p,'w',encoding='utf-8').write(s);print('ok')
