#!/usr/bin/env python3
import sys, os
V = sys.argv[1]
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
def rw(p, f):
    s = open(p, encoding='utf-8').read(); t = f(s); assert t != s, p; open(p, 'w', encoding='utf-8').write(t)
def fb(s):
    i = s.index('| FT-F18b |'); j = s.index('\n', i); row = s[i:j]; assert row.endswith('| open |'), row
    s = s[:i] + row[:-len('| open |')] + '| **done v%s** (Phase Rotate effect; Rotate, Shorten and Lock in the lab) |' % V + s[j:]
    return s.rstrip('\n') + '\n\n**28 Nov 2026, v%s: features paused for next week** (docs/streamline-2026-11-28.md, X5): F18 done; F20, F25, F31, the other cards and Push 1 with the user next week.\n' % V
rw('docs/features-build.md', fb)
line = ("- Task FT-F18b (kick and bass lab part 2, lane C, starred card F18 with X15): **done**, v%s. New effect Phase Rotate (shift the phase at one frequency, level unchanged); "
        "in the Kick and bass lab one-click Rotate the bass, Shorten the kick, Lock the bass to the kick. **Features paused for next week.**\n") % V
rw('docs/device-backlog-2026-11-25.md', lambda s: s.replace("- Task FT-F18a (kick and bass lab part 1", line + "- Task FT-F18a (kick and bass lab part 1", 1))
rw('desktop/update-notes.txt', lambda s: s.rstrip('\n') + "\nKick and bass lab (v%s): one click to rotate the bass phase, shorten the kick or duck the bass lows under the kick; new effect Phase Rotate.\n" % V)
E_ = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ftF18b_log.md'), encoding='utf-8').read().replace('{V}', V)
rw('docs/backlog-log.md', lambda s: s.rstrip('\n') + '\n\n' + E_.rstrip('\n') + '\n')
print('docs updated for', V)
