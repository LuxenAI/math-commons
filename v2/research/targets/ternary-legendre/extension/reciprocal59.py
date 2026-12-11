"""Independent short reciprocal GF(4) checks at length 59 using polynomial division."""
from collections import Counter
from functools import reduce
from itertools import combinations, product
from math import comb
from operator import xor

P=59
M=29
FAC=tuple(map(int,"131132103132113211321201321121"))
BAR=(0,1,3,2)
MUL=((0,0,0,0),(0,1,2,3),(0,2,3,1),(0,3,1,2))


def need(test,why):
    if not test:raise ArithmeticError(why)


def mult(a,b):
    c=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):c[i+j]^=MUL[x][y]
    return c


def powers():
    need(mult(FAC,[BAR[x] for x in FAC])==[1]*59,"primitive factors")
    need(next(i for i in range(1,59) if pow(4,i,59)==1)==29,"degree")
    w=[1]+[0]*28;out=[]
    for _ in range(P):
        out.append(tuple(w))
        lead=w[-1];w=[0]+w[:-1]
        for j in range(M):w[j]^=MUL[lead][FAC[j]]
    need(w==[1]+[0]*28 and len(set(out))==P,"order of Z")
    return out


def col_table():
    z=powers();table=[]
    for i in range(1,M+1):
        table.append(tuple(sum((MUL[c][a]^MUL[BAR[c]][b])<<(2*j)
                               for j,(a,b) in enumerate(zip(z[i],z[-i]))) for c in range(4)))
    return table


def generate(sites,cols):
    for w in range(5):
        for group in combinations(sites,w):
            for coeff in product((1,2,3),repeat=w):
                key=reduce(xor,(cols[j][v] for j,v in zip(group,coeff)),0)
                a=sum((v&1)<<j for j,v in zip(group,coeff))
                b=sum((v>>1)<<j for j,v in zip(group,coeff))
                yield key,a,b


def expand(a,b):
    letters=[0]*P
    for j in range(M):
        v=(a>>j&1)+2*(b>>j&1)
        letters[j+1]=v;letters[-(j+1)]=BAR[v]
    for u in (pow(4,i,P) for i in range(M)):
        yield bytes(letters[j*u%P] for j in range(1,M+1))


def run():
    cols=col_table();order=[min(x,P-x)-1 for x in (pow(4,i,P) for i in range(M))]
    need(sorted(order)==list(range(M)),"all lag classes")
    left={}
    for key,a,b in generate(order[:14],cols):left.setdefault(key,[]).append((a,b))
    need(sum(map(len,left.values()))==sum(comb(14,k)*3**k for k in range(5)),"left coverage")
    words=set();nr=0
    for key,a,b in generate(order[14:],cols):
        nr+=1
        for center in (0,1):
            for c,d in left.get(key^center,()):
                if not (a or b or c or d or center):continue
                for t in expand(a|c,b|d):words.add((center,t))
    need(nr==sum(comb(15,k)*3**k for k in range(5)),"right coverage")
    hist=Counter((z,M-t.count(0)) for z,t in words)
    need(hist=={(0,7):29,(0,8):29,(1,7):29,(1,8):58},"unexpected coverage")
    for z,t in words:
        need(reduce(xor,(cols[j][v] for j,v in enumerate(t)),0)==z,"expanded word escaped factor")
    a,b=545,277119008
    need(all((0,w) in words for w in expand(a,b)),"C++ minimum witness missing")
    print("split halves",sum(map(len,left.values())),nr,
          "words by center and pair weight",sorted(hist.items()))
    print("minimum full weight",min(z+2*k for z,k in hist),"witness",a,b)


if __name__=="__main__":run()
