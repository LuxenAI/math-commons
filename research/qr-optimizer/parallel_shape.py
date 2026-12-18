"""A width-pattern lower bound using only integer potentials on raw bytes."""
from collections import defaultdict
from functools import cache
from itertools import accumulate,groupby,product
import json
from math import prod
from pathlib import Path

from mappings import clean
from optimize import AN, HEADER, capacity, offers
from projection import SET

LEFT = 366
STOP = 415


def aligned(c):
    return {w for w,opts in offers(c,True).items() if any(e>0 for e,m in opts)}


def domains(dx,dy,core):
    # Bucket the allowed spellings once. Leave the text arbitrary
    # outside the 49 central positions.
    vocab = defaultdict(list)
    sizes = set(zip(dx[:LEFT]+dx[STOP:],dy[:LEFT]+dy[STOP:]))
    for i in range(65536):
        c = chr(i)
        if c=='\ufffd' or not clean(c):
            continue
        for x,y in product(aligned(c),repeat=2):
            k = len(x),len(y)
            if k in sizes:
                vocab[k].append((c,x,y))
    rows = []
    for i,(a,b) in enumerate(zip(dx,dy,strict=True)):
        if LEFT<=i<STOP:
            c,y,e,m = core[i-LEFT]
            assert len(y)==b
            rows.append([(c,x,y) for x in aligned(c) if len(x)==a])
        else:
            rows.append(vocab[a,b])
    return rows


def prune(rows,u,v):
    # Any byte of a valid stream must remain possible at each offset.
    possible = [set(range(256)) for _ in range(u[-1])]
    while True:
        size = sum(map(len,possible))
        for i in (*range(len(rows)),*reversed(range(len(rows)))):
            a,b = u[i],v[i]
            row = [(c,x,y) for c,x,y in rows[i]
                   if all(z in possible[a+j] for j,z in enumerate(x))
                   and all(z in possible[b+j] for j,z in enumerate(y))
                   and all(not b<=a+j<b+len(y) or y[a+j-b]==z for j,z in enumerate(x))]
            assert row
            rows[i] = row
            for j in range(len(row[0][1])):
                possible[a+j] = {x[j] for _,x,_ in row}
            for j in range(len(row[0][2])):
                possible[b+j] = {y[j] for _,_,y in row}
        if sum(map(len,possible))==size:
            return


@cache
def labels(c,y):
    out = {(e,m) for e,m in offers(c,True)[y] if e>0}
    if c in AN:
        out.update((e,2) for e in SET)
        if c in AN[:10]:
            out.update((e,1) for e in SET)
    return out


def price(rows,u,v,core,w,scale,band):
    def value(k,data):
        return sum(w[k+j].get(z,0) for j,z in enumerate(data))

    d = {(0,0):0}
    for i,row in enumerate(rows):
        best = {}
        for c,x,y in row:
            penalty = value(v[i],y)-value(u[i],x)
            choices = [core[i-LEFT][2:]] if LEFT<=i<STOP else labels(c,y)
            for e,m in choices:
                body = 8*len(y) if m==4 else 13 if m in (8,13) else 3
                cost = scale*body+penalty
                if (e,m) not in best or cost<best[e,m]:
                    best[e,m] = cost
        d = {(e,m):cost+min(z+scale*(12*(a!=e)+HEADER[m][band]*((a,h)!=(e,m)))
                            for (a,h),z in d.items()) for (e,m),cost in best.items()}
        if i==LEFT-1:
            # A coherent prefix spells all 366 bytes in Byte mode.
            # Round its adjusted lower bound to a whole number of runs.
            body = 8*LEFT
            opening = 12+HEADER[4][band]
            gap = min(d.values())-scale*body
            runs = (gap+scale*opening-1)//(scale*opening)
            prefix = body+runs*opening
            d = {(0,0):0}
    suffix = (min(d.values())+scale-1)//scale
    return runs,prefix,suffix,prefix+suffix-12


def seed(rows,u,v,core):
    source = json.loads(Path('parallel_seam.json').read_text(encoding='utf8'))
    data = source['cases']['yen']
    assert source['core']['middle']==''.join(c for c,_,_,_ in core)
    assert source['core']['first']==b''.join(y for _,y,_,_ in core).hex()
    segments = ''.join(f"{e} {m} {''.join(r[1].hex() for r in group)}\n"
                       for (e,m),group in groupby(core,key=lambda r:r[2:]))
    assert segments==Path('out/core/segments.txt').read_text()
    text = data['start']+source['core']['middle']+data['end']
    raw = bytes.fromhex(data['left']+source['core']['first']+data['second']+data['right'])
    assert len(text)==len(rows) and len(raw)==u[-1]
    counts = []
    for i,row in enumerate(rows):
        x = raw[u[i]:u[i+1]]
        y = raw[v[i]:v[i+1]]
        assert (text[i],x,y) in row,(i,text[i],x,y)
        counts.append(len({c for c,a,b in row if a==x and b==y}))
    return prod(counts)


def check():
    data = json.loads(Path(__file__).with_name('parallel_shape.json').read_text(encoding='utf8'))
    dx,dy = ([int(k) for k in data[name]] for name in ('old','new'))
    core = [(c,bytes.fromhex(h),e,m) for c,h,e,m in data['core']]
    assert len(dx)==len(dy)==684 and len(core)==49
    u,v = (list(accumulate(lengths,initial=0)) for lengths in (dx,dy))
    assert (u[LEFT],v[LEFT],u[STOP],v[STOP])==(460,366,551,460)
    assert u[-1]==v[-1]==828
    scale = data['scale']
    w = [{int(k):z for k,z in data['weights'].get(str(i),{}).items()} for i in range(u[-1])]
    assert type(scale)==int and scale>0
    assert all(type(z)==int for ws in w for z in ws.values())
    rows = domains(dx,dy,core)
    prune(rows,u,v)
    sizes = sum(map(len,rows[:LEFT])),sum(map(len,rows[LEFT:]))
    assert sizes==(33130,8550)
    print('Remaining prefix and suffix choices',sizes)
    assert dx[0]==2 and set(dy[:LEFT])=={1}
    assert all(m==4 for row in rows[:LEFT] for c,x,y in row for e,m in labels(c,y))
    assert core[0][2:]==(15,13)
    assert not any(w[v[LEFT]:u[LEFT]])
    assert all(ord(c)!=y[0] for c,x,y in rows[0])
    count = seed(rows,u,v,core)
    assert 10**158<count<10**159
    print('Text choices at the yen bytes',count)
    for b,last in enumerate((9,26,28)):
        z = price(rows,u,v,core,w,scale,b)
        print('Band, runs, prefix, suffix, after join',b,*z)
        assert z[-1]>capacity(last,'L')
        if b==2:
            assert z==(89,5776,6650,12414)
            print('Certified excess over 28-L',z[-1]-capacity(last,'L'))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
