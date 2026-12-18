"""Count essential non-Byte declarations. See BLOCK_FLOOR.md."""
import codecs
from functools import cache

from joint_floor import whole
from mappings import alphabet, clean, units
from optimize import AN
from paired import js_options
from projection import SET


START = {(21,'ˇ','¦'),(9,'‘','®'),(15,'”','±')}
END = set('豈姣')


def valid(t):
    return all(c!='\ufffd' and clean(c) for c in t)


@cache
def native(c):
    return tuple((m,x) for m,x in js_options(c)[1] if m in (8,13))


def catalogue():
    return [(c,m,x) for c,_ in alphabet() for m,x in native(c)]


def boundaries(words):
    assert len(words)==13989
    one = {(e,b):whole(e,bytes([b])) for e in SET for b in range(256)}
    seeds = set()
    for c,m,x in words:
        for e in SET:
            assert one[e,x[1]]!=c
            if one[e,x[0]]==c:
                assert m==13 and len(whole(e,x))==2
                seeds.add((e,c,one[e,x[1]]))
    assert seeds==START
    print('Native options',len(words),'reverse seeds 0, first seeds',sorted(seeds))

    # A final one-byte JS word on 20 could finish a shifted pair.
    # It cannot be the same character as that pair.
    end20 = {x[0]:c for c,_ in alphabet() if (x:=units(c).get(20)) and len(x)==1}
    for b,c in end20.items():
        for a in range(128,256):
            assert whole(20,bytes((a,b)))!=c

    # A last mismatch requires a strictly longer C++ scalar with
    # exactly the JS word as suffix. Work backwards from that match.
    last = [(c,m,x) for c,m,x in words if len(c.encode())==3 and c.encode().endswith(x)]
    assert last==[('亥',13,bytes.fromhex('baa5'))]
    before = [(c,m,x) for c,m,x in words if x[1]==0xe4 and c.encode()[-1]==x[0]]
    assert before==[('比',8,bytes.fromhex('94e4'))]
    third = {(c,m) for c,m,x in words if x==bytes.fromhex('e6af')}
    assert third=={('豈',8),('姣',13)}
    assert whole(26,bytes.fromhex('e6af94e4baa5'))=='比亥'
    print('Last three native words',sorted(third),'then 比 亥')


def sjis_leads():
    # A pending lead is possible only with some valid continuation.
    return {a for a in range(128,256) if any(
        len(d:=whole(20,bytes((a,b))))==1 and valid(d) for b in range(256))}


def starters(s):
    return {c for c in s for _,(a,b) in native(c)
            if 0xc2<=a<=0xf4 and 0x80<=b<=0xbf}


def direct(s,e,leads,kanji=False):
    """Closure within a single assignment, checked to keep raw boundaries."""
    f = set(s)
    pending = list(f)
    while pending:
        c = pending.pop()
        if e==25:
            assert c not in AN
        for m,x in native(c):
            if kanji and m!=8:
                continue
            if e==20:
                a,b = x
                assert not (valid(whole(e,x[:1])) and b in leads)
            if e==26:
                assert c not in starters({c})
            y = whole(e,x)
            if valid(y):
                for d in y:
                    if d not in f:
                        pending.append(d)
                        f.add(d)
    return f


def step(p,x):
    # Inside a 26 block only native words can be unaligned. In a
    # successful stream their outputs contain no supplementary scalar.
    data = p+x
    if any(b>=0xf0 for b in data):
        return None
    try:
        t,n = codecs.utf_8_decode(data,'strict',False)
    except UnicodeError:
        return None
    if not valid(t):
        return None
    return t,data[n:]


def final26(s,words):
    # When the completed lead is zero and an unfinished UTF-8 prefix
    # remains, the next C++ character must be the present JS character.
    extras = {}
    for c,m,x in words:
        for size in range(1,len(c.encode())):
            p = c.encode()[:size]
            row = step(p,x)
            if row and row[0].startswith(c):
                extras.setdefault(p,set()).add(row)
    f = set(s)
    prefixes = {b''}
    while True:
        count = len(f)+len(prefixes)
        for p in list(prefixes):
            out = set(extras.get(p,()))
            for c in f:
                for _,x in native(c):
                    row = step(p,x)
                    if row:
                        out.add(row)
            for t,next_p in out:
                f.update(t)
                prefixes.add(next_p)
        if count==len(f)+len(prefixes):
            break
    print('UTF-8 closure',len(f),'characters',len(prefixes),'prefixes, ends',sorted(END&f))
    assert not (END&f)
    return f,prefixes


def verify():
    words = catalogue()
    boundaries(words)
    leads = sjis_leads()
    for e,c,d in sorted(START):
        f = direct({d},e,leads)
        if e!=15:
            assert f=={d} and not native(d) and d not in AN
    first = direct({'±'},15,leads)
    assert first==set('±Ą”')
    second = set().union(*(direct(first,e,leads) for e in SET))
    active = {e:direct(second,e,leads) for e in SET}
    print('First',sorted(first),'second',len(second),'UTF-8 starters',sorted(starters(second)))
    assert len(second)==57 and not starters(second)
    assert {e:starters(f) for e,f in active.items() if starters(f)}=={25:set('膜臧')}
    print('Third on 25',len(active[25]),'UTF-8 starters',sorted(starters(active[25])))
    final26(active[25],words)

    k = set(first)
    while True:
        f = set().union(*(direct(k,e,leads,kanji=True) for e in SET))
        if k==f:
            break
        k = f
    print('Kanji closure',sorted(k))
    assert len(k)==10 and not starters(k) and not k.intersection(AN)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
