"""Opt-in paired encoder with implicit Latin-1 before the first ECI."""
from argparse import ArgumentParser
from bisect import insort
from pathlib import Path

from guess import agrees
from optimize import AN, HEADER, pack
from paired import _first, _search, divergent_possible


def starts(text,raw,band):
    """Best closed prefix at each possible first explicit declaration."""
    seeds = {}
    # A start (i,cost) offers a Byte ending at j for
    # cost - 8*i + 8*j + header. Test guesses in increasing price order.
    byte = [(0,0,None)]
    packed = {}
    best = (0,None)
    high = False
    for i,c in enumerate(text[:-1]):
        if i>=len(raw) or ord(c)!=raw[i]:
            break
        high |= not c.isascii()
        j = i+1
        nxt = {}
        for mode,chars in ((1,AN[:10]),(2,AN)):
            if c not in chars:
                continue
            if best is not None:
                cost,link = best
                pay,phase = pack(mode,0,1)
                nxt[mode,phase] = cost+HEADER[mode][band]+pay,(link,i,0,mode)
            for (m,r),(cost,link) in packed.items():
                if m!=mode:
                    continue
                pay,phase = pack(m,r,1)
                if (m,phase) not in nxt or cost+pay<nxt[m,phase][0]:
                    nxt[m,phase] = cost+pay,link
        packed = nxt
        best = min(nxt.values(),key=lambda item:item[0],default=None)
        for adjusted,start,link in byte:
            cost = adjusted+8*j+HEADER[4][band]
            if best is not None and cost>=best[0]:
                break
            if agrees(raw[start:j],-3):
                best = cost,(link,start,0,4)
                break
        # A failed guess today can become valid at a later Byte endpoint.
        if best is not None:
            insort(byte,(best[0]-8*j,j,best[1]))
            if high:
                seeds[j] = best
    return seeds


def extension(text,raw,band):
    """Price a non-ASCII implicit prefix followed by at least one explicit ECI."""
    if band not in range(3) or not isinstance(raw,bytes):
        raise ValueError('Expected bytes and a count-width band from 0 to 2')
    return _search(text,raw,band,starts(text,raw,band))


def candidate(text,raw,band,ceiling):
    # Aligned candidates already belong to solve(). An extra declaration
    # on 3 converts a divergent candidate to the original declared model.
    if divergent_possible(text,raw,band,ceiling+12):
        return extension(text,raw,band)
    return None


def first(text,raw,level):
    """Smallest verified grid among the previous routes and the extension."""
    return _first(text,raw,level,candidate)


if __name__=='__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('text')
    cli.add_argument('hex')
    cli.add_argument('png',type=Path)
    cli.add_argument('--level',choices='LMQH',default='M')
    args = cli.parse_args()
    version,plan,image = first(args.text,bytes.fromhex(args.hex),args.level)
    args.png.write_bytes(image)
    print('Version',version,args.level,'bits',plan.bits,'both readers passed')
