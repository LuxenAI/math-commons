"""Replay a small strict cut using uncompressed queues and direct recurrence values."""
from collections import defaultdict
from functools import lru_cache
from heapq import heappop,heappush
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory

from native_strict_move import DEPTH,MARKS,MOVE,RADIUS,ROOT,WEIGHTS,charge,check,local,trim

LEFT,RIGHT = 3700,4100


def replay(rows):
    forward,reverse = defaultdict(set),defaultdict(set)
    for p,c,r,x,y,e,m in rows:
        label = 2*e+(m==13)
        word = tuple(a for a in (x,y) if a)
        forward[p,c].add((r,word,label))
        reverse[r,word].add((p,c,label))
    with WEIGHTS.open() as f:
        scale,extra,n,m = map(int,next(f).split())
        v = dict(tuple(map(int,next(f).split())) for _ in range(n))
        l,h = {},{0:0}
        for _ in range(m):
            a,b,c = map(int,next(f).split())
            l[a],h[a] = b,c
    with MOVE.open() as f:
        divisor = int(next(f))
        weights = dict(tuple(map(int,line.split())) for line in f)
        weights[0] = 0
    marked = set(map(int,MARKS.read_text().split()))

    def step(state,rev):
        p,q,i = state
        if rev:
            for j in range(max(0,len(q)-2),len(q)+1):
                for r,c,k in reverse.get((p,q[j:]),()):
                    if c or not j:
                        yield r,((c,)+q[:j]) if c else (),k
        else:
            for r,out,k in forward.get((p,q[0] if q else 0),()):
                yield r,q[1:]+out,k

    def price(state):
        p,q,i = state
        return v[-p]+sum(v[c] for c in q)

    def cost(u,t,rev):
        a,b = u[2],t[2]
        z = price(t)-price(u)
        w = charge(a,b)+extra+(z+h[b]-h[a] if rev else l[a]-l[b]-z)
        assert w>=0
        return w

    @lru_cache(maxsize=180000)
    def lag(s,depth):
        p,q,i = s
        raw = weights[-p]+sum(weights[c] for c in q)
        base = max(-RADIUS,min(RADIUS,raw//divisor))
        if depth==0 or len(q)>=80 or sum(c in marked for c in q)<2:
            return base
        # Evaluate cheaper candidates first. The depth-zero value
        # is a lower bound on every deeper value by induction.
        val = RADIUS
        candidates = [(cost(s,v,True)+lag(v,0),v) for v in step(s,True)]
        for lo,v in sorted(candidates):
            assert lo>=base
            if lo>=val:
                break
            val = min(val,cost(s,v,True)+lag(v,depth-1))
        assert val>=base
        return val

    def feasible(u,rev):
        now = {u}
        for _ in range(7 if rev else 13):
            if any(not p or len(q)>=80 for p,q,_ in now):
                return True
            now = {t for s in now for t in step(s,rev)}
        return bool(now)

    exits = set()
    result = []
    for rev,threshold in [(False,LEFT*scale),(True,RIGHT*scale)]:
        start = (0,(),0) if rev else (0,(177,),31)
        dist = {start:0}
        todo = [(0,start)]
        peak = 0
        while todo:
            d,u = heappop(todo)
            if d!=dist[u]:
                continue
            peak = max(peak,len(u[1]))
            if rev:
                assert u[:2] not in exits
            else:
                assert u[0] or u[1]
            for t in step(u,rev):
                p,q,i = t
                w = d+cost(u,t,rev)
                if not feasible(t,rev):
                    continue
                if rev:
                    if w+lag(t,0)>=threshold:
                        continue
                    test = w+lag(t,DEPTH)
                    assert lag(u,DEPTH)<=cost(u,t,True)+lag(t,DEPTH)
                else:
                    possible = {j for r,nextq,j in step(t,False)}
                    test = min((w+l[i]+charge(i,j)-h[j] for j in possible),default=w)-lag(t,0)
                    if test>=threshold and possible:
                        test = min(w+l[i]+charge(i,j)-h[j]-lag((p,q,j),DEPTH) for j in possible)
                if test>=threshold:
                    if not rev:
                        exits.add((p,q))
                    continue
                if w<dist.get(t,10**9):
                    dist[t] = w
                    heappush(todo,(w,t))
        result.append(f'{"suffix" if rev else "prefix"} bound {threshold} labels {len(dist)} peak {peak}')
        if not rev:
            result.append(f'cut {len(exits)}')
    result.append(f'total {(LEFT+RIGHT)*scale}')
    return '\n'.join(result)+'\n'


def audit():
    rows = trim(list(local()))
    check(rows)
    expected = replay(rows)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'cut'
        run(['g++','-std=c++17','-O3','-DSTRICT_WIDE','-DSTRICT_MOVE',
             ROOT/'native_strict.cpp','-o',exe],check=True)
        data = ''.join(' '.join(map(str,x))+'\n' for x in rows)
        actual = check_output([exe,str(LEFT),str(RIGHT),WEIGHTS,MOVE,MARKS],text=True,input=data)
    assert actual==expected,(actual,expected)
    print('Small cut agrees with direct recurrence and an exact heap')
    print(actual,end='')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    audit()
