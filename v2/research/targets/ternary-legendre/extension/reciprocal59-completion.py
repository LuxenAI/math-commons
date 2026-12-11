"""Independent, literal positive and exhaustive small-completion controls for the 59-point lift."""
from itertools import product
from functools import reduce
from operator import xor

P = 59
POSITIONS = (1,6,10,16,19,24,29)
ROOTS = (1,3,1,2,2,2,2)
BAR = (0,1,3,2)
MUL = ((0,0,0,0),(0,1,2,3),(0,2,3,1),(0,3,1,2))
EXP = (None,0,1,2)
S = set(POSITIONS) | {P-i for i in POSITIONS}
m = [0]*P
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
    for mask in range(1<<14):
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
        if (u,v)==(1,0):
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


def run():
    groups=orientations()
    check(len(groups)==64 and sum(map(len,groups.values()))==1126,"deficiency and orientation")
    basis=trace_basis()
    check(len(basis.rows)==29 and len(basis.null)==16,"trace rank and nullity")
    controls=[]
    for b in (0,1,62,125):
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
    print("orientation groups",len(groups),"signs",sum(map(len,groups.values())),
          "mod-four rank",len(basis.rows),"nullity",len(basis.null))
    print("literal tiny-domain sizes at mod four and eight",controls)


if __name__=="__main__":
    run()
