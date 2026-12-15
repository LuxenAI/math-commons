"""Price pairs close to a weighted optimum on a one-lead interval."""
from collections import defaultdict, deque

from earliest_dp import START, END, INF, graph, copy
from optimize import HEADER


def near(band,scale,penalty,low,*,ceiling=None,first_step=None,other=None):
    """Keep a shortest input per (gap, wide copy bits, narrower paired bits).

    low maps terminal gaps to minimum scores. At the 9-to-10 transition
    a zero-score cycle can increase both prices, so bound the paired price.
    """
    assert band in (0,1) and (band==1 or ceiling is not None)
    if other is None:
        other = band+1
    cap = max(low)
    _,edges,tail = graph(band,cap,'difference')
    x,start = copy(((0,0,0),),'”',b'\xa1\xb1',other)
    y = 25+HEADER[13][band]
    root = 1,START,start
    back = defaultdict(list)
    forward = {root:[]}
    todo = deque([root])
    while todo:
        key = todo.popleft()
        k,v,r = key
        a,h = v[:2]
        for z,u,c,w in edges.get(v,()):
            if k+z+tail[u]>cap:
                continue
            e,m = u[:2]
            dy = 12*(e!=a)+HEADER[m][band]*((e,m)!=(a,h))+(8*len(w) if m==4 else 13)
            dx,r2 = copy(r,c,w,other)
            target = k+z,u,r2
            if target not in forward:
                forward[target] = []
                todo.append(target)
            forward[key].append((target,dx,dy,c,w))
            back[target].append((key,scale*dx-penalty*dy))
    print('Interior states and edges',len(forward),sum(map(len,forward.values())),flush=True)

    threshold = {q:low[q[0]] for q in forward if q[1]==END and q[0] in low}
    todo = deque(threshold)
    queued = set(todo)
    while todo:
        q = todo.popleft()
        queued.remove(q)
        for p,s in back.get(q,()):
            value = threshold[q]-s
            if value<threshold.get(p,INF):
                threshold[p] = value
                if p not in queued:
                    todo.append(p)
                    queued.add(p)
    for q,value in threshold.items():
        assert all(threshold[p]<=value-s for p,s in back.get(q,()))

    initial = root,x,y
    paths = {initial:('”',b'\xa1\xb1')}
    todo = deque([initial])
    ans = {}
    while todo:
        p = todo.popleft()
        v,x,y = p
        if v[1]==END:
            assert scale*x-penalty*y>=low[v[0]]
            ans.setdefault((v[0],x,y),paths[p])
        for q,dx,dy,c,w in forward[v]:
            if ceiling is not None and y+dy>ceiling:
                continue
            if q not in threshold or scale*(x+dx)-penalty*(y+dy)<threshold[q]:
                continue
            if v==root and first_step is not None:
                assert (c,w)==first_step
            z = q,x+dx,y+dy
            if z not in paths:
                t,r = paths[p]
                paths[z] = t+c,r+w
                todo.append(z)
    print('Interior labels and prices',len(paths),len(ans),flush=True)
    return ans
