"""Check the weighted Lagrange calculation exactly, on ordinary and generalized rows."""
from fractions import Fraction as Q
from itertools import combinations
from math import ceil, prod

if not __debug__:
    raise RuntimeError("Run with assertions enabled")


def row_gen(b,d,limit,K):
    row = [1] + [0] * (K-1)
    yield row
    for u in range(limit):
        row = [(j+d)*row[j] + ((u+1-j+b)*row[j-1] if j else 0) for j in range(K)]
        yield row


def binomial(x,k):
    a = Q(1)
    for i in range(k):
        a *= (x-i) / Q(i+1)
    return a


def det(A):
    if len(A)==1:
        return A[0][0]
    return sum((-1)**i * v * det([r[:i]+r[i+1:] for r in A[1:]]) for i,v in enumerate(A[0]))


def verify(rows,t,J,B,d,C):
    s=len(J)
    nodes=[j+d for j in J]
    w=[1/prod((x-y for y in nodes if y!=x),start=Q(1)) for x in nodes]
    D=[[x/(x-z) if i!=l else sum(x/(x-y) for y in nodes if y!=x) for l,x in enumerate(nodes)] for i,z in enumerate(nodes)]
    # Store each Lagrange coefficient explicitly, bypassing derivative identities.
    L=[]
    for i in range(s):
        coeff=[w[i]]
        for h,x in enumerate(nodes):
            if i!=h:
                coeff=[(coeff[a-1] if a else 0)-(x*coeff[a] if a<len(coeff) else 0) for a in range(len(coeff)+1)]
        L.append(coeff)
    for i in range(s):
        for l,x in enumerate(nodes):
            assert D[i][l] == w[l]/w[i]*sum(a*c*x**a for a,c in enumerate(L[i]))
    for l,(j,x) in enumerate(zip(J,nodes)):
        correction=[Q(0)]*s
        for m in range(1,j+1):
            vector=[w[l]/w[i]*sum(c*(x-m)**a for a,c in enumerate(L[i])) for i in range(s)]
            for h in range(m):
                vector=[((t+B-h)*v+sum(D[i][j]*vector[j] for j in range(s)))/(h+1) for i,v in enumerate(vector)]
            scalar=(-1)**m*C[j-m]/C[j]*((x-m)/x)**t
            correction=[f+scalar*v for f,v in zip(correction,vector)]
        for i in range(s):
            direct=w[l]/w[i]*sum(c*(rows[t+a][j]/(C[j]*x**t)-x**a) for a,c in enumerate(L[i]))
            assert correction[i]==direct


identity_count=0
shift_count=0
for b,d in [(None,1),(1,1),(2,1),(2,3),(Q(1,3),Q(1,4)),(Q(1,2),Q(3,2))]:
    d=Q(d); K=5
    B=1 if b is None else b+d
    if b is None:
        coefficients=[Q(1)]*K
        row_lim=lambda lim: [None]+list(row_gen(Q(1),Q(1),lim-1,K))
        L=K
    else:
        coefficients=[binomial(B+j-1,j) for j in range(K)]
        row_lim=lambda lim: list(row_gen(Q(b),d,lim,K))
        L=K+B if Q(b).denominator==d.denominator==1 else ceil(K+B+max(1,1/B))
    t_cut = 12 * int(L) * (2 * int(L)).bit_length()  # integer upper bound for 12 L log(2L)
    rows=row_lim(t_cut+6)
    for s in (1,2,3,4):
        for J in combinations(range(K),s):
            for t in (1,5):
                verify(rows,t,J,B,d,coefficients)
                identity_count+=1
            values=[det([[rows[t_cut+a+i][j] for j in J] for i in range(s)]) for a in (0,1)]
            assert min(values)>0
            node_product=prod(j+d for j in J)
            if node_product>=2:
                assert values[1]>values[0]
            elif J==(0,):
                assert values[1]==d*values[0]
            shift_count+=1
print("Exact weighted perturbation matrices:",identity_count)
print("Positive determinant pairs beyond the quasilinear cutoff:",shift_count)
