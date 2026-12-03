#!/usr/bin/env python3
"""task PF P8 edit script (re-runnable): the pf-p0 block refreshed from p0_page.js (pfNameLoose: ZIPs from other apps; the UTF-8 name flag)
   and the pf-p8 block (the doors for lane C's DAWproject and stems: PF_HOOKS.zipWriter, zipReader, xml, audioOf, encodeAudio, decodeAudio,
   addAudio, packStems, songInfo, coverOf, quantize).   python3 tools/engine-lab/pf/p8_edit.py [index.html]"""
import sys, os, re
D = os.path.dirname(os.path.abspath(__file__)); F = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, '../../../index.html')
s = open(F, encoding='utf-8').read()
def block(n, after):
    global s
    blk = open(os.path.join(D, n + '_page.js'), encoding='utf-8').read().rstrip('\n').replace('/* pf-' + n + ' end */', '').rstrip('\n')
    B0, B1 = '/* pf-' + n + ' begin */\n', '\n/* pf-' + n + ' end */\n'
    if B0 in s:
        assert s.count(B0) == 1, B0
        s = re.sub(re.escape(B0) + r'[\s\S]*?' + re.escape(B1), lambda m: B0 + blk + B1, s, count=1)
    else:
        a = '/* pf-' + after + ' end */\n'; assert s.count(a) == 1, 'anchor ' + a
        s = s.replace(a, a + B0 + blk + B1, 1)
block('p0', None); block('p8', 'p7')
open(F, 'w', encoding='utf-8').write(s); print('p8 edit ok')
