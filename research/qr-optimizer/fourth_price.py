"""All direct-exit prices at d<=4. Run after third_price.py."""
from itertools import product

from larger import TMP, tables
from mappings import SHARED, units
from optimize import HEADER
from pair_l import catalogue, DOT
from prefix_join import exclude
from round_price import charge
from third_price import entries


def prior(q):
    """Invert every intact or split S ending found under this cap."""
    split=DOT not in q
    if split:
        assert q.startswith(b'\xa4')
        z,rest=b'',q[1:]
    else:
        assert not q.startswith(b'\xa4') and q.count(DOT)==1
        z,rest=q.split(DOT)
    choices=[]
    price=0
    while rest:
        if rest[0]<128:
            price+=charge(rest[0])
            choices.append((rest[:1],))
            rest=rest[1:]
        else:
            choices.append({x for c,y in SHARED.items() if y==rest[:2]
                            for x in units(c).values()})
            price+=13
            rest=rest[2:]
    possible=set()
    for xs in product(*choices):
        x=b''.join(xs)
        if split:
            if not x.endswith(DOT[:1]):
                continue
            x=x[:-1]
        possible.add(x+z)
    return possible,price


def join_limits(data,band,total):
    reserved=24+HEADER[13][band]+13+HEADER[4][band]
    first=12+min(HEADER[13][band]+13,HEADER[4][band]+16)
    allowed={}
    count=0
    for q,c in data.items():
        if total-c-reserved<first:
            continue
        count+=1
        roots,additional=prior(q)
        for a in units('·').values():
            for r in roots:
                t=a+r
                allowed[t]=max(allowed.get(t,-1),total-reserved-c-additional)
    print('Band',band,'ceiling',total,'C cap',total-first-reserved,
          count,'entries',len(allowed),'pre-dot queues',flush=True)
    return allowed


def verify():
    TMP.mkdir(exist_ok=True)
    path=TMP/'fourth-transitions.txt'
    tables(path)
    _,pages=catalogue(path)
    # Other pages already need seven d in the pair relaxation.
    data={}
    for page in (7,22):
        for wrap in (False,True):
            current=entries(pages[page],wrap,196,4)
            assert len(current)==(0 if page==7 else 3 if wrap else 2137)
            assert not data.keys()&current.keys()
            data.update(current)
    for band,limit in enumerate((286,314,316)):
        allowed=join_limits(data,band,limit)
        exclude(allowed,(105,125,127)[band],band)
        print('Full price at least',limit+1,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
