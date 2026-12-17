"""Allow one extra Kanji spelling for U+2225 in the paired experiment."""
from argparse import ArgumentParser
from pathlib import Path

import paired
import prefixed

PARALLEL = '\u2225'
PAIR = b'\x81\x61'


def spellings(c):
    byte,native = paired.js_options(c)
    if c==PARALLEL:
        native += ((8,PAIR),)
    return byte,native


def extra(text,raw,band):
    # Earlier lower bounds are for the old spelling table. Do not
    # use them to prune these two searches.
    if PARALLEL in text and PAIR in raw and '\ufffd' not in text:
        yield paired._search(text,raw,band,spellings=spellings)
        starts = prefixed.starts(text,raw,band)
        if starts:
            yield paired._search(text,raw,band,starts,spellings=spellings)


def first(text,raw,level):
    """Retain the old candidates and verify every new winner on its PNG."""
    return paired._first(text,raw,level,prefixed.candidate,extra_plans=extra)


if __name__=='__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('input',type=Path,help='Text on line one, hexadecimal payload on line two')
    cli.add_argument('png',type=Path)
    cli.add_argument('--level',choices='LMQH',default='L')
    args = cli.parse_args()
    text,data = args.input.read_text(encoding='utf8').split('\n')[:2]
    v,plan,image = first(text,bytes.fromhex(data),args.level)
    args.png.write_bytes(image)
    print('Version',v,args.level,'bits',plan.bits,'both readers passed')
