"""A strict QR endpoint check and length-dependent charge transfer."""
from collections import defaultdict
from functools import cache

from native_strict import local,trim
from native_run_grid import ceil
from optimize import capacity

CORRECTION = 30973
SPLIT = 6950+10830
TOTAL = 100*SPLIT+CORRECTION


def endpoints(rows):
    """First repeated-mode edge forward, no within-mode split backward."""
    fw,rv = defaultdict(list),defaultdict(list)
    for p,c,r,x,y,e,m in rows:
        out = (x,y) if y else (x,) if x else ()
        fw[p,c].append((r,out,e,m))
        rv[r,out].append((p,c,e,m))

    # Each state keeps the prefix, ordered queue, assignment and mode.
    root = 0,(ord('±'),),15,13
    front = [root]
    seen = {root}
    exits = set()
    for p,q,e,m in front:
        assert q or p
        for r,out,f,k in fw[p,q[0] if q else 0]:
            state = r,q[1:]+out,f,k
            if m==k:
                exits.add(state)
            elif state not in seen:
                seen.add(state)
                front.append(state)

    back = [(0,(),0,0)]
    seen = set(back)
    for r,q,f,k in back:
        for count in range(min(2,len(q))+1):
            n = len(q)-count
            for p,c,e,m in rv[r,q[n:]]:
                if not c and n:
                    continue
                # The first reverse step has no following cell.
                if k==m and e!=f:
                    continue
                state = p,((c,)+q[:n] if c else ()),e,m
                if state not in seen:
                    seen.add(state)
                    back.append(state)
    assert (len(front),len(exits),len(back))==(398,317,29)
    residuals = {z[:2] for z in back}
    assert root[:2] not in residuals
    assert all(z[:2] not in residuals for z in exits)
    print('Alternating prefix states, first repeat exits, unsplit suffix states',
          len(front),len(exits),len(back))


@cache
def extra(b,o,d,correction,old=False):
    """Least added declaration and split costs at the given length correction."""
    mid,wide = 13857-correction,18090-correction
    best = 10**9
    for t in range(0 if old else 1,d+1):
        if 12*max(31+o,1+t)+(b-15)*t>=best:
            break
        for h in range(t+1):
            e = max(31+o,1+t,33+o-t,ceil(mid-91*d-301*t-86*h,258)+o,
                    ceil(wide-91*d-401*t-100*h,301)+o)
            best = min(best,12*e+(b-15)*t+4*h)
    return best


def minimum(x,a,b,old=False):
    """Relaxation for a strict improvement, at the specified count widths."""
    low = 10**9
    for delta in (1,0,-1):
        o = 1-delta
        for d in range(0 if old else 2,1820):
            r = max(1,ceil(x-2*delta-13*d,a),67+o-d)
            r += (r+delta)%2
            base = b*r+2*delta+13*d
            if base+12*(31+o)>=low:
                continue
            correction = 18 if old else (r+d-o+26)//100
            low = min(low,base+extra(b,o,d,correction,old))
    return max(low,2200 if b==29 else 2296)


def sufficient(x,a,b,y):
    """Moving-cut sum sufficient to exclude a competitor of price at most y."""
    if y<(2200 if b==29 else 2296):
        return 0
    top = 0
    for delta in (1,0,-1):
        o = 1-delta
        for d in range(2,min(1819,y//13)+1):
            r = max(1,ceil(x-2*delta-13*d,a),67+o-d)
            r += (r+delta)%2
            left = y-b*r-2*delta-13*d
            slack = left-12*(31+o)
            for t in range(1,min(d,slack//(b-15))+1):
                for h in range(min(t,(slack-(b-15)*t)//4)+1):
                    e = (left-(b-15)*t-4*h)//12
                    if e<max(1+t,33+o-t):
                        continue
                    charge = 91*d+301*(e-o)+401*t+100*h
                    top = max(top,100*charge+r+d-o-1)
    return (top-CORRECTION)//100+1


def floors():
    count = changes = survivors = six = 0
    near = []
    for level in 'LMQH':
        for v in range(11,41):
            x,a = capacity(v-1,level)+1,43 if v>27 else 41
            prices = {}
            for b in ((29,31) if v>27 else (29,)):
                old = minimum(x,a,b,True)
                y = minimum(x,a,b)
                assert old<=y
                count += 1
                changes += old<y
                prices[b] = old,y
                if old<y:
                    print('Improved',level,v,'middle' if b==29 else 'wide',old,y)
            for u in range(10,v):
                b = 31 if u>=27 else 29
                old,y = prices[b]
                budget = capacity(u,level)
                assert (old<=budget)==(y<=budget)
                if y<=budget:
                    survivors += 1
                    six += v-u==6
                    if v-u==6 or budget-y<20:
                        near.append((sufficient(x,a,b,budget),level,v,u,y,budget))
    assert (count,changes,survivors,six)==(172,43,360,8)
    print('Checks, improved floors, price-feasible reductions, six-version pairs',
          count,changes,survivors,six)
    print('Sufficient cut sum, level, start, destination, bit floor, capacity')
    for trial in sorted(near):
        print(*trial)


def spans(x,b,y):
    """Bounds on the unique shift for a six-version reduction."""
    a,dv = (123,196) if b==29 else (7,12)
    cap = a*(43*y-b*x+2*(43-b))//dv
    assert cap<2*18072
    # For m nonempty aligned pieces, c Hanzi contacts, g far Kanji
    # endpoints, the total mode runs q are q0, q0+2, q0+4, ...
    forms = {(m+abs(m-c-g),c,g) for m in (1,2) for c in range(m+1)
             for g in range(m+1)}
    top = [0]*(y+1)
    for q,c,g in forms:
        while (p:=(b+12)*q+2*c-2*g)<=y:
            top[p] = max(top[p],43*q-30*c-2*g)
            q += 2
    for p in range(1,y+1):
        top[p] = max(top[p],top[p-1])
        if p>=13 and top[p-13]:
            top[p] = max(top[p],top[p-13]+13)

    shortest = fewest = 1820
    longest = most = outside = 0
    for n in range(67,y//13+1):
        for r in range(3,n-1,2):
            d = n-r
            X = 43*r+2+13*d
            Y = b*r+2+13*d+extra(b,0,d,(n+26)//100)
            budget = y-Y
            if budget<0 or X+top[budget]<x:
                continue
            shortest,longest = min(shortest,n),max(longest,n)
            fewest,most = min(fewest,r),max(most,r)
            # At each q take the largest affordable number z of repeated
            # mode adjacencies outside. The sum q+z decreases as q grows.
            for q,c,g in forms:
                while True:
                    z = (budget-(b+12)*q-2*c+2*g)//13
                    if z<0 or q+z<=outside:
                        break
                    if X+43*q-30*c-2*g+13*z>=x:
                        outside = q+z
                        break
                    q += 2
    assert 67<=shortest<=longest<=1819 and fewest<=most
    return cap,shortest,longest,fewest,most,outside


def six():
    print('Level, start, W ceiling, shift cell range, mode-run range, outside cell limit')
    for level,starts in (('L',(31,32,38,39,40)),('M',(38,39,40))):
        for v in starts:
            u = v-6
            x,b,y = capacity(v-1,level)+1,29 if u<27 else 31,capacity(u,level)
            print(level,v,*spans(x,b,y))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    endpoints(trim(list(local())))
    floors()
    six()
