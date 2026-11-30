"""An order-five local coefficient changes sign. Uses only standard Python 3."""
from itertools import combinations
from math import comb, factorial

COLUMNS = (5, 6, 7, 8, 9)


def product(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, u in enumerate(a):
        for j, v in enumerate(b):
            out[i + j] += u * v
    return out


def binomial_factor(t, k):
    return [comb(k, j) * t**j for j in range(k + 1)]


def determinant(rows):
    # Expand along the last row for every successive prefix by column subsets.
    prev = {(): 1}
    for n, row in enumerate(rows, 1):
        cur = {}
        for subset in combinations(COLUMNS, n):
            cur[subset] = sum(
                (-1)**(j+n-1) * (row[k] if k < len(row) else 0)
                * prev[subset[:j] + subset[j+1:]]
                for j, k in enumerate(subset)
            )
        prev = cur
    return prev[COLUMNS]


def local_mobius(t):
    # A single parameter is 1, and eight parameters are t.
    result = 0
    for special in (0, 1):
        for count in range(9):
            active = product(binomial_factor(1, special), binomial_factor(t, count))
            passive = product(binomial_factor(1, 1-special), binomial_factor(t, 8-count))
            rows = []
            for i in range(5):
                rows.append(product(active, passive))
                degree = len(active) - 1
                active = [(k+1)*a+(degree+2-k)*b
                          for k,(a,b) in enumerate(zip(active+[0],[0]+active))]
            result += (-1)**(9-special-count) * comb(8,count) * determinant(rows)
    return result


def local_exact_cover(t):
    # Group equal regular parameters by the number selected in each nonzero row.
    masks = [tuple((mask >> j) & 1 for j in range(4)) for mask in range(1,16)]
    counts = {(0,0,0,0): 1}
    for _ in range(8):
        new = {}
        for old, multiplicity in counts.items():
            for mask in masks:
                nxt = tuple(a+b for a,b in zip(old,mask))
                if all(a <= j for j,a in enumerate(nxt,1)):
                    new[nxt] = new.get(nxt,0) + multiplicity
        counts = new
    u = {0: [1]}
    weights = [u]
    for i in range(4):
        new = {}
        for j in range(i+2):
            a, b = u.get(j,[]), u.get(j-1,[])
            row = [0]*(i+2)
            for k,v in enumerate(a):
                row[k] += (k+1)*v
                row[k+1] += (i+j+1-k)*v
            for k,v in enumerate(b):
                row[k+1] += j*v
            new[j] = row
        weights.append(new)
        u = new
    result = 0
    for regular, multiplicity in counts.items():
        for mask in masks:
            if any(a+b > j for j,(a,b) in enumerate(zip(regular,mask),1)):
                continue
            rows = [product(binomial_factor(1,1),binomial_factor(t,8))]
            for i,(q,s) in enumerate(zip(regular,mask),1):
                remainder = product(binomial_factor(t,8-q),binomial_factor(1,1-s))
                row = product(remainder, weights[i][q+s])
                rows.append([(1+t)**q * 2**s * v for v in row])
            result += multiplicity * determinant(rows)
    return result


def polynomial(t):
    return 80640 * t**21 * (1+t)**8 * (84+1310*t+606*t**2+117*t**3-2*t**4)


def full_minor_polynomials():
    # Five consecutive derivative-recurrence rows from the seed (1+x)(1+t*x)^8.
    # Use Newton differences, binomial(x,j), to recover all degree-40 polynomials.
    grid = []
    for t in range(41):
        row = product([1,1], binomial_factor(t,8))
        minors = {(): 1}
        for i in range(5):
            cur = {}
            for subset in combinations(range(14), i+1):
                cur[subset] = sum(
                    (-1)**(j+i) * (row[k] if k < len(row) else 0)
                    * minors[subset[:j]+subset[j+1:]] for j,k in enumerate(subset)
                )
            minors = cur
            n = len(row)-1
            row = [(k+1)*a+(n+2-k)*b for k,(a,b) in enumerate(zip(row+[0],[0]+row))]
        grid.append(minors)
    scale = factorial(40)
    falling, weights = [1], []
    for j in range(41):
        weights.append([v * (scale // factorial(j)) for v in falling])
        falling = product(falling, [-j,1])
    for subset in grid[0]:
        vals = [minors[subset] for minors in grid]
        coefficients = [0]*41
        for basis in weights:
            for k,v in enumerate(basis):
                coefficients[k] += v*vals[0]
            vals = [b-a for a,b in zip(vals,vals[1:])]
        assert all(v % scale == 0 and v >= 0 for v in coefficients)
        assert any(coefficients)
    return len(grid[0])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    # Each determinant has degree at most 5*8 in t. Distinct nodes certify identity.
    assert all(local_mobius(t) == polynomial(t) for t in range(41))
    value = local_exact_cover(64)
    assert value == local_mobius(64) == polynomial(64) < 0
    print("Order-five identity certified at 41 integer nodes.")
    print("Exact-cover and subset-inversion value at t=64:", value)
    assert full_minor_polynomials() == comb(14,5)
    print("All 2002 full five-column minors of this seed pencil are positive for t>0.")
