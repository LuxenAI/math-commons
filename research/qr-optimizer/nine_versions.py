"""Exhaustively compare the original and decoder-aware guarantees for one family."""
from bisect import bisect_left
from collections import Counter
from csv import writer
from pathlib import Path

from check_guess_proof import brute,old_floor
from guess import agrees
from guess_floor import price
from mappings import PLAIN,HANZI,SHARED,units
from optimize import capacity
from text_qr import first

BYTE = (12,20,20)
HANZI = (16,18,20)
LEVELS = 'LMQH'
EXAMPLES = {'L':(546,795),'M':(434,625),'Q':(308,443),'H':(236,339)}


def check_alphabet():
    for c,x in zip('ﾂ｡', (b'\xc2',b'\xa1'), strict=True):
        assert units(c)=={20:x,26:c.encode()} and c not in PLAIN
    assert units('ⅰ')=={26:'ⅰ'.encode()}
    assert PLAIN['ⅰ']==b'\xa2\xa1' and 'ⅰ' not in HANZI and 'ⅰ' not in SHARED


def formula(k,l):
    # k even positive is the number of halfwidth characters. l counts
    # small Roman numeral ones. Every no-ECI Shift JIS route fails the
    # aggregate UTF guess, since its Byte data repeats C2 A1.
    before = []
    exact = []
    for b,h in zip(BYTE,HANZI,strict=True):
        before.append(b+h+8*k+13*l)
        exact.append(min(b+24*(k+l),b+h+24*k+13*l,2*b+24+8*k+24*l))
    return tuple(before),tuple(exact)


def enumerate_level(e):
    # The four alternatives have version-dependent constant terms.
    # Subtract each constant before finding the first capacity.
    fixed = [[],[],[],[]]
    for v in range(1,41):
        band = (v>9)+(v>26)
        b,h = BYTE[band],HANZI[band]
        for row,a in zip(fixed,(b+h,b,b+h,2*b+24),strict=True):
            row.append(capacity(v,e)-a)
    assert all(row==sorted(row) for row in fixed)
    old,pure,mix,decl = fixed
    gap = Counter()
    boundaries = Counter()
    for k in range(2,old[-1]//8+1,2):
        for l in range(1,(old[-1]-8*k)//13+1):
            v = bisect_left(old,8*k+13*l)+1
            w = min(bisect_left(pure,24*(k+l)),bisect_left(mix,24*k+13*l),
                    bisect_left(decl,8*k+24*l))+1
            if w>40:
                break
            gap[w-v] += 1
            boundaries[v,w] += 1
    assert max(gap)==9
    print(e,'fitting (k,l) pairs',gap.total(),'nine-version pairs',gap[9],
          'distribution',sorted(gap.items()),flush=True)
    return boundaries


def check_prices(k,l):
    text = 'ﾂ｡'*(k//2)+'ⅰ'*l
    assert not agrees(text[:k].encode('shift_jis'),-20)
    before,exact = formula(k,l)
    assert old_floor(text,brute(text,False,False)[0],False)==before
    assert brute(text)[0]==exact
    assert tuple(price(text,b) for b in range(3))==exact
    return text,before,exact


def verify(out):
    check_alphabet()
    out.mkdir(exist_ok=True,parents=True)
    with (out/'version-pairs.csv').open('w',newline='') as file:
        csv = writer(file)
        csv.writerow(('level','old_bound','minimum_version','number_of_pairs'))
        for e in LEVELS:
            pairs = enumerate_level(e)
            for (v,w),n in sorted(pairs.items()):
                csv.writerow((e,v,w,n))
            k,l = EXAMPLES[e]
            text,before,exact = check_prices(k,l)
            qr = first(text,e)
            assert capacity(30,e)<before[-1]<=capacity(31,e)
            assert capacity(39,e)<exact[-1]<=capacity(40,e)
            assert qr.version==40 and qr.plan.bits==exact[-1]
            (out/f'{e}.png').write_bytes(qr.png)
            (out/f'{e}.txt').write_text(text+'\n',encoding='utf8')
            print(e,k,l,'before',before,'exact',exact,'verified',qr.version,
                  'segments',[(a,m,len(x)) for a,m,x in qr.plan.segments],flush=True)
    for k in (2,4,8,12,20):
        for l in (1,2,3,7,12,30):
            check_prices(k,l)
    print('Short checks',30,flush=True)


if __name__=='__main__':
    from argparse import ArgumentParser
    cli = ArgumentParser()
    cli.add_argument('out',type=Path)
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify(cli.parse_args().out)
