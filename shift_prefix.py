"""Lower-bound a pending queue by its bytes and their last possible labels."""
from collections import defaultdict
from functools import lru_cache

from direct_price import prefix_rules
from mappings import units
from optimize import HEADER, capacity
from prefix_join import backward, front
from shift_exit import ENTRIES

# Six units per bit. The verifier checks each inequality on integer data.
WEIGHTS=(72,)*64+(
    81,84,78,83,89,91,78,94,97,78,78,78,78,91,78,81,
    84,84,93,84,83,89,91,101,96,102,93,91,78,91,84,96,
    93,125,119,81,123,78,78,78,78,121,91,130,100,115,125,100,
    78,78,78,87,101,106,78,108,101,95,99,99,87,84,84,72,
    72,72,72,72,72,75,75,73,75,75,75,81,72,72,78,72,
    73,73,72,72,72,72,72,72,72,72,72,72,72,72,72,73,
    72,72,72,77,83,82,75,73,85,75,85,84,72,78,78,76,
    75,78,72,85,85,91,88,91,72,72,72,72,85,72,75,78,
    78,87,78,77,83,85,95,106,96,87,85,84,100,78,90,87,
    90,95,87,85,100,100,102,95,96,93,93,102,116,104,102,101,
    72,72,72,81,95,104,106,104,89,116,100,81,79,78,102,72,
    111,81,111,111,106,81,79,94,120,117,117,120,117,120,120,120)
INF=10**6


def price(q):
    return sum(map(WEIGHTS.__getitem__,q))


def prices(table):
    exact=defaultdict(dict)
    partial=defaultdict(dict)
    opening={e for entries in table[2].values() for x,e,m,y in entries}
    assert opening=={26,28,29,30} and min(WEIGHTS)>=72 and len(WEIGHTS)==256

    def record(row,label,value):
        row[label]=min(row.get(label,INF),value)

    count=0
    for words in table[0].values():
        for x,e,m,y in words:
            assert 127 not in x+y and min(x+y)>=64
            delta=6*(8*len(y) if m==4 else 13)+price(x)-price(y)
            assert delta>=0
            count+=1
            record(exact[y],(e,m),delta)
            for j in range(len(y)):
                record(partial[y[j:]],(e,m),delta)
    print('Verified',count,'word prices',flush=True)
    return exact,partial,opening


def test(data,band):
    exact,partial,opening=data
    headers={m:6*row[band] for m,row in HEADER.items()}
    initial={(e,m):0 for e in opening for m in (4,8,13)}

    @lru_cache(maxsize=180000)
    def state(q):
        # Values indexed by the label following the pending suffix.
        # An absent label gets the common price for a new declaration.
        if not q:
            return 144,initial
        default,transparent=INF,{}
        if q[-1]<128:
            default,transparent=state(q[:-1])
        current={}
        for n in range(1,min(len(q),4)+1):
            r,w=q[:-n],q[-n:]
            prev,labels=state(r)
            for label,v in (exact if r else partial).get(w,{}).items():
                value=v+labels.get(label,prev)
                if value<current.get(label,INF):
                    current[label]=value
            if not all(c&192==128 for c in w[1:]):
                continue
            # Uncatalogued UTF-8 identities, including partial first words.
            if ((n==2 and 194<=w[0]<=223) or (n==3 and 224<=w[0]<=239)
                    or (n==4 and 240<=w[0]<=244)):
                size=n
            elif not r and n<=3 and 128<=w[0]<=191:
                size=n+1
            else:
                continue
            value=48*size+labels.get((26,4),prev)
            if value<current.get((26,4),INF):
                current[26,4]=value

        result=current.copy()
        for (e,m),v in current.items():
            charged=v+headers[m]
            default=min(default,charged+72)
            if e in (20,29):
                other=(e,4 if m!=4 else 8 if e==20 else 13)
                if charged<result.get(other,INF):
                    result[other]=charged
        for label,v in transparent.items():
            result[label]=min(v,result.get(label,INF))
        return default,{k:v for k,v in result.items() if v<default}

    def affordable(q,e,m,limit):
        default,values=state(q)
        return price(q)+values.get((e,m),default)<=6*limit
    return affordable


def grids(low):
    assert low==881
    for level,version in [('L',6),('Q',9)]:
        assert capacity(version-1,level)<low<=1043<=capacity(version,level)
        print(level,'minimum version',version,'previous capacity',capacity(version-1,level))


def verify():
    table=prefix_rules(True)
    data=prices(table)
    assert all(q[-2:]==b'\xa1\xa4' and 0xa4 not in q[:-2] for q in ENTRIES)
    # First exclude version 8-Q. All five entries have the mark at the end.
    bill=41+426+120
    cap=capacity(8,'Q')-bill
    assert cap==293
    limits={x+q[:-2]:cap for q in ENTRIES for x in units('·').values()}
    assert len(limits)==15
    bound=131
    backward(table,front(bound,0),bound,limits,0,affordable=test(data,0))
    print('Full price at least',cap+bill+1,flush=True)
    grids(cap+bill+1)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
