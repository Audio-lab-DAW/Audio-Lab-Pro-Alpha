# task OV4 (lane F): askChoice/askText sheets: Tab trap, focus return, key hints
p='index.html';s=open(p,encoding='utf8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:60],s.count(a));s=s.replace(a,b)
rep("function askText(title,val){return new Promise(res=>{dlgRes=res;",
"""let ovOpen=null;
function ovOpenerSave(){const a=document.activeElement;ovOpen=a&&a!==document.body?a:null}
function ovOpenerBack(){const a=ovOpen;ovOpen=null;if(a&&a.isConnected&&a.focus)try{a.focus({preventScroll:true})}catch(e){}}
addEventListener('keydown',e=>{if(e.key!=='Tab')return;const m=[$('#cdlg'),$('#dlg')].find(x=>x&&!x.hidden);if(!m)return;const f=[...m.querySelectorAll('button,input,select,textarea,[tabindex]:not([tabindex="-1"])')].filter(x=>!x.disabled&&x.offsetParent!==null);if(!f.length)return;const i=f.indexOf(document.activeElement);if(i<0||(e.shiftKey&&i===0)||(!e.shiftKey&&i===f.length-1)){e.preventDefault();f[e.shiftKey?f.length-1:0].focus()}},true);
function askText(title,val){return new Promise(res=>{ovOpenerSave();dlgRes=res;""")
rep("const dlgClose=v=>{$('#dlg').hidden=true;if(dlgRes){dlgRes(v);dlgRes=null}};",
    "const dlgClose=v=>{$('#dlg').hidden=true;if(dlgRes){dlgRes(v);dlgRes=null}ovOpenerBack()};")
rep("<div class=\"sf\"><span></span><button type=\"button\" id=\"dlgC\">Cancel</button>",
    "<div class=\"sf\"><span class=\"ovkh\">Esc cancel · ↵ OK</span><button type=\"button\" id=\"dlgC\">Cancel</button>")
rep("function askChoice(title,text,btns,icon){return new Promise(res=>{const m=$('#cdlg');",
    "function askChoice(title,text,btns,icon){return new Promise(res=>{ovOpenerSave();const m=$('#cdlg');")
rep("m.hidden=false;\n  const done=v=>{m.hidden=true;m.onclick=null;",
    "m.hidden=false;if(!m.querySelector('.ovkh'))$('#cdB').insertAdjacentHTML('afterend','<div class=\"ovkh cdk\"></div>');m.querySelector('.cdk').textContent='Esc cancel · ↵ '+((btns.find(b=>/pri/.test(b.cls||''))||btns[0]).label);\n  const done=v=>{m.hidden=true;ovOpenerBack();m.onclick=null;")
rep("#cdlg,#dlg,#cdlg.modal{z-index:2147480000!important}","#cdlg,#dlg,#cdlg.modal{z-index:2147480000!important}.ovkh{font:10px/1 var(--mono,ui-monospace,monospace);opacity:.55;letter-spacing:.04em;align-self:center}.cdk{text-align:center;margin-top:8px}")
open(p,'w',encoding='utf8').write(s)
