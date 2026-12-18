"""Maximum X-Y through excess 35 and the least Y for each peak grid saving."""
from collections import Counter
from pathlib import Path

from cuts import factors
from kanji_cut import segments
from mappings import CODECS, SINGLE, alphabet, units
from optimize import band_of, capacity, certify, solve
from period import price
from period_budget import boundaries, optimum as earlier, witness as previous
from period_phase import filtered, read, saved, wide
from period_strict import parse, score
from period_tier import OPEN
from projection import floor


OUT = Path('out/period-35')
AREA = ((5, 1, 16, 6), (295, 140, 84, 68), (1049, 794, 554, 444))


def optimum(t, b, budget):
    if budget < 0 or budget > 35:
        raise ValueError
    g, d = earlier(t, b, min(27, budget))
    if budget >= 32:
        if t == 1:
            v = (146, 200, 198)[b]
        elif t <= 4:
            v = (191, 250, 252)[b]
        elif t == 5 or t%3 == 0:
            v = (215, 282, 284)[b]
        else:
            v = 0
        if v > g:
            g, d = v, 32
    if budget >= 35 and t >= 6 and g < (316 if b else 236):
        return (316 if b else 236), 35
    return g, d


def witness(t, b, budget):
    g, d = optimum(t, b, budget)
    if d <= 27:
        return previous(t, b, d)
    if d == 35:
        s, raw = previous(5, b, 27)
        q, r = divmod(t-5, 3)
        prefix = '😀'*q+('', '߿', '☃')[r]
    elif t <= 2:
        s, raw = previous(t, b, 24)
        return s+'В', raw+b'\xc2'
    elif t == 4:
        s, raw = previous(2, b, 24)
        prefix = '☃'
    else:
        prefix = '☃' if t == 5 else '😀'*((t-3)//3)
        s, raw = 'ط··‘Є‘РяР’ВВ»', bytes.fromhex('d8b7c2b7a1a4a1aed08491d0ffd092c2c2bb')
    return prefix+s, prefix.encode()+raw


def crossings():
    boundaries()
    starts, possible, again = set(), set(), set()
    for c, spellings in alphabet():
        for a,y in units(c).items():
            if y.startswith(b'\x98'):
                starts.add((a,len(y)))
                if len(y) == 2:
                    possible.update((y,x) for x in spellings if x.startswith(y[1:]))
            if a == 20 and y[:1] in (b'\xc4', b'\xef', b'\xf0'):
                again.update((y,x) for x in spellings)
    assert starts == {(23,1), (24,1), (20,2)}
    assert possible == {(b'\x98\xa8',b'\xa8\xc4'), (b'\x98\xd1',b'\xd1\xf0')}
    assert again == {(b'\xc4',b'\xc4'), (b'\xc4',b'\xef\xbe\x84')}
    print('98 can leave C4 or F0 on 20. C4 repeats or requires EF. Neither EF nor F0 can start.')


def retained(b):
    middle = min(1,b)
    _, paths, _ = read(saved(middle,35),middle,35)
    if b == 2:
        paths = [filtered(map(wide,rows),35) for rows in paths]
    counts = Counter()
    high = {}
    for s in paths[1]:
        fields = s.split()
        assert int(fields[1].split('+')[1]) >= 3*19
        assert fields[2:4] == ['1','26.4=bd/bdbdef']
        counts['reverse'] += 1
    for s in paths[0]:
        row, k, y, a, m, tail = parse(s,b)
        d = y-price(k,b)
        assert k > 0 and 0 <= d <= 35
        if tail:
            counts[a] += 1
            assert m == 4
            if a == 20:
                assert tail == b'\xbd' and d >= 19
            else:
                assert (a == 13 and tail == b'\x98') or (
                    a == 16 and tail in (b'\x83', b'\x97') and d >= 19)
                if d+OPEN[b] <= 35:
                    assert (b,a) == (0,13) and d in (3,11)
            continue
        assert a in SINGLE or a in (3,29)
        assert row[-1][1] == {(26,4)}
        if m == 13:
            assert a == 29 and d >= 32
            counts['native'] += 1
        else:
            assert m == 4 and (a != 29 or d >= 11)
            counts['byte'] += 1
        tag = (k,d,a == 29,m)
        high[tag] = max(segments(row,b)-y, high.get(tag,-10000))
    print('Band', b, 'contacts', dict(counts), 'classes', len(high),
          'max k', max(key[0] for key in high), flush=True)
    assert (counts,len(high),max(key[0] for key in high)) == (
        ({'reverse':110, 'byte':8414, 13:5262, 20:114, 16:376, 'native':10},98,14),
        ({'reverse':11, 'byte':2485, 13:910, 20:21, 16:88, 'native':8},81,14),
        ({'reverse':11, 'byte':2480, 13:910, 20:21, 16:88},76,14))[b]
    return high


def proof(b):
    high = retained(b)
    maxk = max(key[0] for key in high)
    exceptions = set()
    for t in range(1,maxk+4):
        table = [-1]*36
        for (k,delta,gb,m), gap in high.items():
            if k > t:
                continue
            r = (0,16,8)[(t-k)%3]
            adjust = score(k,b)+r-score(t,b)
            assert adjust in (0,24)
            for v in (0,1):
                if v and (m == 13 or (gb and k == t)):
                    continue
                lower = delta+adjust//3+8*(v and not gb)
                upper = gap+OPEN[b]*((t>k)+v)
                if not b and ((t==5 and lower<=23 and upper>=188) or
                              (t==6 and lower<=31 and upper>=212)):
                    exceptions.add((t,k,delta,lower,v))
                for d in range(lower,36):
                    table[d] = max(table[d],upper)
        for d, bound in enumerate(table):
            g, cost = optimum(t,b,d)
            assert g == bound and table.index(g) == cost, (b,t,d,g,cost,table)
            if t > maxk:
                assert (g,cost) == optimum(t+3,b,d)
    assert maxk >= 6
    assert exceptions == (set() if b else {(5,4,19,19,0),(5,5,19,19,0),
                                           (6,4,19,27,1),(6,5,19,27,0)})
    print('Budgets 0..35, t through', maxk+3, 'then all three residues', sorted(exceptions))


def examples(b):
    seen = 0
    for t in range(1,19):
        for g, d in sorted({optimum(t,b,budget) for budget in range(36)}):
            s, raw = witness(t,b,d)
            y = price(t,b)+d
            for expanded in (False,True):
                plan = solve(s,raw,b,expanded)
                rows = list(factors(s,raw,expanded))
                assert rows and all(not group for group,_ in rows)
                bits = min(segments(row,b) for _,row in rows)
                assert bits == plan.bits == y+g*(not expanded), (t,b,g,d,s,bits,plan.bits)
            assert any((a,m)==(30,13) and z.startswith(b'\xa1\xa4') for a,m,z in plan.segments)
            assert sum(len(z)-len(z.decode(CODECS[a])) for a,m,z in plan.segments if m==4) == t
            seen += 1
        if t<=8:
            print('Band',b,'t',t,'savings at 27,32,35',*[optimum(t,b,d)[0] for d in (27,32,35)])
    print('Distinct optima through t=18',seen,flush=True)


def bound(b,cap,budget=35):
    upper, t = 0, 1
    while (p := price(t,b)) <= cap:
        d = min(budget,cap-p)
        x = p+d+optimum(t,b,d)[0]
        if (b,t,d) in ((0,5,23),(0,6,31)):
            # The four exceptional contacts in proof() force 19 modulo eight.
            assert x in (441,481) and p+d-1+optimum(t,b,d-1)[0] == x-1
            x -= 1
        upper = max(upper,x)
        t += 1
    return upper


def version_bound(b,v,level):
    stop = (9,26,40)[b]
    x = bound(b,capacity(v,level))
    if not x:
        return None
    if x <= capacity(stop,level):
        return next(w for w in range(v,stop+1) if capacity(w,level) >= x)
    if b == 2:
        return 40
    wider = (24*x+52)//19 if not b else 11*x//10
    return next(w for w in range(stop+1,(26,40)[b]+1) if capacity(w,level) >= wider)


def area(b):
    start,stop = ((1,9),(10,26),(27,40))[b]
    for level,t in zip('LMQH',AREA[b],strict=True):
        budget = 24 if (b,level)==(0,'L') else 32 if not b and level in 'MH' else 35
        s,z = witness(t,b,budget)
        g,d = optimum(t,b,budget)
        if b==2 and level!='H':
            assert d==27 and g==316
            s,z,d = s+'В',z+b'\xc2',35
        y = price(t,b)+d
        for expanded,tag in ((False,'strict'),(True,'expanded')):
            v,plan,png = certify(s,z,level,expanded)
            assert band_of(v)==b and plan.bits==y+g*(not expanded), (b,level,t,y,g,plan.bits)
            (OUT/f'{t}-{level}-{tag}.png').write_bytes(png)
            if not expanded:
                w=v
        assert sum(len(u)-len(u.decode(CODECS[a])) for a,m,u in plan.segments if m==4)==t
        assert any((a,m)==(30,13) and u.startswith(b'\xa1\xa4') for a,m,u in plan.segments)
        if not b:
            assert floor(s,z,b)==y
        assert w == version_bound(b,v,level)
        assert w>start and bound(b,y-1) <= capacity(w-1,level)
        for j in range(start,stop+1):
            if j!=v and (k := version_bound(b,j,level)):
                assert (17+4*w)*(17+4*j) > (17+4*v)*(17+4*k), (b,level,j,k,v,w)
        print('Band',b,level,'t',t,'budget',d,'bits',y+g,y,'versions',w,v,
              'grid saving',f'{100*(1-((17+4*v)/(17+4*w))**2):.4f}%',
              'strict bound at Y-1',bound(b,y-1),'capacity',capacity(w-1,level),flush=True)


def extra_q():
    x = bound(0,capacity(4,'Q'),34)
    assert x <= capacity(6,'Q')
    print('Through 34 extra bits, strict Q price at expanded version 4 at most', x)
    s,z = witness(25,0,35)
    assert bound(0,472) <= capacity(7,'Q') and floor(s,z,0) == 473
    for expanded, tag in ((False,'strict'), (True,'expanded')):
        v,plan,png = certify(s,z,'Q',expanded)
        assert (v,plan.bits) == ((5,473) if expanded else (8,709))
        (OUT/f'25-Q-{tag}.png').write_bytes(png)
    print('Q 8 to 5 need at least 473 bits. Both readers passed. At 472 strict at most',bound(0,472))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    OUT.mkdir(exist_ok=True,parents=True)
    crossings()
    for b in range(3):
        proof(b)
        examples(b)
        area(b)
    extra_q()
