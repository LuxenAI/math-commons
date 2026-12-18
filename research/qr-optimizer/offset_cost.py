"""Force overhead for any non-aligned route in paired.declared. See OFFSET_COST.md."""
from collections import Counter
from fractions import Fraction
from itertools import product

from joint_floor import whole
from mappings import PLAIN, alphabet, units
from optimize import HEADER, band_of, capacity, offers
from paired import js_options
from projection import SET

SIDES = dict(L=(40,16),M=(33,13),Q=(33,13),H=(39,16))


def catalogue():
    words = set()
    direct = Counter()
    prefixes = set()
    suffixes = set()
    byte = 0
    for c,_ in alphabet():
        for e,x in units(c).items():
            assert b'\0' not in x and whole(e,x)==c
            byte+=1
        for m,x in js_options(c)[1]:
            if m not in (8,13):
                assert c.isascii() and x==c.encode()
                continue
            assert not c.isascii() and x[0]>=128 and len(x)==2 and 0 not in x
            words.add((c,m,x))
            for e in SET:
                if whole(e,x)==c:
                    assert (e,m) in offers(c,True)[x]
                    direct[e,m]+=1
                if whole(e,x[:1])==c:
                    prefixes.add((c,m,e,x))
                if whole(e,x[1:])==c:
                    suffixes.add((c,m,e,x))
            if len(c.encode())==3:
                if c.encode().startswith(x):
                    prefixes.add((c,m,26,x))
                if c.encode().endswith(x):
                    suffixes.add((c,m,26,x))
    assert direct=={(20,8):6872,(29,13):7104,(30,13):114}
    assert len(words)==13989 and byte==49510
    assert prefixes=={(c,13,e,PLAIN[c])for e,c in ((21,'ˇ'),(9,'‘'),(15,'”'),(26,'缂'))}|{
        ('鬯',8,26,bytes.fromhex('e9ac'))}
    assert suffixes=={('亥',13,26,bytes.fromhex('baa5'))}
    second = {(c,m,x)for c,m,x in words if x[-1]==0xe4 and c.encode()[-1]==x[0]}
    third = {(c,m)for c,m,x in words if x==bytes.fromhex('e6af')}
    assert second=={('比',8,bytes.fromhex('94e4'))}
    assert third=={('豈',8),('姣',13)}
    assert '比亥'.encode()==bytes.fromhex('e6af94e4baa5')
    print('Byte entries including ASCII in the table scan',byte,'native',len(words))
    print('Synchronous native labels',sorted(direct.items()))
    print('First',sorted(prefixes),'last',sorted(suffixes))
    print('Final native predecessors',second,sorted(third))
    for e in (9,15,21):
        letters = {whole(e,bytes([i]))for i in range(256)}
        assert not any(0xc2<=x[0]<=0xf4 and c in letters for c,m,x in words)
        print(e,'native UTF-8 starters in alphabet',0)
    return words


def minimum(i,j):
    """Lower bound on 5Y-X when there is a Byte segment and an offset."""
    decl = 5*12
    header = {m:5*HEADER[m][j] for m in HEADER}
    native = 5*13-(12+HEADER[4][i]+16)
    assert native>=17
    k = decl+header[8]+native
    h = decl+header[13]+native
    packed = min(decl+header[m]-HEADER[m][i]+4*b for m,b in ((1,4),(2,6)))
    terminal = decl+header[13]+header[8]+3*native
    start_single = h+min(k,h,packed)
    start_utf8 = 2*min(k,h)
    return header[4]+terminal+min(start_single,start_utf8)


def check_sizes():
    from area import records
    # Reuse the aligned theorem for the synchronous branch.
    examples = {(l,v):(w,aw) for l,v,w,_,_,aw,*_ in records()}
    assert len(examples)==160
    for i,j in product(range(3),repeat=2):
        assert minimum(i,j)>=(585 if j==0 else 665)
        print('Bands',i,j,'5Y-X at least',minimum(i,j))
    for level,(b,w) in SIDES.items():
        record = Fraction(17+4*w,17+4*b)**2
        assert examples[level,b]==(w,w)
        larger = 0
        margins = []
        for u in range(1,41):
            bound,actual = examples[level,u]
            assert bound==actual and Fraction(17+4*bound,17+4*u)**2>=record
            for v in range(1,u):
                if Fraction(17+4*v,17+4*u)**2>=record:
                    continue
                larger+=1
                cap = capacity(v,level)
                limit = capacity(u-1,level)
                # No Byte. Copy the packed data and use one declared
                # Byte word for each native scalar on average.
                assert 48*cap<=13*limit
                # At least one Byte. A strictly smaller area cannot fit.
                delta = 5*cap-limit
                margin = minimum(band_of(u-1),band_of(v))-delta
                assert margin>=0,(level,u,v,delta)
                margins.append((margin,u,v,delta))
        print(level,record,'smaller ratios',larger,'minimum margin, versions, delta',
              min(margins),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    catalogue()
    check_sizes()
