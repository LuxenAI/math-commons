"""Literal planted and exhaustive tiny-domain controls for the period-59 lifting equations.

Use --discover to reconstruct the five centered orbit representatives from an irreducible
factor, and --orbit all to exercise the carry at every weight.
"""
from itertools import product, combinations
from collections import defaultdict
from argparse import ArgumentParser
from functools import reduce
from operator import xor

P = 59
ORBITS = {
    "14": (0,(1,6,10,16,19,24,29),(1,3,1,2,2,2,2)),
    "15": (1,(1,2,6,10,11,27,28),(1,2,1,2,2,2,3)),
    "16": (0,(1,2,3,12,18,21,23,27),(1,2,2,3,3,1,1,1)),
    "17a": (1,(1,2,10,15,18,20,23,26),(1,3,2,3,2,2,1,2)),
    "17b": (1,(1,3,6,14,15,16,22,23),(1,2,3,1,3,3,3,3)),
}
BAR = (0,1,3,2)
MUL = ((0,0,0,0),(0,1,2,3),(0,2,3,1),(0,3,1,2))
EXP = (None,0,1,2)
def configure(orbit):
    global CENTER, POSITIONS, ROOTS, S, m
    CENTER,POSITIONS,ROOTS = ORBITS[orbit]
    S = set(POSITIONS) | {P-i for i in POSITIONS} | ({0} if CENTER else set())
    m = [0]*P
    m[0]=CENTER
    for i,t in zip(POSITIONS,ROOTS):
        m[i],m[-i] = t,BAR[t]


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def add(x,y):
    return [a^b for a,b in zip(x,y)]


def dagger(x):
    return [BAR[x[-i % P]] for i in range(P)]


def mul(x,y):
    out = [0]*P
    for i,a in enumerate(x):
        if a:
            for j,b in enumerate(y):
                out[(i+j)%P] ^= MUL[a][b]
    return out


def pack(x):
    return sum(t<<(2*i) for i,t in enumerate(x))


def unpack(v):
    return [(v>>(2*i))&3 for i in range(P)]


def herm(i,c):
    out=[0]*P
    out[i]=c
    out[-i%P]=BAR[c]
    return out


class Basis:
    def __init__(self):
        self.rows={}
        self.null=[]

    def add(self,column,tag):
        residue,mask=self.reduce(column,tag)
        if residue:
            self.rows[residue.bit_length()]=(residue,mask)
        else:
            self.null.append(mask)

    def reduce(self,value,mask=0):
        while value and value.bit_length() in self.rows:
            row,tag=self.rows[value.bit_length()]
            value^=row
            mask^=tag
        return value,mask

    def solutions(self,value):
        residue,one=self.reduce(value)
        if residue:
            return set()
        result={one}
        for v in self.null:
            result.update({w^v for w in result})
        return result


def orientations():
    groups={}
    principal_mod_two = (m.count(1)-m.count(3))%2
    for mask in range(1<<(len(POSITIONS)*2+CENTER)):
        a=[0]*P
        u=v=b=0
        for j,i in enumerate(POSITIONS):
            for k,r in enumerate((i,P-i)):
                sign=1-2*((mask>>(2*j+k))&1)
                if sign<0:
                    a[r]=m[r]
                u+=sign*((m[r]==1)-(m[r]==3))
                v+=sign*((m[r]==2)-(m[r]==3))
            if ((mask>>(2*j))&3) in (1,2):
                b|=1<<j
        if CENTER:
            neg=(mask>>(2*len(POSITIONS)))&1
            u+=1-2*neg
            a[0]=neg
        if (u,v)==(principal_mod_two,0) and (principal_mod_two or not (mask&1)):
            groups.setdefault(b,[]).append((mask,a))
    return groups


def literal(T,a):
    x,y=[],[]
    for i,c in enumerate(T):
        if i in S:
            e=EXP[m[i]]
            x.append((e+(2 if a[i] else 1))%3)
            y.append((e+(1 if a[i] else 2))%3)
        else:
            x.append(EXP[c])
            y.append(EXP[c])
    check(None not in x and None not in y,"physical nonzero letter")
    output=[]
    for s in range(P):
        counts=[0,0,0]
        for w in (x,y):
            for j,t in enumerate(w):
                counts[(w[(s+j)%P]-t)%3]+=1
        output.append((counts[0]-counts[2]+2-120*(s==0),counts[1]-counts[2]))
    return output


def residual(T,a,divisor=1):
    out=[]
    for x,y in literal(T,a):
        check(x%divisor==y%divisor==0,"necessary lower binary digit")
        out.append((x//divisor%2)+2*(y//divisor%2))
    return pack(out)


def representative(h):
    T=[0]*P
    for i in range(30):
        if i in S:
            continue
        if i==0:
            T[i]=1 if h[i]==0 else 2
        else:
            T[i]=next(c for c in (1,2,3) if c!=h[i])
            T[-i]=BAR[T[i]^h[i]]
    check(add(T,dagger(T))==h,"specified trace")
    return T


def trace_basis():
    basis=Basis()
    for i in range(30):
        if i not in S:
            for c in ((1,) if not i else (1,2)):
                v=herm(i,c)
                basis.add(pack(mul(m,v)),pack(v))
    return basis


def stage_controls(T,a,h):
    # Stage one: free both ends independently at two unchanged position pairs.
    # Column variables use the field basis; letters equal to zero are rejected.
    indices=[i for i in range(1,30) if i not in S][:2]
    sites=indices+[-i%P for i in indices]
    variables=[]
    first=Basis()
    for i in sites:
        for c in (1,2):
            v=[0]*P
            v[i]=c
            first.add(pack(mul(m,add(v,dagger(v)))),1<<len(variables))
            variables.append(v)
    base=residual(T,a)
    actual={}
    for digits in product((1,2,3),repeat=4):
        candidate=T.copy()
        tag=0
        for j,(i,t) in enumerate(zip(sites,digits)):
            candidate[i]=t
            tag|=(t^T[i])<<(2*j)
        actual[tag]=residual(candidate,a)
    target=actual[sorted(actual)[24]]
    allowed=set(actual)
    check(first.solutions(target^base)&allowed=={v for v,w in actual.items() if w==target},
          "literal and linear mod-four completions")
    # Stage two: preserve h. Include some zero-trace carries and some
    # nonzero-trace position pairs whenever the sampled profile admits both.
    zero=[i for i in range(1,30) if i not in S and not h[i]]
    nonzero=[i for i in range(1,30) if i not in S and h[i]]
    selected=(zero[:2]+nonzero[:2])
    selected+=(list(i for i in zero+nonzero if i not in selected))[:4-len(selected)]
    second=Basis()
    columns, no_carry=[], []
    choices=[]
    variable_count=0
    for i in selected:
        tags={}
        for c in ((1,2) if not h[i] else (h[i],)):
            v=herm(i,c)
            y=add(mul(v,v),mul(h,v))
            no_carry.append(pack(y))
            if not h[i]:
                y=add(y,mul(m,v))
            columns.append(pack(y))
            second.add(pack(y),1<<variable_count)
            tags[c]=1<<variable_count
            variable_count+=1
        if not h[i]:
            tags[3]=tags[1]^tags[2]
        tags[0]=0
        choices.append([(c,tag) for c,tag in tags.items() if T[i]^c])
    out={}
    for changes in product(*choices):
        candidate=T.copy()
        tag=0
        for i,(c,v) in zip(selected,changes):
            candidate[i]^=c
            candidate[-i]^=BAR[c]
            tag^=v
        out[tag]=residual(candidate,a,2)
    base=out[0]
    def apply(cols,mask):
        return reduce(xor,(c for j,c in enumerate(cols) if mask>>j&1),0)
    check(all(apply(columns,v)==(base^w) for v,w in out.items()), "each planted lifted target")
    check(any(apply(no_carry,v)!=(base^w) for v,w in out.items()), "omitted carry negative control")
    for target in {0,base,out[sorted(out)[-1]]}:
        check(second.solutions(target^base)&set(out)=={v for v,w in out.items() if w==target},
              "literal and linear mod-eight completions")
    return len(actual),len(out)


def run(orbit):
    configure(orbit)
    groups=orientations()

    basis=trace_basis()

    controls=[]
    possible = [b for b in sorted(groups) if not basis.reduce(pack(mul(m,add(groups[b][0][1],
                                                                           dagger(groups[b][0][1])))))[0]]
    if orbit=="14":
        check(len(possible)==64 and sum(map(len,groups.values()))==1126,"orientation census")
        check(len(basis.rows)==29 and len(basis.null)==16,"trace dimension")
    sample=(0,1,62,125) if orbit=="14" else [possible[i] for i in (0,1,len(possible)//2,-1)]
    for b in sample:
        _,a=groups[b][0]
        bb=add(a,dagger(a))
        rem,hcode=basis.reduce(pack(mul(m,bb)))
        check(not rem,"trace equations")
        for i,v in enumerate(basis.null):
            if (0xa53c>>i)&1:
                hcode^=v
        h=unpack(hcode)
        T=representative(h)
        check(residual(T,a)==0,"direct mod-four baseline")
        controls.append(stage_controls(T,a,h))
    print("orbit",orbit,"orientation groups",len(groups),"signs",sum(map(len,groups.values())),
          "trace-compatible groups",len(possible),"compatible signs",sum(len(groups[b]) for b in possible),
          "mod-four rank",len(basis.rows),"nullity",len(basis.null))
    print("literal tiny-domain sizes at mod four and eight",controls)


def discover():
    F=tuple(map(int,"131132103132113211321201321121"))
    bar=BAR; mt=MUL
    polynomial=[0]*59
    for i,x in enumerate(F):
        for j,y in enumerate(F):
            polynomial[i+j]^=MUL[x][BAR[y]]
    check(polynomial==[1]*59 and next(i for i in range(1,59) if pow(4,i,59)==1)==29,
          "two irreducible primitive factors")
    def enc(a):return sum(v<<(2*i) for i,v in enumerate(a))
    z=[1]+[0]*28;pc=[]
    for _ in range(59):
     pc.append([enc([mt[c][s] for s in z]) for c in range(4)])
     hi=z[-1];z=[a^mt[hi][b] for a,b in zip([0]+z[:-1],F)]
    check(z==[1]+[0]*28,"order of primitive root")
    w=[[pc[j][c]^pc[-j][bar[c]] for c in range(4)] for j in range(30)]
    def terms(k):
     for ids in combinations(range(2,30),k):
      for cs in product((1,2,3),repeat=k):
       yield reduce(xor,(w[j][c] for j,c in zip(ids,cs))),tuple(zip(ids,cs))
    def canonical(p):
     v=[0]*59
     for i,c in p:v[i]=c;v[-i]=bar[c]
     return min(tuple((i,v[i*d%59]) for i in range(1,30) if v[i*d%59]) for d in [pow(4,k,59) for k in range(29)])
    h=defaultdict(list)
    for k,p in terms(3):h[k].append(p)
    ans=defaultdict(set);count=defaultdict(int)
    for size in (3,4):
     for v,p in terms(size):
      for c in (1,2,3):
       for center in (0,1):
        key=v^w[1][c]^center
        for q in h.get(key,()):
         if q[-1][0]>=p[0][0]:continue
         a=((1,c),)+q+p;ans[(center,size+4)].add(canonical(a));count[center,size+4]+=1
    expected=defaultdict(set)
    for center,positions,roots in ORBITS.values():
        expected[center,len(positions)].add(canonical(tuple(zip(positions,roots))))
    check(ans==expected,"anchored reciprocal difference orbits")
    check(dict(count)=={(0,7):7,(1,7):7,(0,8):8,(1,8):16},"anchored counts")
    for key in sorted(ans):
        print("center/pairs",key,"anchored",count[key],"classes",len(ans[key]))

if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--orbit",choices=tuple(ORBITS)+("all",),default="14")
    parser.add_argument("--discover",action="store_true",help="independently regenerate the five orbit representatives")
    args=parser.parse_args()
    if args.discover:
        discover()
    for orbit in (ORBITS if args.orbit=="all" else (args.orbit,)):
        run(orbit)
