"""Opt in to 954 extra reader-specific QR word choices for fixed pairs."""
from collections import defaultdict
from functools import cache
from pathlib import Path

import paired
import parallel_word
import prefixed


@cache
def table():
    data = defaultdict(list)
    for row in Path(__file__).with_name('extra_words.txt').read_text(encoding='ascii').splitlines():
        cp,e,m,h = row.split()
        data[chr(int(cp,16))].append((int(e),int(m),bytes.fromhex(h)))
    return {c:tuple(v) for c,v in data.items()}


@cache
def spellings(c):
    ordinary,native = parallel_word.spellings(c)
    choices = table().get(c)
    if not choices:
        return ordinary,native
    byte = dict(ordinary)
    for e,m,w in choices:
        if m==4:
            previous = byte.get(e,())
            if isinstance(previous,bytes):
                previous = (previous,)
            byte[e] = previous+(w,)
        else:
            native += ((m,w),)
    return byte,native


def candidates(text,raw,band):
    # Keep every previous fallback. A new plan may fail the final scan.
    yield from parallel_word.extra(text,raw,band)
    if '\ufffd' in text or not any(w in raw for c in set(text) for e,m,w in table().get(c,())):
        return
    yield paired._search(text,raw,band,spellings=spellings)
    starts = prefixed.starts(text,raw,band)
    if starts:
        yield paired._search(text,raw,band,starts,spellings=spellings)


def first(text,raw,level):
    return paired._first(text,raw,level,prefixed.candidate,extra_plans=candidates)


if __name__=='__main__':
    from argparse import ArgumentParser
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('input',type=Path,help='Text followed by hex bytes on line two')
    cli.add_argument('png',type=Path)
    cli.add_argument('--level',choices='LMQH',default='L')
    args = cli.parse_args()
    t,h = args.input.read_text(encoding='utf8').split('\n')[:2]
    v,p,image = first(t,bytes.fromhex(h),args.level)
    args.png.write_bytes(image)
    print('Version',v,args.level,'bits',p.bits,'both readers passed')
