"""Replay a shared character-count lower bound and its minimum L1 weight proof.

The graph has only two coordinates, raw bytes consumed and C++ scalars
emitted. JS output is tested locally and contributes an additive charge.
No linear programming or floating-point computation is used in the proof.
"""
from collections import Counter, defaultdict
from functools import cache
import json
from pathlib import Path

from optimize import capacity
from parallel_full import (FEE, HEADER, INF, ZERO, add, eci_blocks,
                           live_scalar_graph, segment_choices, segments)
from parallel_nine import example, TARGETS as NINE
from parallel_ten import TARGETS as TEN
from parallel_low import TARGETS as LOW
from parallel_reverse import prefix

FILES = {'low':LOW, 'ten':TEN, 'nine':NINE}
START = (0,0)


def projected(blocks,raw,n):
    """Price each declared interval by C++ alone after ruling out implicit mode."""
    @cache
    def cost(word):
        row = [ZERO]+[INF]*len(word)
        for a in range(len(word)):
            for b in range(a+1,len(word)+1):
                for m,_,payload in segment_choices(0,word[a:b],None):
                    v = add(add(row[a],HEADER[m]),(payload,)*3)
                    row[b] = tuple(map(min,row[b],v))
        return add(FEE,row[-1])

    dp = {START:ZERO}
    for i,row in enumerate(blocks):
        for p,options in row.items():
            if (i,p) not in dp:
                continue
            for j,_,k in options:
                v = add(dp[i,p],cost(raw[i:j]))
                dp[j,k] = tuple(map(min,dp.get((j,k),INF),v))
    return dp[len(raw),n]


def graph(text,raw,blocks):
    answers = segments(raw,blocks)

    @cache
    def local(e,word):
        # Retain a JS string if it appears anywhere in the target. It need
        # not touch the occurrence chosen for the preceding declaration.
        row = [{} for _ in range(len(word)+1)]
        row[0][''] = 12
        for a,starts in enumerate(row[:-1]):
            if not starts:
                continue
            for b in range(a+1,len(word)+1):
                for m,out,payload in segment_choices(e,word[a:b],answers):
                    delta = HEADER[m][2]+payload
                    for before,base in starts.items():
                        s = before+out
                        if s in text:
                            row[b][s] = min(row[b].get(s,INF[2]),base+delta)
        return row[-1]

    # A canonical order makes a witness a list of integer edge indices.
    bids = {}
    for i,row in enumerate(blocks):
        for p,options in row.items():
            for j,e,k in options:
                for s,cost in local(e,raw[i:j]).items():
                    key = i,j,p,k,s
                    bids[key] = min(bids.get(key,INF[2]),cost)
    result = []
    for (i,j,p,k,s),cost in sorted(bids.items()):
        diff = Counter(s)
        diff.subtract(text[p:k])
        result.append(((i,p),(j,k),cost,{c:n for c,n in diff.items() if n}))
    return result


def minimum(edges,finish,weights):
    dp = {START:0}
    for a,b,cost,diff in edges:
        if a in dp:
            extra = sum(weights.get(c,0)*n for c,n in diff.items())
            dp[b] = min(dp.get(b,INF[2]),dp[a]+cost+extra)
    return dp[finish]


def follow(edges,finish,path):
    v = START
    total = 0
    diff = Counter()
    for i in path:
        assert type(i) is int and 0<=i<len(edges)
        a,b,cost,x = edges[i]
        assert a==v
        total += cost
        diff.update(x)
        v = b
    assert v==finish
    return total,diff


def verify(extended=False,merged=False):
    families = dict(FILES)
    if extended or merged:
        from parallel_eleven import TARGETS
        families['eleven'] = TARGETS
        from parallel_limit import TARGETS as LIMIT
        families['limit'] = LIMIT
        filename = 'parallel_extended.json'
        expected = (31,184,42,27,5520,30)
        if merged:
            from parallel_seed import TARGETS as SEED
            families['seed'] = SEED
            filename = 'parallel_merged.json'
            expected = (32,191,50,30,84231,441)
    else:
        filename = 'parallel_counts.json'
        expected = (30,174,25,25,2958,17)
    cert = json.loads(Path(__file__).with_name(filename).read_text(encoding='utf8'))
    weights = cert['weights']
    assert all(len(c)==1 and type(w) is int for c,w in weights.items())
    if merged:
        old = json.loads(Path(__file__).with_name('parallel_extended.json').read_text())['weights']
        assert weights=={**old,chr(0x435):-7}
    norm = sum(map(abs,weights.values()))
    assert (len(weights),norm)==expected[:2]
    cuts = defaultdict(list)
    for witness in cert['paths']:
        cuts[witness['case']].append(witness)
    pressure = Counter()
    deficit = count = 0
    for family,table in families.items():
        for label,(_,_,_,_,goal) in table.items():
            name = family+'/'+label
            text,raw = example(label,'parallel_'+family+'.json')
            prefix(text,raw)
            blocks = eci_blocks(text,raw,live_scalar_graph(text,raw))
            small,medium,wide = projected(blocks,raw,len(text))
            assert small>capacity(9,'L') and medium>capacity(26,'L')
            if family=='low' and label in ('tree','flex','repair'):
                assert wide=={'tree':13063,'flex':13082,'repair':13106}[label]
                assert wide>capacity(29,'L')
            edges = graph(text,raw,blocks)
            finish = len(raw),len(text)
            unweighted = minimum(edges,finish,{})
            weighted = minimum(edges,finish,weights)
            assert wide<=unweighted<weighted==goal
            print(name,'C++ only',wide,'local JS',unweighted,
                  'weighted',weighted,'edges',len(edges),flush=True)
            count += 1
            for witness in cuts.pop(name,[]):
                scale = witness['multiplier']
                assert type(scale) is int and scale>0
                cost,diff = follow(edges,finish,witness['edges'])
                assert cost+sum(weights.get(c,0)*n for c,n in diff.items())==goal
                deficit += scale*(goal-cost)
                for c,n in diff.items():
                    pressure[c] += scale*n
    assert not cuts and (count,len(cert['paths']))==expected[2:4]
    bound = max(map(abs,pressure.values()))
    assert (deficit,bound)==expected[4:]
    assert bound*norm==deficit
    print(f'All {count} exact wide prices. Total absolute weight',norm)
    print(len(cert['paths']),'paths give',deficit,'<=',bound,'times any successful L1 norm')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    from argparse import ArgumentParser
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--extended',action='store_true',help='Include the 29-L cases')
    parser.add_argument('--merged',action='store_true',help='Verify all 50 fixed examples and the sharper norm')
    args = parser.parse_args()
    verify(args.extended,args.merged)
