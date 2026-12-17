"""Direct encoder for the models in CORE_FAMILY.md and CORE_THREE_RAW.md."""
from functools import cache, lru_cache
from itertools import groupby
from pathlib import Path

from emit import render, stream
from optimize import HEADER, Plan, capacity


@cache
def table(length=64):
    def label(c,token):
        e,m,w = token.split(',')
        return c,int(e),int(m),bytes.fromhex(w)

    result = {}
    name = {64:'core_template.txt',84:'core_template84.txt'}[length]
    for line in Path(__file__).with_name(name).read_text(encoding='utf8').splitlines():
        key,c,*tokens = line.split()
        result[key] = tuple(label(c,z) for z in tokens)
    return result


@lru_cache(128)
def layout(text):
    if len(text)==84:
        data = table(84)
        rows = tuple(data[str(i)] for i in range(84))
        return rows if all(row[0][0]==c for row,c in zip(rows,text,strict=True)) else None
    if len(text)!=64 or ''.join(c for c,_ in groupby(text[20:48:2]))!='÷≤●∵◆↑∥‖′':
        return None
    rows = []
    for i,c in enumerate(text):
        key = str(i)
        if i in range(20,48,2):
            key = ('C' if i<46 and text[i+2]==c else 'E')+c
        row = table()[key]
        if row[0][0]!=c:
            return None
        rows.append(row)
    return tuple(rows)


@cache
def choices(before,row,after,band):
    # A variable position is bracketed by fixed positions. Charge its
    # header and the next header to account for possible segment joins.
    result = {}
    for x in row:
        _,e,m,w = x
        bits = 8*len(w) if m==4 else 13
        bits += 12*((before[1]!=e)+(after[1]!=e))
        bits += HEADER[m][band]*(before[1:3]!=(e,m))
        bits += HEADER[after[2]][band]*(after[1:3]!=(e,m))
        if w not in result or bits<result[w][0]:
            result[w] = bits,x
    return tuple(x for bits,x in result.values())


def solve(text,raw,band):
    """Return an optimal plan in the matching core model or None outside both."""
    if band not in (0,1,2) or not isinstance(raw,bytes):
        raise ValueError('Expected prescribed bytes and a count-width band from 0 to 2')
    rows = layout(text)
    if rows is None:
        return None
    pos = 0
    path = []
    for i,row in enumerate(rows):
        suffix = b''
        if len(row)>1:
            # At length 84 a one-byte spelling can be the prefix of
            # a two-byte spelling. The next word is fixed and resolves it.
            if len(text)==84:
                suffix = rows[i+1][0][-1]
            row = choices(rows[i-1][0],row,rows[i+1][0],band)
        for x in row:
            if raw.startswith(x[-1]+suffix,pos):
                path.append(x)
                pos += len(x[-1])
                break
        else:
            return None
    if pos!=len(raw):
        return None
    segs = tuple((e,m,b''.join(x[-1] for x in words))
                 for (e,m),words in groupby(path,key=lambda z:z[1:3]))
    bits = 0
    prev = 0
    for e,m,w in segs:
        bits += 12*(e!=prev)+HEADER[m][band]+(8*len(w) if m==4 else 13*(len(w)//2))
        prev = e
    return Plan(bits,segs)


def first(text,raw,level):
    plan = solve(text,raw,1)
    if plan is None:
        raise ValueError('Outside the certified 64- and 84-scalar families')
    v = next(i for i in range(10,27) if capacity(i,level)>=plan.bits)
    if len(stream(v,plan.segments))!=plan.bits:
        raise ArithmeticError('Price mismatch')
    return v,plan,render(text,raw,level,v,plan.segments)


if __name__=='__main__':
    from argparse import ArgumentParser
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('input',type=Path,help='Text followed by hex bytes on line two')
    cli.add_argument('png',type=Path)
    cli.add_argument('--level',choices='LMQH',default='L')
    args = cli.parse_args()
    text,data = args.input.read_text(encoding='utf8').split('\n')[:2]
    v,plan,image = first(text,bytes.fromhex(data),args.level)
    args.png.write_bytes(image)
    print('Version',v,args.level,'bits',plan.bits,'both readers passed')
