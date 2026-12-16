"""Fresh referee check: every sha256 in the section-8 table (and the 4.5 table) of MANUSCRIPT.md
against the files on disk. Run from order-kernel/:  python3 -I -B referee3/round2/fresh_hash_check.py"""
import hashlib, os, re, sys

def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()

text = open('MANUSCRIPT.md', encoding='utf-8').read()
print('MANUSCRIPT.md sha256', sha('MANUSCRIPT.md'))
s8 = text[text.index('## 8. Hashes'):text.index('## Appendix L4')]
rows = re.findall(r'^\| `([^`]+)` \| (.*?) \| `([0-9a-f]{64})` \|$', s8, re.M)
bad = 0
for path, role, h in rows:
    if not os.path.exists(path):
        print('MISSING', path); bad += 1; continue
    a = sha(path)
    ok = (a == h)
    bad += (not ok)
    print('%-5s %s %s' % ('OK' if ok else 'DIFF', h[:12], path) + ('' if ok else '  actual ' + a))
nlines = len([l for l in s8.splitlines() if l.startswith('| `')])
print('section 8: %d table rows parsed (%d lines starting "| `"), %d mismatches' % (len(rows), nlines, bad))
# section 4.5 certificate table
s45 = text[text.index('### 4.5 The certificates'):text.index('### 4.6')]
rows45 = re.findall(r'^\| `([^`]+\.json)` \|.*\| `([0-9a-f]{64})` \|$', s45, re.M)
b45 = 0
for path, h in rows45:
    ok = sha(path) == h
    b45 += (not ok)
    print('4.5 %-5s %s %s' % ('OK' if ok else 'DIFF', h[:12], path))
print('section 4.5: %d rows, %d mismatches' % (len(rows45), b45))
# hashes quoted in the Appendix L4 text
app = text[text.index('## Appendix L4'):]
for path in ['supplement/l4_proof_checks.py', 'supplement/l4_proof_checks_out.txt', 'supplement/L4-PROOF.md']:
    a = sha(path)
    print('appendix mentions current %s: %s' % (path, a in app))
print('TOTAL MISMATCHES', bad + b45)
sys.exit(1 if bad + b45 else 0)
