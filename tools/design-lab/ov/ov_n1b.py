# task OV N1b (lane F): the draggable part of the strip must stay visible (devices window), and the clamp also runs while dragging
p='index.html';s=open(p,encoding='utf8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:60],s.count(a));s=s.replace(a,b)
rep("function ovReach(){if(document.querySelector('.fwin.mv,#prHead.grab'))return;const vw=innerWidth,vh=innerHeight;",
    "function ovReach(){const vw=innerWidth,vh=innerHeight;")
rep("let dx=0,dy=0;if(hr.right<64)dx=64-hr.right;else if(hr.left>vw-64)dx=vw-64-hr.left;",
    "let dx=0,dy=0;const keep=Math.min(hr.width,220);if(hr.right<keep)dx=keep-hr.right;else if(hr.left>vw-keep)dx=vw-keep-hr.left;")
rep("addEventListener('pointerup',()=>setTimeout(ovReach,60),true);",
    "addEventListener('pointerup',()=>setTimeout(ovReach,60),true);{let q=0;addEventListener('pointermove',e=>{if(!e.buttons||q)return;q=requestAnimationFrame(()=>{q=0;ovReach()})},true)}")
open(p,'w',encoding='utf8').write(s)
