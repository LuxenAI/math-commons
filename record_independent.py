"""Count Unicode strings permitting the 39-H to 20-H drop using mask and UTF parser DPs."""
from collections import Counter,defaultdict
from hashlib import sha256
from math import comb
from pathlib import Path
from csv import writer

from mappings import clean,units,PLAIN
from optimize import capacity,HEADER,pack
from utf8_floor import byte_limit

RAW = 382
MIN = 1140
MAX = 3*RAW
STATES = (-1,0,1,2,3)


def budgets():
    hits = []
    for e in 'LMQH':
        for old in range(20,41):
            for new in range(1,old-18):
                if 3*byte_limit(new,e)>byte_limit(old-1,e):
                    hits.append((e,old,new))
    assert hits==[('H',39,20)]
    assert byte_limit(38,'H')==MIN-1 and byte_limit(20,'H')==RAW
    assert byte_limit(39,'H')>=MAX and 3*byte_limit(19,'H')<MIN
    assert capacity(20,'H')==3080 and capacity(38,'H')==9136
    # No Byte means at least 10 bits per 3 UTF-8 bytes.
    assert (10*MIN+2)//3>3080
    # Pay Byte header, charge every scalar 8/3 per UTF-8 byte.
    # At most one extra segment or ECI may fit.
    slack = capacity(20,'H')-HEADER[4][1]-8*MIN//3
    assert slack==20 and 2*12>slack
    # Inventory all prices for a second segment with unmarked Byte.
    # Non-ASCII Byte data must be SJIS, the other unmarked assignments
    # carry at most two UTF-8 bytes per Byte byte.
    inventory = []
    for mode in [1,2,4,8,13]:
        if mode==4:
            inventory.append((mode,380,0,MIN))
            continue
        price,r = HEADER[mode][1],0
        native = mode in (8,13)
        for extra in range(1,MAX+1):
            z,r = pack(mode,r,1)
            price += z
            remaining = (3080-20-price)//8
            if remaining<=0:
                break
            lo,hi = (2*extra,3*extra) if native else (extra,extra)
            for u in range(max(lo,MIN-3*remaining),hi+1):
                # Any SJIS Byte deficit lies in {0,2,3,4,...}.
                for byte_len in range((MIN-u+2)//3,remaining+1):
                    for d in range(3*byte_len+u-MIN+1):
                        if d==1:
                            continue
                        inventory.append((mode,byte_len,extra,3*byte_len-d+u))
    assert sorted(inventory)==sorted([(4,380,0,1140),(8,379,1,1140),
                                    (1,380,1,1141),(1,379,3,1140),(1,378,6,1140)]),inventory
    assert 20+378*24+18+20==9130<=9136
    assert 20+8*MIN>9136 and 18+10>=3*8
    print('Extra modes (mode, Byte length, extra scalars, U)',inventory)


def alphabet():
    singles = defaultdict(dict)
    sjis = {}
    for n in range(65536):
        c = chr(n)
        if not clean(c) or c in '\ufeff\ufffd':
            continue
        codes = units(c)
        u = len(c.encode())
        assert all(len(x)<=u for x in codes.values())
        assert c.encode()!=PLAIN.get(c)
        if 20 in codes:
            sjis[c] = codes[20]
            assert len(sjis[c])==1 or sjis[c]!=c.encode()
        for e,x in codes.items():
            if len(x)==1:
                singles[e][c] = u
    # Supplementary characters have only the UTF-8 spelling in the model.
    eligible = {e for e,words in singles.items() if 3 in words.values()}
    masks = Counter()
    for e in eligible:
        for c in singles[e]:
            masks[c] |= 1<<e
    options = defaultdict(Counter)
    for c,m in masks.items():
        options[len(c.encode())][m] += 1
    every = sum(1<<e for e in eligible)
    assert options[1]=={every:95}
    assert all(masks[c]==1<<20 for c,x in sjis.items() if len(x)==1 and not c.isascii())
    assert Counter((len(x),len(c.encode())) for c,x in sjis.items())=={(1,1):95,(1,3):63,(2,2):122,(2,3):6750}
    print('One-byte pages with 3-byte UTF-8 words',sorted(eligible))
    print('Number of membership masks by UTF-8 width',sorted((u,len(d)) for u,d in options.items()))
    return every,options,sjis


def advance(row,letters):
    nxt = Counter()
    for old,count in row.items():
        for mask,weight in letters.items():
            if old&mask:
                nxt[old&mask] += count*weight
    return nxt


def declared(every,options):
    # Process a canonical order of widths then multiply by the number
    # of permutations. Intersection of availability masks is commutative.
    powers = [{every:1}]
    for i in range(381):
        powers.append(advance(powers[-1],options[3]))
    result = Counter()
    for n in (380,381):
        for a in range(2):
            for b in range(4):
                u = 3*n-2*a-b
                if u<MIN:
                    continue
                row = powers[n-a-b]
                for _ in range(b):
                    row = advance(row,options[2])
                result[n,u] += sum(row.values())*95**a*comb(n,a)*comb(n-a,b)
    # One double-byte word is possible only in Shift JIS. It must have
    # width three, accompanied by 379 halfwidth words unique to ECI 20.
    result[380,1140] += 380*6750*63**379
    return result


def utf(state,x):
    for b in x:
        if state==-1:
            return -1
        if state:
            if b<128:
                return -1
            state -= 1
        elif b<128:
            pass
        elif b>>5==6:
            state = 1
        elif b>>4==14:
            state = 2
        elif b>>3==30:
            state = 3
        else:
            return -1
    return state


def implicit(sjis):
    # 382-byte strings with U>=1140 have at least 378 halfwidth
    # characters and at most three others. Every one has a KKK run.
    # The only rejection is completion of the loose UTF guess.
    transitions = Counter()
    for c,x in sjis.items():
        for state in STATES:
            transitions[state,len(x),3*len(x)-len(c.encode()),utf(state,x)] += 1
    options = defaultdict(list)
    for (p,l,d,q),multiplicity in transitions.items():
        options[p].append((l,d,q,multiplicity))
    dps = [Counter() for _ in range(RAW+1)]
    dps[0][0,0,0] = 1
    for i,row in enumerate(dps[:-1]):
        for (n,d,p),count in row.items():
            for length,delta,q,weight in options[p]:
                if i+length<=RAW and d+delta<=MAX-MIN:
                    dps[i+length][n+1,d+delta,q] += count*weight
    accepted,rejected = Counter(),Counter()
    for (n,d,p),count in dps[RAW].items():
        dest = rejected if p==0 else accepted
        dest[n,MAX-d] += count
    # Check totals without a reader guess using the multinomial theorem.
    whole = Counter()
    for a in range(4):
        for b in range(2):
            for c in range(3):
                u = MAX-2*a-4*b-3*c
                if u<MIN:
                    continue
                n = RAW-b-c
                k = n-a-b-c
                ways = comb(n,a)*comb(n-a,b)*comb(n-a-b,c)
                whole[n,u] += ways*95**a*122**b*6750**c*63**k
    assert accepted+rejected==whole
    assert rejected[382,1146]==(32*63)**191
    return accepted,rejected


def verify(output=None):
    budgets()
    every,options,sjis = alphabet()
    explicit = declared(every,options)
    implicit_only,excluded = implicit(sjis)
    keys = sorted(explicit.keys()|implicit_only.keys())
    assert keys==[(380,1140),*((381,u) for u in range(1140,1144)),*((382,u) for u in range(1140,1147,2))],keys
    rows = []
    for key in keys:
        default = explicit[key]+implicit_only[key]
        row = *key,default,explicit[key],implicit_only[key],excluded[key]
        rows.append(row)
        print(*key,'digits and last 16 digits',[(len(str(n)),str(n)[-16:]) for n in row[2:]])
    for i,label in enumerate(('default','declared','implicit_only','bad_utf'),2):
        total = sum(row[i] for row in rows)
        print(label,'total',total)
        print(label,'column SHA256 (decimal, newline after each row)',
              sha256(''.join(str(row[i])+'\n' for row in rows).encode()).hexdigest())
    if output:
        with Path(output).open('w') as f:
            w = writer(f)
            w.writerow(['N','U','default','declared','implicit_only','bad_utf'])
            w.writerows(rows)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    from sys import argv
    verify(argv[1] if len(argv)>1 else None)
