"""Least prices at counts 11 and 12 for 7-Q to 4-Q. See PERIOD_Q12.md."""
from pathlib import Path
from subprocess import PIPE, check_output, run
from tempfile import TemporaryDirectory

from bound352 import write_index
from cuts import proofs
from larger import TMP, tables
from mappings import CODECS, HANZI, SHARED, SINGLE, alphabet, units
from onset import catalog
from optimize import capacity, certify
from period import price
from period_q import parse
from period_q_tails import forward, pairs, reverse
from projection import floor

HERE = Path(__file__).resolve().parent
Y = {11:345,12:350}
X = {11:632,12:616}


def example(t):
    if t == 11:
        text = '😀😀ط·ˇぁ忖ЁввЇбТаВвТ\xa0\xa0'
        h = 'f09f9880f09f9880d8b7a1a4a1a6a4a1e2e2a7a7d2d2a7d1c2d0b2d2c2a0a0'
    else:
        assert t == 12
        text = '😀😀ط·”¤””и”§и§ц§іСџ'
        h = 'f09f9880f09f9880d8b7a1a4a1b1a1e8a1b1a1b1a7daa1b1a7e8a7f6a7b3d19f'
    return text,bytes.fromhex(h)


def fixtures():
    out = HERE/'out'/'period-q12'
    out.mkdir(parents=True,exist_ok=True)
    for t in Y:
        text,raw = example(t)
        for expanded,version,bits in ((False,7,X[t]),(True,4,Y[t])):
            v,plan,png = certify(text,raw,'Q',expanded)
            assert (v,plan.bits) == (version,bits)
            if expanded:
                assert any(a == 30 and m == 13 and b'\xa1\xa4' in z for a,m,z in plan.segments)
                assert sum(len(z)-len(z.decode(CODECS[a])) for a,m,z in plan.segments if m == 4) == t
                assert floor(text,raw,0) == bits
            else:
                assert next(proofs(text,raw,False))['bits'] == bits
            tag = 'expanded' if expanded else 'strict'
            (out/f'{t}-{tag}.png').write_bytes(png)
        print('t',t,'strict',X[t],'expanded',Y[t],'excess',Y[t]-price(t,0),
              'both readers',raw.hex(),flush=True)


def extras(limit):
    """0 high Byte only, 1 at least one ASCII Byte, 2 any other mode."""
    blocks = [(8,8,0,1)] + [(8*i,24+8*i,i-1,0) for i in range(1,5)]
    for n in range(1,1+limit//3):
        blocks.extend([(12+13*n,40*n,0,2), (14+(10*n+2)//3,8*n,0,2),
                       (13+(11*n+1)//2,8*n,0,2)])
    best = [{} for _ in range(limit+1)]
    best[0][0,0] = 0
    for i,row in enumerate(best):
        for (j,kind),v in row.items():
            for p,a,k,h in blocks:
                if p+i <= limit and j+k <= max(Y):
                    dst = best[i+p]
                    key = j+k, max(h,kind)
                    dst[key] = max(dst.get(key,-1),v+a)
    return best


def bound(rows):
    limit = max(Y.values())-1
    dp = extras(limit-182)
    copies = rewrites = 0
    upper = dict.fromkeys(Y,0)
    for direction,r,g,first,last,end,start,k,tag in rows:
        p = r+8*k
        assert direction == start == end == 1 and first == last == 4 and p >= 182
        for i in range(limit-p+1):
            for (j,h),v in dp[i].items():
                t = k+j
                if t not in Y or p+i >= Y[t]:
                    continue
                u = p+g
                if u+v > 608:
                    slack = Y[t]-1-p-i
                    assert h <= 1 and slack <= 15 and tag%32 in (3,*SINGLE)
                    if h == 0 and slack < 12 and tag >= 32:
                        rewrites += 1
                        continue
                    assert i%8 == 0
                    n = i//8-j-h
                    needed = (j+2)//3
                    assert n >= needed
                    openings = int(j>0) + min(1+int(slack >= 12),n-needed)
                    v = i + 24*openings
                    copies += 1
                assert u+v <= 608, (t,k,p,g,i,j,h,v,tag)
                upper[t] = max(upper[t],u+v)
    print('Terminal summaries',len(rows),'rewrites',rewrites,'exterior copies',copies,flush=True)
    print('Strict upper costs on surviving rows',upper,flush=True)
    assert upper == {11:608,12:608}


def catalogue():
    assert [capacity(v,'Q') for v in (3,4,6,7)] == [272,384,608,704]
    assert 8*(20+29) > 384 and 384+12*15 < 608
    old = dict(alphabet())
    exact,_,starts = catalog(old,1)
    # A retained interval cannot start on the S segment of the dot.
    residuals = {q for q,(_,_,a,_,_) in starts if a == 30}
    assert residuals == {b'\xb1',b'\xae'}
    for row in exact.values():
        for x,y,a,_,_ in row:
            if a == 30:
                assert len(y) == 2 and not (len(x) == 1 and y.endswith(x))
                assert all(not (q+y).startswith(x) for q in residuals)
    pages = {a for q,(x,y,a,m,hit) in starts if m == 4}
    assert pages == {26,28,29}
    assert all(len(y)>1 for c in old if not c.isascii()
               for a,y in units(c).items() if a in pages)
    assert all(HANZI.get(c) == y for c in old if (y:=units(c).get(29)) and len(y)==2
               and (0xa1 <= y[0] <= 0xa4 or 0xb0 <= y[0] <= 0xfa))
    shared = set(SHARED.values())
    overlap = [(c,y) for c in old if (y:=units(c).get(29)) in shared]
    assert len(overlap) == 113 and all(SHARED[c] == y for c,y in overlap)
    print('Verified',len(overlap),'shared and 29 overlaps',flush=True)


def verify():
    catalogue()
    cap = max(Y[t]-1-8*t for t in Y)
    budget = max(4*(Y[t]-1)-616-24*t for t in Y)
    assert (cap,budget) == (256,496)
    print('Normalized cap',cap,'score',budget,'t through',max(Y),flush=True)
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP,prefix='audit_q12_') as folder:
        root = Path(folder)
        tables(root/'table')
        write_index(root/'index',normalize=True)
        reverse()
        forward(root/'table',root/'direct')
        pairs(root/'table',root/'pairs')
        cc = ['g++','-std=c++20','-O3']
        run([*cc,HERE/'period_two.cpp','-o',root/'two'],check=True)
        with (root/'table').open() as source, (root/'costs').open('w') as target:
            result = run([root/'two'],stdin=source,stdout=target,check=True,
                         stderr=PIPE,text=True)
            print(result.stderr,end='',flush=True)
        flags = ['-DQR_H7=12','-DQR_Q7','-DQR_Q12']
        run([*cc,*flags,HERE/'sweep.cpp','-o',root/'check'],check=True)
        args = [root/'check',str(cap),str(budget),root/'index',
                root/'direct',root/'pairs',root/'costs']
        with (root/'table').open() as source:
            result = check_output(args,stdin=source,text=True)
        bound(parse(result))
    fixtures()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
