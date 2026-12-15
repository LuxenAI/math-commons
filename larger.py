"""Compare the compiled positive-interval search with the small reference."""
from pathlib import Path
from subprocess import run,check_output
from mappings import alphabet,units,HANZI
from onset import catalog
from bound224 import mask,tail_floor

TMP=Path('.tmp')


def tables(path):
    old=dict(alphabet())
    for c in old:
        if not c.isascii():
            assert all(x!=c.encode() for e,x in units(c).items() if e!=26)
        if c in HANZI:
            assert HANZI[c]==units(c)[29]
    for rev in (1,-1):
        exact,_,starts=catalog(old,rev)
        if rev==1:
            pages={e for _,(_,_,e,b,_) in starts if b==4}
            assert pages=={26,28,29}
            assert all(len(x)>1 for c in old if not c.isascii()
                       for e,x in units(c).items() if e in pages)
        print('Tail',rev,tail_floor(exact,rev),flush=True)
    with path.open('w') as out:
        for k in sorted(exact):
            for x,y,a,b,hit in sorted(exact[k]):
                print(x[::-1].hex(),y[::-1].hex(),a,b,mask(x,y,a,-1),int(hit),file=out)


def solve(cap,budget,reverse_index=None):
    path=TMP/'transitions.txt'
    with path.open('r') as data:
        cmd=[str(TMP/'sweep'),str(cap),str(budget)]
        if reverse_index is not None:
            cmd.append(str(reverse_index))
        lines=check_output(cmd,stdin=data,text=True).splitlines()
    ends=set()
    for line in lines:
        if line.startswith('states'):
            print(cap,budget,line,flush=True)
        else:
            assert line.startswith('end ')
            ends.add(tuple(map(int,line.split()[1:])))
    return ends


BASE={222:392,230:424,238:480,246:512,254:544,262:576,270:584}


def extras(room=90):
    # (lower price, upper contribution to the reconstructed base spelling).
    # The ASCII Byte charge is separate from chargeable non-ASCII runs.
    blocks=[(8,8),(8,32),(16,40),(24,48),(32,56)]
    for i in range(1,1+room//3):
        blocks.extend([(12+13*i,40*i),(14+(10*i+2)//3,8*i),
                       (13+(11*i+1)//2,8*i)])
    assert 14+(10*(room//3+1)+2)//3>room
    best=[{} for _ in range(room+1)]
    best[0][0]=0
    for i,states in enumerate(best):
        for n,u in states.items():
            for price,val in blocks:
                if price+i>=len(best):
                    continue
                # A nonnegative n denotes only single-byte non-ASCII words.
                j=n+1 if n>=0 and (price,val)==(8,32) else -1
                row=best[price+i]
                row[j]=max(row.get(j,0),u+val)
    return best


def finish(terms):
    from frontier import maximum
    best=extras()
    special=set()
    for t in range(225,273):
        high=max(val for x,val in BASE.items() if x<=t)
        gain=max(val-x for x,val in BASE.items() if x<=t)
        assert 4*t-high<=524 and 3*t-gain<=524
        assert maximum(t)<=gain and t+maximum(t)<=high
        for d,p,g,m,b,end,start in terms:
            assert d==1 and m==b==4 and end and start and p>=182
            for i in range(t-p+1):
                for n,u in best[i].items():
                    if p+g+u>high or g+u-i>gain:
                        slack=t-p-i
                        assert n>=2 and slack<8 and i==8*n
                        special.add((p,g,i,n,u,slack))
                        # All these units continue the final Byte mode.
                        # The suffix starts at an alignment. Their entire
                        # copied spelling requires only one declaration.
                        u=24+8*n
                    assert p+g+u<=high and g+u-i<=gain
    assert len(special)==9
    print('Boundary cases',sorted({(p,n) for p,g,i,n,u,slack in special}))
    print('Sharp savings and absolute limits for 48 ceilings')


def witnesses():
    import frontier_l
    from optimize import certify
    from cuts import proofs
    from projection import floor
    assert frontier_l.BASE==BASE
    assert {p for p,_,_ in frontier_l.POINTS}==BASE.keys()
    dest=Path('out/272')
    dest.mkdir(parents=True,exist_ok=True)
    for p,text,h in frontier_l.POINTS:
        raw=bytes.fromhex(h)
        assert floor(text,raw,0)==p
        for flag in (False,True):
            v,plan,png=certify(text,raw,'L',flag)
            assert plan.bits==next(proofs(text,raw,flag))['bits']==(p if flag else BASE[p])
            assert v==(2 if flag else 3 if BASE[p]<=440 else 4)
            tag='expanded' if flag else 'base'
            (dest/f'{p}-{tag}.png').write_bytes(png)
        print('L',BASE[p],p,BASE[p]-p,h)
        if p==270:
            for level,pair in [('M',(5,3)),('Q',(6,3)),('H',(8,4))]:
                for flag in (False,True):
                    v,plan,png=certify(text,raw,level,flag)
                    assert v==pair[flag] and plan.bits==(p if flag else BASE[p])
                    tag='expanded' if flag else 'base'
                    (dest/f'{p}-{level}-{tag}.png').write_bytes(png)


def build():
    TMP.mkdir(exist_ok=True)
    run(['g++','-std=c++20','-O3','-Wall','-Wextra','sweep.cpp','-o',str(TMP/'sweep')],check=True)
    tables(TMP/'transitions.txt')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    build()
    small=solve(224,523)
    # Exact projected summaries of the independent Python 224-bit run.
    expected={(1,p,3*p-496,4,4,1,1) for p in range(182,225,8)}
    expected|={(1,p,3*p-520,4,4,1,1) for p in range(198,225,8)}
    assert small==expected
    larger=solve(272,523)
    assert len(larger)==22 and small<=larger
    finish(larger)
    witnesses()
