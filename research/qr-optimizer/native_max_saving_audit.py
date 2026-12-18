"""Independent right-to-left price audit on either native residual cover."""
from argparse import ArgumentParser
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory

from native_cover import candidate
from native_limit import pages,table
from optimize import capacity

SOURCE = Path(__file__).with_suffix('.cpp')
LIMIT = 23648
DIGEST = {
    (1,1): 'e138ad955d1b09f20bb06f120844fb5aaac81a5c46caa3d945f7bdee0d6edb37',
    (2,1): '7cde603b19ad1f2a26cfa3c7ce28deaf31bc277e8e0a22e6ca869042f2c24549',
    (2,2): '1f5e5dbcdadf8c39d02a58962b4a517132e76f2f56b7df7558d0a86c88423ef5',
}
EXPANDED_DIGEST = {
    (1,1): '33b725102c95007c66e8fd1308ae2797d6fa570c3404e130c97d6740b7781c75',
    (2,1): 'aea6edc1242d792a23a598ba6c99cad324bffe85d413231b9f60420f1f59fb62',
    (2,2): '549cf98a245d5e35d4c5558af06560bcdce72205fd6b72e351d3d46656a52603',
}
EXTRA = {
    (1,1): (('L',25,10208,5762),('Q',21,4088,3190)),
    (2,2): (('H',38,9129,5289),),
}
# Compare aligned and competing prices at the prescribed widths. A cap is
# an upper bound. It does not force either plan into that actual version band.
PRICES = {
    (1,1): ((10955,6051),(8483,5005),(6028,3990),(4763,3459)),
    (2,1): ((23647,10939),(17572,8496),(11409,6029),(8246,4768)),
    (2,2): ((23647,11203),(18667,9159),(13327,6987),(10202,5726)),
}


def incoming(expanded):
    # Match zero, one or two emitted characters at the end of the queue
    # and restore a consumed character at the front of what remains.
    states = candidate()
    if expanded:
        path = SOURCE.with_name('native_max_saving_states.txt')
        rows = list(map(int,path.read_text(encoding='ascii').splitlines()))
        assert len(rows)==715 and rows==sorted(set(rows)) and states<set(rows)
        states = set(rows)
        for v in states:
            a,b,c = ((v>>s)&65535 for s in (0,16,32))
            assert 0<=v>>48<369 and (a or not b) and (b or not c)
    rules = defaultdict(list)
    normal = set()
    for p,c,r,t,e,m,w in table():
        label = e,m,pages(m,w)
        rules[r,t].append((p,c,*label))
        if p==r==0 and c and t==c:
            normal.add((0,*label))
    graph = defaultdict(list)
    for v in states:
        q = v&((1<<48)-1)
        size = (q.bit_length()+15)//16
        for k in range(min(2,size)+1):
            shift = 16*(size-k)
            tail = q&((1<<shift)-1)
            if tail>>32:
                continue
            for p,c,e,m,group in rules[v>>48,q>>shift]:
                if not c and tail:
                    continue
                prev = (p<<48)|(tail<<16)|c
                if prev in states and prev:
                    graph[v].append((prev,e,m,group))
    assert len(normal)==5 and sum(map(len,graph.values()))==(1605 if expanded else 1379)
    # The opener leaves a single plus-minus scalar and no UTF-8 prefix.
    graph[177].append((-1,15,13,(29,30)))
    return graph,sorted(normal)


def network(graph,normal,i,j,complete,expanded):
    # The next assignment, native mode and forced aligned page summarize
    # the already processed suffix. A zero page is still unconstrained.
    source = (0,0,0,0,False)
    states,index = [source],{source:0}
    arcs,ends = [],[]
    for u,(q,e,m,f,seen) in enumerate(states):
        if q==0 and seen:
            ends.append(u)
            if not complete:
                continue
        rows = graph[q]+(normal if q==0 and complete else [])
        for prev,a,k,choices in rows:
            page = choices[0] if len(choices)==1 else 0
            split = k!=m or bool(f and page and f!=page)
            forced = page if split or page else f
            target = (max(prev,0),a,k,forced,seen or prev==-1)
            if target not in index:
                index[target] = len(states)
                states.append(target)
            # Charge at right ends of aligned runs, actual segments and
            # assignment runs. A page disagreement forces an aligned split.
            header = 12+4*(k==13)
            x = 13+(header+2*i+12)*split
            y = 13+(header+2*j)*((a,k)!=(e,m))+12*(a!=e)
            arcs.append((u,index[target],x,y,int(prev==0)))
    actual = len(states),len(arcs),len(ends)
    if expanded:
        assert actual==((3243,7928,9) if complete else (1616,3914,2))
    else:
        assert actual==((2787,6682,9) if complete else (1388,3291,2))
    return len(states),arcs,ends


def solve(exe,n,arcs,ends,limit=LIMIT):
    data = f'{n} {len(arcs)} {limit} {len(ends)}\n'
    data += ' '.join(map(str,ends))+'\n'
    data += ''.join(' '.join(map(str,edge))+'\n' for edge in arcs)
    result = {}
    for row in check_output([exe],input=data.encode('ascii')).splitlines():
        x,y,out = map(int,row.split())
        assert x not in result and 13<=x<=limit and 13<=y<=limit
        result[x] = y,out
    return result


def unit_test(exe):
    # Direct exhaustive walks on a small graph exercise a repeated boundary,
    # overlapping minima, a 45-bit jump and an infeasible competing price.
    arcs = [(0,1,13,14,1),(0,2,13,14,0),(2,1,13,13,0),(1,2,45,30,1),
            (2,2,13,13,1),(1,1,13,45,1),(0,1,39,45,0)]
    expected = {}
    def visit(u,x,y,out):
        if u:
            expected[x] = min(expected.get(x,(1000,0)),(y,out))
        for a,b,p,q,r in arcs:
            if a==u and max(x+p,y+q)<=103:
                visit(b,x+p,y+q,out+r)
    visit(0,0,0,0)
    assert solve(exe,3,arcs,[1,2],103)==expected


def verify(expanded=False):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert capacity(40,'L')==LIMIT
    graph,normal = incoming(expanded)
    digests = EXPANDED_DIGEST if expanded else DIGEST
    counts = (21773,21669) if expanded else (21736,21662)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'reverse'
        run(['g++','-O3','-std=c++17',SOURCE,'-o',exe],check=True)
        unit_test(exe)
        for (i,j),digest in digests.items():
            isolated,complete = [solve(exe,*network(graph,normal,i,j,full,expanded))
                                 for full in (False,True)]
            assert len(isolated)==counts[i-1]
            assert len(complete)==(21828 if i==1 else 21934)
            assert all(out==0 and complete[x][0]<=y for x,(y,out) in isolated.items())
            payload = ''.join(f'{x} {y}\n' for x,(y,_) in sorted(complete.items()))
            assert sha256(payload.encode('ascii')).hexdigest()==digest
            print('Bands',i,j,'isolated',len(isolated),'complete',len(complete),'SHA256',digest)
            for level,(a,b) in zip('LMQH',PRICES[i,j],strict=True):
                high_x = capacity(26 if i==1 else 40,level)
                high_y = capacity(26 if j==1 else 40,level)
                for result in (isolated,complete):
                    best = max((x-y,x,y,out) for x,(y,out) in result.items()
                               if x<=high_x and y<=high_y)
                    assert best==(a-b,a,b,0)
                print(level,'gain',a-b,'bits',a,b)
            if expanded:
                for level,v,a,b in EXTRA.get((i,j),()):
                    high = capacity(v,level)
                    for result in (isolated,complete):
                        best = max((x-y,x,y,out) for x,(y,out) in result.items()
                                   if x<=high and y<=high)
                        assert best==(a-b,a,b,0)
                    print('Extra',level,v,'gain',a-b,'bits',a,b)
    print('All',15 if expanded else 12,'fixed-width maxima admit a single isolated shift')


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--expanded',action='store_true',
                        help='use 715 residuals and check three additional caps')
    verify(parser.parse_args().expanded)
