"""A sharp area bound with arbitrary qualifying Hanzi prefixes."""
from csv import DictReader
from fractions import Fraction

from core_cycle import ROOT, OUT, SEED, first, head
from core_encode import read_product
from core_floor import js
from core_family import step
from mappings import PLAIN
from optimize import band_of, capacity
from queue_cost import read
from source_eci import single


def alphabet():
    legal = {}
    for c,w in PLAIN.items():
        assert len(w)==2 and all(v>=161 for v in w)
        if w in (b'\xef\xbb',b'\xfe\xff',b'\xff\xfe') or c.isascii() or c.encode()[:2]==w:
            continue
        if any(single(e,w[:n])==c for e in (3,20,26) for n in (1,2)):
            continue
        assert single(32,w)==c
        legal[c] = w
    assert len(legal)==7115 and PLAIN.keys()-legal.keys()=={'缂','锘'}
    queries = {(13,0,w):c for c,w in legal.items()}
    assert dict(js(list(queries)))==queries
    return legal


def splice(letters):
    # Verify membership of every constructed example independently of
    # the prices. A change of page cannot strand a partial C++ scalar.
    seed,h = SEED.read_text(encoding='utf8').splitlines()
    layouts = read_product('core_template83.txt')
    assert all(rows[:16]==layouts[seed][:16] for rows in layouts.values())
    common = [row[0] for row in layouts[seed][:16]]
    assert all(len(row)==1 for row in layouts[seed][:16])
    assert common[-1]==('｡',20,4,b'\xa1')
    assert all(m==13 and letters[c]==w for c,e,m,w in common[:-1])
    assert bytes.fromhex(h)[:30]==b''.join(w for c,e,m,w in common[:-1])
    price = sum(step(x,y)[2] for x,y in zip([(None,0,0,b'')]+common,common[:-1]))
    assert price==15*45-128
    assert read(20,b'',letters['♀'])==('｡',b'\xe2')
    for n in range(4,457):
        seq = tuple(head(n))
        last = 0
        pending = b''
        out = []
        for c,e in seq:
            assert e!=last and e<128 and not pending
            text,pending = read(e,pending,letters[c])
            out.append(text)
            last = e
        assert (last,pending)==(20,b'\xe2')
        assert ''.join(out)==''.join(c for c,e in seq)+'｡'
    print('Hanzi alphabet',len(letters),'seed prefix wide bits',price,'verified prefix lengths',453)


def bound():
    with (ROOT/'out/core-implicit/prices.csv').open(encoding='utf8') as f:
        rows = [tuple(int(x) for x in row.values()) for row in DictReader(f)]
    assert len(rows)==4019 and sum(row[4] for row in rows)==572184
    best = {}
    for e in 'LMQH':
        cases = []
        for u in range(1,41):
            # Give the entire spare capacity to additional Hanzi words.
            cap = capacity(u,e)
            upper = 0
            for row in rows:
                extra = (cap-row[band_of(u)])//13
                if extra < -14:
                    continue
                # The 83-word reference can gain at most two bits per
                # segment when widened. Replace the prefix by singles.
                upper = max(upper,row[3]+2*83+128+45*extra)
            if upper:
                # If both versions exist then the old version is at most
                # 40 even when our constructed price exceeds 40 capacity.
                v = min(first((upper,)*3,e),40)
                cases.append((Fraction((17+4*u)**2,(17+4*v)**2),u,v,upper))
        ratio,u,v,limit = min(cases)
        best[e] = v,u,limit
        print(e,'minimum remaining grid fraction',str(ratio),'versions',v,u,'declared upper',limit)
    assert best=={'L':(39,20,21679),'M':(38,20,16369),'Q':(37,20,11284),'H':(37,20,8494)}
    with (OUT/'prices.csv').open(encoding='utf8') as f:
        data = list(DictReader(f))
    for e,(v,u,_) in best.items():
        assert any((row['level'],int(row['declared_version']),int(row['implicit_version']))==(e,v,u)
                   for row in data)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    splice(alphabet())
    bound()
