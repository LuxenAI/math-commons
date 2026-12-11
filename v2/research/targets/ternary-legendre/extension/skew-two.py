"""Finite controls for the two-skew cyclotomic and amplitude restrictions."""
from collections import Counter
from math import isqrt


def require(test, message):
    if not test:
        raise ArithmeticError(message)


def subsets(values):
    totals = [0]
    for x in values:
        totals += [v+x for v in totals]
    return totals


def codewords(p, q, eigenvalue):
    """Binary code of the quadratic-character convolution on the primitive part."""
    def chi(j):
        return 0 if j % p == 0 else (1 if pow(j,(p-1)//2,p)==1 else -1)
    require((eigenvalue**2-chi(-1)*p) % q == 0, "invalid character eigenvalue")
    first = [(chi(i) - eigenvalue*(i==0) + eigenvalue*pow(p,-1,q)) % q for i in range(p)]
    matrix = [[first[(i-j)%p] for j in range(p)] for i in range(p)]
    pivots = []
    for k in range(p):
        rank = len(pivots)
        row = next((i for i in range(rank,p) if matrix[i][k]),None)
        if row is None:
            continue
        pivots.append(k)
        matrix[rank],matrix[row] = matrix[row],matrix[rank]
        inv = pow(matrix[rank][k],-1,q)
        matrix[rank] = [v*inv % q for v in matrix[rank]]
        for i in range(p):
            v = matrix[i][k]
            if v and i != rank:
                matrix[i] = [(a-v*b)%q for a,b in zip(matrix[i],matrix[rank])]
    free = [i for i in range(p) if i not in pivots]
    require(len(pivots) == (p-1)//2, "QR code rank")
    half = len(free)//2
    nx,ny = 1<<half, 1<<(len(free)-half)
    rows = []
    for i,j in enumerate(pivots):
        left = bytes(v % q for v in subsets([-matrix[i][k] for k in free[:half]]))
        right = bytes(v % q for v in subsets([-matrix[i][k] for k in free[half:]]))
        by = [int(bytes(49 if x==v else 48 for x in reversed(right)),2) for v in range(q)]
        gates = [by[-v%q] | by[(1-v)%q] for v in range(q)]
        rows.append((j,left,right,gates))
    left_bits = subsets([1<<j for j in free[:half]])
    right_bits = subsets([1<<j for j in free[half:]])
    binary = set()
    for a in range(nx):
        allowed = (1<<ny)-1
        for _,left,_,gates in rows:
            allowed &= gates[left[a]]
            if not allowed:
                break
        while allowed:
            bit = allowed & -allowed
            b = bit.bit_length()-1
            allowed -= bit
            x = left_bits[a] | right_bits[b]
            for j,left,right,_ in rows:
                v = (left[a]+right[b])%q
                require(v in (0,1), "nonbinary pivot")
                x |= v<<j
            support = [j for j in range(p) if (x>>j)&1]
            require(all(sum(first[(i-j)%p] for j in support)%q==0 for i in range(p)),
                    "codeword fails original cyclic equations")
            binary.add(x)
    ring = (1<<p)-1
    expected = {0,ring}
    if p == 59:
        # For this sign of the eigenvalue, the nonresidues give the weight-29 seed.
        seed = [j for j in range(1,p) if chi(j)<0]
        for j in range(p):
            x = sum(1<<((i+j)%p) for i in seed)
            expected.update((x,ring^x))
    require(binary == expected, "unexpected binary QR support")
    return Counter(bin(x).count("1") for x in binary)


def norm(p, coeffs):
    # Multiplication in Z[z] on the monomial basis through degree p-2.
    n = p-1
    mat = [[coeffs[(i-j)%p]-coeffs[(p-1-j)%p] for j in range(n)] for i in range(n)]
    last, sign = 1,1
    for j in range(n-1):
        if mat[j][j] == 0:
            pivot = next((i for i in range(j+1,n) if mat[i][j]),None)
            if pivot is None:
                return 0
            mat[pivot],mat[j] = mat[j],mat[pivot]
            sign = -sign
        pivot = mat[j][j]
        for i in range(j+1,n):
            x = mat[i][j]
            for k in range(j+1,n):
                v,r = divmod(pivot*mat[i][k]-x*mat[j][k],last)
                require(r==0, "fraction-free elimination did not divide exactly")
                mat[i][k] = v
        last = pivot
    return sign*mat[-1][-1]


def prime_factors(n):
    factors = set()
    for j in range(2,isqrt(n)+1):
        if j*j>n:
            break
        if n%j==0:
            factors.add(j)
            while n%j==0:
                n//=j
    if n>1:
        factors.add(n)
    return factors


def degree_two():
    p, v = 53,23
    require(v*v%p==p-1, "wrong Frobenius representative")
    counts = Counter()
    relevant = set()
    for k in range(2,27):
        b = [0]*p
        for m,n,c in ((1,v*k,1),(k,v,-1)):
            for x in (-1,1):
                for y in (-1,1):
                    b[(x*m+y*n)%p] += c*x*y
        require(all(b[i]==b[-i%p]==b[(v*i)%p] for i in range(p)), "crossed-product invariance")
        full = norm(p,b)
        small = isqrt(isqrt(full))
        require(small > 0 and small**4 == full, "unexpected crossed-product norm")
        counts[small] += 1
        for q in prime_factors(small):
            if q % p in (v,p-v):
                require(small % (q*q)!=0, "possible common degree-four prime")
                relevant.add(q)
    require(relevant == {23,83,719}, "degree-four prime controls")
    return counts


def geometry(p):
    def distance(x):
        return min(x%p,-x%p)
    largest = max(min(max(distance(k),distance(k*r)) for k in range(1,(p+1)//2))
                  for r in range(2,(p+1)//2))
    require(largest==7,"simultaneous representative bound")
    def tri(x):
        return p-4*distance(x)
    c = [7*tri(j) for j in range(p)]
    d = [4*tri(j-p//4) for j in range(p)]
    imag = [sum(d[j]*c[(j+i)%p]-c[j]*d[(j+i)%p] for j in range(p)) for i in range(p)]
    limit = (p+1)*sum(x*x+3*y*y for x,y in zip(c,d))-sum(c)**2-3*sum(d)**2
    h = (p+1)//3
    # Normalize the first amplitude to the larger magnitude and positive sign,
    # and absorb the sign of the second into its oriented lag r.
    surviving = Counter()
    seven = []
    for a in range(1,h+1,2):
        for b in range(1,a+1,2):
            if 3*p*(a*a+b*b) > 2*(p-1)*h*h:
                continue
            for r in range(2,p-1):
                if all(9*abs(a*imag[k]+b*imag[k*r%p])<=limit for k in range(1,(p+1)//2)):
                    surviving[a,b] += 1
                    if (a,b)==(7,7):
                        seven.append(r)
    require(seven == ([] if p==53 else [3,20]), "signed equal-amplitude seven control")
    require(all(a<=7 or b<a for a,b in surviving),"large equal odd amplitudes survived")
    return surviving


def main():
    for p,q,r in ((53,7,2),(59,5,1)):
        print(p,"mod",q,"binary code weights",dict(sorted(codewords(p,q,r).items())))
    print("53 degree-13 crossed-product norms",dict(sorted(degree_two().items())))
    for p in (53,59):
        print(p,"odd amplitude/ratio counts after integer probes",dict(sorted(geometry(p).items())))


if __name__=="__main__":
    main()
