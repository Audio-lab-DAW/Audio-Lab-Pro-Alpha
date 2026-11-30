# task NB: puts native/bridge/page-nb.js into index.html between its markers (re-run on the fresh file after every
# rebase) and sets VERSION to the given value.  python3 tools/native-lab/edits/nb_page_insert.py [0.374]
import re, sys, pathlib
root = pathlib.Path(__file__).resolve().parents[3]
ix = root / 'index.html'; s = ix.read_text(); blk = (root / 'native/bridge/page-nb.js').read_text().rstrip('\n')
a = s.index('/* ===== task NB: the native engine bridge'); b = s.index("/* ===== end of task NB's block ===== */") + len("/* ===== end of task NB's block ===== */")
s = s[:a] + blk + s[b:]
if len(sys.argv) > 1:
    s, n = re.subn(r"(const VERSION=')[0-9.]+(')", r"\g<1>" + sys.argv[1] + r"\g<2>", s, count=1); assert n == 1, 'VERSION not found'
ix.write_text(s); print('inserted', len(blk), 'chars')
