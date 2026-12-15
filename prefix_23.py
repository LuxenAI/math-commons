"""Sharp 575-bit extension threshold at version 10-M. See PREFIX_23.md."""
from collections import defaultdict
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from cuts import proofs
from larger import TMP, tables
from mappings import CODECS, HANZI, SHARED, SINGLE, units
from optimize import HEADER, capacity, certify, offers, solve
from projection import floor

HOME = Path(__file__).resolve().parent
H = bytes.fromhex('d6d0d6d0a1b1b1b1a1c0a1c0a1b1c0a1a1c0c0a1a1a6c0c0a1b1a1a6')
B = bytes.fromhex('a1a1a7b7')
S = bytes.fromhex('a1b1a1a7a1a4a1b1a1b1')
RAW = H+B+S
TEXT = H.decode('gb2312') + B.decode(CODECS[4]) + S.decode('euc_kr')
LEAD = bytes.fromhex('a7a1a4a1b1a1b1')
WIN = bytes.fromhex('a7a1aaa7a8b1c08cc6c1d08cd6d18de6fdf6a7b3d1d1d19f')
SHORT = bytes.fromhex('c088a7a7d088a7afa3cda3dda3eda3fda3a7a3c2a0')
X, Z, CAP = 1457, 1728, 574


def prefix(expanded):
    """Minimal price by cut, allowing every implicit guess."""
    roots = (-2,-3,-26,-20) if expanded else (-2,-3,-26)
    row = {(0,e,0):0 for e in roots}
    chains = {()}
    for ch in TEXT:
        assert not ch.isascii()
        opts = offers(ch,expanded)
        nxt = {}
        paths = set()
        for chain in chains:
            left = RAW[sum(map(len,chain)):]
            assert not any(len(x)>len(left) and x.startswith(left) for x in opts)
            paths.update(chain+(x,) for x in opts if left.startswith(x))
        chains = paths
        for (pos,e,m),cost in row.items():
            for x,labels in opts.items():
                if not RAW.startswith(x,pos):
                    continue
                for p,t in labels:
                    if p == -1 and e < -2:
                        p = e
                    elif (p<0 and p!=e) or (p>0 and e<-2):
                        continue
                    assert t in (4,8,13)
                    val = (cost + 12*(p!=e) + HEADER[t][0]*(p!=e or t!=m)
                           + (8*len(x) if t==4 else 13))
                    key = pos+len(x),p,t
                    nxt[key] = min(nxt.get(key,10**6),val)
        row = nxt
    return row,chains


def fixed():
    assert TEXT == '中中”北±±”馈±馈ˇ览”ˇĄĄ§ˇ”¨·””'
    assert (len(TEXT),len(RAW)) == (23,42)
    assert capacity(9,'M')+1 == X and capacity(10,'M') == Z
    assert (HEADER[4][:2],HEADER[8][:2],HEADER[13][:2]) == ((12,20),(12,14),(16,18))
    strict,chains = prefix(False)
    assert strict == {(35,15,4):782}
    expanded,_ = prefix(True)
    assert expanded == {**strict,(41,15,4):378,(42,29,4):386,(42,29,13):387,(42,30,13):359}
    print('Expanded prefix prices',sorted(expanded.items()))
    chain, = chains
    assert b''.join(chain)+LEAD == RAW
    mask = joins = eligible = 0
    for i,(c,x) in enumerate(zip(TEXT,chain)):
        pages = {p for p,y in units(c).items() if y==x}
        if i<3:
            assert pages == ({29} if i<2 else {15})
        assert not (len(x)==2 and 20 in pages)
        eligible += HANZI.get(c)==x
        word = sum(1<<p for p in pages)
        common = mask & word
        joins += bool(common)
        mask = common or word
    assert (mask,joins,eligible) == (1<<15,2,11)
    assert 8*35+24*21-2 == 782 and 8*35+32*21-5*11+2 == 899
    assert 782+8*len(LEAD) == 838 and 899+8*len(LEAD) == 955
    print('Unique strict words', ' '.join(x.hex() for x in chain))
    print('Strict bases including the pending bytes',838,955,'lead',LEAD.hex())


def inventory(path):
    """Replay the 41-byte obstruction, the forced change and the all-20 closure."""
    shift = set()
    starters = set()
    with path.open() as rows:
        for line in rows:
            x,y,p,m,mask,hit = line.split()
            x,y,p,m = bytes.fromhex(x),bytes.fromhex(y),int(p),int(m)
            assert len(x)<=3
            if p and len(y)==1:
                starters.add(p)
            if not p:
                continue
            if y.startswith(RAW[41:]):
                assert not LEAD[:-1].startswith(x)
            if p==30:
                assert not LEAD.startswith(x)
            if p==20:
                assert not (len(y)>len(x) and y.endswith(x))
                shift.add((x,y))
    assert starters == {3,20,*SINGLE}
    seen = {x[:-len(y)] for x,y in shift if len(x)>len(y) and x.endswith(y)}
    assert seen == {bytes.fromhex('efbd')}
    pending = list(seen)
    while pending:
        r = pending.pop()
        assert min(r)>=128
        for x,y in shift:
            if len(x+r)>len(y) and (x+r).endswith(y):
                q = (x+r)[:-len(y)]
                if q not in seen:
                    seen.add(q)
                    pending.append(q)
    assert seen == set(map(bytes.fromhex,('efbd','bdef','efbdbdef'))) and LEAD not in seen
    print('No continuation at 41 bytes, no S continuation, inverse closure on 20',
          sorted(q.hex() for q in seen))


def arithmetic():
    """All body totals for at least two changes. Overestimate the ASCII allowance."""
    cases = defaultdict(set)
    for h in range(17):
        for b in range(28):
            for t in range(28-b):
                used = 13*h+8*(b+t)
                for a in range(max(0,1+3*(CAP-359-48-used)//10)):
                    spare = CAP-359-used-(10*a+2)//3
                    x = 838+40*h+32*b+8*(a+t)
                    if x<X:
                        continue
                    # If a neutral segment is present, its header already
                    # raises the openings to 61. Otherwise all ASCII is Byte.
                    assert spare<60
                    paid = CAP-359-used-8*a
                    z = 955+48*h+40*b+8*(a+t)
                    for r in (48,52):
                        if paid>=r:
                            cases[r].add((h,b,t,a,(x-X)//24,z-Z))
    assert cases[48] == {(0,20,0,0,0,27),(1,18,0,1,0,3),(1,18,1,0,0,3),
                         (1,19,0,0,1,35),(2,17,0,0,0,3),(3,16,0,0,0,11)}
    assert cases[52] == {(0,20,0,0,0,27),(2,17,0,0,0,3)}
    print('Two-change profiles at 48',sorted(cases[48]),'at 52',sorted(cases[52]))


def one_page(rows):
    expected = {19:{5},20:{4,5,6},21:{2,4,5,6},
                22:set(range(1,7)),23:set(range(1,7)),24:set(range(1,7))}
    result = defaultdict(set)
    for line in rows:
        tag,page,count,joins,value = line.split()
        assert tag=='single' and page=='22' and value=='0'
        result[int(count)].add(int(joins))
    assert result == expected
    print('One-page joins through six', {n:sorted(v) for n,v in result.items()})
    assert 4*(CAP-359-24) - 24*7 < X-838
    # A nonempty neutral group starts with at least the cost of the
    # corresponding mode. A mixture cannot beat both modes or Byte.
    assert (HEADER[1][0],HEADER[2][0]) == (14,13)
    for n,joins in result.items():
        left = CAP-359-24-8*n
        for a in range(60):
            cost = min(8*a,14+(10*a+2)//3,13+(11*a+1)//2)
            if cost>left:
                continue
            for j in sorted(joins):
                if 838+32*n+8*a-24*j < X:
                    continue
                assert a<=2
                assert 955+40*n+8*a-32*j > Z
    print('No one-page suffix through',CAP)


def traverse(folder,path):
    binary = folder/'prefix23'
    run(['g++','-std=c++20','-O2','-D_GLIBCXX_ASSERTIONS','-Wall','-Wextra',HOME/'prefix_23.cpp','-o',binary],check=True)
    with path.open() as data:
        lines = check_output([binary],stdin=data,text=True).splitlines()
    one_page([line for line in lines if line.startswith('single ')])
    extras = [line for line in lines if not line.startswith('single ')]
    assert extras == ['BB 20 0 27 excluded'] + [
        f'{code} {h} {b} {a} {j} {v} {d} excluded' for d in (0,1)
        for code,h,b,a,j,v in [('K',1,18,1,0,3),('K',1,19,0,1,35),
                               ('K',2,17,0,0,3),('H',2,17,0,0,3),('K',3,16,0,0,11)]]
    print('Excluded two one-byte groups and ten mixed tests')


def example(tail=WIN,trim=False):
    text = TEXT[int(trim):] + tail.decode(CODECS[22])
    raw = RAW[2*int(trim):] + tail
    return (text+'!',raw+b'!') if trim else (text,raw)


def examples():
    dest = HOME/'out'/'prefix-23'
    dest.mkdir(exist_ok=True,parents=True)
    for tag,last,trim,want in [('attainment',WIN,False,(1462,1723,575,10)),
                               ('over',SHORT,False,(1462,1731,551,11)),
                               ('under',SHORT,True,(1456,1726,546,9))]:
        text,raw = example(last,trim)
        x,z,y,v = want
        assert solve(text,raw,0,False).bits == x
        assert solve(text,raw,1,False).bits == z
        assert solve(text,raw,0,True).bits == y
        assert [p['bits'] for p in proofs(text,raw,False)][:2] == [x,z]
        assert next(proofs(text,raw,True))['bits'] == y == floor(text,raw,0)
        for expanded,label in [(False,'strict'),(True,'expanded')]:
            version,plan,png = certify(text,raw,'M',expanded)
            assert (version,plan.bits) == ((5,y) if expanded else (v,x if v==9 else z))
            assert raw==b''.join(data for _,_,data in plan.segments)
            (dest/f'{tag}-{label}.png').write_bytes(png)
        print(tag,'M',v,'to 5, X Z Y',x,z,y,'cuts, projection and both readers')
    from v10_further import example as known
    other,bytes_ = known('M')
    assert not other.startswith(TEXT) and not bytes_.startswith(RAW)
    print('The 554-M example has different prefixes.')


def verify():
    fixed()
    arithmetic()
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as temp:
        folder = Path(temp)
        path = folder/'rules'
        tables(path)
        inventory(path)
        traverse(folder,path)
    examples()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
