"""Check the five-surplus V, one K exception. Run in the private lab."""
from mappings import alphabet,masks,pages,reversible,shared_hanzi,CYCLES,reduced_heights
from residual import singleton_pages,cjk,byte_tables,close,finished,edges
from collections import defaultdict
from itertools import chain

def direct(old,labels,rev):
    # s=1..5 active surplus. Identical UTF-8 tokens rotate pending strings.
    # The only missing positive-lag equal token is a three-byte rotation.
    G = cjk(old,labels,shared_hanzi,rev)
    active=defaultdict(set)
    for e in (20,26,28,29):
        B = byte_tables(old,labels,e,rev)
        row=[{(b'',0)}]+[set() for _ in range(5)]
        for t in range(5):
            for q,m in row[t]:
                opts=B.get(q[0],()) if q else chain.from_iterable(B.values())
                nxt=[(w[len(x):],len(y)-1,l) for x,y,l,_ in opts
                     if (w:=q+y).startswith(x) and len(w)>len(x)]
                if e==26 and len(q)==3 and t==3:
                    try:
                        ch=q[::rev].decode('utf-8')
                    except UnicodeError:
                        ch=''
                    if len(ch)==1 and ch not in old:
                        nxt.append((q,2,1<<26))
                for r,z,l in nxt:
                    if z+t<=5 and not l&m:
                        assert min(r)>=128
                        row[t+z].add((r,l))
        for t in range(1,6):
            for r,m in row[t]:
                for x,y,l,dot in G.get(r[0],()):
                    if dot and not l&m and (w:=r+y).startswith(x):
                        assert t==5 and len(w)-len(x)>=2
                        active[e].add((w[len(x):],l,0,False))
    return set().union(*active.values())

def main():
    old=dict(alphabet())
    ids=masks(old)
    pages0=singleton_pages(old,ids,reduced_heights(pages(old)))
    for rev in (1,-1):
        K=cjk(old,ids,reversible,rev)
        seeds=direct(old,ids,rev)
        print('Orientation',rev,'seeds',len(seeds))
        for e in sorted(CYCLES):
            table=defaultdict(list)
            for x,y,l,f in chain.from_iterable(pages0[e].values()):
                table[x[::rev][0]].append((x[::rev],y,l,f))
            kfirst={w for v in seeds for w in edges(v,K,0)}
            a=close(kfirst,table,0)
            b=close(seeds,table,0)
            c={w for v in b if v[-1] for w in edges(v,K,0)}
            print(e,len(a),len(b),len(c),finished(a),finished(b),finished(c))
            assert not (finished(a) or finished(b) or finished(c))
if __name__=='__main__':main()
