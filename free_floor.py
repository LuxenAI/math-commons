"""Independent text-only floors for the five inputs in check_prefixed.py.

No raw bytes are supplied. Enumerate complete data segments ending at a
Unicode position and relax all Byte-guess checks and count overflows.
The divergence bound uses the earlier fourteen-block theorem.
"""
from functools import cache

from mappings import HANZI, PLAIN, SHARED, SINGLE, clean, units

SET = {2,3,*SINGLE,20,25,26,27,28,29,30}

AN = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:'
WIDTH = {1:(10,12,14), 2:(9,11,13), 4:(8,16,16), 8:(8,10,12), 13:(8,10,12)}
INF = 10**9
ROOTS = (-3,-20,-26)
EXPECTED = {
    ('L',8):  ((911,959,975),   (923,968,980),   656),
    ('M',9):  ((829,877,890),   (854,901,914),   590),
    ('Q',12): ((834,882,895),   (859,904,916),   598),
    ('H',14): ((813,861,874),   (838,883,895),   577),
    ('H',26): ((2188,2236,2252),(2197,2244,2257),1918),
}


def body(mode,n):
    if mode==1:
        return (10*n+2)//3
    if mode==2:
        return (11*n+1)//2
    if mode==4:
        return 8*n
    return 13*n


@cache
def choices(c,page):
    """Mode and count on a page. Negative pages are fixed no-ECI guesses.

    Page zero denotes the Latin-1 part before the first explicit ECI.
    At a declared alignment native words have to reproduce both readers'
    scalar on their bytes. See the identity audit in EARLIEST.md.
    """
    options = []
    u = units(c)
    if c in AN[:10]:
        options.append((1,1))
    if c in AN:
        options.append((2,1))
    if w:=u.get(abs(page) or 3):
        options.append((4,len(w)))
    if (page<0 or page==20) and len(u.get(20,b''))==2:
        options.append((8,1))
    if ((page<0 and c in PLAIN) or (page==29 and c in HANZI)
            or (page==30 and c in SHARED)):
        options.append((13,1))
    return dict(options)


def segments(text,end,page):
    """Walk a whole segment backwards, counting all remaining viable modes."""
    counts = dict.fromkeys(WIDTH,0)
    for start in range(end-1,-1,-1):
        add = choices(text[start],page)
        counts = {m:n+add[m] for m,n in counts.items() if m in add}
        if not counts:
            return
        for m,n in counts.items():
            # Hanzi includes a four-bit subset indicator.
            base = 4+4*(m==13)+body(m,n)
            yield start,tuple(base+w for w in WIDTH[m])


def minima(values):
    return tuple(map(min,zip(*values,strict=True)))


def aligned(text):
    # Source costs already include the declaration needed for the next
    # segment's page. A no-ECI root can never enter a declared path.
    pages = tuple(sorted(SET))
    source = [{**dict.fromkeys(ROOTS+(0,),(0,)*3),**dict.fromkeys(pages,(12,)*3)}]
    for end in range(1,len(text)+1):
        closed = {}
        for p in ROOTS+(0,)+pages:
            values = [(INF,)*3]
            for i,price in segments(text,end,p):
                values.append(tuple(x+y for x,y in zip(source[i][p],price,strict=True)))
            closed[p] = minima(values)
        before_switch = minima(closed[p] for p in (0,)+pages)
        next_page = tuple(min(INF,v+12) for v in before_switch)
        # Declaring again is allowed only for positive pages. Dominating
        # the redundant same-page declaration costs no extra state.
        source.append({p:minima((closed[p],next_page)) if p>0 else closed[p]
                       for p in closed})
    return {p:closed[p] for p in ROOTS},minima(closed[p] for p in pages)


def body_floor(c):
    # Minimum JS payload, even if the C++ reader has a different boundary.
    u = units(c)
    low = min(8*len(w) for w in u.values())
    if c in PLAIN or len(u.get(20,b''))==2:
        low = min(low,13)
    if c in AN:
        low = min(low,3 if c in AN[:10] else 5)
    return low


def lower(text):
    assert text and all(clean(c) and c not in '\ufeff\ufffd' for c in text)
    implicit,explicit = aligned(text)
    # QUEUE_FLOOR.md applies within one disagreement interval. Each of its
    # fourteen essential declared blocks pays for an ECI and at least one
    # data opening. The prefix cannot contain an aligned native word on 15.
    payload = sum(map(body_floor,text))
    divergent = tuple(payload+14*(12+w) for w in (12,14,16))
    floor = minima((*implicit.values(),explicit,divergent))
    return floor,implicit,explicit,payload,divergent


def verify():
    from check_prefixed import CASES
    covered = set()
    for level,v,prefix,(suffix,_),_ in CASES:
        key = (level,v)
        assert key not in covered
        covered.add(key)
        text = prefix+suffix
        floor,implicit,explicit,payload,divergent = lower(text)
        assert (floor,explicit,payload)==EXPECTED[key]
        assert floor==implicit[-26]
        assert implicit[-3]==implicit[-20]==(INF,)*3
        assert all(a<min(b,c) for a,b,c in zip(floor,explicit,divergent,strict=True))
        print(level,v,len(text),'scalars, implicit UTF-8',floor,
              'declared aligned',explicit,'JS payload at least',payload,
              'divergent at least',divergent,flush=True)
    assert covered==set(EXPECTED)
    print('All 15 floors use the implicit UTF-8 route. No implicit Latin-1 or Shift JIS fit.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
