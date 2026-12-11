"""Check the binary-field binomial argument on all small full-color words."""
from collections import Counter
from itertools import combinations, product

# GF(4), with 2 representing the residue of omega and 3 that of omega^2.
MUL = ((0,0,0,0),(0,1,2,3),(0,2,3,1),(0,3,1,2))
CONJ = (0,1,3,2)
COLORS = (1,2,3)


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def parity(x):
    n=len(x)
    out=[]
    for s in range(1,(n+1)//2):
        c=0
        for i,v in enumerate(x):
            c ^= MUL[v][CONJ[x[(i+s)%n]]]
        out.append(c)
    return tuple(out)


def forced(x,y):
    n=len(x)
    pos=[i for i in range(n) if x[i]!=y[i]]
    need(1<=len(pos)<=2,"expected one or two disagreements")
    i,j=pos[0],pos[-1]
    scale=MUL[x[i]^y[i]][x[j]^y[j]]
    return tuple(MUL[scale][CONJ[x[(i+j-k)%n]]] for k in range(n))


def direct(n):
    words=list(product(COLORS,repeat=n))
    cache={w:parity(w) for w in words}
    outcomes=Counter()
    for x in words:
        if len(set(x))<3:continue
        for w in (1,2):
            for pos in combinations(range(n),w):
                for values in product(*(set(COLORS)-{x[i]} for i in pos)):
                    z=list(x)
                    for i,v in zip(pos,values):z[i]=v
                    y=tuple(z)
                    if cache[x]!=cache[y]:continue
                    outcomes[w]+=1
                    need(y==forced(x,y),"parity condition did not imply reflection")
    need(all(outcomes[w]>0 for w in (1,2)),"positive controls missing")
    return dict(outcomes)


if __name__=="__main__":
    for p in (5,7):
        print("period",p,"all parity-compatible neighbors",direct(p))
    # Two complementary words at period five can be one or two edits apart
    # if such an alignment exists. The individual real, flat word is a
    # positive control for the conclusion about constant agreements.
    x=(1,2,3,3,2)
    need({sum(v==x[(i+s)%5] for i,v in enumerate(x)) for s in range(1,5)}=={1},"flat control")
    print("period five constant-agreement control passed")
