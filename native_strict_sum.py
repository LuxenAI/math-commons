"""Exact strict shifts at n+d=101 and every version reduction at equality."""
from argparse import ArgumentParser
import sys
from collections import Counter, defaultdict
from csv import writer
from functools import cache
from itertools import groupby
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from emit import render, stream
from hanzi_bound import version
from native_exact import shortest
from native_pair import cells
from native_peak import route_peak
from native_strict_peak import save
from native_strict_repeats import OUT, ROOT, distances, strict
from native_tuned import follow, read
from optimize import capacity

SOURCE = Path(__file__).with_suffix('.cpp')


def cover(rows,lead):
    with TemporaryDirectory() as tmp:
        exe,path = Path(tmp)/'sum',Path(tmp)/'residuals'
        run(['g++','-O3','-std=c++17','-I',ROOT,SOURCE,'-o',exe],check=True)
        data = ''.join(f'{p} {c} {r} {x} {y} {e} {m}\n'
                       for p,c,r,x,y,(_,e,m,_) in rows)
        sys.stdout.flush()
        run([exe,str(lead),path],text=True,input=data,check=True)
        found = {tuple(map(int,s.split())) for s in path.read_text().splitlines()}
        assert len(found)==159 and (0,177) in found and (0,) in found
        assert max(map(len,found))==3
        return found


def graph(rows,allowed):
    rules=defaultdict(list)
    keys={(q[0],q[1] if len(q)>1 else 0) for q in allowed}
    for p,c,r,x,y,cell in rows:
        if (p,c) in keys:
            out=(x,y) if y else (x,) if x else ()
            rules[p,c].append((r,out,cell))
    source=((-1,),0,0)
    states=[source]
    idx={source:0}
    edges=[]
    ends=[]
    for u,(q,last_e,last_m) in enumerate(states):
        if q==(0,):
            ends.append(u)
            continue
        choices=[((0,177),('”',15,13,b'\xa1\xb1'))] if not u else [
            ((r,)+q[2:]+out,cell) for r,out,cell in rules[q[0],q[1] if len(q)>1 else 0]]
        for v,cell in sorted(choices):
            if v not in allowed:continue
            c,e,m,w=cell
            key=v,e,m
            if key not in idx:
                idx[key]=len(states)
                states.append(key)
            new=(e,m)!=(last_e,last_m)
            wide=13+12*(last_e!=e)+new*(16+4*(m==13))
            edges.append((u,idx[key],1+(last_m==m),wide,cell))
    assert len(ends)==1 and len(states)==399 and len(edges)==1051
    assert len({(u,cell) for u,v,c,y,cell in edges})==len(edges)
    return len(states),ends[0],edges


def tight_graph(rows,allowed):
    size,end,edges=graph(rows,allowed)
    f,_=distances(size,0,edges,lambda t:t[2],False)
    b,_=distances(size,end,edges,lambda t:t[2],True)
    assert f[end]==b[0]==101
    adj=defaultdict(list)
    for u,v,c,y,cell in edges:
        if f[u]+c+b[v]==101:
            assert f[u]+c==f[v]
            adj[u].append((v,y,cell))
    assert len(adj)==224 and sum(map(len,adj.values()))==291
    print('Modes and assignments',size,'edges',len(edges),'tight',len(adj)+1,sum(map(len,adj.values())))
    return end,adj


def prices(end,adj,middle):
    source=(1,0,())
    layer={0:source}
    answers={}
    for n in range(1,102):
        nxt={}
        for u,(count,price,walk) in layer.items():
            for v,y,cell in adj[u]:
                cost=price+y-2*(middle and y>13)
                paths,best,steps=nxt.get(v,(0,10**9,()))
                nxt[v]=paths+count,min(cost,best),walk+(cell,) if cost<best else steps
        layer=nxt
        if end in layer:
            answers[n]=layer[end]
    return answers


def verify(n,walk,price,middle):
    text=''.join(c for c,e,m,w in walk)
    tape=b''.join(w for c,e,m,w in walk)
    assert len(walk)==n and '·' not in text
    assert [(m,c,w)for c,e,m,w in walk]==list(cells(text,tape))
    assert sum(u[2]==v[2] for u,v in zip(walk,walk[1:]))+n==101
    q,peak=follow(walk)
    assert q=='' and peak<=2
    q='';p=b''
    for i,(c,e,m,w) in enumerate(walk):
        z,p=read(e,p,w)
        assert (q+z).startswith(c)
        q=(q+z)[1:]
        assert q or p or i==n-1
    groups=[(e,m,b''.join(t[3] for t in seg)) for (e,m),seg in groupby(walk,key=lambda t:t[1:3])]
    assert len(stream(26 if middle else 40,groups))==price
    return peak


def projected_counts(end,adj,label):
    # Determinize on just the letter being counted. Distinct prefixes with
    # the same set of possible states contribute their multiplicity once.
    layer = Counter({frozenset({0}):1})
    totals = {}
    for n in range(1,102):
        nxt = Counter()
        for states,count in layer.items():
            groups = defaultdict(set)
            for u in states:
                for v,_,cell in adj[u]:
                    groups[label(*cell)].add(v)
            for choices in groups.values():
                nxt[frozenset(choices)] += count
        accepted = sum(count for states,count in nxt.items() if end in states)
        if accepted:
            totals[n] = accepted
        layer = nxt
    return totals


def polynomial():
    # Count by excess length over 67, checking the factorization exactly.
    p = {0:19,2:93,4:110,6:31}
    for coefficient in [1]*16+[2]*3:
        q = Counter(p)
        for j,c in p.items():
            q[j+1] += c*coefficient
        p = q
    return {67+j:c for j,c in p.items()}


def census(end,adj,folder):
    middle = prices(end,adj,True)
    wide = prices(end,adj,False)
    counts = {n:row[0] for n,row in middle.items()}
    assert sorted(middle)==sorted(wide)==list(range(67,93))
    assert counts==polynomial() and sum(counts.values())==447676416
    assert counts==projected_counts(end,adj,lambda c,e,m,w:c)
    assert counts==projected_counts(end,adj,lambda c,e,m,w:w)
    print('Distinct texts, byte streams and paths',sum(counts.values()))
    tests = []
    with (folder/'native-strict-sum.csv').open('w',encoding='ascii',newline='') as f:
        out = writer(f,lineterminator='\n')
        out.writerow(('cells','repeats','texts','aligned_middle','shift_middle',
                      'aligned_wide','shift_wide','attaining_peak'))
        for n in counts:
            d = 101-n
            a,m,l = middle[n]
            b,y,r = wide[n]
            assert a==b and l==r
            assert verify(n,l,m,True)==verify(n,r,y,False)==2
            x,z = 41*n-28*d+2,43*n-30*d+2
            out.writerow((n,d,a,x,m,z,y,2))
            # Above 9-L even with two bits off every middle-width header
            # and one more per cell for a possible singleton Hanzi as Byte.
            assert m-3*n>capacity(9,'L')
            for level in 'LMQH':
                for v in range(10,41):
                    aligned,shift = (x,m) if v<27 else (z,y)
                    if shift<=capacity(v,level)<aligned:
                        tests.append((n,d,level,v,aligned,shift))
    assert tests==[(87,14,'Q',18,3177,3171)]
    print('Only capacity crossing',tests[0])


def winners(end,adj):
    # Count every middle-width price at length 87, including non-minima.
    layer = Counter({(0,0):1})
    for _ in range(87):
        nxt = Counter()
        for (u,c),count in layer.items():
            for v,y,cell in adj[u]:
                nxt[v,c+y-2*(y>13)] += count
        layer = nxt
    result = {c:t for (u,c),t in layer.items() if u==end}
    assert sum(result.values())==2543074 and sorted(result)[:2]==[3171,3183]
    assert capacity(18,'Q')==3176 and result[3171]==29

    @cache
    def best(u,n):
        if not n:
            return 0 if u==end else 10**9
        return min((y-2*(y>13)+best(v,n-1) for v,y,cell in adj[u]),default=10**9)

    def paths(u,n):
        if not n:
            assert u==end
            yield ()
            return
        for v,y,cell in adj[u]:
            if best(u,n)==y-2*(y>13)+best(v,n-1):
                for tail in paths(v,n-1):
                    yield (cell,)+tail

    assert best(0,87)==3171
    walks = list(paths(0,87))
    assert len(walks)==len(set(walks))==29
    return walks


def archive(walks,folder):
    texts = set()
    with ZipFile(folder/'native-strict-sum.zip','w') as z:
        for i,walk in enumerate(walks,1):
            assert verify(87,walk,3171,True)==2
            text = ''.join(c for c,e,m,w in walk)
            raw = b''.join(w for c,e,m,w in walk)
            texts.add(text)
            data = list(cells(text,raw))
            stem = f'Q-{i:02d}'
            save(z,stem+'.txt',text+'\n'+raw.hex()+'\n')
            for aligned,label,k,bits in ((True,'aligned',19,3177),(False,'best',18,3171)):
                plans = [shortest(text,data,b,aligned=aligned) for b in range(3)]
                assert version([p.bits for p in plans],'Q')==k
                plan = plans[1]
                assert plan.bits==bits and route_peak(text,raw,plan)==(0 if aligned else 2)
                assert len(stream(k,plan.segments))==bits
                save(z,stem+'-'+label+'.png',render(text,raw,'Q',k,plan.segments))
                save(z,stem+'-'+label+'.segments',
                     ''.join(f'{a} {m} {w.hex()}\n' for a,m,w in plan.segments))
    assert len(texts)==29
    print('Verified all 29 version reductions and 58 QR images')


def replay(lead,folder):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    rows = list(strict())
    allowed = cover(rows,lead)
    end,adj = tight_graph(rows,allowed)
    folder.mkdir(exist_ok=True,parents=True)
    census(end,adj,folder)
    archive(winners(end,adj),folder)


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--lead',choices=(3,4),type=int,default=4)
    parser.add_argument('--folder',type=Path,default=OUT)
    replay(**vars(parser.parse_args()))
