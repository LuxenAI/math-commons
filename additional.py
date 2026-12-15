"""Additional prices above the first rounded bound. See ADDITIONAL.md."""
from collections import defaultdict
from itertools import chain

from mappings import alphabet
from narrow_l import labels, traverse, undominated
from onset import catalog
from optimize import capacity
from reprice import arithmetic, FLOORS as PREVIOUS


FLOORS = {'L':643,'M':530,'Q':429,'H':343}


def check_terminals():
    exact,_,_ = catalog(dict(alphabet()),1)
    pages = set()
    for entries in exact.values():
        for x,y,page,mode,_ in entries:
            if len(x)==2 and len(y)==1 and x.endswith(y):
                assert mode==4 and (3<=page<=18 or 21<=page<=24)
                pages.add(page)
    assert pages==set(range(3,14)) | set(range(15,19)) | set(range(21,25))
    print('Forward two-byte terminals restricted to single-byte pages')


def check_utf8():
    for c,words in alphabet():
        encoded = c.encode()
        assert all(len(x)<=len(encoded) for x in words)
        if not c.isascii():
            assert len(encoded)<=3
    print('UTF-8 dominates each catalogued alternative in byte length')


def cases(level, start=None, stop=None, *, ordered=None, profiles=arithmetic,
          exact_loss=False, suffix_count=False, prefix_price=False, few_d=False, force88=False, single104=False):
    if ordered is None:
        ordered = level=='L'
    x = capacity(9,level)+1
    groups = defaultdict(set)
    tests = set()
    prices = range(start or PREVIOUS[level],stop or FLOORS[level])
    assert prices
    for row in chain.from_iterable(profiles(level,y) for y in prices):
        j,h,t,u,d,b,g,s,a,mode = row[:10]
        k = row[10] if len(row)==11 else (g-x)//3+u+a
        if mode and s>=800 and j>=92:
            # A neutral segment between equal labels can disappear
            # with a 16-bit opening while keeping all the Hanzi words.
            groups[0].add((j-16,h,max(1,h-(s-800)//24),b,t,u,d,k,a))
        # At J=88 a forced C leads to either a reverse unmarked
        # ending or a 76-bit retained interval. See TERMINAL_PRICE.md.
        if few_d and j==88 and d<=2 and b>2*t+2*(d//2)+2*u+2 and b-(t+2)//3<36:
            continue
        if s>=1800 and j>=112:
            # Three missing 12-bit openings. A fourth opening, or
            # even a 16-bit one among the three, exceeds the room.
            assert not mode and s<2000
            groups[0].add((j-36,h,max(1,h-(s-1800)//24),b,t,u,d,k,a))
        if s>=1648 and j>=108 and h>2:
            # Losing two 16-bit openings without a neutral separator
            # also loses two Hanzi cells. See ENDPOINTS.md.
            assert not mode
            groups[0].add((j-32,h-2,max(1,h-(s-1600)//24),b,t,u,d,k,a))
        if s>=1424 and j>=104 and h>1:
            # Losing 12+16 requires an omitted Hanzi word.
            groups[0].add((j-28,h-1,max(1,h-(s-1400)//24),b,t,u,d,k,a))
        if s>=1200 and j>=100:
            # Two lost openings cost at least 24 bits. A loss of 28 also
            # omits a Hanzi cell, costing at least 1,424 in total.
            groups[0].add((j-24,h,1,b,t,u,d,k,a))
        if s>=600 and j>=88:
            # Keep the full b,t counts for the optional endpoint check.
            key = (4,b,t) if exact_loss and j==112 and not mode else 0
            if single104 and j==116:
                key = 6
            groups[key].add((j-12,h,max(1,h-(s-600)//24),b,t,u,d,k,a))
        if s>=824 and j>=92 and h>1:
            groups[3].add((j-16,h-1,max(1,h-(s-800)//24),b,t,u,d,k,a))
        # Full J=88 only. Keep every omitted-header alternative above.
        if force88 and j==88 and not a and b>2*t+2*(d//2)+2*u+2:
            if d>=3:
                groups[5].add((j,h,h,b,t,u,d,k,a))
            continue
        if j in (76,84,96) and b<=t:
            # No guaranteed singleton. Allow the whole segment grammar.
            groups[0].add((j,h,1,b,t,u,d,k,a))
            continue
        if j in (84,96):
            continue
        if j in (76,88,100) and not t:
            continue
        if few_d and j==88 and d<=2 and b>2*t+2*(d//2)+2*u+2:
            continue
        # Changed halfwidth kana cost exactly two d units apiece.
        extra = 0 if j==76 else 1 if j==80 else (j-28)//12+4+(s>=792)+(s>=1056)+(s>=1320)+(s>=1584)+(s>=1848)
        if j==76 and prefix_price:
            # The initial label and S spend at least two units of t+u.
            extra=-1
        needs_c = b>2*t+2*(d//2)+u+extra
        if j==76 and needs_c:
            # A four-byte UTF-8 identity alone would use three d.
            initial = (t+1)//2 if d<=2 else (t+2)//3
            if 128*d+b-initial<292:
                continue
        if (j==76 or (j==88 and needs_c)) and a<=2 and 4<=h<=31:
            if t+u<=10 or (t+u<=11 and j==76 and needs_c and 128*d+b<648):
                continue
            if j==76:
                # A Shift JIS exit with at least one extra byte leaves
                # at most ten for the prefix if the total is eleven.
                # If the final page is 20, at least this many excess
                # bytes must occur there. See EXPANDED_PRICES.md.
                required = b-t-2*(d//2)-u-1
                short = suffix_count and t+u-required<=10
                key = 2 if needs_c or short or (t+u<=11 and b>t+d+u+1) else 0
                groups[key].add((j,h,h,b,t,u,d,k,a))
                continue
        if j==76 and needs_c and t+u>=11:
            groups[2].add((j,h,h,b,t,u,d,k,a))
        elif j in (80,92) and needs_c:
            if (j==80)!=(t==0) or 128*d+b-t<292:
                continue
            tests.add((h+t,t,u,d,(g-x)//3,min(s//24,1+u+(g-x)//24),b-t))
        else:
            key = (j,b,t) if j in (100,104) else 0
            minimum = max(1,h-min(s//24,2+u+(g-x)//24))
            groups[key].add((j,h,minimum,b,t,u,d,k,a))
    # The boundary test uses the exact number t of pairs in Byte.
    by_t = defaultdict(set)
    for test in tests:
        by_t[test[1] if ordered else None].add(test)
    tests = sorted(row for group in by_t.values() for row in undominated(group,set())[0])
    patterns = []
    for key,rows in groups.items():
        _,small = undominated(set(),rows)
        flag = (4 if key[0]==4 else 1) if isinstance(key,tuple) else key
        patterns.extend((*row,flag) for row in small)
    return tests,sorted(patterns,reverse=True)


def search(level, start=None, stop=None):
    tests,patterns = cases(level,start,stop)
    flags = ['-DQR_SHORT','-DQR_HIGH','-DQR_WIDTH','-DQR_ROUND','-DQR_EXTRA','-DQR_EXTEND']
    if level=='L':
        check_terminals()
        flags.extend(['-DQR_SINGLE','-DQR_ORDER','-DQR_PRICE'])
    tag = ('price-' if level=='L' else 'more-') + level
    if start:
        tag += '-'+str(start)
    traverse(tests,patterns,tag,flags)
    print('Version 10-'+level,'requires at least',stop or FLOORS[level],'expanded bits',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    labels()
    check_utf8()
    for level in FLOORS:
        if level=='Q':
            for price in range(PREVIOUS[level],FLOORS[level]):
                search(level,price,price+1)
        else:
            search(level)
