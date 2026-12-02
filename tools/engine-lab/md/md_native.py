"""task MD native (lane O): registers task MD's devices in the native engine (re-runnable, asserted anchors).
    python3 tools/engine-lab/md/md_native.py native/engine/core/devices.cpp native/engine/engine_main.cpp"""
import sys
p = sys.argv[1]; s = open(p).read()
INC = '#include "dev_md.h"  // task MD native\n'
if INC not in s:
    a = '#include "dev_mb.h"\n'; assert a in s, 'anchor include'; s = s.replace(a, a + INC)
B0, B1 = '    // ==== task MD native (lane O) ====\n', '    // ==== end task MD native ====\n'
BODY = (B0 +
 '    // the current Transient shaper (H33) and Clipper (H34) replace the older ports above (dyn::Trn, shape::Clip)\n'
 '    deviceRegistry()["trans"] = mk<md::Trn>();\n'
 '    deviceRegistry()["clip"] = mk<md::Clip>();\n'
 '    // the master headroom guard (H35): the page puts it at the end of the master chain while it is on\n'
 '    deviceRegistry()["mdhg"] = mk<md::Hg>();\n' + B1)
if B0 in s:
    i = s.index(B0); j = s.index(B1) + len(B1); s = s[:i] + BODY + s[j:]
else:
    a = '    deviceRegistry()["mband"] = mk<mb::Multiband>();\n'; assert a in s, 'anchor mband'; s = s.replace(a, a + BODY)
open(p, 'w').write(s)
# the guard's read-out on the meters line (engine_main.cpp), re-runnable
if len(sys.argv) > 2:
    q = sys.argv[2]; e = open(q).read()
    I0 = '#include "core/dev_md.h"   // task MD native: the headroom guard\'s read-out\n'
    if I0 not in e:
        a = '#include "mix/meters.h"       // task NB, meters from the engine\n'; assert a in e, 'anchor meters include'; e = e.replace(a, a + I0)
    M0 = '        // ==== task MD native: the headroom guard (H35) ====\n'
    M1 = '        // ==== end task MD native ====\n'
    MB = (M0 + '        { static uint64_t hgSeen = 0; const md::HgOut& ho = md::hgOut(); const uint64_t lv = ho.live.load();\n'
          '          if (lv != hgSeen) { hgSeen = lv; line += ",\\"mdhg\\":[" + jnum(std::round(ho.t.load() * 1000) / 1000) + "," + jnum(std::round(ho.g.load() * 1000) / 1000) + "," + std::to_string(ho.id.load()) + "]"; } }\n' + M1)
    if M0 in e:
        i = e.index(M0); j = e.index(M1, i) + len(M1); e = e[:i] + MB + e[j:]
    else:
        a = '        if (!ids.empty()) { line += ",\\"ids\\":" + ids; sentGen = gen; idT = now; }\n'; assert e.count(a) == 1, 'anchor ids line'; e = e.replace(a, a + MB)
    open(q, 'w').write(e)
print('md_native: ok')
