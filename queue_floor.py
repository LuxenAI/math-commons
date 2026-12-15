"""Fourteen essential declarations for a scalar offset. See QUEUE_FLOOR.md."""
from collections import defaultdict
from functools import cache
from itertools import product

from block_floor import (AN, END, SET, boundaries, catalogue, native, sjis_leads,
                         starters, step, units, valid, whole)
from count_floor import A, B, charges
from mappings import alphabet
from optimize import HEADER


SINGLE = SET-{20,25,26,28,29,30}
SURVIVE = (1,10,36,130,480,1914,8368,38567,172683)


@cache
def inactive(c):
    return not native(c) and c not in AN


@cache
def leads():
    return sjis_leads()


def audit(words):
    boundaries(words)
    assert not {x for c,m,x in words}&{c.encode()[-2:] for c in END}
    assert not any(0 in x for c,m,x in words)
    for c in AN:
        assert 0<ord(c)<128
        assert all(whole(e,c.encode())==c for e in SET-{25})
    for e in SINGLE:
        page = {whole(e,bytes([a])) for a in range(256)}
        assert not starters(page) and not page&set('蠕寰宠')
    labels = 0
    for c,_ in alphabet():
        for e,x in units(c).items():
            labels+=1
            assert 0 not in x and whole(e,x)==c and e!=25
            if e==20:
                assert len(x)==1 or (8,x) in native(c)
            if e==26:
                assert x==c.encode()
    assert labels==49510
    for a in range(128,256):
        d = whole(20,bytes([a]))
        if valid(d):
            assert inactive(d) and units(d).get(20)==bytes([a])
    for c,m,x in words:
        assert len(x)==2 and x[0]>=128 and not c.isascii()
        for e in (28,29,30):
            assert not valid(whole(e,x[:1]))
            assert not valid(y:=whole(e,x)) or len(y)==1
            assert x[1]>=64  # not a digit after a GB18030 lead
    print('Audited Byte labels',labels,'Shift JIS leads',len(leads()))


def reverse(words,targets):
    """Single-character preimages under a block other than 26."""
    prev = defaultdict(set)
    for e in (20,25,28,29,30):
        for c,m,x in words:
            y = whole(e,x)
            if valid(y) and len(y)==1:
                prev[e,y].add(c)
            if e==20 and valid(whole(20,x[:1])) and x[1] in leads():
                d = whole(20,x[::-1])
                if valid(d) and len(d)==1:
                    prev[e,d].add(c)
    result = set(targets)
    for e in (20,25,28,29,30):
        seen = set(targets)
        todo = list(seen)
        while todo:
            c = todo.pop()
            if e==25:
                assert not all(chr(b) in AN for b in c.encode('utf-16-be'))
            for d in prev[e,c]-seen:
                todo.append(d)
                seen.add(d)
        result.update(seen)
    return result


@cache
def decode(e,p,x):
    if e==26:
        return step(p,x)
    data = p+x
    if e==25:
        if len(data)==1:
            return '',data
        d = chr(int.from_bytes(data[:2],'big'))
        if valid(d):
            return d,data[2:]
        return
    d = whole(e,data)
    if valid(d):
        return d,b''
    if e==20 and x[-1] in leads():
        d = whole(e,data[:-1])
        if valid(d):
            return d,x[-1:]


@cache
def empty_steps():
    # A zero completed lead with a pending prefix requires an immediate
    # first output equal to the current JS scalar.
    result = defaultdict(set)
    for c,m,x in catalogue()+[(c,2,c.encode()) for c in AN]:
        for e,data in ((25,c.encode('utf-16-be')),(26,c.encode())):
            for n in range(1,len(data)):
                p = data[:n]
                row = decode(e,p,x)
                if row and row[0].startswith(c) and not any(map(inactive,row[0][1:])):
                    result[e,p].add((row[0][1:],row[1]))
    return result


@cache
def transitions(c,e,p):
    if not c:
        assert p and e in (25,26)
        return empty_steps()[e,p]
    out = set()
    words = {x for m,x in native(c)}
    if c in AN:
        words.add(c.encode())
    if e==20 and (u:=units(c).get(20)):
        words.add(u)
    if not p and units(c).get(e):
        out.add((c,b''))
    for x in words:
        row = decode(e,p,x)
        if row:
            d,t = row
            change = sum(map(inactive,d))-inactive(c)
            if e==20:
                change+=int(bool(p))-int(bool(t))
            assert change>=0
            if not change:
                out.add((d,t))
    return out


@cache
def starts(c):
    return [(e,d,t) for e in SET for d,t in transitions(c,e,b'') if d!=c or t]


def canon(q):
    return min(q[i:]+q[:i] for i in range(len(q)))


def reverse26(words,targets):
    # Read the final complete native words backwards from an aligned end.
    pairs = defaultdict(set)
    for c,m,x in words:
        pairs[x].add(c)
    tails = {(c,d) for c in targets for d in pairs[c.encode()[-2:]]}
    assert tails=={('漯','集'),('蓿','徳')}
    middle = {(c,d,f) for c,d in tails
              for f in pairs[d.encode()[-1:]+c.encode()[:-2]]}
    assert middle=={('蓿','徳','宠')}
    assert pairs['徳'.encode()[:-1]]==set('蠕寰')
    assert all(not pairs[c.encode()[-2:]] for c in '蠕寰宠')
    return {canon('蠕宠'),canon('寰宠')}


def symbolic_tail():
    # One exceptional growing queue after eight blocks.
    assert transitions('·',15,b'')-{('·',b'')}=={('”¤',b'')}
    chars = set('”¤±×')
    for c in chars:
        assert transitions(c,15,b'')-{(c,b'')}==({('”±',b'')} if c=='”' else set())
    assert not starters(chars)
    for e in SET-{26}:
        seen = set(chars)
        todo = list(seen)
        while todo:
            c = todo.pop()
            assert c not in AN
            for d,p in transitions(c,e,b''):
                if p:
                    assert e==20 and c=='¤' and (d,p)==('｡',b'\xe8')
                    assert all(not transitions(a,20,p) for a in chars-{'¤'})
                if e==20 and not p:
                    assert d==c
                for a in set(d)-seen if not p else ():
                    todo.append(a)
                    seen.add(a)
        assert not starters(seen)
        if e==20:
            assert seen==chars
    print('Symbolic tail on 15 cannot supply a UTF-8 starter in one more block')


def advance(queues,n):
    """Add one block, allowing arbitrary rotations between blocks."""
    result = set(queues)
    banks = defaultdict(set)
    for q in queues:
        for i,c in enumerate(q):
            for e,d,p in starts(c):
                if n==8 and e==15 and q=='·×':
                    continue  # separate unbounded case
                if n==9 and e in SINGLE and len(q)>=4 and not starters(q):
                    continue  # cannot reach a target in the remaining blocks
                if n==10 and (e in SINGLE or (e!=26 and len(q)>4)):
                    continue  # cannot get down to a target of length at most two
                banks[e].add((q[i+1:]+q[:i]+d,p))
    for e,seen in banks.items():
        todo = list(seen)
        while todo:
            q,p = todo.pop()
            if not p:
                assert q
                result.add(canon(q))
            if n==9 and e in SINGLE and len(q)>=4 and not starters(q):
                continue  # all future changes in this block exceed four
            for d,t in transitions(q[:1],e,p):
                state = (q[1:]+d,t)
                if state not in seen:
                    seen.add(state)
                    todo.append(state)
    return result


def prices():
    for i,j in product(range(3),repeat=2):
        _,m = charges(i,j)
        assert min(m[1],m[2])>=m[8] and m[13]>m[8]
        # At least 14 declarations, 3 H segments and another 12
        # essential data segments including the final Kanji.
        extra = 14*12*B[i]+3*m[13]+12*m[8]
        h = HEADER[13][j]
        k = HEADER[8][j]
        cheapest = min(k+13,HEADER[1][j]+7,HEADER[2][j]+11)
        floor = 14*12+2*(h+13)+11*cheapest+h+k+39
        print('Widths',i,j,'Y at least',floor,'and',B[i],'Y >=',A,'X +',extra)


def verify():
    words = catalogue()
    audit(words)
    two = reverse(words,END)
    three = reverse(words,two)
    assert two==set('豈姣粂崖漯蓿')
    assert three==two|set('考蕉邯驼')
    print('Singleton targets',sorted(two),sorted(three))
    three.update(reverse26(words,two))
    print('Additional targets',sorted(q for q in three if len(q)==2))
    symbolic_tail()
    queues = {'±'}
    for n,expected in enumerate(SURVIVE,1):
        if n>1:
            queues = advance(queues,n)
        assert not queues&three and len(queues)==expected
        print('Blocks',n,'queues',len(queues),'maximum length',max(map(len,queues)))
    extra = advance(queues,10)
    assert not extra&three and len(extra)==314788
    print('Tenth block',len(extra),'queues with no three-block finish')
    prices()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()

