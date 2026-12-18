"""Exclude a Numeric or Alphanumeric segment through version 4-L.

In an expanded spelling with a declared incompatible dot, the pressure
proof charges at least 5,642 on the retained interval. A neutral segment
with an ASCII count a, header H and data cost P adds 50(H+P)-166a,
even if its bytes participate in the interval by rotation. At most one
such segment fits the 742 slack, with no other ASCII or omitted header.
See NEUTRAL_L.md for the refinement using the base price on a digit run.
"""
from collections import Counter

from bridge import lower
from optimize import capacity


def candidates(level='L', ceiling=capacity(4,'L')):
    x,z=capacity(9,level)+1,capacity(10,level)
    for y in range(lower(level),ceiling+1):
        slack=50*y-11*(8*((x+7)//8))-6*(4*x-3*z)-5642
        # Minimum neutral charge is 702 at three Numeric digits.
        assert slack<702+234
        for mode,header in [(1,14),(2,13)]:
            if slack<50*header:
                continue
            for a in range(1,y//3+1):
                data=(10*a+2)//3 if mode==1 else (11*a+1)//2
                extra=50*(header+data)-166*a
                assert extra>=702
                if extra>slack:
                    continue
                room=y-header-data
                for j in range(76,room,4):
                    for h in range(1,(room-j)//13+1):
                        n,r=divmod(room-j-13*h,8)
                        if r:
                            continue
                        # n Byte bytes here are entirely non-ASCII.
                        for t in range(n+1):
                            for u in range(h+n-t):
                                g=8*(n+2*h+a)+24*(n-t+h-u)
                                if g<x:
                                    break
                                for d in range(h+t+1):
                                    p=8*(n+2*h)+15*(h+t-d)+13*a
                                    if p<4*x-3*z:
                                        break
                                    score=50*y-11*g-6*p-extra
                                    assert score==50*j+24*h+174*t+264*u+90*d
                                    if score>=5642:
                                        yield y,mode,a,j,h,t,u,d,p,n-t


def verify():
    bound=4*(capacity(9,'L')+1)-3*capacity(10,'L')
    seen=Counter()
    largest=0
    for y,mode,a,j,h,t,u,d,p,_ in candidates():
        seen[y,mode,a]+=1
        assert mode==1
        # One Byte digit loses five. Otherwise all digits are
        # consecutive neutral data, worth at most 8a+4 altogether.
        largest=max(largest,p-min(5,5*a-4))
        assert largest<bound
    assert all(y==640 for y,mode,a in seen)
    assert (sum(seen.values()),len(seen),largest)==(80,16,851)
    print('Before digit repricing',sorted(seen.items()))
    print('No neutral segment survives through 640 bits at 10-L')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
