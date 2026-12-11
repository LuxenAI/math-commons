"""Independent split-field word census at 11 and 23 and receipt checks at four primes.

python3 -IB hopping_split_audit.py 23
python3 -IB hopping_split_audit.py receipts DIRECTORY   # 11.txt, 23.txt, 47.txt, 59.txt, or hcsNN
The DFT enumerates every nonzero normalized candidate without exponent folding.
"""
from argparse import ArgumentParser
from collections import Counter
from itertools import permutations
from pathlib import Path

PARAM = {11:(1,11), 23:(1,3851), 47:(1,1001523179), 59:(20381027,28537)}
REFERENCE = {11:{3:660,4:66,5:132,9:66}, 23:{10:138,11:276,21:138},
             47:{22:282,23:564,45:282}, 59:{28:354,29:708,57:354}}
TRANS = [bytes.maketrans(bytes(range(3)), bytes(v)) for v in permutations(range(3))]


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def literal_census(words, p):
    hits = {}
    strata = [Counter() for _ in range(4)]
    stages = [0]*(2+p//2)
    for index,w in enumerate(words):
        stages[0] += 1
        a, b = w.count(0), w.count(1)
        c = p-a-b
        h, rem = divmod(a*(a-1)+b*(b-1)+c*(c-1), p-1)
        if rem or h == p:
            continue
        stages[1] += 1
        for s in range(1, p//2+1):
            if sum(x == y for x,y in zip(w,w[s:]+w[:s])) != h:
                break
            stages[1+s] += 1
        else:
            need(w not in hits, 'duplicate inverse DFT word')
            hits[w] = h
            strata[index%4][h] += 1
    return hits, stages, strata


def field_words(p):
    f = (p-1)//2
    g = 3**f-1
    # b^5=2+b or b^11=2+b^2. Verify that b traverses every nonzero
    # base-three coefficient vector, thereby proving the quotient is a field.
    monomial = 3**{11:1,23:2}[p]
    z, powers = 1, []
    for _ in range(g):
        powers.append(z)
        high,z = divmod(3*z, g+1)
        old = z//monomial % 3
        z += (2*high)%3 + (((old+high)%3)-old)*monomial
    need(z == 1 and min(powers)==1 and max(powers)==g and len(set(powers))==g,
         'invalid field generator')
    # The relative trace is constant in this power basis; only its constant
    # coefficient is needed. Compute traces of b^k directly from Frobenius.
    subgroup = [pow(3,i,g) for i in range(f)]
    trace = bytes(sum(powers[k*t%g] % 3 for t in subgroup)%3 for k in range(g))
    step = g//p
    indices = {pow(3,i,p) for i in range(f)}
    need(pow(3,f,p)==1 and len(indices)==f and p-1 not in indices, 'DFT cosets')
    offsets = [j*step for j in range(p)]
    inv_p = pow(p,-1,3)
    # Left coordinates u=b^k at theta=b^(g/p) and right coordinates
    # v at theta^-1. Emit (u,u^-1), (u,-u^-1), (u,0), (0,u^-1).
    for k in range(g):
        left = bytes(inv_p*trace[(k-i)%g]%3 for i in offsets)
        right = bytes(inv_p*trace[(-k+i)%g]%3 for i in offsets)
        yield bytes((x+y)%3 for x,y in zip(left,right))
        yield bytes((x-y)%3 for x,y in zip(left,right))
        yield left
        yield right


def affine_orbit(w):
    p = len(w)
    result = set()
    for a in range(1, p):
        z = bytes(w[(a*i)%p] for i in range(p))
        for i in range(p):
            t = z[i:]+z[:i]
            result.update(t.translate(s) for s in TRANS)
    return result


def orbit_sizes(hits):
    by_h = {}
    for w,h in hits.items():
        if h not in by_h:
            by_h[h] = affine_orbit(w)
        need(w in by_h[h], 'separate affine class at same agreement')
    return {h:len(v) for h,v in by_h.items()}


def census(p):
    hits, stages, strata = literal_census(field_words(p),p)
    need(stages[0]==4*(3**((p-1)//2)-1),'normalized word count')
    expected = ({3:220,9:22},{4:22},{5:22},{5:22}) if p==11 else (
        {21:46},{10:46},{11:46},{11:46})
    need(all(counts==control for counts,control in zip(strata,expected)), 'field strata counts')
    labeled = Counter({h:3*v for h,v in Counter(hits.values()).items()})
    need(labeled==REFERENCE[p] and orbit_sizes(hits)==REFERENCE[p], 'DFT classification')
    print(p,'unfolded normalized stages',stages,'labeled',dict(sorted(labeled.items())))


def product(a,b):
    p=len(a)
    return tuple(sum(a[i]*b[(j-i)%p] for i in range(p))%3 for j in range(p))


def power(a,k):
    h=(1,)+(0,)*(len(a)-1)
    while k:
        if k&1:
            h=product(h,a)
        a=product(a,a)
        k//=2
    return h


def primes(n):
    d=2
    while d*d<=n:
        if n%d==0:
            yield d
            while n%d==0:
                n//=d
        d+=1
    if n>1:
        yield n


def read_receipt(p,path):
    A,T=PARAM[p]
    g=3**((p-1)//2)-1
    need(g==2*p*A*T and set(primes(T))=={T} and
         (A==1 or set(primes(A))=={A}) and A!=T,'parameters')
    f=(p-1)//2
    for q in (p,T):
        residues={pow(3,i,q) for i in range(f)}
        need(len(residues)==f and pow(3,f,q)==1 and q-1 not in residues,'odd order')
    lines=path.read_text(encoding='ascii').splitlines()
    head=lines[-2].split()
    need(len(head)==7 and head[:3]==['length',str(p),'outer'] and head[4]=='generator','header')
    outer,u,v=map(int,[head[3],head[5],head[6]])
    need(outer==(T-1)//(2*f)+1 and min(u,v)>=0 and max(u,v)<1<<p and not(u&v),'outer/generator masks')
    if T < 30000:
        signed = {s*pow(3,i,T)%T for s in (1,-1) for i in range(f)}
        minima = {min(a*j%T for a in signed) for j in range(T)}
        need(len(minima)==outer and max(minima)<=T//4,'direct outer quotient')
    gen=tuple(((u>>i)&1)+2*((v>>i)&1) for i in range(p))
    one=(1,)+(0,)*(p-1)
    need(sum(gen)%3==1 and product(gen,gen[:1]+gen[:0:-1])==one and power(gen,g)==one and
         all(power(gen,g//q)!=one for q in primes(g)), 'exact generator order')
    qr={i*i%p for i in range(1,p)}
    e=(2,)+(1,)*(p-1)
    chi=tuple(0 if not j else 1 if j in qr else 2 for j in range(p))
    seeds=(e,chi,tuple((-x-y)%3 for x,y in zip(e,chi)),tuple((-x+y)%3 for x,y in zip(e,chi)))
    footer=lines[-1].split()
    need(footer[0]=='counts','footer')
    counts=list(map(int,footer[1:]))
    need(len(counts)==f+3 and counts==sorted(counts,reverse=True) and counts[0]==4*A*outer and
         counts[-1]==len(lines)-2, 'summary counts')
    words,keys={},set()
    for line in lines[:-2]:
        tag,m,i,j,lam,s=line.split()
        m,i,j,lam=map(int,(m,i,j,lam))
        need(tag=='hit' and 0<=m<4 and 0<=i<A and 0<=j<=T//4 and (m,i,j) not in keys,'hit key')
        need(j==min(x*j*pow(3,k,T)%T for x in (1,-1) for k in range(f)), 'exponent representative')
        w=bytes(map(int,s))
        need(w==bytes(product(seeds[m],power(gen,T*i+A*j))), 'word does not match key')
        need(w not in words and all(sum(w[t]==w[(t+s)%p] for t in range(p))==lam
                                    for s in range(1,p)), 'incorrect literal word')
        words[w]=lam;keys.add((m,i,j))
    need(orbit_sizes(words)==REFERENCE[p], 'wrong labeled orbit sizes')
    print(p,'generator order',g,'outer',outer,'literal hits',len(words),'valid')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('11','23','receipts'))
    parser.add_argument('directory',type=Path,nargs='?')
    args=parser.parse_args()
    if args.mode=='receipts':
        if args.directory is None:
            parser.error('receipts requires the directory of the four raw outputs')
        for p in PARAM:
            deposited=args.directory/f'{p}.txt'
            read_receipt(p,deposited if deposited.is_file() else args.directory/f'hcs{p}')
    else:
        census(int(args.mode))
