"""Rate and area limits for common implicit and declared word boundaries."""
from fractions import Fraction
from itertools import product

from block_floor import valid
from core_floor import js
from optimize import AN, HEADER, band_of, capacity
from projection import SET
from source_eci import single


def readings():
    # No null byte occurs in a shared word. Check the ASCII properties
    # used to count losses of original QR-alphanumeric bytes.
    packed = set(AN)
    for e in SET:
        for i in range(1,256):
            c = single(e,bytes([i]))
            if c and c in packed:
                assert ord(c)==i
            if e!=25 and chr(i) in packed:
                assert c==chr(i)
    for e in (20,25,26,28,29,30):
        for i,j in product(range(1,256),repeat=2):
            assert single(e,bytes([i,j])) not in packed

    # The automatic Byte character set is shared by all Byte segments.
    # Check the complete Latin-1 and Shift JIS singleton repertoires.
    raw = {e:{} for e in (3,20,26)}
    for e in (3,20):
        for i in range(1,256):
            w = bytes([i])
            c = single(e,w)
            if c and valid(c):
                raw[e][w] = c
                assert i<128 and ord(c)==i or e==3 and ord(c)==i>=160 or (
                    e==20 and 161<=i<=223 and ord(c)==0xff61+i-161)
    literal = {(4,e,w):c for e in (3,20) for w,c in raw[e].items()}
    assert dict(js(sorted(literal)))==literal
    for (m,a,w),c in js([(4,e,w) for e in sorted(SET)
                          for w in sorted(set(raw[3])|set(raw[20]))]):
        if c and c in (raw[3].get(w),raw[20].get(w)):
            assert single(a,w)==c
    print('Clean Latin-1 and Shift JIS singleton counts',len(raw[3]),len(raw[20]))

    # Exhaust every two-byte automatic Byte scalar in the clean model.
    for i,j in product(range(128,256),range(256)):
        w = bytes([i,j])
        c = single(20,w)
        if c and valid(c):
            assert c not in packed and j>=64
            raw[20][w] = c
    sjis = {w:c for w,c in raw[20].items() if len(w)==2}
    kanji = {w for (_,_,w),c in js([(8,0,w) for w in sjis]) if c==sjis[w]}
    remain = sjis.keys()-kanji
    assert len(kanji)==6872 and len(remain)==7
    utf = {chr(i).encode():chr(i) for i in range(128,2048) if valid(chr(i))}
    for m,a in [(8,0),(13,0),(4,20),(4,26),(4,28),(4,29)]:
        for (_,_,w),c in js([(m,a,w) for w in sorted(remain|utf.keys())]):
            assert not (w in remain and c==sjis[w])
            if w in utf and c==utf[w]:
                assert (m,a)==(4,26)
    print('Shift JIS doubles with Kanji',len(kanji),'incompatible',len(remain),
          'canonical two-byte UTF-8 scalars',len(utf))


def rate(q):
    # Work in units of 1/26 bit. All rates here are lower bounds on
    # (q/13) times automatic price minus the constructed declared price.
    b = (q-41)//2
    assert b in (1,2)
    assert q==12+HEADER[13][b]+13
    assert q-4==12+HEADER[8][b]+13
    assert HEADER[4][b]==20
    a = Fraction(q,13)
    g = 12+HEADER[2][b]+Fraction(1,2)
    beta = (a-1)*Fraction(11,2)
    gamma = 8*(a-1)
    h = 2*g-3*beta
    x = gamma-32
    y = 2*(8*a-Fraction(11,2))-g
    z = 8*a-Fraction(11,2)-g+12
    k = 16*a-(q-4)
    assert 0<h<=2*gamma
    assert x<0<z<=y and x+y>=0
    # Alphanumeric segment with one or more surviving copy blocks.
    retained = a*13+beta-g-2*max(0,g-beta-12)
    erased = a*13+beta-g+min(12,beta)-h
    numeric = a*14-(12+HEADER[1][b])
    native = a*12-h
    # Singleton stretch, corrected for a possible erased packed run.
    low = min(x,z-h,x+z+12-h)
    assert k+low>=0
    byte = a*12+low
    margins = [retained,erased,numeric,native,byte]
    assert all(v>=12 and (v*26).denominator==1 for v in margins)
    print('Rate',q,'split credit',h,'minimum margins in 1/26 bits',
          [int(v*26) for v in margins])


def bounds():
    for q in (43,45):
        rate(q)
    for level in 'LMQH':
        rows = []
        for u in range(1,41):
            cap = capacity(u,level)
            # We need only nondecreasing versions. Use the middle
            # bound also at narrow widths, preserving segment counts.
            for v in range(u,41):
                q = 43 if v<27 else 45
                if q*cap-156<=13*capacity(v,level):
                    break
            rows.append((Fraction((17+4*u)**2,(17+4*v)**2),u,v))
        print(level,'smallest remaining fraction and versions',min(rows),
              'largest drop',max(v-u for ratio,u,v in rows))
        assert max(v-u for ratio,u,v in rows)==20
        assert min(rows)==((Fraction(8649,29929),19,39) if level=='H'
                           else (Fraction(529,1849),13,28))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    readings()
    bounds()
