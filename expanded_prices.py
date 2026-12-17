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
import cyclic_g
from short_labels import verify as check_labels
from prefix76 import verify as check_76
from round_price import verify as check_round
from shift_exit import verify as check_shift

FLOORS = dict(additional.FLOORS,L=664,M=551,Q=452,H=350)

def single_ascii(y,slack):
    for other in range(slack//234+1):
        yield 0,0,other,8*other,234*other
        for mode,header in [(1,14),(2,13)]:
            for size in range(1,(y-76-13)//3+1):
                data=(10*size+2)//3 if mode==1 else (11*size+1)//2
                charge=50*(header+data)-166*size+234*other
                if charge<=slack:
                    yield mode,size,other,8*other+header+data,charge

def ascii_parts(y,slack):
    # Three neutral segments cost at least 2,106. A pair may coexist with Byte ASCII.
    entries = list(single_ascii(y,slack))
    yield from entries
    if slack>=1404:
        neutral = [row for row in entries if row[0] and not row[2] and row[4]+702<=slack]
        for i,(_,n,_,paid,cost) in enumerate(neutral):
            for _,m,_,more,fee in neutral[i:]:
                for other in range((slack-cost-fee)//234+1):
                    yield 3,n+m,other,paid+more+8*other,cost+fee+234*other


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


def split_cap(g, x, u, a, other, paid, mode):
    """Maximum base Kanji count, negative if no spelling. See SPLIT_COPY.md."""
    q = 2 if mode==3 else int(mode>0)
    extra = min(q,u+other)
    margin = g-x-8*a+paid+12*extra
    if margin < 0:
        return -1
    return min((g-x)//3+u+a, margin//3+u+other-extra)


def arithmetic(level,y,*,endpoints=False,tight=False):
    x,z=capacity(9,level)+1,capacity(10,level)
    slack=50*y-11*(8*((x+7)//8))-6*(4*x-3*z)-5642
    # Seven exterior joins cost 1848. Check neutral losses separately.
    assert slack<=2012 and 4*y-8*((x+7)//8)<IMPLICIT and 8*y<5*x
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
                            explicit_required=8*total+12*(h+b+a)+eligible<x
                            if explicit_required and (a<=4 or (mode==1 and not other)):
                                if rounded(total,eligible,g,x)<4*x-3*z:continue
                            assert mode!=3 or s<600
                            assert s<(2000 if extended(level,y) else 1056)
                            # Two omitted Hanzi openings also omit two cells
                            # unless a neutral segment separates equal labels.
                            assert not mode or s<1200 or j<100
                            if tight:
                                if explicit_required and rounded(total,eligible,g,x,a//5)<4*x-3*z:
                                    continue
                                k=split_cap(g,x,u,a,other,paid,mode)
                                if k<0:
                                    continue
                            counts[("mixed" if mode and other else str(mode)),a>4]+=1
                            row=(j,h,t,u,d,b,g,s,a,mode)
                            yield row+(k,) if tight else row
    print(level,y,slack,counts,flush=True)


def extended(level,y):
    return y>={'H':347,'L':644,'M':531,'Q':430}[level]


def forced(level,y):
    return y>={'L':649,'M':537,'Q':437}.get(level,10000)


def cases(level,y,*,tight=False):
    low = y >= {"L":645,"M":532,"Q":431}.get(level,10000)
    endpoints = extended(level,y) or (level=='H' and y>=346)
    tests,patterns = additional.cases(level,y,y+1,ordered=True,
        profiles=partial(arithmetic,endpoints=endpoints,tight=tight),exact_loss=endpoints,
        suffix_count=(level=='Q' and (y==429 or y>=432)),
        prefix_price=extended(level,y),few_d=low,force88=forced(level,y),
        single104=y>={'L':653,'M':541,'Q':439}.get(level,10000))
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


def flags_for(level,y):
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
    if y>={'L':653,'M':541,'Q':439}.get(level,10000):
        flags.extend(['-DQR_SIX','-DQR_FOUR116','-DQR_REVPAIR','-DQR_LAYOUT112','-DQR_SINGLE100','-DQR_FREE_G','-DQR_ASCII_BK'])
    if y>={'Q':444,'M':545,'L':657}.get(level,10000):
        flags.extend(['-DQR_SEVEN','-DQR_DIRECT17','-DQR_REACH100'])
    if y>={'Q':445,'M':545,'L':657}.get(level,10000):
        flags.extend(['-DQR_GSC',f'-DQR_REVERSE82={y}','-DQR_MARK34','-DQR_OPENING120','-DQR_FIVE116','-DQR_NOJOIN38','-DQR_ROTATED38','-DQR_SPAN37'])
    if y>={'Q':445,'M':544,'L':657}.get(level,10000):
        flags.append('-DQR_CYCLIC_G')
    if y>={'Q':446,'M':546,'L':657}.get(level,10000):
        flags.extend(['-DQR_ISOLATED16','-DQR_SPAN35','-DQR_PRE30','-DQR_TWOEND','-DQR_ZERO35','-DQR_END_H','-DQR_FIND35','-DQR_LATE4','-DQR_K_TOUCH','-DQR_GBMARK','-DQR_TERMINAL83','-DQR_POSITION','-DQR_HKS32','-DQR_DOT_SOURCE','-DQR_NATIVE_ROOM'])
    if level == 'M' and 547 <= y < 554:
        flags.append(f'-DQR_FORWARD_M={y}')
    if level in 'LMQ' and {'Q':447,'M':546,'L':659}[level] <= y < {'Q':460,'M':555,'L':673}[level]:
        flags.extend(['-DQR_FULL104',f'-DQR_FULL76={y}'])
    if (level,y) in (('L',660),('M',548),('L',661),('M',549)):
        flags.extend(['-DQR_QUEUE_WORDS','-DQR_REVERSE104'])
    if (level,y) in (('L',661),('M',549)):
        flags.extend(['-DQR_WORDS100','-DQR_WORDS104'])
    if level=='Q' and y==448:
        flags.extend(['-DQR_QUEUE_WORDS','-DQR_REVERSE104','-DQR_WORDS100','-DQR_WORDS104'])
    if level=='L' and y==660:
        flags.append('-DQR_WORDS104')
    if level=='M' and y==549:
        flags.append('-DQR_LATE_F')
    if level=='M' and y==548:
        flags.extend(['-DQR_WORDS100','-DQR_LATE_F'])
    if y>={'Q':449,'M':550,'L':662}.get(level,10000):
        flags.extend(['-DQR_QUEUE_WORDS','-DQR_REVERSE104','-DQR_WORDS100','-DQR_WORDS104'])
        if y>={'Q':449,'M':550,'L':663}[level]:
            flags.append('-DQR_EIGHT')
    if y>={'Q':448,'M':549,'L':661}.get(level,10000):
        flags.append('-DQR_ASCII104')
    if (level,y) in (('Q',451),('L',664)):
        flags.extend(['-DQR_DIRECT31',f'-DQR_TURN112={y}','-DQR_RETAINED76'])
    if (level,y)==("L",664):
        flags.extend(["-DQR_NATIVE40","-DQR_HGHSC","-DQR_HKS24"])
    return flags


def search(level,y,*,tight=False,subset=None):
    tests,patterns = cases(level,y,tight=tight)
    if subset is not None:
        start,stop=subset
        if not 1<=start<=stop<=len(patterns):
            raise ValueError(f'Choose a header interval within 1 to {len(patterns)}')
        patterns=patterns[start-1:stop]
        # Keep a single GB control so the executable checks its input.
        tests=tests[:1]
    flags = flags_for(level,y)
    tag='expanded-'+level+str(y)
    if subset is not None:
        tag+=f'-rows-{start}-{stop}'
    traverse(tests,patterns,tag,flags)
    if subset is None:
        print('Excluded',y,'for',level,flush=True)
    else:
        print(f'Checked {level} {y} header rows {start} through {stop} only',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    from argparse import ArgumentParser
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--case',nargs=2,metavar=('LEVEL','PRICE'),
                        help='Test one price after the shared prerequisites')
    parser.add_argument('--rows',type=int,nargs=2,metavar=('FIRST','LAST'),
                        help='Test only this inclusive range of header patterns, numbered from 1')
    parser.add_argument('--tight',action='store_true',
                        help='Apply neutral block and split-copy bounds before traversal')
    args=parser.parse_args()
    if args.case:
        level,price=args.case
        high={'Q':451,'L':664,'M':551,'H':349}
        if level not in high or price not in map(str,range(additional.FLOORS[level],high[level]+1)):
            parser.error('Choose a price in the checked arithmetic range')
    elif args.rows:
        parser.error('--rows requires --case')
    labels()
    closure()
    endpoint_checks()
    check_exit()
    check_prefix()
    check_terminal()
    check_reverse()
    check_last()
    check_shrink()
    import direct17
    direct17.verify()
    check_round()
    check_shift()
    phase_prices.verify()
    hs_price.verify()
    cyclic_g.verify()
    if not args.case or int(args.case[1]) >= {'Q':445,'M':545,'L':657}.get(args.case[0],10000):
        import gsc_price
        gsc_price.verify()
        import reverse82
        reverse82.verify()
        import mark_reach
        mark_reach.verify()
        import opening120
        opening120.verify()
        import nojoin38
        nojoin38.verify()
        import rotated38
        rotated38.verify()
        import entry_span
        entry_span.verify()
    if args.case and tuple(args.case) in (('Q','451'),('L','664')):
        import direct31
        direct31.verify()
        import turn112
        turn112.verify()
    check_labels()
    check_76()
    additional.check_utf8()
    additional.check_terminals()
    if args.case:
        search(args.case[0],int(args.case[1]),tight=args.tight,subset=args.rows)
    else:
        for level in FLOORS:
            for y in range(additional.FLOORS[level],FLOORS[level]):
                search(level,y,tight=args.tight)
