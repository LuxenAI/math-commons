"""Test individual asymmetric length-53 real words against arbitrary mates.

The quick 105.104 example uses only Python. General filtering additionally
uses python-flint and the existing checked ideal and character routines.
"""
from argparse import ArgumentParser
from collections import Counter
from math import isqrt
from pathlib import Path
import json

from real53_power import coefficients, fold, need, summary, within

EXAMPLES = (
    (88314812129686,4975445142176777),
    (140812156060566,6483184617601025),
    (300670528264470,5180943903301769),
    (2886254533616982,4787898285562537),
    (2902782134848919,4821526334472808),
    (6862419389317462,427196265424417),
    (7046221408602423,1150493597241856),
)


def determinant(d):
    # Multiplication by 18-sum d_s e_s in the basis e_1,...,e_26.
    m=[]
    for j in range(1,27):
        row=[0]*27;row[j]=18
        for s,v in enumerate(d,1):
            row[fold(j+s)]-=v
            row[fold(j-s)]-=v
        m.append([v-2*row[0] for v in row[1:]])
    sign,previous=1,1
    for k in range(25):
        i=next((j for j in range(k,26) if m[j][k]),None)
        if i is None:return 0
        if i!=k:
            m[k],m[i]=m[i],m[k]
            sign=-sign
        pivot=m[k][k]
        for i in range(k+1,26):
            for j in range(k+1,26):
                v=pivot*m[i][j]-m[i][k]*m[k][j]
                m[i][j],r=divmod(v,previous)
                need(r==0,"nonexact determinant division")
            m[i][k]=0
        previous=pivot
    return sign*m[-1][-1]


def simple():
    e,f=EXAMPLES[3];d=coefficients(e,f)
    need(within(d) and not within(d,105),"individual spectrum")
    n=determinant(d);q=406340717
    need(n==255915072193219341173969220283,"complement norm")
    need(q%159==158 and all(q%i for i in range(2,isqrt(q)+1)),"rational prime")
    need(n%q==0 and (n//q)%q!=0,"odd valuation")
    print("certified power below 108",summary(d),"mate norm",n,"v_q = 1 at",q)


def screen(words):
    from affine53_sieve import verified_factors
    from real_pair import LAGS, mate_coefficient, mate_norm
    from ideals53 import candidates, prefilter
    from jacobi53 import CHI, MOD
    rows=[];seen=set()
    for e,f in sorted(words):
        key=e,min(f,((1<<53)-1)^e^f)
        need(key not in seen,"duplicate input")
        seen.add(key)
        d=coefficients(e,f)
        need(within(d),"input exceeds the individual power ceiling")
        orbit=tuple(d[fold(s)-1] for s in LAGS)
        n=determinant(d)
        need(n==mate_norm(orbit) and n>0 and n%53==52,"inconsistent norm")
        fs=verified_factors(n)
        counts=Counter()
        initial=prefilter(n,fs,counts)
        pats=list(candidates(n,*initial," ".join(map(str,orbit)))) if initial else []
        checks=[]
        for pat in pats:
            coeff=[mate_coefficient(q) for q,j,t in pat]
            value=sum(t*CHI[j]*c for (q,j,t),c in zip(pat,coeff))%MOD
            checks.append({"terms":pat,"coefficients":coeff,"value":value})
        if not initial: reason=next(iter(counts))
        elif not pats: reason="no signed divisor"
        elif all(c["value"] for c in checks): reason="nonzero character"
        else: reason="unresolved"
        rows.append({"E":e,"F":f,"mate_norm":str(n),"factors":sorted(fs.items()),
                     "reason":reason,"characters":checks})
    return rows


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--simple",action="store_true")
    p.add_argument("--examples",action="store_true")
    p.add_argument("--spectra",type=Path,help="read the below_ceiling list of a real53_power.py JSON")
    p.add_argument("--json",type=Path)
    a=p.parse_args()
    if a.simple:simple()
    if a.spectra or a.examples:
        need(not (a.spectra and a.examples),"choose one input")
        words=((r["E"],r["F"]) for r in json.loads(a.spectra.read_text())["below_ceiling"]) if a.spectra else EXAMPLES
        rows=screen(words)
        if a.json:a.json.write_text(json.dumps(rows,indent=2)+"\n")
        print("individual mate tests",len(rows),dict(Counter(r["reason"] for r in rows)))
    if not (a.simple or a.examples or a.spectra):p.error("select a test")
