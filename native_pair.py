"""Direct plans for a mix of shared Kanji and Hanzi with prescribed bytes."""
from itertools import groupby

from emit import render
from hanzi import choose, plans as hanzi_plans
from mappings import PLAIN, SHARED, reversible
from optimize import HEADER, Plan


def cells(text,raw):
    if not text or not isinstance(raw,bytes) or len(raw)!=2*len(text):
        raise ValueError('Expected two prescribed bytes per scalar')
    for i,c in enumerate(text):
        w = raw[2*i:2*i+2]
        if PLAIN.get(c)==w:
            yield 13,c,w
        elif reversible(c)==w:
            yield 8,c,w
        else:
            raise ValueError(f'Unknown native spelling at character {i+1}')


# The original width table in native_wide.py uses the first certificate.
# The encoder uses the newer floors from NATIVE_BIAS and NATIVE_RUN_FLOOR.
MIN_SHIFT = 67
SHIFT_FLOOR = 6365
MIDDLE_FLOOR = 7263
WIDE_FLOOR = 41360
MIN_ECI = 31
MIN_SEGMENTS = 32
END_BYTES = bytes.fromhex('e6af94e4baa5')
DUAL_BYTES = frozenset(SHARED.values())-{PLAIN['·']}


def _clip(start,span,segments):
    """Price the aligned wide plan clipped to this interval, keeping all splits."""
    runs = modes = pos = last = 0
    wide = 13*span
    for _,mode,part in segments:
        end = pos+len(part)//2
        if pos>=start+span:
            break
        if end>start:
            runs += 1
            modes += mode!=last
            wide += 12+HEADER[mode][2]
            last = mode
        pos = end
    return wide,runs,modes


def _previous(span,wide,runs,modes):
    return (3*wide-10*modes>=SHIFT_FLOOR or
            32*wide-200*runs+45*(modes-1)-65*span>=9*SHIFT_FLOOR)


def _candidate(span,wide,runs,modes):
    """Upper bounds on a possible tie in each band. See NATIVE_FAST.md."""
    extra = wide-13*span
    s = max(MIN_SEGMENTS,modes)
    base = 12*MIN_ECI+8  # The forced Hanzi opener and closer each cost four extra.
    if (extra>=base+16*s and 16*wide>=WIDE_FLOOR and
            3*wide-10*s>=MIDDLE_FLOOR):
        return True
    if extra-2*runs>=base+14*s and 3*wide-10*runs>=MIDDLE_FLOOR:
        return True
    # On a narrow tie the overhead is at most u. Repricing changes the
    # cost by at most two bits per segment plus the lost Byte discounts.
    u = extra-4*runs
    gain = min((u-20)//9+modes-1,(5*u-64)//27-2*MIN_ECI)
    return u>=base+12*s and 3*wide-20*runs+5*gain>=MIDDLE_FLOOR


def _interval(start,span,raw):
    # An odd byte offset can never be a cell boundary.
    end = 2*(start+span)
    lo = 2*(start+MIN_SHIFT)-len(END_BYTES)
    while True:
        j = raw.rfind(END_BYTES,lo,end)
        if j<0:
            return start,0
        if not j%2:
            end = j+len(END_BYTES)
            break
        end = j+len(END_BYTES)-1
    i = raw.find(PLAIN['”'],2*start,end-2*(MIN_SHIFT-1))
    while i>=0 and i%2:
        i = raw.find(PLAIN['”'],i+1,end-2*(MIN_SHIFT-1))
    return (i//2,(end-i)//2) if i>=0 else (start,0)


def needs_search(start,span,segments,raw=None):
    """Can a shift inside this interval tie or beat an aligned price?"""
    metrics = _clip(start,span,segments)
    if not _previous(span,*metrics):
        return False
    if raw is not None:
        left,n = _interval(start,span,raw)
        if n!=span:
            span = n
            if n:
                metrics = _clip(left,n,segments)
    if span and _candidate(span,*metrics):
        return True
    # A flexible interval between forced 29 and 30 may have different
    # optimal segment boundaries. Preserve the previous tie decision.
    return any(e==30 and (w[:2] in DUAL_BYTES or w[-2:] in DUAL_BYTES)
               for e,_,w in segments)


def plans(text,raw):
    """Exact automatic and declared prices. See NATIVE_PAIR.md and NATIVE_EXACT.md."""
    data = list(cells(text,raw))
    start = text.find('”±')
    span = text.rfind('亥')-start+1
    shifted = start>=0 and span>=MIN_SHIFT and any(m==8 for m,_,_ in data)
    prices = [[0]*3 for _ in range(2)]
    parts = [[[] for _ in range(3)] for _ in range(2)]
    possible = True
    for mode,run in groupby(data,key=lambda z:z[0]):
        _,letters,words = zip(*run)
        w = b''.join(words)
        if mode==13:
            _,auto,declared = hanzi_plans(''.join(letters))
        else:
            auto = tuple(Plan(13*len(letters)+h,((0,8,w),)) for h in HEADER[8])
            declared = tuple(Plan(p.bits+12,((20,8,w),)) for p in auto)
        for route,branch in enumerate((auto,declared)):
            if branch is None:
                possible = False
                continue
            for b,p in enumerate(branch):
                prices[route][b] += p.bits
                parts[route][b].extend(p.segments)

    def finish(i):
        return tuple(Plan(prices[i][b],tuple(parts[i][b])) for b in range(3))
    auto = finish(0)
    if shifted and possible:
        shifted = needs_search(start,span,parts[1][2],raw)
    if shifted:
        from native_exact import declared as search
        return auto,search(text,data)
    return auto,finish(1) if possible else None


def encode(text,raw,level,*,declared=False):
    auto,marked = plans(text,raw)
    costs = marked if declared else auto
    if marked and not declared:
        costs = tuple(min(x,y,key=lambda p:p.bits) for x,y in zip(auto,marked,strict=True))
    v,p = choose(costs,level)
    return v,p,render(text,raw,level,v,p.segments)


if __name__=='__main__':
    from argparse import ArgumentParser
    from pathlib import Path
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('input',type=Path,help='Unicode text and hex bytes on separate lines')
    cli.add_argument('png',type=Path)
    cli.add_argument('--level',choices='LMQH',default='Q')
    cli.add_argument('--declared',action='store_true')
    args = cli.parse_args()
    try:
        text,h = args.input.read_text(encoding='utf8').splitlines()
        v,p,image = encode(text,bytes.fromhex(h),args.level,declared=args.declared)
    except ValueError as exc:
        cli.error(str(exc))
    args.png.write_bytes(image)
    print(f'{v}-{args.level} · {17+4*v} × {17+4*v} · {p.bits} bits · both pinned readers passed')
