"""Reversible character mappings for the private paired-reader QR experiments."""
from functools import cache
from unicodedata import category

SINGLE = {i+2:f'iso8859_{i}' for i in range(2,17) if i!=12}
SINGLE.update({21:'cp1250',22:'cp1251',23:'cp1252',24:'cp1256'})
CODECS = {3:'latin1',**SINGLE,20:'shift_jis',26:'utf8',28:'big5',29:'gb2312'}
CYCLES = {4,6,12,15,18}
BIG5_EXCLUDED = {0xa246,0xa247,0xa244,0xa145,0xa1c2,0xa1e3,0xa1f3,0xa1f2,0xa241,0xa242,0xa14e,
                 0xa1c5,0xa15a,0xa1c3}


def clean(c):
    return category(c) not in ('Cc','Co','Cs')


def decode1(x,codec):
    try:
        c = x.decode(codec)
        if len(c)==1 and clean(c) and c.encode(codec)==x:
            return c
    except UnicodeError:
        pass


def hanzi_tables():
    plain,strict,shared = {},{},{}
    for hi in (*range(0xa1,0xa5),*range(0xb0,0xfb)):
        for lo in range(0xa1,0xff):
            x = bytes((hi,lo))
            c = decode1(x,'gb18030')
            if c is None:
                continue
            plain[c] = x
            if c==decode1(x,'gb2312'):
                strict[c] = x
            if c==decode1(x,'euc_kr'):
                shared[c] = x
    assert (len(plain),len(strict),len(shared))==(7117,7104,114)
    assert shared.keys()-strict.keys()=={'·'}
    return plain,strict,shared


PLAIN,HANZI,SHARED = hanzi_tables()
shared_hanzi = SHARED.get
hanzi = HANZI.get


def singles():
    out = {}
    for e,codec in ((3,'latin1'),*SINGLE.items()):
        for b in range(256):
            x = bytes([b])
            c = decode1(x,codec)
            if c is not None:
                out.setdefault(c,{})[e] = x
    return out


ONE = singles()


def reversible(c):
    try:
        x = c.encode('shift_jis')
        if x.decode('shift_jis')==x.decode('cp932')==c and c!='＼':
            return x
    except UnicodeError:
        pass


def unit(e,c):
    if ord(c)<128:
        return c.encode()
    try:
        codec = CODECS[e]
        x = c.encode(codec)
        if len(x)!=2 or x.decode(codec)!=c:
            return
    except UnicodeError:
        return
    code = int.from_bytes(x,'big')
    if e==28 and (0xc6a1<=code<=0xc7fc or code in BIG5_EXCLUDED):
        return
    if e==29 and code in (0xa1a4,0xa1aa):
        return
    return x


@cache
def units(c):
    result = {26:c.encode(),**ONE.get(c,{})}
    if x:=reversible(c):
        result[20] = x
    for e in (28,29):
        if x:=unit(e,c):
            result[e] = x
    return result


def alphabet():
    for i in range(65536):
        c = chr(i)
        if not clean(c):
            continue
        data = units(c)
        if len(data)>1 or c in PLAIN:
            yield c,set(data.values())


def masks(old):
    return {(c,x):sum(1<<e for e,y in units(c).items() if x==y) for c,row in old.items() for x in row}


def pages(old):
    data = {e:{} for e in (3,*SINGLE)}
    for c,d in ONE.items():
        for e,x in d.items():
            data[e][x[0]] = old[c]
    return data


def reduced_heights(data):
    cycles = {}
    for e,d in data.items():
        graph = {x:{w[0] for w in words if len(w)==1 and x!=w[0]} for x,words in d.items()}
        for x in graph:
            for neighbours in graph.values():
                if x in neighbours:
                    neighbours.update(graph[x])
        marks = {x for x in graph if x in graph[x]}
        if marks:
            cycles[e] = marks
    print('Cyclic pages',sorted((e,len(v)) for e,v in cycles.items()))
    assert cycles.keys()==CYCLES
    return cycles
