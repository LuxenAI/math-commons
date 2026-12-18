"""Sharp weighted count of declarations and segments. See OPENING_FLOOR.md."""
from collections import defaultdict, deque
from itertools import groupby, product
from heapq import heappop, heappush
from subprocess import run

from active_floor import A, B, margins
from boundary_example import build
from earliest_dp import START, END, moves
from multi_lead import TMP, audit, basic, catalogue, dominance
from optimize import HEADER

LIMITS = ((13,14,28),(25,26,51),(36,39,74))
BOUND = 74
OVERHEAD = ((325,381,680),(360,424,754),(380,454,804))


def cost(band):
    """Lowest overhead on the complete graph at completed lead <= 1."""
    prices = {START:12+HEADER[13][band]}
    work = [(prices[START],START)]
    while work:
        d,v = heappop(work)
        if d!=prices[v]:
            continue
        if v==END:
            return d
        a,h,p,q = v
        for _,e,m,_,r,t in moves(a if p else 0,p,q):
            u = e,m,r,t
            y = d+12*(a!=e)+HEADER[m][band]*((a,h)!=(e,m))
            if y<prices.get(u,10**9):
                prices[u] = y
                heappush(work,(y,u))
    raise AssertionError('Missing terminal')


def one():
    """Nondominated pairs of declaration and segment counts, at lead <= 1."""
    rows = defaultdict(set)
    todo = deque()

    def push(v,d,s):
        costs = rows[v]
        if any(a<=d and b<=s for a,b in costs):
            return
        rows[v] = {(a,b) for a,b in costs if a<d or b<s}
        rows[v].add((d,s))
        todo.append((v,d,s))

    push(START,1,1)
    while todo:
        v,d,s = todo.popleft()
        if (d,s) not in rows[v] or v==END:
            continue
        a,h,p,q = v
        for _,e,m,_,r,t in moves(a if p else 0,p,q):
            push((e,m,r,t),d+(e!=a),s+((e,m)!=(a,h)))
    print('One-lead states',len(rows),'end counts',sorted(rows[END]),flush=True)
    assert rows[END]=={(23,28)}
    assert all(min(fee*d+s for d,s in rows[END])==bound
               for fee,(_,_,bound) in enumerate(LIMITS))


def multiple():
    """Any multiple-lead path below a threshold would cause a meeting."""
    TMP.mkdir(exist_ok=True)
    basic()
    catalogue()
    audit()
    binary = TMP/'opening-fee'
    run(['g++','-std=c++20','-O3','-Wall','-Wextra','-D_GLIBCXX_ASSERTIONS',
         'multi_lead.cpp','-o',binary],check=True)
    for j,(left,right,bound) in enumerate(OVERHEAD):
        dominance(j)
        peak = 12+max(h[j] for h in HEADER.values())
        assert left+right+2-peak==bound
        run([binary,str(left),str(right),str(j),'overhead'],check=True)
        print('Overhead floor',bound,flush=True)
    for fee,(left,right,bound) in enumerate(LIMITS):
        dominance(None,fee)
        assert left+right+2-(fee+1)==bound
        run([binary,str(left),str(right),str(fee),'openings'],check=True)
        print('Minimum',fee,'E + N =',bound,flush=True)


def constant(i,j):
    m = margins(i,j)
    assert min(m.values())==m[8]
    return min((12*B[i]*e + m[8]*max(e+1,28,51-e,BOUND-2*e) +
                3*(m[13]-m[8]),e) for e in range(14,BOUND+1))


def consequences():
    _,_,plan = build()
    e = sum(1 for _,g in groupby(plan,key=lambda seg:seg[0]))
    assert (e,len(plan))==(23,28) and 2*e+len(plan)==BOUND
    segments = LIMITS[0][2]
    print('2E + N at least',BOUND,'and N at least',segments)
    for j,(_,_,want) in enumerate(OVERHEAD):
        actual = 12*e + sum(HEADER[m][j] for _,m,_ in plan)
        assert actual==cost(j)==want
        print('Band',j,'overhead reached',actual,flush=True)
    for i,j in product(range(3),repeat=2):
        delta,e = constant(i,j)
        print('Widths',i,j,B[i],'Y >=',A,'X +',delta,'minimum at E',e)
    assert constant(2,1)==(429088,14)
    assert (A*21696+429088+B[2]-1)//B[2]==7085


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    one()
    multiple()
    consequences()
