"""Re-check every sha256 pinned in MANUSCRIPT.md section 8 and the section 4.5 table.
Run from order-kernel/: python3 -I -B referee3/round2/hash_check.py"""
import hashlib, re, sys, os
txt = open('MANUSCRIPT.md', encoding='utf-8').read()
print('MANUSCRIPT.md sha256', hashlib.sha256(open('MANUSCRIPT.md','rb').read()).hexdigest())
sec8 = txt[txt.index('## 8. Hashes'):txt.index('## Appendix L4')]
rows = re.findall(r'^\| `([^`]+)` \|.*\| `([0-9a-f]{64})` \|\s*$', sec8, re.M)
sec45 = txt[txt.index('### 4.5 The certificates'):txt.index('### 4.6')]
rows45 = re.findall(r'^\| `([^`]+)` \|.*\| `([0-9a-f]{64})` \|\s*$', sec45, re.M)
def h(p):
    return hashlib.sha256(open(p,'rb').read()).hexdigest()
bad = 0
for label, rs in (('sec8', rows), ('sec4.5', rows45)):
    for p, d in rs:
        if not os.path.exists(p):
            print('MISSING', label, p); bad += 1; continue
        a = h(p)
        ok = (a == d)
        bad += (not ok)
        print(('OK ' if ok else 'MISMATCH ') + label, p, d[:12], a[:12])
    print(label, 'rows', len(rs))
# other full hashes quoted in the text
for p, d in [('supplement/l4_proof_checks.py','b62b01a33e7824a9d87e688b931b78e7a0d513075087869d8c4b279734299aba'),
             ('supplement/l4_proof_checks_out.txt','495d6eed57b915ac5343c0bef7248e6a3ccc39968acc1abee16b6444f596842e'),
             ('supplement/L4-PROOF.md','1b01e161d911935d7399b53fb4d211041190b7704dee9d144950fe62bc8f2b86')]:
    a = h(p); print(('OK ' if a==d else 'MISMATCH ')+'appendix', p, a[:12]); bad += (a!=d)
print('TOTAL MISMATCH/MISSING', bad)
sys.exit(1 if bad else 0)
