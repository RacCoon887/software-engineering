import csv, re, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path

BOT_RE = re.compile(r'(bot|dependabot|renovate|github-actions|pre-commit-ci)', re.I)
CODE_EXTS = {'.py', '.js', '.ts', '.jsx', '.tsx', '.rs', '.go', '.java', '.c', '.h', '.cpp', '.hpp', '.cs', '.rb', '.php', '.sh'}
EVIDENCE_CHECKS = [
    ('tests', lambda r: any(p.is_dir() and 'test' in p.name.lower() for p in r.rglob('*'))),
    ('ci', lambda r: (r / '.github' / 'workflows').is_dir() and any((r / '.github' / 'workflows').iterdir())),
    ('security', lambda r: any((r / n).exists() for n in ['SECURITY.md', 'security.md', '.github/SECURITY.md'])),
    ('contributing', lambda r: any((r / n).exists() for n in ['CONTRIBUTING.md', 'CONTRIBUTING.rst', 'CONTRIBUTING'])),
    ('license', lambda r: any((r / n).exists() for n in ['LICENSE', 'LICENSE.md', 'LICENSE.txt', 'COPYING'])),
    ('readme', lambda r: any((r / n).exists() for n in ['README.md', 'README.rst', 'README'])),
    ('changelog', lambda r: any((r / n).exists() for n in ['CHANGES.md', 'CHANGELOG.md', 'HISTORY.md', 'NEWS.rst'])),
    ('pre_commit', lambda r: (r / '.pre-commit-config.yaml').exists()),
    ('typing', lambda r: (r / 'py.typed').exists() or any(p.suffix == '.pyi' for p in r.rglob('*.pyi'))),
    ('docs', lambda r: (r / 'docs').is_dir()),
    ('issue_template', lambda r: (r / '.github' / 'ISSUE_TEMPLATE').is_dir() or (r / '.github' / 'issue_template.md').exists()),
    ('pr_template', lambda r: (r / '.github' / 'pull_request_template.md').exists() or (r / '.github' / 'PULL_REQUEST_TEMPLATE').is_dir()),
    ('packaging', lambda r: any((r / n).exists() for n in ['pyproject.toml', 'setup.py', 'setup.cfg', 'Cargo.toml', 'package.json', 'go.mod'])),
]

def run_git(repo, args):
    return subprocess.run(['git', '-C', str(repo), *args], capture_output=True, text=True, encoding='utf-8', errors='replace', check=True).stdout

def classify_commit(s):
    s = s.lower()
    if any(k in s for k in ['doc', 'readme', 'typo', 'changelog', 'spelling']): return 'документація'
    if any(k in s for k in ['fix', 'bug', 'error', 'crash', 'issue', 'resolve']): return 'виправлення'
    if any(k in s for k in ['feat', 'add', 'support', 'implement', 'new', 'allow']): return 'удосконалення'
    if any(k in s for k in ['python', 'py3', 'compat', 'upgrade', 'bump', 'dep', 'version', 'platform', 'os']): return 'адаптація'
    if any(k in s for k in ['test', 'pytest', 'coverage']): return 'тести'
    if any(k in s for k in ['refactor', 'clean', 'simplify', 'move', 'rename']): return 'рефакторинг'
    if any(k in s for k in ['ci', 'lint', 'flake', 'mypy', 'ruff', 'workflow', 'style', 'format']): return 'службові'
    return 'інше'

def build_commits(repo, out_dir):
    raw = run_git(repo, ['log', '--all', '--numstat', '--format=@@REC@@%H@@COL@@%cI@@COL@@%an <%ae>@@COL@@%P@@COL@@%s'])
    amap, rows = {}, []
    for ch in raw.split('@@REC@@'):
        ch = ch.strip()
        if not ch: continue
        ls = ch.splitlines()
        hd = ls[0].split('@@COL@@')
        if len(hd) < 5: continue
        h, dt, au, pa, sb = hd[:5]
        amap.setdefault(au, f'author_{len(amap)+1}')
        fc = ins = dels = 0
        for ln in ls[1:]:
            ps = ln.split('\t')
            if len(ps) >= 3:
                fc += 1
                if ps[0].isdigit(): ins += int(ps[0])
                if ps[1].isdigit(): dels += int(ps[1])
        rows.append({'hash': h, 'date': dt, 'author': amap[au], 'bot': int(bool(BOT_RE.search(au) or BOT_RE.search(sb))), 'merge': int(len(pa.strip().split()) > 1), 'files': fc, 'insertions': ins, 'deletions': dels, 'category': classify_commit(sb)})
    with (out_dir / 'commits.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['hash','date','author','bot','merge','files','insertions','deletions','category'])
        w.writeheader(); w.writerows(rows)

def build_tags(repo, out_dir):
    raw = run_git(repo, ['for-each-ref', '--sort=creatordate', '--format=%(refname:short)@@COL@@%(creatordate:iso-strict)', 'refs/tags'])
    rows = []
    for ln in raw.splitlines():
        if not ln.strip(): continue
        ps = ln.split('@@COL@@')
        tg, dt = ps[0], ps[1] if len(ps) > 1 else ''
        all_f = [p for p in run_git(repo, ['ls-tree', '-r', '--name-only', tg]).splitlines() if p.strip()]
        code_f = [p for p in all_f if Path(p).suffix.lower() in CODE_EXTS]
        rows.append({'tag': tg, 'date': dt, 'files': len(all_f), 'code_files': len(code_f)})
    with (out_dir / 'tags.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['tag','date','files','code_files'])
        w.writeheader(); w.writerows(rows)

def build_ownership(repo, out_dir):
    hfiles = [p for p in run_git(repo, ['ls-tree', '-r', '--name-only', 'HEAD']).splitlines() if p.strip()]
    cnt, amap = defaultdict(Counter), {}
    raw = run_git(repo, ['log', '--no-merges', '--name-only', '--format=@@REC@@%an <%ae>'])
    cur = ''
    for ln in raw.splitlines():
        ln = ln.strip()
        if not ln: continue
        if ln.startswith('@@REC@@'):
            ra = ln[7:]; amap.setdefault(ra, f'author_{len(amap)+1}'); cur = amap[ra]
        elif cur and ln in hfiles: cnt[ln][cur] += 1
    rows = [{'file': fp, 'owner': cnt[fp].most_common(1)[0][0], 'commits': cnt[fp].most_common(1)[0][1]} if cnt.get(fp) else {'file': fp, 'owner': 'none', 'commits': 0} for fp in hfiles]
    with (out_dir / 'ownership.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['file','owner','commits'])
        w.writeheader(); w.writerows(rows)

def build_evidence(repo, out_dir):
    rows = [{'evidence': n, 'present': int(bool(fn(repo)))} for n, fn in EVIDENCE_CHECKS]
    with (out_dir / 'evidence.csv').open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['evidence','present'])
        w.writeheader(); w.writerows(rows)

def main():
    repo = Path(sys.argv[1]).resolve(); out_dir = Path.cwd()
    build_commits(repo, out_dir); build_tags(repo, out_dir); build_ownership(repo, out_dir); build_evidence(repo, out_dir)
    print('DONE_METRICS')

if __name__ == '__main__': main()
