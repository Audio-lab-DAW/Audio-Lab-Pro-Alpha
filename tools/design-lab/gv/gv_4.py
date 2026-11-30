# task GV step 4 (H4): the glass look. Engine setLook(1):
#  - blur: the same-size pass (blur Light, the default, at both levels) was the dual-Kawase up kernel: 8 taps on a ring with no centre, so a small
#    bright thing became a ring (the "circles"). Now a separable Gaussian (9 taps in 5 linear lookups, two passes, sigma about 1.6 pyramid texels). Deeper
#    pyramids (Regular, Heavy) go up with a 3x3 binomial tent that has a centre.
#  (a cubic B-spline lookup in the face was tried: no visible gain over the Gaussian alone, 4 lookups per pixel; left out)
#  - the edge: the lens band is 1.4x wider and the bend 1.6x deeper (capped at three quarters of the short side) and splits the colours a little (red bends further than blue),
#    and the lens is on at level Light too.
# Switch UI.gvSw.h4 (on unless unticked). python3 tools/design-lab/gv/gv_4.py index.html
import sys
P = sys.argv[1]; s = open(P, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:90], s.count(a)); s = s.replace(a, b)
assert 'FS_GAUSS' not in s
# 1 shaders
rep("  var FS_SCENE0 = '#version 300 es\\n", r"""  /* task GV H4: a separable Gaussian (9 taps as 5 linear lookups) and an up step with a centre (3x3 binomial tent, offsets of one source texel) */
  var FS_GAUSS = '#version 300 es\nprecision highp float;in vec2 v;uniform sampler2D t;uniform vec2 px;out vec4 o;' +
    'void main(){o=texture(t,v)*.2270270;o+=(texture(t,v+px*1.3846154)+texture(t,v-px*1.3846154))*.3162162;o+=(texture(t,v+px*3.2307692)+texture(t,v-px*3.2307692))*.0702703;}';
  var FS_UP2 = '#version 300 es\nprecision highp float;in vec2 v;uniform sampler2D t;uniform vec2 px;out vec4 o;' +
    'void main(){vec2 a=px*2.;o=texture(t,v)*4.;o+=(texture(t,v+vec2(a.x,0.))+texture(t,v-vec2(a.x,0.))+texture(t,v+vec2(0.,a.y))+texture(t,v-vec2(0.,a.y)))*2.;' +
    'o+=texture(t,v+a)+texture(t,v-a)+texture(t,v+vec2(a.x,-a.y))+texture(t,v-vec2(a.x,-a.y));o/=16.;}';
  var FS_SCENE0 = '#version 300 es\n""")
# 2 the face: the colour split at the edge, only in the look-1 program
rep("  function fsGlass(model) {\n    return '#version 300 es\\nprecision highp float;uniform sampler2D t;uniform vec2 res;uniform vec4 rc,tint,rimp,ed;uniform vec3 face,shd;uniform vec2 md;uniform float rad,band,amt,dpr,sq,lr;uniform vec2 lk;in vec2 p;out vec4 o;' + SDF + KF +",
    "  function fsGlass(model, look) {\n    return '#version 300 es\\nprecision highp float;uniform sampler2D t;uniform vec2 res;uniform vec4 rc,tint,rimp,ed;uniform vec3 face,shd;uniform vec2 md;uniform float rad,band,amt,dpr,sq,lr;uniform vec2 lk;in vec2 p;out vec4 o;' + SDF + KF +")
rep("    'vec2 sp=p-dv*amt*lk;c=texture(t,vec2(sp.x/res.x,1.-sp.y/res.y)).rgb;' +",
    "    (look ? 'vec2 dd=dv*amt*lk,sp=p-dd;c=texture(t,vec2(sp.x/res.x,1.-sp.y/res.y)).rgb;if(dot(dd,dd)>.25){vec2 sr=p-dd*1.22,sb=p-dd*.8;c.r=texture(t,vec2(sr.x/res.x,1.-sr.y/res.y)).r;c.b=texture(t,vec2(sb.x/res.x,1.-sb.y/res.y)).b;}' :\n" +
    "    'vec2 sp=p-dv*amt*lk;c=texture(t,vec2(sp.x/res.x,1.-sp.y/res.y)).rgb;') +")
# 3 state and api
rep('    var follow = false, urgent = false;', '    var look = 0; /* task GV H4: 0 = the look up to engine 2.4, 1 = Gaussian blur, stronger edge with a colour split, lens at Light too */\n    var follow = false, urgent = false;')
rep('      setFollow: function (b) { follow = !!b; return api; },', "      setFollow: function (b) { follow = !!b; return api; },\n      setLook: function (n) { n = n ? 1 : 0; if (n === look) return api; look = n; if (mode === 'gl') { pyrDirty = bDirty = true; } panelsDirty = true; return api; },   /* task GV H4 */")
# 4 build: same-size Gaussian (two passes) or the tent up step
rep("""      /* 3: up (with one level: a single pass at the same size) */
      gl.useProgram(prog.u.p); t = L[m - 1].t;""", """      /* task GV H4: one level = a Gaussian in two passes (L0 -> its second target -> L0), the result in L0 */
      if (look && m === 1) {
        var G2 = prog.gs || (prog.gs = mk(VS_FULL, FS_GAUSS));
        gl.useProgram(G2.p);
        gl.bindFramebuffer(gl.FRAMEBUFFER, l0.f2); gl.viewport(0, 0, l0.w, l0.h); gl.bindTexture(gl.TEXTURE_2D, l0.t); gl.uniform2f(G2.u.px, 0.66 / l0.w, 0); each(rs, l0, tri);
        gl.bindFramebuffer(gl.FRAMEBUFFER, l0.f); gl.bindTexture(gl.TEXTURE_2D, l0.t2); gl.uniform2f(G2.u.px, 0, 0.66 / l0.h); each(rs, l0, tri);
        P.out = l0.t; P.ready = true;
        if (withFlats) stats.flatPyramids++; else stats.pyramids++;
        return;
      }
      /* 3: up (with one level: a single pass at the same size) */
      var UP = look ? (prog.u2 || (prog.u2 = mk(VS_FULL, FS_UP2))) : prog.u;
      gl.useProgram(UP.p); t = L[m - 1].t;""")
rep("        gl.uniform2f(prog.u.u.px, 1 / L[i].w, 1 / L[i].h); each(rs, L[i], tri); t = L[i].t2;", "        gl.uniform2f(UP.u.px, 1 / L[i].w, 1 / L[i].h); each(rs, L[i], tri); t = L[i].t2;")
# 5 the face program and the edge
rep("      var G = prog.g[opt.corners] || (prog.g[opt.corners] = mk(VS_QUAD, fsGlass(opt.corners))), u = G.u,", "      var gk = opt.corners + (look ? '+gv' : ''), G = prog.g[gk] || (prog.g[gk] = mk(VS_QUAD, fsGlass(opt.corners, look))), u = G.u,")
rep("        if (ln[0] && LV.lens && !hc && p.lens !== false) { band = Math.max(0.5, Math.min(ln[1], sh / ln[0])); amt = Math.min(sh / 2, Math.max(24, band * 1.2)); } else { band = 0.5; amt = 0; }",
    "        if (ln[0] && (LV.lens || look) && !hc && p.lens !== false) { band = Math.max(0.5, Math.min(ln[1], sh / ln[0])) * (look ? 1.4 : 1); band = Math.min(band, sh / 2); amt = look ? Math.min(sh * 0.75, Math.max(24, band * 1.2) * 1.6) : Math.min(sh / 2, Math.max(24, band * 1.2)); } else { band = 0.5; amt = 0; }")
rep("        var bd = ln[0] && LV.lens && !moreC()", "        var bd = ln[0] && (LV.lens || look) && !moreC()")
rep("lens: LV.lens ? opt.lens : 'off'", "lens: LV.lens || look ? opt.lens : 'off'")
# 6 the app: the switch on every engine (docked and floating)
rep("  GLE.g=g;GLE.cv=c;GLE.n.made++;try{g.setFollow(gvSw('h2'))}catch(e){}}", "  GLE.g=g;GLE.cv=c;GLE.n.made++;try{g.setFollow(gvSw('h2'));g.setLook(gvSw('h4')?1:0)}catch(e){}}")
rep("try{g.setFollow(gvSw('h2'))}catch(e){}L=GLF.L[i]={i,cv:c,g,", "try{g.setFollow(gvSw('h2'));g.setLook(gvSw('h4')?1:0)}catch(e){}L=GLF.L[i]={i,cv:c,g,")
blk = r'''/* task GV H4: the switch for the glass look (Gaussian blur, stronger edge with a colour split) on every engine */
GVX_APPLY.h4=on=>{if(GLE.g)GLE.g.setLook(on?1:0);for(const L of GLF.L)if(L&&L.g)L.g.setLook(on?1:0)};
'''
rep('function askChoice(title,text,btns,icon){', blk + 'function askChoice(title,text,btns,icon){')
open(P, 'w', encoding='utf-8').write(s); print('gv_4 applied')
