"""Exact automatic and declared QR Model 2 plans for shared Hanzi cells."""
from itertools import groupby

from emit import render, stream
from mappings import HANZI, PLAIN, SHARED
from optimize import HEADER, Plan, band_of, capacity


def raw_bytes(text):
    """The exact raw payload, with no normalization or replacements."""
    if not isinstance(text,str) or not text:
        raise ValueError('Expected nonempty Hanzi text')
    try:
        return b''.join(PLAIN[c] for c in text)
    except KeyError as exc:
        raise ValueError(f'Outside the shared Hanzi alphabet at {exc.args[0]!r}') from None


def declared_runs(text):
    """Minimum number of ECI runs, favoring one-cell runs on 29 for narrow counts."""
    pages = []
    for c in text:
        if c not in HANZI and c not in SHARED:
            return None
        pages.append((0 if c in HANZI else 30) if c in SHARED else 29)
    # A flexible interval takes a common neighboring page when one exists.
    # Between opposite pages, attach it to 30 to preserve 29 singletons.
    i = 0
    while i<len(pages):
        if pages[i]:
            i += 1
            continue
        j = i+1
        while j<len(pages) and not pages[j]:
            j += 1
        a = pages[i-1] if i else 0
        b = pages[j] if j<len(pages) else 0
        pages[i:j] = [max(a,b,29)]*(j-i)
        i = j
    return tuple((e,sum(1 for _ in g)) for e,g in groupby(pages))


def plans(text):
    """Return raw bytes and plans for all three count bands.

    A None declared branch means no declared spelling. Prices beyond a
    band's capacity ignore count overflow, which cannot affect any fit.
    """
    raw = raw_bytes(text)
    n = len(text)
    automatic = tuple(Plan(13*n+h,((0,13,raw),)) for h in HEADER[13])
    runs = declared_runs(text)
    if runs is None:
        return raw,automatic,None
    segments = []
    start = 0
    for page,k in runs:
        end = start+2*k
        segments.append((page,13,raw[start:end]))
        start = end
    singletons = sum(e==29 and k==1 for e,k in runs)
    narrow = tuple((e,4 if e==29 and len(w)==2 else m,w) for e,m,w in segments)
    marked = tuple(Plan(13*n+(12+h)*len(runs)-(singletons if b==0 else 0),
                        narrow if b==0 else tuple(segments)) for b,h in enumerate(HEADER[13]))
    return raw,automatic,marked


def choose(costs,level):
    if level not in ('L','M','Q','H'):
        raise ValueError('Expected L, M, Q or H')
    if costs is None:
        raise ValueError('No declared encoding for this text and these bytes')
    for v in range(1,41):
        p = costs[band_of(v)]
        if p.bits<=capacity(v,level):
            if len(stream(v,p.segments))!=p.bits:
                raise ArithmeticError('Bit price mismatch')
            return v,p
    raise ValueError('Does not fit a single QR Model 2 symbol at this level')


def encode(text,level,*,declared=False,raw=None):
    payload,automatic,marked = plans(text)
    if raw is not None and (not isinstance(raw,bytes) or raw!=payload):
        raise ValueError('Prescribed bytes do not match the Hanzi cells')
    v,p = choose(marked if declared else automatic,level)
    return v,p,render(text,payload,level,v,p.segments)


def main():
    from argparse import ArgumentParser
    from pathlib import Path
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('text')
    parser.add_argument('png',type=Path)
    parser.add_argument('--level',choices='LMQH',default='H')
    parser.add_argument('--declared',action='store_true',help='Require at least one ECI declaration')
    parser.add_argument('--hex',help='Require exact raw payload as hex')
    args = parser.parse_args()
    try:
        raw = None if args.hex is None else bytes.fromhex(args.hex)
        v,p,image = encode(args.text,args.level,declared=args.declared,raw=raw)
    except ValueError as exc:
        parser.error(str(exc))
    args.png.write_bytes(image)
    print(f'{v}-{args.level} · {17+4*v} × {17+4*v} · {p.bits} bits · both pinned readers passed')
    print('Raw hex',raw_bytes(args.text).hex())


if __name__=='__main__':
    main()
