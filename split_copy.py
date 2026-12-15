"""Check the neutral split bound and its use in the interval search. See SPLIT_COPY.md."""
from pathlib import Path

from expanded_prices import arithmetic, cases, split_cap
from mappings import alphabet, units
from optimize import capacity, certify, offers, solve


CHECKS = (
    ('Q',443,18147,72,2259), ('Q',444,21283,111,2762),
    ('M',544,17327,253,1826), ('M',545,19501,283,1885),
    ('L',656,13670,232,1320), ('L',657,15471,284,1389),
)


def inventory():
    # A neutral segment cannot precede U+FEFF in a valid spelling.
    assert offers('\ufeff',True) == {b'\xef\xbb\xbf':[(26,4),(-26,4)]}
    for c,_ in alphabet():
        if c.isascii():
            continue
        pages = units(c)
        assert all(x!=c.encode() for p,x in pages.items() if p!=26)
        if len(pages.get(20,b''))==2:
            assert all(x!=pages[20] for p,x in pages.items() if p!=20)
    assert {p for p,x in units('ط').items() if x == b'\xd8'} == {24}
    assert units('駅')[20] == b'\x89w'


def controls():
    out = Path('out/split-copy')
    out.mkdir(exist_ok=True,parents=True)
    # Text, greedy high runs, number of copied neutral segments,
    # remaining ASCII in Byte, predicted narrow base price.
    for i,(text,r,q,other,x) in enumerate([
        ('ط00000000ط',1,1,0,93),
        ('駅00000000駅ط',2,1,0,135),
        ('駅00000000駅00000000駅ط',2,2,0,201),
        ('ط00000000z00000000ط',1,2,1,154),
        ('ط00000000駅',2,1,0,110),
    ]):
        raw = b''.join({'駅':b'\x89w','ط':b'\xd8'}.get(c,c.encode()) for c in text)
        a = sum(c.isascii() for c in text)
        u = len(text)-a-r
        g = 8*len(raw)+24*r
        k = text.count('駅')
        e = min(q,u+other)
        paid = 41*q+8*other
        assert a == 8*q+other
        assert g-8*a+paid+12*e-3*max(0,k-u-other+e) == x
        # The older bound remains available. The exact new inequality
        # must still retain each of the five examples.
        assert split_cap(g,x,u,a,other,paid,1 if q==1 else 3) == k
        base = solve(text,raw,0,False)
        assert base.bits == x and sum(m==1 for _,m,_ in base.segments) == q
        assert all(b==b'00000000' for _,m,b in base.segments if m==1)
        for expanded in (False,True):
            v,plan,png = certify(text,raw,'H',expanded)
            assert v<=9 and plan.bits == x
            (out/f'{i}-{"expanded" if expanded else "base"}.png').write_bytes(png)
        print('Equality',i,'G',g,'additional openings',e,'Kanji',k,'X',x,'H version',v)
    # Sanity check an internal BOM. The UTF-8 word immediately before it
    # must stay with it when copying the Numeric block.
    text = 'ط00000000a\ufeff'
    raw = b'\xd8'+text[1:].encode()
    plan = solve(text,raw,0,False)
    assert plan and any(m==1 for _,m,_ in plan.segments)
    assert any(m==4 and b.endswith(b'a\xef\xbb\xbf') for _,m,b in plan.segments)


def verify():
    inventory()
    controls()
    for level,y,left,tests,patterns in CHECKS:
        rows = list(arithmetic(level,y,endpoints=True,tight=True))
        gb,headers = cases(level,y,tight=True)
        x = capacity(9,level)+1
        for _,_,_,u,_,_,g,_,a,_,k in rows:
            assert 0 <= k <= (g-x)//3+u+a
        assert (len(rows),len(gb),len(headers)) == (left,tests,patterns)
        print('Retained',level,y,left,'profiles',tests,'GB tests',patterns,'header patterns',flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
