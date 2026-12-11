"""Independent field-free checks of the winding construction and its Fourier bounds."""
import argparse
from fractions import Fraction
from pathlib import Path
import re


def cos_interval(x, error):
    # Taylor's theorem at zero for real arguments. |cos'| and every derivative <= 1.
    power = Fraction(1)
    result = power
    for j in range(1, 14):
        power *= -x*x / ((2*j-1)*(2*j))
        result += power
    radius = error + abs(power * x / 27)
    return result-radius, result+radius


def atan_interval(q):
    z = Fraction(1, q)
    terms = [(-1)**j * z**(2*j+1) / (2*j+1) for j in range(7)]
    total = sum(terms)
    return total-z**15/15, total


def certified_grids(source_name="winding-construction.cpp", scale=4096):
    # Machin's formula. Bounds follow directly from the alternating series.
    a, b = atan_interval(5), atan_interval(239)
    lo, hi = 16*a[0]-4*b[1], 16*a[1]-4*b[0]
    grid = {}
    source = Path(__file__).with_name(source_name).read_text()
    for pp, values in re.findall(r"case (\d+): return \{([\d,\-]+)\};", source):
        p = int(pp)
        grid[p] = list(map(int, values.split(",")))
        assert len(grid[p]) == (p+1)//2
        for j, c in enumerate(grid[p]):
            left, right = cos_interval(2*j*lo/p, 2*j*(hi-lo)/p)
            assert c-1 < scale*left <= scale*right < c+1
    assert set(grid) == {5, 11, 17, 53, 59}
    return grid


def profiles(word):
    p = len(word)
    return [tuple(sum((word[(j+s)%p]-word[j]) % 3 == d for j in range(p))
                  for d in range(3)) for s in range(p)]


def winding(word):
    return [(c[1]-c[2])//3 for c in profiles(word)]


def dot_shift(a, b):
    return [sum(a[(i+s)%len(a)]*b[i] for i in range(len(a))) for s in range(len(a))]


def convolve(a, b):
    return [sum(a[(s-i)%len(a)]*b[i] for i in range(len(a))) for s in range(len(a))]


def masks(word):
    return [int(c==0) for c in word], [int(c==1) for c in word]


def derivative_check(first, second, expected):
    x, y = list(map(int,first)),list(map(int,second))
    p=len(x)
    a,b = masks(x)
    c,d = masks(y)
    assert a!=c and all(z==v[-i%p] for v in (a,c) for i,z in enumerate(v))
    assert all(not a[i]*c[(i+1)%p] and not a[i]*c[(i-1)%p] for i in range(p))
    for i in range(p):
        assert b[i]-b[-i%p] == c[(i-1)%p]-c[(i+1)%p]
        assert d[i]-d[-i%p] == a[(i+1)%p]-a[(i-1)%p]
    px,py=profiles(x),profiles(y)
    combined=[[j+k for j,k in zip(u,v)] for u,v in zip(px,py)]
    assert any(v[1]!=v[2] for v in px)
    assert all(v[1]==v[2] for v in combined)
    error=sum((v[0]-v[1]+2)**2 for v in combined[1:])
    assert error==expected
    # Independent, exact group-ring version of the Fourier identity. Reducing
    # modulo J permits a constant offset in the coefficients from the zero mode.
    coeff = [0]*p
    coeff[0],coeff[2],coeff[-2] = 5,-1,-1
    def even(a,b):
        t=[2*y+x-1 for x,y in zip(a,b)]
        return [(t[i]+t[-i%p])//2 for i in range(p)]
    u,v = even(a,b),even(c,d)
    anchored=convolve(coeff,[x+y for x,y in zip(dot_shift(a,a),dot_shift(c,c))])
    formula=[3*(e+f+g) for e,f,g in zip(anchored,dot_shift(u,u),dot_shift(v,v))]
    assert len({t-4*(v[0]-v[1]) for t,v in zip(formula,combined)})==1
    return error


def control11():
    rows = ("12010220201","00211221210")
    x,y = [list(map(int,w)) for w in rows]
    a,b=masks(x);c,d=masks(y)
    assert all(v[i]==v[-i%11] for v in (a,c) for i in range(11))
    assert any(winding(x)) and any(winding(y))
    assert all(tuple(u+v for u,v in zip(k,l))==(6,8,8) for k,l in zip(profiles(x)[1:],profiles(y)[1:]))
    # Compare each computed single-column parity with the physical Gram after a flip.
    def parity(b,d):
        rows=[[0 if A[i] else 1 if B[i] else 2 for i in range(11)] for A,B in ((a,b),(c,d))]
        z=[sum(uu[0] for uu in both)-6 for both in zip(*[profiles(r) for r in rows])]
        assert all(not (v%2) for v in z[1:])
        return [(v//2)%2 for v in z[1:]]
    for A,B,side in ((a,b,0),(c,d,1)):
        for j in range(1,6):
            if A[j] or B[j]!=B[-j]:continue
            K=[int(i in (j,11-j)) for i in range(11)]
            change=convolve(K,[K[i]^A[i]^B[i]^B[-i%11] for i in range(11)])
            new=[v^k for v,k in zip(B,K)]
            out=parity(b,new) if side else parity(new,d)
            assert out==[t%2 for t in change[1:]]
    return rows


def audit_lifts(file):
    rows = []
    summary = None
    for line in file:
        if line.startswith("lift "):
            rows.append(tuple(map(int, line.split()[1:])))
        elif line.startswith("quartic "):
            assert summary is None
            summary = line.split()
        else:
            raise ValueError("unrecognized audit record")
    assert len(rows) == len(set(rows)) == 50
    assert summary is not None and summary[1:4] == ["centered=126544275", "spectral=593996", "matrix=593996"]
    assert summary[5:] == ["integer=102", "balanced=50", "50", "0", "0", "0", "0"]
    for p, a, b, c, d, nx, ny in rows:
        assert p == 53
        anchors, bases = [], []
        for A, B, target in ((a,b,nx),(c,d,ny)):
            am = [(A>>i)&1 for i in range(p)]
            bm = [(B>>i)&1 for i in range(p)]
            assert not (A&B) and (sum(am),target) in ((17,18),(18,17),(18,18))
            assert all(am[i] == am[-i%p] for i in range(p))
            assert all(not (bm[i] and bm[-i%p]) for i in range(1,p//2+1))
            remain = target-sum(bm)
            assert remain>=0 and remain%2==0
            assert remain//2<=sum(not (am[i] or bm[i] or bm[-i]) for i in range(1,27))
            anchors.append(am); bases.append(bm)
        def physical():
            words = [[0 if A[i] else 1 if B[i] else 2 for i in range(p)] for A,B in zip(anchors,bases)]
            combined = [tuple(v+w for v,w in zip(l,r)) for l,r in zip(*map(profiles,words))]
            assert all(c[1]==c[2] and c[0]%2==0 for c in combined[1:])
            return sum((((c[0]-34)//2)%2)<<j for j,c in enumerate(combined[1:27]))
        target = physical()
        pivots = {}
        def reduce(bits):
            while bits and bits.bit_length() in pivots:
                bits ^= pivots[bits.bit_length()]
            return bits
        for A,B in zip(anchors,bases):
            for j in range(1,27):
                if A[j] or B[j] or B[-j]: continue
                B[j] = B[-j] = 1
                column = reduce(physical() ^ target)
                B[j] = B[-j] = 0
                if column: pivots[column.bit_length()] = column
        assert reduce(target)
    return len(rows)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lifts", type=argparse.FileType("r"))
    args = parser.parse_args()
    if args.lifts:
        print("direct physical parity rejected all branches", audit_lifts(args.lifts))
    certified_grids()
    certified_grids("winding-construction-runs.cpp", 1<<24)
    print("certified rational cosine enclosures for 5, 11, 17, 53, 59")
    print("exact physical targets and parity columns at 11",*control11())
    for rows in (
        ("02010000012022112111222120120211222211121201100000201",
         "21011221221020020001212010210202121000200102111222101",1656),
        ("00120201221101000120221012222111221102220110002012112020110",
         "12210102100102122210201221020000201122010211222020011010211",2016),
    ):
        print("exact derivative windings and Gram formula",len(rows[0]),derivative_check(*rows))
