"""Exact paired-grammar frontier through narrow capacity 352.

See BOUND352.md for the reduction, pruning and assumptions.
"""
from pathlib import Path

from bound224 import mask
from frontier import maximum
from frontier_m import BASE,ROWS
from larger import build,solve,extras,TMP
from mappings import alphabet,units
from onset import catalog
from tail_prune import Tail,post_dot_floor


def write_index(path, *, normalize=False):
    """Reverse lower bounds, including both orientations of a sign crossing."""
    old=dict(alphabet())
    with path.open('w') as output:
        for rev in (1,-1):
            exact,_,_=catalog(old,rev)
            cap=post_dot_floor(exact,rev,normalize=normalize)
            assert cap==(80 if rev==1 else 96)
            if rev<0:
                # A reversed Latin-1 suffix cannot be the only group
                # between the final G and closure. Its only terminal
                # needs a pending byte 83, impossible from these pages.
                ends=set()
                for cells in exact.values():
                    for x,y,a,b,dot in cells:
                        if a in (0,30):
                            assert y[-1]!=0x83
                        if a==0:
                            if len(x)>len(y) and x.endswith(y):
                                ends.add(x[:-1])
                            if len(x)==3 and x[1:2]==y:
                                ends.add(x[:1])
                assert ends=={bytes([0x83])}
            checker=Tail(old,exact,rev,normalize=normalize)
            forward,reverse=(76905,39014) if normalize else (74175,37090)
            assert sum(map(len,checker.d.values()))==(forward if rev==1 else reverse)
            for q,row in sorted(checker.d.items()):
                for (a,b),p in sorted(row.items()):
                    print('P',rev,q.hex(),a,b,p,file=output)
            for a,table in sorted(checker.same.items()):
                for q,p in sorted(table.items()):
                    print('S',rev,q.hex(),a,4,p,file=output)


def finish(terms):
    expected={273:608,278:616,281:640,
              **{p:4*p-472 for p in range(286,351,8)}}
    assert BASE==expected
    best=extras(170)
    assert all(d==1 and m==b==4 and start and end and p>=182 for d,p,g,m,b,end,start in terms)
    assert min(3*p-g for d,p,g,m,b,end,start in terms)==472
    special=set()
    for t in range(273,353):
        high=max(val for x,val in BASE.items() if x<=t)
        gain=max(val-x for x,val in BASE.items() if x<=t)
        assert 4*t-high<=504 and 3*t-gain<=504
        assert maximum(t)<=gain and t+maximum(t)<=high
        for _,p,g,*_ in terms:
            for i in range(t-p+1):
                for n,u in best[i].items():
                    if p+g+u>high or g+u-i>gain:
                        assert n>=2 and t-p-i<8 and i==8*n
                        special.add((p,g,i,n,u,t-p-i))
                        u=24+8*n
                    assert p+g+u<=high and g+u-i<=gain
    assert len(special)==39
    print('Singleton exceptions',len(special),'all charged to one trailing run')
    # Copyable branch of the compact affine corollary. Incompatible
    # spellings have f>=472 as certified by the terminal check above.
    for y in range(18,353):
        upper=y+maximum(y)
        if upper>=267:
            assert 4*y-upper>=472
    assert 4*353-472==940
    for p,x in BASE.items():
        if p>=286:
            assert 4*p-x==472
    print('Sharp gains and absolute base bounds for all 80 ceilings')
    print('For 267 <= X <= 940 the lower bound is Y >= ceil((X+472)/4)')


def witnesses():
    from optimize import certify
    from cuts import proofs
    from projection import floor
    dest=Path('out/352')
    dest.mkdir(parents=True,exist_ok=True)
    assert {p:x for p,x,_,_ in ROWS}==BASE
    for p,x,text,h in ROWS:
        raw=bytes.fromhex(h)
        assert floor(text,raw,0)==p
        for flag in (False,True):
            v,plan,png=certify(text,raw,'M',flag)
            assert plan.bits==next(proofs(text,raw,flag))['bits']==(p if flag else x)
            assert v==(3 if flag else 5 if x<=688 else 6 if x<=864 else 7)
            tag='expanded' if flag else 'base'
            (dest/f'{p}-{tag}.png').write_bytes(png)
        print(p,x,x-p,4*p-x,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    build()
    index=TMP/'tails.txt'
    write_index(index)
    # Differential check with the earlier traversal at its largest cap.
    direct=solve(272,523)
    assert len(direct)==22 and direct==solve(272,523,index)
    terms=solve(352,503,index)
    assert len(terms)==27
    finish(terms)
    witnesses()
