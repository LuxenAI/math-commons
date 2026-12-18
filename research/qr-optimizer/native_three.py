"""Sharp cycle slopes for mixed native declared shifts with lead at most three or four."""
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from mappings import SHARED
from native_dot import structure
from native_limit import pages, table
from optimize import band_of, capacity

ROOT = Path(__file__).resolve().parent
DOT = ord('·')
# (X band, Y band) -> a,b,c certifying b Y - a X >= c for every shift.
RULES = {
    (2,2):(11,27,2512),
    (2,1):(2,5,441),
    (1,1):(18,43,3775),
    (2,0):(53,135,11254),
    (1,0):(53,129,10702),
    (0,0):(106,243,19865),
}


def partition(local):
    # A partition heuristic. Soundness only uses the fact that every
    # concrete transition is included in the projected relation.
    ranks = defaultdict(int)
    arcs = []
    for p,c,r,t,e,m,w in local:
        if p or r or not 0<t<65536 or DOT in (c,t):
            continue
        if e==30 and m==13 and w not in SHARED.values():
            weight = 1
        elif e==30 and m==8:
            weight = -2
        else:
            weight = -5 if m==13 else -4
        arcs.append((c,t,weight))
    for _ in range(20):
        for c,t,v in arcs:
            ranks[c] = max(ranks[c],ranks[t]+v)
    assert all(ranks[c]>=ranks[t]+v for c,t,v in arcs)
    assert max(ranks.values())==11

    def symbol(c):
        if c==DOT:
            return 14
        if c==ord('・'):
            return 15
        return 1+ranks[c] if c else 0

    closing = {p for p,c,r,t,e,m,w in local if p and not r}
    def prefix(p):
        return 0 if not p else 2 if p in closing else 1

    return symbol,prefix,max(ranks.values())


def four_classes(local):
    original,prefix,highest = partition(local)
    def symbol(c):
        if c in (ord('”'),ord('ˇ')):
            return 13
        return 16 if c==ord('…') else original(c)
    return symbol,prefix,highest


def reduce_table(local,lead=3):
    symbol,prefix,highest = (partition if lead==3 else four_classes)(local)
    rows = set()
    for p,c,r,t,e,m,w in local:
        choices = pages(m,w)
        a = 31 if len(choices)>1 else choices[0]
        output = symbol(t&65535) | (symbol(t>>16)<<8)
        rows.add((prefix(p),symbol(c),prefix(r),output,e,m,a))
    assert len(rows)=={3:1514,4:1635}[lead] and pages(13,bytes.fromhex('a1b1'))==(29,30)
    print('Projected rules',len(rows),'rank maximum',highest)
    return symbol(ord('±')),sorted(rows)


def verify(lead=3):
    structure()
    start,rows = reduce_table(list(table()),lead)
    data = f'{start} {len(rows)}\n'
    data += ''.join(' '.join(map(str,row))+'\n' for row in rows)
    for (i,j),(a,b,c) in RULES.items():
        # A real cycle returns to the same residual and assignment state.
        assert a*(486,516,540)[i]==b*(212,216,220)[j]
        data += f'{i} {j} {a} {b} {c}\n'
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'three'
        run(['g++','-O3','-std=c++17',f'-DQUEUE_LIMIT={lead}',ROOT/'native_three.cpp','-o',exe],check=True)
        print(check_output([exe],text=True,input=data),end='')


def ceilings():
    for level in 'LMQH':
        candidates = []
        for u in range(1,40):
            for v in range(u+1,41):
                a,b,c = RULES[band_of(v-1),band_of(u)]
                if b*capacity(u,level)-a*(capacity(v-1,level)+1)>=c:
                    candidates.append((Fraction((17+4*u)**2,(17+4*v)**2),v,u))
        fraction,v,u = min(candidates)
        print(level,'upper area saving',1-fraction,'at',v,'to',u,
              'upper version drop',max(v-u for _,v,u in candidates))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
    ceilings()
