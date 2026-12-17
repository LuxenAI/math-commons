"""Check the 102 lead-three length optima by reading cells from right to left."""
from collections import defaultdict
from csv import DictReader
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory

from native_limit import ROOT,pages,table
from optimize import capacity

OUT = ROOT/'out'


def backward():
    # A reverse edge removes the output suffix, restores the consumed
    # scalar on the left and restores the old UTF-8 prefix.
    states = set(map(int,(ROOT/'native_length_states.txt').read_text().split()))
    assert len(states)==5826 and {0,177}<=states
    by_output = defaultdict(set)
    ordinary,opening = set(),set()
    for p,c,r,t,e,m,w in table():
        choices = pages(m,w)
        forced = choices[0] if len(choices)==1 else 0
        by_output[r,t].add((p,c,e,m,forced))
        if not (p or r) and c and t&65535==c:
            if t==c:
                ordinary.add((0,e,m,forced))
            else:
                opening.add((t>>16,e,m,forced))
    assert opening=={(177,15,13,0)} and len(ordinary)==5
    arcs = defaultdict(set)
    for v in states:
        q,prefix = v&((1<<48)-1),v>>48
        n = (q.bit_length()+15)//16
        for remaining in range(max(0,n-2),min(n,2)+1):
            suffix,tail = divmod(q,1<<(16*remaining))
            for p,c,e,m,forced in by_output[prefix,suffix]:
                if c==0 and tail:
                    continue
                u = (p<<48)|(tail<<16)|c
                if u and u in states:
                    arcs[v].add((u,e,m,forced))
    arcs[177].add((0,15,13,0))
    arcs[0].update(ordinary)
    return {v:sorted(adj) for v,adj in arcs.items()}


def network(arcs,i,j):
    # The forced aligned page is zero on an all-ambiguous Hanzi run.
    # Any nonzero residual forces a shift before the reverse walk ends.
    states = [(0,0,0,0,False)]
    ids = {states[0]:0}
    edges,ends = [],[]
    for idx,(v,page,mode,prior,shift) in enumerate(states):
        if shift and not v:
            ends.append(idx)
        for u,e,m,forced in arcs.get(v,()):
            split = mode!=m or bool(forced and prior and forced!=prior)
            aligned = forced if forced or split else prior
            k = (u,e,m,aligned,shift or bool(u))
            if k not in ids:
                ids[k] = len(states)
                states.append(k)
            header = (16 if m==13 else 12)
            x = 13+(12+header+2*i)*split
            y = 13+12*(page!=e)+(header+2*j)*((page,mode)!=(e,m))
            edges.append((idx,ids[k],x,y))
    return len(states),ends,edges


def targets(name):
    rows = {}
    with (OUT/name).open(encoding='ascii') as handle:
        for row in DictReader(handle):
            e = row['level']
            v,u = (int(row[k]) for k in ('aligned_version','minimum_version'))
            assert v>=u and 1<=u<=v<=40
            if v>u:
                assert (e,v,u) not in rows and u>=10
                rows[e,v,u] = row
    assert len(rows)==102
    return rows


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    rows = targets('native-open-length.csv')
    references = targets('native-prices.csv')
    assert rows.keys()==references.keys()
    assert all(row['earlier_cells']==references[k]['input_cells'] for k,row in rows.items())
    arcs = backward()
    total = direct = joint = gaps = 0
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'audit'
        run(['g++','-std=c++17','-O3',Path(__file__).with_suffix('.cpp'),'-o',exe],check=True)
        for i,j in ((1,1),(2,1),(2,2)):
            size,ends,edges = network(arcs,i,j)
            cases = [(e,v,u) for e,v,u in rows if (1+(v>27),1+(u>=27))==(i,j)]
            src = f'{size} {len(ends)} {len(edges)} {41+2*i}\n'
            src += ' '.join(map(str,ends))+'\n'
            src += ''.join(f'{a} {b} {x} {y}\n' for a,b,x,y in edges)
            # Use the earlier feasible lengths as upper bounds. The audited
            # lengths and secondary prices never enter the executable.
            src += ''.join(f'{capacity(v-1,e)+1} {capacity(u,e)} {references[e,v,u]["input_cells"]}\n'
                           for e,v,u in cases)
            result = check_output([exe],input=src,text=True).splitlines()
            visits = 0
            for key,line in zip(cases,result,strict=True):
                n,price,labels,first,floor = map(int,line.split())
                want = tuple(int(rows[key][k]) for k in ('minimum_cells','minimum_bits_at_minimum_cells'))
                assert (n,price)==want,(key,n,price,want)
                assert first<=n and floor<=price
                direct += first==n
                joint += first==n and floor==price
                gaps = max(gaps,n-first)
                visits += labels
            total += len(cases)
            print('Reverse bands',i,j,'states',size,'edges',len(edges),'ends',len(ends),
                  'labels',visits,'matched',len(cases),flush=True)
    assert total==102
    print('Direct length and joint bounds',direct,joint,'largest length gap',gaps)
    print('Matched all 102 lengths and all 102 prices at those lengths')


if __name__=='__main__':
    verify()
