"""Exact price extrema for scalar and UTF-8 counts. See TEXT_BOUNDS.md."""
from guess import admissible
from optimize import HEADER


def widths(text):
    counts = [0]*4
    for c in text:
        counts[len(c.encode())-1] += 1
    return tuple(counts)


def digit(n, band):
    return HEADER[1][band] + (10*n+2)//3 if n else 0


def bounds(counts, band, declared=False):
    a,b,c,t = counts
    if min(counts)<0 or not any(counts) or band not in range(3):
        raise ValueError('Expected four nonnegative width counts, a nonempty text and band 0, 1 or 2')
    k,h = (HEADER[m][band] for m in (8,4))
    d = digit(a,band)
    r = min(8*a,d)
    j = b+c
    if not t:
        if not j:
            return d,'digits'
        prices = [(k+13*j+d,'kanji')]
        base = h+8*j+r
        if not c:
            prices.append((base,'latin'))
        else:
            prices.append((base+12,'greek'))
            if not declared:
                prices.append((base+8*b,'sjis'))
        return min(prices)
    base = h+32*t+r
    prices = [(base+12*declared+16*b+24*c,'utf8')]
    if not declared and j:
        prices.append((base+k+13*j,'mixed'))
    if c:
        prices.append((base+h+24+8*j,'greek+26'))
    elif b:
        prices.append((base+h+12+8*j,'latin+26'))
    return min(prices)


def witness(counts,band,declared=False):
    cost,kind = bounds(counts,band,declared)
    a,b,c,t = counts
    parts = []
    guess = -3
    if kind in ('kanji','mixed','sjis'):
        native = kind!='sjis'
        x = '§'*b+('漢' if native else 'ｶ')*c
        parts.append((0,8 if native else 4,x,x.encode('shift_jis')))
        if not native:
            guess = -20
    if kind.startswith('latin'):
        parts.append((0,4,'ÿ'*b,b'\xff'*b))
    if kind.startswith('greek'):
        parts.append((9,4,'Α'*b+'€'*c,b'\xc1'*b+b'\xa4'*c))
    if t:
        x = ('§'*b+'ｶ'*c if kind=='utf8' else '')+'😀'*t
        explicit = declared or kind.endswith('+26')
        if not explicit:
            guess = -26
        parts.append((26 if explicit else 0,4,x,x.encode()))
    if a:
        e = parts[-1][0] if parts else 0
        if kind in ('digits','kanji') or digit(a,band)<=8*a:
            parts.append((e,1,'0'*a,b'0'*a))
        else:
            _,m,x,raw = parts.pop()
            assert m==4
            parts.append((e,4,x+'0'*a,raw+b'0'*a))
    plan = [(e,m,w) for e,m,x,w in parts]
    assert admissible(max(e for e,m,w in plan) or guess,plan)
    text = ''.join(x for e,m,x,w in parts)
    return cost,kind,text,plan


def joint(n,u,band,declared=False):
    """Least bits and an attaining histogram at N scalars and U UTF-8 bytes."""
    if not 1<=n<=u<=4*n:
        raise ValueError('Expected 1 <= scalars <= bytes <= 4 * scalars')
    d = u-n
    if d<=2*n:
        choices = [(n-(d+1)//2,d%2,d//2,0)]
        if d<=n:
            choices.append((n-d,d,0,0))
        if d>=n:
            choices.append((0,2*n-d,d-n,0))
    else:
        choices = [(0,0,4*n-u,u-3*n)]
    return min((bounds(row,band,declared)[0],row) for row in choices)


def widest(counts,band,declared=False):
    """Maximum of the minimum prices for texts without an initial BOM."""
    bounds(counts,band,declared)
    text = ''.join(s*n for s,n in zip('aܐक😀',counts,strict=True))
    return HEADER[4][band]+8*len(text.encode())+12*(declared and any(counts[1:])),text
