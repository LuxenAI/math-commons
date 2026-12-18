"""Enumerate attainable length pairs and verify each capacity discontinuity."""
from collections import Counter, defaultdict
from pathlib import Path
from subprocess import run

from joint_lengths import OUT, TMP, scan
from length_bound import floor_bits
from optimize import band_of, capacity


def count():
    TMP.mkdir(exist_ok=True,parents=True)
    OUT.mkdir(exist_ok=True,parents=True)
    binary = TMP/'pairs'
    run(['g++','-std=c++20','-Wall','-Wextra','-D_GLIBCXX_ASSERTIONS','-O3',
         'length_pairs.cpp','-o',binary],check=True)
    cells = defaultdict(list)
    prices = []
    for v in range(1,41):
        for level in 'LMQH':
            c = capacity(v,level)
            prices.append(c)
            cells[band_of(v),c].append((v,level))
    log = run([binary],input=' '.join(map(str,prices)),capture_output=True,
              check=True,text=True).stdout
    pairs = []
    events = Counter()
    for row in log.splitlines():
        kind,j,c,*data = row.split()
        key = int(j),int(c)
        assert key in cells
        if kind=='pairs':
            pairs.append((*key,int(data[0])))
        else:
            assert kind=='break'
            events[*key,data[0],*map(int,data[1:])]+=1
    assert len(pairs)==160
    grouped = {(j,c):n for j,c,n in pairs}
    assert Counter((j,c) for j,c,n in pairs)=={k:len(v) for k,v in cells.items()}
    assert all(n==grouped[j,c] for j,c,n in pairs)
    assert sum(n>0 for j,c,n in pairs)==127
    assert [max(n for j,c,n in pairs if j==b) for b in range(3)]==[7733,1339838,7053963]
    lines = ['version,level,capacity,attainable_length_pairs']
    for (j,c),items in cells.items():
        for v,level in items:
            lines.append(f'{v},{level},{c},{grouped[j,c]}')
    Path('out/length-pairs.csv').write_text('\n'.join(lines)+'\n')
    print('Counts',len(pairs),'largest',max(grouped.values()),flush=True)
    return cells,events


def gaps():
    cells,events = count()
    widths = Counter()
    rows = ['version,level,capacity,fixed,first_scalars,first_bytes,first_bits,'
            'missing_lengths,last_missing_bits,next_scalars,next_bytes,next_bits']
    witnesses = set()
    for (j,c,axis,t,d,prev,value),occurrences in sorted(events.items()):
        assert len(cells[j,c])==occurrences
        # Step toward the previous position in the selected slice.
        dm,dn = {'m':(0,1),'n':(1,0),'k':(1,1)}[axis]
        m,n = t+33,t+d+63
        assert value==floor_bits(m,n,j)<=c<prev==floor_bits(m-dm,n-dn,j)
        width = 1
        while floor_bits(m-(width+1)*dm,n-(width+1)*dn,j)>c:
            width+=1
            assert width<=m+n
        p,q = m-(width+1)*dm,n-(width+1)*dn
        prior = floor_bits(p,q,j)
        assert prior<=c
        for v,level in cells[j,c]:
            widths[axis,width]+=1
            rows.append(f'{v},{level},{c},{axis},{p},{q},{prior},{width},{prev},{m},{n},{value}')
            witnesses.update(((p,q,v,level),(m,n,v,level)))
            if axis=='m':
                assert band_of(v+1)==j and capacity(v+1,level)>=prev
                witnesses.add((m,n-1,v+1,level))
    print('Gaps by fixed coordinate and number of missing integers',widths,flush=True)
    assert len(rows)==44
    Path('out/length-gaps.csv').write_text('\n'.join(rows)+'\n')
    for args in sorted(witnesses):
        scan(*args)
    print('Unique neighboring symbols checked',len(witnesses),flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    gaps()
