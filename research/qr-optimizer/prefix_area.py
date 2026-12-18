"""Maximum area saving of the undeclared Latin-1 prefix extension."""
from collections import deque
from fractions import Fraction

from earliest_dp import END, START, graph
from optimize import HEADER, band_of, capacity
from test_prefixed import cap_bound

# Minimum destinations from the onset proof. Known attaining previous and
# new versions from check_prefixed.py, including 28-H to 26-H.
CASES = {'L':(8,9,8),'M':(9,10,9),'Q':(12,13,12),'H':(14,28,26)}


def width_floor():
    """Verify a potential for 2Y - 7 times the number of added width bits."""
    initial,edges,_ = graph(0,float('inf'))
    def weight(u,v,dy):
        m = v[1]
        delta = (HEADER[m][1]-HEADER[m][0])*(v[:2]!=u[:2])
        return 2*dy-7*delta
    bound = {START:2*initial-14}
    work = deque([START])
    queued = set(work)
    while work:
        u = work.popleft()
        queued.remove(u)
        for dy,v,_,_ in edges.get(u,()):
            cost = bound[u]+weight(u,v,dy)
            if v not in bound or cost<bound[v]:
                bound[v] = cost
                if v not in queued:
                    queued.add(v)
                    work.append(v)
    assert bound[START]==68
    assert all(bound[v]<=bound[u]+weight(u,v,dy)
               for u,row in edges.items() for dy,v,_,_ in row)
    assert bound[END]==1654
    print('One-lead minimum',bound[END],'labels',len(bound))
    # An exterior Byte segment contributes at least -16. Every other
    # segment or declaration can pay for one neighboring Byte segment.
    for m,body in [(1,4),(2,6),(8,13),(13,13)]:
        assert 2*(HEADER[m][0]+body)-7*2>=16
    assert 2*12>=16 and 2*(HEADER[4][0]+8)-7*8==-16
    return bound[END]-32


def cross(margin):
    for e in 'LM':
        cap = capacity(9,e)
        miss = capacity(10,e)+1
        # Width increments are even. Conversion adds at most 12 bits.
        required = ((miss-cap-12+1)//2)*2
        one = 2*(cap+12)-7*required
        many = cap-5*required//2
        assert one<margin
        assert many<=1041  # PREFIX_PRESSURE.md, separately replayed.
        print(e,'widening required',required,'upper scores',one,many)


def saving(a,b):
    return 1-Fraction(17+4*b,17+4*a)**2


def versions():
    cap_bound()
    count = 0
    global_bound = 0
    for e,(start,src,dest) in CASES.items():
        best = Fraction(0)
        for v in range(1,40):
            count += 1
            if v<start:
                assert capacity(v,e)<(1329,1457)[band_of(v)]
                continue
            # Only v=26 can have more than one step. All earlier 9 to 10
            # transitions were checked above, including a miss by one bit.
            a = min(40,v+1+int(v==26))
            best = max(best,saving(a,v))
        actual = saving(src,dest)
        if e=='Q':
            assert actual<=best==saving(28,26)
        else:
            assert actual==best
        global_bound = max(global_bound,best)
        print(e,src,'to',dest,'attained',actual,'upper',best,f'{float(best)*100:.6f}%')
    assert count==156 and global_bound==saving(9,8)
    print('Global maximum',global_bound)


def verify():
    cross(width_floor())
    versions()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
