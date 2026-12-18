"""Count the strict reductions through n+d=104 from right to left."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from csv import reader
from functools import cache
from hashlib import sha256
from itertools import product
from pathlib import Path

from native_strict_repeats import OUT,strict
from optimize import capacity

START,END = (-1,),(0,)
H,K = 13,8
OPEN = ('”',b'\xa1\xb1')
CLOSE = ('亥',b'\xba\xa5')
DIGEST = 'a3071933622445dcd5a7abd791e486898d180bf37bc88dc8a64db0c3ac043a3f'


def reversed_rules(cover):
    # Index by resulting prefix and emitted suffix. A letter is exactly
    # the pair of the Unicode scalar and its prescribed two bytes.
    wanted = {(q[0],q[j:]) for q in cover for j in range(max(1,len(q)-2),len(q)+1)}
    possible = defaultdict(list)
    pool = {}
    for p,c,r,x,y,(text,e,m,raw) in strict():
        letter = text,raw
        out = (x,y) if y else (x,) if x else ()
        if p==r==0 and out==(c,) and c==ord(text):
            assert pool.setdefault(letter,m)==m
        if (r,out) in wanted:
            possible[r,out].append((p,c,e,m,letter))
    adj = defaultdict(set)
    for q in cover:
        for j in range(max(1,len(q)-2),len(q)+1):
            for p,c,e,m,letter in possible[q[0],q[j:]]:
                if not c and j!=1:
                    continue
                prev = (p,c)+q[1:j] if c else (p,)
                if prev in cover and prev!=END:
                    assert pool[letter]==m
                    adj[q].add((prev,e,m,letter))
    adj[0,177].add((START,15,H,OPEN))
    assert pool[OPEN]==H and {t[1:] for t in adj[END]}=={(26,H,CLOSE)}
    assert len(pool)==13976 and sum(map(len,adj.values()))==610
    return adj,Counter(pool.values())


def shifts(adj):
    @cache
    def has_prefix(q,k,budget):
        # The remaining budget includes any repeat at the join with k.
        if q==START:
            return budget==0
        if budget<=0:
            return False
        return any(has_prefix(u,m,budget-1-(k==m)) for u,e,m,letter in adj[q])

    counts = Counter()
    visited = 0
    for target in (101,103):
        # Keep minimum prices for every (residual, next assignment)
        # compatible with one fixed suffix of Unicode/byte pairs.
        layer = Counter({(target,0,((END,0,0),)):1})
        for n in range(1,target+1):
            if not layer:
                break
            visited += len(layer)
            more = Counter()
            for (rem,k,choices),words in layer.items():
                groups = defaultdict(dict)
                for q,next_e,price in choices:
                    for u,e,m,letter in adj[q]:
                        budget = rem-1-(m==k)
                        if not has_prefix(u,m,budget):
                            continue
                        # No competing endpoints within three positions.
                        # Three prefix cells plus the join cost at most six.
                        if 2<=n<=4:
                            assert letter!=CLOSE
                        if u!=START and budget<=6:
                            assert letter!=OPEN
                        # Charge the rightmost cell of each segment, and
                        # the rightmost cell of each run of assignments.
                        cost = price+13+12*(e!=next_e)+(14+4*(m==H))*((m,e)!=(k,next_e))
                        part = groups[letter,m,budget]
                        part[u,e] = min(part.get((u,e),10**6),cost)
                for (letter,m,budget),part in groups.items():
                    if budget==0:
                        assert set(part)=={(START,15)}
                        counts[target,n,part[START,15]] += words
                    else:
                        options = tuple(sorted((u,e,price) for (u,e),price in part.items()))
                        more[budget,m,options] += words
            layer = more
        assert not layer
    assert visited==449282 and len(counts)==7471
    assert min(y-3*n for t,n,y in counts)==2030
    assert sum(counts.values())==72803745792
    print('Reverse classes',visited,'price bins',len(counts),'distinct shifts',sum(counts.values()))
    return counts


def outside(base):
    # Generate one side outward from a Hanzi contact. A new exterior
    # run pays a declaration even when its mode matches the shift.
    sides = Counter({(0,0,0,0):1})
    stack = list(sides)
    for n,t,p,k in stack:
        for m in (H,K):
            score = t+1+(m==(k or H))
            if score>3:
                continue
            key = n+1,score,p+13+(26+4*(m==H))*(m!=k),m
            if key not in sides:
                stack.append(key)
            sides[key] += sides[n,t,p,k]*base[m]
    joined = Counter()
    for ((a,u,p,k),x),((b,v,r,m),y) in product(sides.items(),repeat=2):
        if u+v<=3:
            joined[a+b,u+v,p+r,1-(k==K)-(m==K)] += x*y
    return joined


def all_pairs(hist,base):
    ext = outside(base)
    answers,by_pair = Counter(),Counter()
    for (t,n,y),value in hist.items():
        for (extra,z,p,delta),multiplier in ext.items():
            if t+z>104:
                continue
            size = n+extra
            d = t+z-size
            runs = size-d
            assert (runs+delta)%2==0
            hanzi = (runs+delta)//2
            aligned = 13*size+30*hanzi+26*(runs-hanzi)
            bits = y+p
            assert bits-3*size>capacity(9,'L') and aligned<=capacity(25,'H')
            if bits>=aligned:
                continue
            wins = []
            for e in 'LMQH':
                v = next(i for i in range(10,26) if aligned<=capacity(i,e))
                u = next(i for i in range(10,v+1) if bits<=capacity(i,e))
                if u<v:
                    assert u==v-1
                    answers[e,t+z,size,d,delta,v,aligned,bits] += multiplier*value
                    wins.append(e)
            if wins:
                by_pair[tuple(wins)] += multiplier*value
    assert all(len(levels)==1 for levels in by_pair)
    assert sum(by_pair.values())==sum(answers.values())==1801702146
    print('Disjoint winners',*(f'{e} {by_pair[e,]}' for e in 'LMQH'))
    return answers


def verify(folder):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    data = (folder/'native-strict-levels.txt').read_bytes()
    assert sha256(data).hexdigest()==DIGEST
    cover = {tuple(map(int,line.split())) for line in data.splitlines()}
    assert len(cover)==231
    adj,base = reversed_rules(cover)
    totals = all_pairs(shifts(adj),base)
    with (folder/'native-strict-levels.csv').open(encoding='ascii') as f:
        csv = reader(f)
        next(csv)
        reported = [(row[0],*map(int,row[1:])) for row in csv]
    assert len(totals)==26
    assert sorted(reported)==[(*k,v) for k,v in sorted(totals.items())]
    print('Matched',len(totals),'rows and',sum(totals.values()),'distinct winning inputs')


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--folder',type=Path,default=OUT)
    verify(**vars(parser.parse_args()))
