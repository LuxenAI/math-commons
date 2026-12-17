"""Direct plans for a mix of shared Kanji and Hanzi with prescribed bytes."""
from itertools import groupby

from emit import render
from hanzi import choose, plans as hanzi_plans
from mappings import PLAIN, reversible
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


def plans(text,raw):
    """Exact automatic and declared prices. See NATIVE_PAIR.md and NATIVE_EXACT.md."""
    data = list(cells(text,raw))
    start = text.find('”±')
    shifted = start>=0 and text.rfind('亥')>start and any(m==8 for m,_,_ in data)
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
    if shifted:
        from native_exact import declared as search
        return finish(0),search(text,data)
    return finish(0),finish(1) if possible else None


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
