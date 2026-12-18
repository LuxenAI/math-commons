"""Check every productive word at completed lead at most one, without a price horizon."""
from collections import defaultdict
from earliest_dp import START, moves, copyable
from block_floor import catalogue, whole
from projection import SET


def closure(root,edges):
    seen = {root}
    todo = [root]
    while todo:
        v = todo.pop()
        for u in edges(v):
            if u not in seen:
                seen.add(u)
                todo.append(u)
    return seen


def verify():
    bad = {(c,x) for c,m,x in catalogue() if not copyable(c,x)}
    assert len(bad)==12
    assert all(whole(e,x)!=c for c,x in bad for e in SET)
    print('Omitted native words',sorted(c for c,x in bad))
    start = 0,b'',START[-1]
    end = 0,b'',''
    back = defaultdict(list)
    labels = []

    def successors(v):
        if v==end:
            return
        for c,e,m,x,r,t in moves(*v):
            u = e if r else 0,r,t
            labels.append((u,c,x))
            back[u].append(v)
            yield u

    reachable = closure(start,successors)
    productive = closure(end,lambda u:back[u])
    active = [(c,x) for u,c,x in labels if u in productive]
    assert end in reachable and not bad.intersection(active)
    assert all(copyable(c,x) for c,x in active)
    print('Before coaccessibility test',len(reachable),len(labels),
          'uncopyable',sum((c,x)in bad for u,c,x in labels))
    print('After coaccessibility test',len(productive),len(active),'uncopyable 0')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()

