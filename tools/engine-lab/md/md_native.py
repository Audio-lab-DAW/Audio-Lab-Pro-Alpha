"""task MD native (lane O): registers task MD's devices in the native engine (re-runnable, asserted anchors).
    python3 tools/engine-lab/md/md_native.py native/engine/core/devices.cpp"""
import sys
p = sys.argv[1]; s = open(p).read()
INC = '#include "dev_md.h"  // task MD native\n'
if INC not in s:
    a = '#include "dev_mb.h"\n'; assert a in s, 'anchor include'; s = s.replace(a, a + INC)
B0, B1 = '    // ==== task MD native (lane O) ====\n', '    // ==== end task MD native ====\n'
BODY = (B0 +
 '    // the current Transient shaper (H33) and Clipper (H34) replace the older ports above (dyn::Trn, shape::Clip)\n'
 '    deviceRegistry()["trans"] = mk<md::Trn>();\n'
 '    deviceRegistry()["clip"] = mk<md::Clip>();\n' + B1)
if B0 in s:
    i = s.index(B0); j = s.index(B1) + len(B1); s = s[:i] + BODY + s[j:]
else:
    a = '    deviceRegistry()["mband"] = mk<mb::Multiband>();\n'; assert a in s, 'anchor mband'; s = s.replace(a, a + BODY)
open(p, 'w').write(s); print('md_native: ok')
