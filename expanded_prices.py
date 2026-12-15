"""Check a wider range of ASCII and neutral profiles near version 10."""
from collections import Counter
from functools import partial

from mappings import alphabet, HANZI, SHARED
from onset import catalog
from narrow_l import labels, traverse
from hanzi_closure import closure
from hanzi_exit import check_exit
from implicit_prices import FLOOR as IMPLICIT
from prefix_price import verify as check_prefix
from optimize import capacity
from terminal_price import verify as check_terminal
from reverse_gate import verify as check_reverse
from last_group import verify as check_last
from reverse_shrink import verify as check_shrink
from reprice import rounded,width
import additional
import phase_prices
import hs_price
from short_labels import verify as check_labels
from prefix76 import verify as check_76
from round_price import verify as check_round
from shift_exit import verify as check_shift

FLOORS = dict(additional.FLOORS,L=653,M=541,Q=438,H=350)

def ascii_parts(y,slack):
    for other in range(slack//234+1):
        yield 0,0,other,8*other,234*other
        for mode,header in [(1,14),(2,13)]:
            for size in range(1,(y-76-13)//3+1):
                data=(10*size+2)//3 if mode==1 else (11*size+1)//2
                charge=50*(header+data)-166*size+234*other
                if charge<=slack:
                    yield mode,size,other,8*other+header+data,charge

def endpoint_checks():
    # A digit cannot be the first low byte in a positive interval.
    old=dict(alphabet())
    assert min(min(w) for c,xs in old.items() if not c.isascii() for w in xs)==64
    assert all(min(x)>=64 for table in (HANZI,SHARED) for x in table.values())
    # With d=0, a reverse terminal can only use a declared C page.
    exact,_,_=catalog(old,-1)
    endings={(page,mode) for entries in exact.values() for x,y,page,mode,_ in entries
             if len(x)==2 and x.endswith(y) and len(y)==1}
    assert all(mode==4 and (0<=page<=18 or 21<=page<=24) for page,mode in endings)
    assert (0,4) in endings
    print('Digit barrier and reverse endpoints checked')


def arithmetic(level,y,*,endpoints=False):
    x,z=capacity(9,level)+1,capacity(10,level)
    slack=50*y-11*(8*((x+7)//8))-6*(4*x-3*z)-5642
    assert slack<1404 and 4*y-8*((x+7)//8)<IMPLICIT and 8*y<5*x
    counts=Counter()
    for mode,size,other,paid,charge in ascii_parts(y,slack):
        a=size+other
        room=y-paid
        for j in range(76,room,4):
            for h in range(1,(room-j)//13+1):
                n,rem=divmod(room-j-13*h,8)
                if rem:continue
                for t in range(n+1):
                    b=n-t
                    total=2*h+n+a
                    cap=slack+5642-charge-50*j-24*h-174*t
                    if cap<0:break
                    for u in range(min(h+b,cap//264+1)):
                        r=h+b-u
                        g=8*total+24*r
                        if g<x:break
                        if endpoints and slack-charge<600 and mode==1 and not other and g-(8*a-paid)<x:break
                        for d in range(min((cap-264*u)//90,h+t)+1):
                            s=50*j+24*h+174*t+264*u+90*d-5642
                            if s<0:continue
                            eligible=h+t-d
                            assert s+charge<=slack
                            p=8*total+15*eligible+5*a
                            if p<4*x-3*z:break
                            if width(r,eligible)>z-x:continue
                            assert 8*total+12*(h+b+a)+eligible<x
                            if a<=4 or (mode==1 and not other):
                                if rounded(total,eligible,g,x)<4*x-3*z:continue
                            assert s<(1400 if extended(level,y) else 1056)
                            if j in (80,92):
                                assert s<1320
                            counts[("mixed" if mode and other else str(mode)),a>4]+=1
                            yield j,h,t,u,d,b,g,s,a,mode
    print(level,y,slack,counts,flush=True)


def extended(level,y):
    return y>={'H':347,'L':644,'M':531,'Q':430}[level]


def forced(level,y):
    return y>={'L':649,'M':537,'Q':437}.get(level,10000)


def cases(level,y):
    low = y >= {"L":645,"M":532,"Q":431}.get(level,10000)
    endpoints = extended(level,y) or (level=='H' and y>=346)
    tests,patterns = additional.cases(level,y,y+1,ordered=True,
        profiles=partial(arithmetic,endpoints=endpoints),exact_loss=endpoints,
        suffix_count=(level=='Q' and (y==429 or y>=432)),
        prefix_price=extended(level,y),few_d=low,force88=forced(level,y))
    assert y<8*128
    # With t=0 and at most one d, a retained price below 128 is impossible.
    kept = [row for row in patterns if not (row[0]<128 and row[4]==0 and row[6]<=1)]
    print('Header patterns removed by closure',len(patterns)-len(kept),flush=True)
    # Skip the expensive long Byte prefixes when even the shortest
    # terminal must violate a d limit. Check both possible header totals.
    def blocked(row):
        j,h,_,_,t,_,d,_,a,_=row
        if low and j<100 and d<=1:
            return True
        if h!=1 or a or d:
            return False
        return (j in (76,88) and t>=11) or (extended(level,y) and j==88)
    return tests,[row for row in kept if not blocked(row)]


def search(level,y):
    tests,patterns = cases(level,y)
    flags = ['-DQR_SHORT','-DQR_HIGH','-DQR_WIDTH','-DQR_ROUND','-DQR_EXTRA',
             '-DQR_HANZI','-DQR_DEEP','-DQR_EXTEND','-DQR_SINGLE','-DQR_ORDER','-DQR_PRICE']
    if extended(level,y) or (level=='H' and y>=346):
        flags.append('-DQR_LAST')
    if extended(level,y):
        flags.extend([f'-DQR_MIDDLE={capacity(10,level)}',
                      f'-DQR_NARROW={capacity(9,level)+1}'])
        if level!='H' or y>=348:
            flags.extend(['-DQR_EXIT','-DQR_DROP'])
    if y>={'Q':435,'M':537,'L':648}.get(level,10000):
        flags.extend(['-D_GLIBCXX_ASSERTIONS','-DQR_ONE','-DQR_TAIL'])
    if forced(level,y) or (level=='Q' and y==436):
        flags.append('-DQR_88')
    if forced(level,y):
        flags.append('-DQR_DOT_PRICE')
    if y>={'L':651,'M':539,'Q':438}.get(level,10000):
        flags.extend(['-DQR_HS','-DQR_REMAINDER'])
    elif level=='M' and y>=538:
        flags.append("-DQR_HS")
    if y>={'L':653,'M':541,'Q':438}.get(level,10000):
        flags.extend(['-DQR_PREFIX76','-DQR_REVERSE88'])
    traverse(tests,patterns,'expanded-'+level+str(y),flags)
    print('Excluded',y,'for',level,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    labels()
    closure()
    endpoint_checks()
    check_exit()
    check_prefix()
    check_terminal()
    check_reverse()
    check_last()
    check_shrink()
    check_round()
    check_shift()
    phase_prices.verify()
    hs_price.verify()
    check_labels()
    check_76()
    additional.check_utf8()
    additional.check_terminals()
    for level in FLOORS:
        for y in range(additional.FLOORS[level],FLOORS[level]):
            search(level,y)
