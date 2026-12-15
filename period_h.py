"""Sharp expanded bit counts for 7-H to 4-H. See PERIOD_H.md."""
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from bound352 import write_index
from cuts import proofs
from frontier_l import POINTS
from larger import TMP, tables
from mappings import CODECS, alphabet, units
from onset import catalog
from optimize import capacity, certify
from period import price
from period_budget import optimum, witness
from projection import floor

OUT = Path(__file__).with_name('out')/'period-h'
Y = (276, 246, 254, 257, 262, 270, 270, 273, 281)
X = (496, 512, 520, 493, 501, 509, 485, 485, 493)


def example(t):
    if t == 0:
        return '\u3000‘źĽĽĄĄˇ·”¤§¤ГГø', bytes.fromhex('a1a1a1aebca5a5a1a1b7a1a4a1b1a4a7a4c3c3b8')
    if t in (1,2):
        y = 246 if t == 1 else 238
        p = '' if t == 1 else '߿'
        [(s,h)] = [(s,h) for j,s,h in POINTS if j == y]
        return p+s, p.encode()+bytes.fromhex(h)
    if t == 3:
        return 'ط·ЎЄЎР„‘РяР’ВВ\xa0В', bytes.fromhex('d8b7a1a4d08ed084a1d08491d0ffd092c2c2a0c2')
    if 4 <= t <= 6:
        p = ('߿','☃','😀')[t-4]
        z = 'В' if t < 6 else ''
        return (p+'ط··‘Є‘РяР’ВВ\xa0'+z,
                p.encode()+bytes.fromhex('d8b7c2b7a1a4a1aed08491d0ffd092c2c2a0')+z.encode('cp1251'))
    assert t in (7,8)
    return witness(t, 0, Y[t]-price(t, 0))


def fixtures():
    OUT.mkdir(exist_ok=True, parents=True)
    for t in range(9):
        text, raw = example(t)
        for expanded, version, bits in ((False,7,X[t]), (True,4,Y[t])):
            v, plan, png = certify(text, raw, 'H', expanded)
            assert (v,plan.bits) == (version,bits), (t, v, plan)
            assert next(proofs(text, raw, expanded))['bits'] == bits
            if expanded:
                assert any(a == 30 and m == 13 and b'\xa1\xa4' in z for a,m,z in plan.segments)
                assert sum(len(z)-len(z.decode(CODECS[a])) for a,m,z in plan.segments if m==4) == t
                assert floor(text, raw, 0) == bits
            tag = 'expanded' if expanded else 'strict'
            (OUT/f'{t}-{tag}.png').write_bytes(png)
        print('t',t,'strict',X[t],'expanded',Y[t],'excess',Y[t]-price(t,0) if t else '-',
              'both readers',raw.hex(),flush=True)


def contacts(temp, cap, count):
    exe = temp/'check'
    run(['g++', '-std=c++20', '-O3', '-DQR_H7='+str(count),
         Path(__file__).with_name('sweep.cpp'), '-o', exe], check=True)
    with (temp/'table').open() as source:
        result = check_output([exe,str(cap),str(4*cap-488),temp/'index'],
                              stdin=source, text=True)
    rows = []
    for line in result.splitlines():
        if line.startswith('states '):
            print('cap',cap,'count',count,line,flush=True)
        else:
            assert line.startswith('end ')
            rows.append(tuple(map(int,line.split()[1:])))
    return rows


def extras(limit):
    """At given cost, extra count and kind, maximize the extra Byte cover."""
    blocks = [(8,8,0,True)] + [(8*i,24+8*i,i-1,False) for i in range(1,5)]
    for n in range(1,1+limit//3):
        blocks.extend([(12+13*n,40*n,0,True), (14+(10*n+2)//3,8*n,0,True),
                       (13+(11*n+1)//2,8*n,0,True)])
    best = [{} for _ in range(limit+1)]
    best[0][0,False] = 0
    for i,row in enumerate(best):
        for (j,other),cover in row.items():
            for p,a,t,nonbyte in blocks:
                if i+p <= limit:
                    dst = best[i+p]
                    key = j+t, other or nonbyte
                    dst[key] = max(dst.get(key,-1), cover+a)
    return best


def positive(rows):
    high = [0]*7
    special = []
    dp = extras(269-182)
    assert len(rows)==173
    for direction,p,g,first,last,end,start,k,single in rows:
        assert first == last == 4 and 182 <= p <= 269
        for i in range(270-p):
            for (j,other),v in dp[i].items():
                t = j+k
                if not 1 <= t <= 6 or p+i >= Y[t]:
                    continue
                if p+g+v > 480:
                    assert direction == start == end == 1 and not other and Y[t]-p-i <= 8
                    special.append((t,k,p,g,i,v))
                    # No new segment fits. All exterior words copy into
                    # at most two runs, and the first page has no singletons.
                    v = i + 24*(1+(j>0))
                high[t] = max(high[t],p+g+v)
    assert high == [0,480,464,472,472,480,480] and len(special)==6
    print('Special exterior cases (t,k,p,g,i,v)',sorted(special))
    print('Surviving upper allocations at t = 1..6', high[1:])


def singletons(rows):
    assert sorted(rows) == [(1,p,3*p-596,13,4,1,1,0,1) for p in (255,263,271)]
    for _,p,g,*_ in rows:
        assert 4*275-488-(3*p-g) == 16 < 4*12
        # No extra mode header fits this score. One omitted leading Hanzi
        # is necessary. Even allowing one opening per exterior singleton,
        # each continuation costs at least eight bits.
        if p+13 <= 275:
            rest = 275-p-13
            assert rest < 13 and p+g+40+32*(rest//8) <= 480
    print('Three isolated Hanzi starts excluded at t = 0')


def large_counts():
    assert [capacity(v,'H') for v in (3,4,6,7)] == [208,288,480,528]
    for t in range(7,11):
        ceiling = Y[t]-1 if t <= 8 else 288
        d = ceiling-price(t,0)
        assert 0 <= d <= 27
        upper = ceiling+optimum(t,0,d)[0]
        assert upper <= 480
        print('t',t,'through',ceiling,'strict at most',upper)
    assert price(11,0) == 294
    thresholds = tuple(Y[t]-price(t,0) for t in range(1,9))
    assert thresholds == (64,56,51,48,40,32,27,19)
    print('Least excess at t = 1..8', *thresholds)


def verify():
    assert 8*capacity(4,'H') < 5*capacity(6,'H')
    old = dict(alphabet())
    _, _, starts = catalog(old,1)
    pages = {a for q,(x,y,a,m,hit) in starts if m==4}
    assert pages == {26,28,29}
    assert all(len(y)>1 for c in old if not c.isascii()
               for a,y in units(c).items() if a in pages)
    print('Forward growing Byte pages without non-ASCII singletons',sorted(pages))
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as folder:
        root = Path(folder)
        tables(root/'table')
        write_index(root/'index')
        singletons(contacts(root,275,0))
        positive(contacts(root,269,8))
    large_counts()
    fixtures()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
