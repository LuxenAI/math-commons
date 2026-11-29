"""Fresh direct rational checks of two exact threshold formulas and four witnesses."""
from math import comb, gcd
from flint import fmpq, fmpq_mat, fmpz_mat


def identity(n):
    return fmpq_mat([[int(i == j) for j in range(n)] for i in range(n)])


def submatrix(mat, indices):
    return fmpq_mat([[mat[i, j] for j in indices] for i in indices])


def moments(d, m):
    out = []
    for k in range(1, 2*d+2):
        out.append(sum(comb(k,l) * fmpq.bernoulli(l) * m**(k-l)
                       for l in range(k+1)) / k)
    return fmpq_mat([[out[i+j] for j in range(d+1)] for i in range(d+1)])


def signs_leading(mat):
    return [int((det > 0) - (det < 0))
            for size in range(1, mat.nrows()+1)
            for det in [submatrix(mat, range(size)).det()]]


def both_formulas(d):
    n = d+1
    brute = next(m for m in range(1, n+1) if min(signs_leading(moments(d, m))) == 1)
    vand = fmpq_mat([[j**i for j in range(n)] for i in range(n)])
    schur = identity(n) - vand.transpose() * moments(d, n).inv() * vand
    common = 1
    for entry in schur.entries():
        den = int(entry.denom())
        common = common // gcd(common, den) * den
    c = [[int(schur[i,j]*common) for j in range(n)] for i in range(n)]
    mnorm = max(2, max(sum(map(abs, row)) for row in c))
    base = 1+(2*mnorm)**n
    scaled = fmpz_mat([[-entry * base**j for j,entry in enumerate(row)] for row in c])
    coeff = scaled.charpoly().coeffs()
    suffixes = [submatrix(fmpq_mat(c),range(j,n)).det() for j in range(n)] + [1]
    assert all((a<0) == (b<0) and a and b for a,b in zip(coeff,suffixes))
    assert max(i+1 for i,a in enumerate(coeff) if a<0) == brute
    eigenbase = 4*mnorm**(n+1)
    symmetric = fmpq_mat([[c[i][j] * eigenbase**(i+j) for j in range(n)] for i in range(n)])
    center = fmpq(eigenbase)**(2*(brute-1))
    lower = symmetric + (center/eigenbase)*identity(n)
    upper = symmetric + (center*eigenbase)*identity(n)
    assert -1 in signs_leading(lower)
    assert min(signs_leading(upper)) == 1
    print("degree",d,"threshold",brute,"coefficient and strict spectrum tests passed",flush=True)


def witness(d, r):
    low = signs_leading(moments(d,r-1))
    high = signs_leading(moments(d,r))
    assert -1 in low and min(high) == 1
    print("degree",d,"threshold",r,"first negative leading determinant order",low.index(-1)+1,flush=True)


if __name__ == "__main__":
    for degree in range(7):
        both_formulas(degree)
    for degree, threshold in ((2,3), (13,11), (24,20), (35,30)):
        witness(degree, threshold)
