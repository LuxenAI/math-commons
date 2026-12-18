"""Sharp price by packed eligibility and UTF-8 widths. See TEXT_BOUNDS.md."""
from guess import admissible
from optimize import AN, HEADER
from text_bounds import bounds, digit, witness as width_witness


def classes(text):
    """Digits, other Alphanumeric, remaining ASCII, then widths 2 to 4."""
    counts = [0]*6
    for c in text:
        if c.isascii():
            i = 0 if c in AN[:10] else 1 if c in AN else 2
        else:
            i = 1+len(c.encode())
        counts[i] += 1
    return tuple(counts)


def packs(x,y,z,band):
    """Assign all digits and all remaining Alphanumeric characters together."""
    for numeric in (0,x) if x else (0,):
        possible = x-numeric+y
        for alpha in (0,possible) if possible else (0,):
            cost = digit(numeric,band)
            if alpha:
                cost += HEADER[2][band]+(11*alpha+1)//2
            yield cost,numeric,alpha,x+y+z-numeric-alpha


def options(counts,band,declared=False):
    x,y,z,b,c,t = counts
    if min(counts)<0 or not any(counts) or band not in range(3):
        raise ValueError('Expected a nonempty six-class histogram and band 0, 1 or 2')
    h,k = HEADER[4][band],HEADER[8][band]
    high = b+c
    for cost,n,a,p in packs(x,y,z,band):
        ascii_cost = cost+8*p
        if t:
            # All the cheapest high-word spellings already include a Byte run.
            base,kind = bounds((0,b,c,t),band,declared)
            yield ascii_cost+base,kind,n,a
        elif not high:
            yield ascii_cost+h*bool(p),'ascii',n,a
        else:
            yield ascii_cost+k+13*high+h*bool(p),'kanji',n,a
            base = ascii_cost+h+8*high
            if not c:
                yield base,'latin',n,a
            else:
                yield base+12,'greek',n,a
                if not declared:
                    # One B6 surrounded by ten or more ASCII Byte characters
                    # cannot pass the aggregate Shift JIS guess. One full
                    # double-byte word always suffices instead.
                    double = b==0 and c==1 and p>=10
                    yield base+8*(b+double),'double' if double else 'sjis',n,a


def minimum(counts,band,declared=False):
    return min(options(counts,band,declared))


def witness(counts,band,declared=False):
    cost,kind,n,a = minimum(counts,band,declared)
    x,y,z,b,c,t = counts
    segments = []
    guess = -3
    text = ''
    if t:
        _,_,text,plan = width_witness((0,b,c,t),band,declared)
        segments.extend(plan)
        guess = -26
    elif kind=='latin':
        text = 'ÿ'*b
        segments.append((0,4,text.encode('latin1')))
    elif kind=='greek':
        text = 'Α'*b+'€'*c
        segments.append((9,4,text.encode('iso8859_7')))
    elif kind!='ascii':
        text = '§'*b+('ｶ' if kind=='sjis' else '漢')*c
        mode = 8 if kind=='kanji' else 4
        segments.append((0,mode,text.encode('shift_jis')))
        if mode==4:
            guess = -20

    page = segments[-1][0] if segments else 0
    available = '0'*(x-n)+'A'*y
    tail = available[a:]+'a'*z
    if tail:
        word = tail.encode()
        if segments and segments[-1][1]==4:
            word = segments.pop()[2]+word
        segments.append((page,4,word))
        text += tail
    if a:
        segments.append((page,2,available[:a].encode()))
        text += available[:a]
    if n:
        segments.append((page,1,b'0'*n))
        text += '0'*n
    assert admissible(page or guess,segments)
    assert classes(text)==tuple(counts)
    return cost,kind,text,segments
