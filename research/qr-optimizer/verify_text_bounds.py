"""Cross-check QR price floors conditioned on all four UTF-8 width counts."""
from collections import Counter
from functools import cache
from utf8_independent import STEP, HEAD, catalogue
from emit import stream, render
from mappings import units, PLAIN
from optimize import capacity

from text_bounds import bounds, joint, widest, widths, witness
from text_qr import plans

INF = 10**9


def setup(declared):
    modes = dict(catalogue())
    for e in ([3] if declared else [3,20,26]):
        yield -e,modes[e]
    # Implicit prefix on plans with declarations.
    yield 0,[z for z in modes[3] if z[0] in (1,2,4)]
    # Unify all non-UTF-8 pages, allowing switches among them for free.
    yield 1,[z for z in modes[0] if z[1]<4]
    yield 26,[z for z in modes[26] if not declared or z[0] not in (8,13)]


def steps(allowed,band):
    @cache
    def edges(page,mode,phase):
        out = {}
        for p,row in allowed.items():
            if p!=page and (page<0 or p<=0):
                continue
            for m,u,length in row:
                for start in ([True,False] if (page,mode)==(p,m) else [True]):
                    cost = 12*(page!=p)+HEAD[m][band]*start
                    pos = 0 if start else phase
                    cost += STEP[m][pos]*length
                    key = (p,m,(pos+1)%len(STEP[m])),u-1
                    if cost<out.get(key,INF):
                        out[key] = cost
        return tuple((w,i,d) for (w,i),d in out.items())
    return edges


def joint_verify(limit=64):
    """Collapse the count state to (number of scalars, total UTF-8 bytes)."""
    for declared in (False,True):
        allowed = dict(setup(declared))
        for band in range(3):
            edges = steps(allowed,band)
            current = [{(p,0,0):0 for p in allowed if p<=0}]
            tested = 0
            for n in range(1,limit+1):
                nxt = [{} for _ in range(4*n+1)]
                for j,row in enumerate(current):
                    for state,x in row.items():
                        for w,i,cost in edges(*state):
                            dst = nxt[j+1+i]
                            if x+cost<dst.get(w,INF):
                                dst[w] = x+cost
                current = nxt
                for u in range(n,4*n+1):
                    best = min(d for (p,m,r),d in current[u].items() if p)
                    price,key = joint(n,u,band,declared)
                    assert price==best and sum(key)==n
                    cost,kind,text,plan = witness(key,band,declared)
                    assert cost==best and len(text)==n and len(text.encode())==u
                    tested += 1
            print('Declared',declared,'band',band,'joint pairs',tested,flush=True)


def verify(limit=18, readers=False):
    assert all(set(units(c))=={26} and c not in PLAIN for c in 'ܐक😀')
    assert widths('aܐक😀')==(1,1,1,1)
    for declared in (False,True):
        allowed = dict(setup(declared))
        for band,v in enumerate((9,15,27)):
            edges = steps(allowed,band)
            current = {(0,0,0,0):{(p,0,0):0 for p in allowed if p<=0}}
            seen = Counter()
            checks = {}
            for n in range(1,limit+1):
                nxt = {}
                for counts,row in current.items():
                    targets = [nxt.setdefault(counts[:i]+(counts[i]+1,)+counts[i+1:],{}) for i in range(4)]
                    for state,x in row.items():
                        for w,i,d in edges(*state):
                            dest = targets[i]
                            if x+d<dest.get(w,INF):
                                dest[w] = x+d
                current = nxt
                by_length = {}
                for counts,row in current.items():
                    best = min(d for (p,m,r),d in row.items() if p)
                    cost,kind,text,plan = witness(counts,band,declared)
                    assert best==cost,(counts,band,best,cost,kind)
                    actual = Counter(len(x.encode()) for x in text)
                    assert tuple(actual[i] for i in range(1,5))==counts
                    if band or all(m!=4 or len(x)<256 for e,m,x in plan):
                        assert len(stream(v,plan))==best
                    u = len(text.encode())
                    by_length[u] = min(by_length.get(u,INF),best)
                    upper,worst = widest(counts,band,declared)
                    assert widths(worst)==counts and upper>=cost
                    if n<=8:
                        assert next(plans(text,band,declared=declared)).bits==cost
                        assert next(plans(worst,band,declared=declared)).bits==upper
                    seen[kind] += 1
                    if readers and cost<=capacity(v,'L'):
                        key = kind,tuple((e,m) for e,m,w in plan),tuple(map(bool,counts))
                        checks[key] = text,plan
                assert all(by_length[u]==joint(n,u,band,declared)[0] for u in range(n,4*n+1))
            for text,plan in checks.values():
                render(text,b''.join(w for e,m,w in plan),'L',v,plan)
            print('Declared',declared,'band',band,'histograms',sum(seen.values()),'reader pairs',len(checks),sorted(seen.items()),flush=True)


if __name__=='__main__':
    from argparse import ArgumentParser
    p = ArgumentParser()
    p.add_argument('--readers',action='store_true')
    p.add_argument('--limit',type=int,default=18)
    args = p.parse_args()
    if not __debug__:
        raise RuntimeError('Enable assertions')
    joint_verify()
    verify(args.limit,args.readers)
