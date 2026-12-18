"""Sharp byte threshold at H. See PULSE_HIGH.md."""
from collections import defaultdict, deque
from pathlib import Path
from subprocess import run

from five_versions import sample
import multi_lead
from optimize import capacity
from paired import declared
from pulse_compact import JOIN, START, entries, exits, step, witness
from pulse_reach import END, ROTATED, TARGET, TMP, TAIL, head, verify_path


def prices(edges,start,goal,low,initial):
    """Maximum X and minimum Y separately for lengths low and low+1."""
    reverse = defaultdict(set)
    for v,row in edges.items():
        for u,c,e,m,w in row:
            reverse[u].add((v,len(w)))
    d = {goal:0}
    todo = deque([goal])
    while todo:
        u = todo.popleft()
        for v,n in reverse[u]:
            if d[u]+n<d.get(v,10**9):
                d[v] = d[u]+n
                todo.append(v)
    assert d[start]==low
    buckets = [{} for _ in range(low+2)]
    buckets[0][start,initial] = 0,0
    result = {}
    for i,states in enumerate(buckets):
        for (v,k),(x,y) in states.items():
            if v==goal:
                final,a,b = k,x,y
                if initial==START:
                    for j,c in enumerate(ROTATED[0]):
                        w = ROTATED[1][2*j:2*j+2]
                        final,dx,dy = step(final,c,28 if c=='℃' else 30,13,w)
                        a+=dx
                        b+=dy
                    assert final==JOIN
                left,right = result.get(i,(-1,10**9))
                result[i] = max(left,a),min(right,b)
            if v==goal and initial!=START:
                continue
            for u,c,e,m,w in edges.get(v,()):
                j = i+len(w)
                if j+d.get(u,10**9)>low+1:
                    continue
                z,dx,dy = step(k,c,e,m,w)
                left,right = buckets[j].get((u,z),(-1,10**9))
                buckets[j][u,z] = max(left,x+dx),min(right,y+dy)
    print('Bytes before pulse' if initial==START else 'Exit bytes',result)
    return result


def bounds(path):
    edges,goal = entries()
    head = prices(edges,(),goal,43,START)
    tail = prices(exits(path),(0,TARGET),END,105,JOIN)
    assert head=={43:(1509,1301),44:(1549,1244)}
    assert tail=={105:(1498,1671),106:(1506,1614)}
    values = []
    for a,b in ((43,105),(43,106),(44,105)):
        extra = 173-a-b-24
        values.append((head[a][0]+tail[b][0]+40*extra,head[a][1]+tail[b][1]))
    x,y = max(a for a,b in values),min(b for a,b in values)
    assert (x,y)==(3047,2915)
    assert capacity(19,'H')<y<x<=capacity(20,'H')
    assert capacity(9,'H')<y-8*173
    print('At 173 bytes X at most',x,'Y at least',y)


def example():
    t,r = head()
    assert t[7]=='藩' and r[12:14]==b'\xc3\xbf'
    entry = t[:8]+t[7:],r[:14]+r[12:]
    pieces = entry,ROTATED,TAIL
    text,raw = sample(pieces,1)
    assert (len(text),len(raw))==(92,174)
    verify_path(pieces,declared(text,raw,1))
    witness('first',text,raw,3085,3017,[('H',21,20)],Path('out/pulse-high'))


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    TMP.mkdir(exist_ok=True)
    multi_lead.basic()
    multi_lead.catalogue()
    multi_lead.audit()
    binary = TMP/'pulse-high'
    path = TMP/'pulse-high.keys'
    run(['g++','-O3','-Wall','-Wextra','-std=c++20','-D_GLIBCXX_ASSERTIONS',
         'pulse_reach.cpp','-o',binary],check=True)
    run([binary,'16','106','576','raw_potential.txt',TMP/'lead-actions.bin',
         TMP/'lead-copy.bin',path,'1'],check=True)
    bounds(path)
    example()


if __name__=='__main__':
    verify()
