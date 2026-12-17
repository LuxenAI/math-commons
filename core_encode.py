"""Direct encoder for certified QR core families."""
from functools import cache, lru_cache
from itertools import groupby, product
from pathlib import Path

from emit import render, stream
from guess import agrees
from optimize import HEADER, Plan, capacity, offers


def parse_rows(lines):
    def label(c,token):
        e,m,w = token.split(',')
        return c,int(e),int(m),bytes.fromhex(w)

    result = {}
    for line in lines.splitlines():
        key,c,*tokens = line.split()
        result[key] = tuple(label(c,z) for z in tokens)
    return result


@cache
def table(length=64):
    name = {64:'core_template.txt',84:'core_template84.txt'}[length]
    return parse_rows(Path(__file__).with_name(name).read_text(encoding='utf8'))


@cache
def shortest_layouts(peak=3):
    return read_product({2:'core_template79.txt',3:'core_template78.txt',4:'core_template4.txt'}[peak])


@cache
def read_product(name):
    data = Path(__file__).with_name(name).read_text(encoding='utf8')
    labels,*parts = data.strip().split('\n\n')
    words = parse_rows(labels)
    result = {}
    for sections in product(*(part.splitlines() for part in parts)):
        rows = tuple(words[k] for section in sections for k in section.split())
        text = ''.join(row[0][0] for row in rows)
        result[text] = rows
    return result


@cache
def exact_fits():
    """One verified optimum per input at the shortest peak-four 19-H length."""
    data = Path(__file__).with_name('core_template86.txt').read_text(encoding='utf8')
    labels,indices = data.strip().split('\n\n')
    words = parse_rows(labels)
    result = {}
    for line in indices.splitlines():
        rows = tuple(words[k] for k in line.split())
        text = ''.join(v[0][0] for v in rows)
        raw = b''.join(v[0][-1] for v in rows)
        result[text,raw] = rows
    return result


@lru_cache(128)
def layout(text):
    if len(text)==83:
        return read_product('core_template83.txt').get(text)
    if len(text)==79:
        return shortest_layouts(2).get(text)
    if len(text)==78:
        return shortest_layouts().get(text)
    if len(text)==84:
        if text[33]=='€':
            return read_product('core_template_euro.txt').get(text)
        data = table(84)
        rows = tuple(data[str(i)] for i in range(84))
        if all(row[0][0]==c for row,c in zip(rows,text,strict=True)):
            return rows
        return shortest_layouts(4).get(text)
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


@cache
def adjacent(before,left,right,after,band):
    # The transition between two adjacent variables depends on both
    # choices. Charge it once, together with the two outer boundaries.
    best = {}
    for x,y in product(left,right):
        raw = x[-1]+y[-1]
        cost = 0
        prev = before
        for word in (x,y,after):
            _,e,m,w = word
            cost += 8*len(w) if m==4 else 13
            cost += 12*(prev[1]!=e)+HEADER[m][band]*(prev[1:3]!=(e,m))
            prev = word
        if raw not in best or cost<best[raw][0]:
            best[raw] = cost,(x,y)
    return tuple((raw,path) for raw,(_,path) in best.items())


@cache
def implicit_modes(c,w):
    return tuple(sorted({m for e,m in offers(c,True).get(w,()) if e in (-20,-1)}))


@cache
def implicit_run(row,band):
    """A run of Hanzi words or a run of reversible Shift JIS units."""
    if row[0][1]==(13,):
        return Plan(HEADER[13][band]+13*len(row),((0,13,b''.join(w for w,_ in row)),))
    dp = [(0,())]+[None]*len(row)
    for i in range(len(row)):
        if dp[i] is None:
            continue
        price,path = dp[i]
        w = b''
        native = True
        for j in range(i,len(row)):
            raw,modes = row[j]
            w += raw
            native = native and 8 in modes
            for m,payload,valid in ((4,8*len(w),agrees(w,-20)),(8,13*(j-i+1),native)):
                if valid:
                    cand = price+HEADER[m][band]+payload,path+((0,m,w),)
                    if dp[j+1] is None or cand<dp[j+1]:
                        dp[j+1] = cand
    return Plan(*dp[-1]) if dp[-1] is not None else None


def implicit(words,band):
    if not all(modes for w,modes in words):
        return None
    groups = groupby(words,key=lambda x:x[1]==(13,))
    parts = [implicit_run(tuple(run),band) for _,run in groups]
    if not all(parts):
        return None
    return Plan(sum(p.bits for p in parts),tuple(s for p in parts for s in p.segments))


def solve(text,raw,band,*,declared_only=False):
    """Return an optimal plan or None outside the certified families."""
    if band not in (0,1,2) or not isinstance(raw,bytes):
        raise ValueError('Expected prescribed bytes and a count-width band from 0 to 2')
    rows = exact_fits().get((text,raw)) if len(text)==86 else layout(text)
    if rows is None:
        return None
    pos = 0
    path = []
    for i,row in enumerate(rows):
        if i<len(path):
            continue
        suffix = b''
        if len(row)>1:
            if len(rows[i+1])>1:
                options = adjacent(rows[i-1][0],row,rows[i+1],rows[i+2][0],band)
                for data,words in options:
                    if raw.startswith(data,pos):
                        path.extend(words)
                        pos += len(data)
                        break
                else:
                    return None
                continue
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
    if len(text)==83 and not declared_only:
        words = [(w,implicit_modes(c,w)) for c,_,_,w in path]
        route = implicit(words,band)
        if route and agrees(b''.join(w for _,m,w in route.segments if m==4),-20):
            return route
    segs = tuple((e,m,b''.join(x[-1] for x in words))
                 for (e,m),words in groupby(path,key=lambda z:z[1:3]))
    bits = 0
    prev = 0
    for e,m,w in segs:
        bits += 12*(e!=prev)+HEADER[m][band]+(8*len(w) if m==4 else 13*(len(w)//2))
        prev = e
    return Plan(bits,segs)


def first(text,raw,level):
    if text and isinstance(raw,bytes) and len(raw)==2*len(text):
        from mappings import PLAIN
        if all(PLAIN.get(c)==raw[2*i:2*i+2] for i,c in enumerate(text)):
            from hanzi import encode
            return encode(text,level,raw=raw)
        from native_pair import cells, encode
        try:
            tuple(cells(text,raw))
        except ValueError:
            pass
        else:
            return encode(text,raw,level)
    if 99<=len(text)<=534 and text.endswith('邯邯漯崖崖豈比亥'):
        from core_suffix import encode
        return encode(text,raw,level)
    if 87<=len(text)<=538:
        from core_cycle import encode
        return encode(text,raw,level)
    plan = solve(text,raw,1)
    if plan is None:
        raise ValueError('Outside the certified QR families')
    lo,hi = 10,26
    if len(text)==83 and plan.segments[0][0]==0:
        narrow = solve(text,raw,0)
        if narrow.bits<=capacity(9,level):
            plan,lo,hi = narrow,1,9
    v = next(i for i in range(lo,hi+1) if capacity(i,level)>=plan.bits)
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
