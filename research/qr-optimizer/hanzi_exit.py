"""Backward closure at a Hanzi-only exit. See H350.md."""
from mappings import alphabet
from onset import catalog


def check_exit():
    old=dict(alphabet())
    for direction in (1,-1):
        exact,_,_=catalog(old,direction)
        rules={(x,y,page) for entries in exact.values() for x,y,page,mode,_ in entries
               if mode==13}
        assert all(len(x)<=3 and len(y)==2 and min(y)>=128 for x,y,_ in rules)
        terminals={(x.hex(),y.hex(),page) for x,y,page in rules
                   if len(x)>len(y) and x.endswith(y)}
        expected=('e4baa5','baa5',29) if direction==1 else ('82bce7','bce7',29)
        assert terminals=={expected}
        start=bytes.fromhex(expected[0])[:1]
        # Every predecessor p obeys p+y = x+q. A low ASCII byte could
        # only rotate a low byte from the back of q.
        todo=[start]
        seen=set()
        edges=set()
        while todo:
            q=todo.pop()
            if q in seen:
                continue
            assert len(q)==1 and q[0]>=128
            seen.add(q)
            for x,y,page in rules:
                if len(x+q)>len(y) and (x+q).endswith(y):
                    p=(x+q)[:-len(y)]
                    assert page==29 and len(p)==1 and p[0]>=128
                    edges.add((p.hex(),x.hex(),y.hex(),q.hex()))
                    todo.append(p)
        if direction==1:
            assert edges=={('d1','d1d1','d1d1','d1'),('d1','d1e8','e8e4','e4'),
                           ('e4','e4e4','e4e4','e4')}
        else:
            assert not edges
        print('Direction',direction,'terminal',expected,'predecessors',sorted(edges))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check_exit()
