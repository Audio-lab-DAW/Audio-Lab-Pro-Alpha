#!/usr/bin/env python3
"""Task RN step 5 (5 Dec 2026, the user: "rename all the old versions as well, mostly to put them in order ... I want everything to be
sequential"). Renames every GitHub release's TITLE to one pattern and marks only the newest as Latest:
  native-app-NN       -> "Fortuan 4:2:1 Alpha 0.xxx (build NN)"   (0.xxx from the old title, else from the zip's name)
  vX.Y.0 (page only)  -> "Fortuan 4:2:1 Alpha 0.xxx"
  native-lab-N        -> "Fortuan 4:2:1 Alpha lab test N (VST3 host, not the app)"
Tags are never renamed, moved or deleted (the updaters read them). gh calls retry on 5xx and 429.
  python3 tools/release-titles/rn_titles.py <list file> [--go]     (without --go: writes the before/after list only)
Run by .github/workflows/release-titles.yml (Actions > Release titles > Run workflow): this session may not edit releases itself."""
import json, os, re, subprocess, sys, time
REPO=os.environ.get('GITHUB_REPOSITORY') or 'Audio-lab-DAW/Audio-Lab-Pro-Alpha'
DRY='--go' not in sys.argv
def gh(args, tries=4):
    for i in range(tries):
        r=subprocess.run(['gh','api']+args,capture_output=True,text=True)
        if r.returncode==0: return json.loads(r.stdout) if r.stdout.strip() else {}
        err=r.stderr+r.stdout
        if re.search(r'HTTP 5\d\d|HTTP 429|timeout|connection reset|EOF',err) and i<tries-1: time.sleep([10,30,60][i]); continue
        raise RuntimeError(err[:300])
rels=[]
for p in range(1,6):
    page=gh(['repos/%s/releases?per_page=100&page=%d'%(REPO,p)])
    if not page: break
    rels+=page
def ver_of(r):
    m=re.search(r'\b(0\.\d{3})\b',r.get('name') or '')
    if m: return m.group(1)
    for a in r.get('assets',[]):
        m=re.search(r'(0\.\d{3})(?:\.\d+)?-',a['name'])
        if m: return m.group(1)
    m=re.match(r'^v(0\.\d+)\.\d+$',r['tag_name'])
    return m.group(1) if m else None
plan=[]
for r in rels:
    t=r['tag_name']; v=ver_of(r)
    m=re.match(r'^native-app-(\d+)$',t); l=re.match(r'^native-lab-(\d+)$',t)
    if m: new='Fortuan 4:2:1 Alpha %s (build %s)'%(v,m.group(1)) if v else 'Fortuan 4:2:1 Alpha (build %s)'%m.group(1)
    elif l: new='Fortuan 4:2:1 Alpha lab test %s (VST3 host, not the app)'%l.group(1)
    elif v: new='Fortuan 4:2:1 Alpha %s'%v
    else: new=r.get('name') or t
    plan.append((r,new))
# the newest by creation date
newest=max(rels,key=lambda r:r['created_at'])
lines=[]
for r,new in plan:
    lines.append('%s | %s -> %s'%(r['tag_name'],r.get('name'),new))
open(sys.argv[1],'w').write('\n'.join(lines)+'\n')
print(len(plan),'releases; newest',newest['tag_name'],'| dry' if DRY else '| go')
if DRY: sys.exit(0)
done=0
for r,new in plan:
    if r['id']==newest['id']: continue
    args=['-X','PATCH','repos/%s/releases/%d'%(REPO,r['id']),'-f','name='+new,'-f','make_latest=false']
    gh(args); done+=1
gh(['-X','PATCH','repos/%s/releases/%d'%(REPO,newest['id']),'-f','name='+dict((x['id'],n) for x,n in plan)[newest['id']],'-F','prerelease=false','-f','make_latest=true'])
print('renamed',done+1)
