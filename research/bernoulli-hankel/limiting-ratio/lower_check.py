"""Exact finite corroboration of the discrete-primitive obstruction."""
from fractions import Fraction as F
from math import comb


def multiply(left, right):
    out = [0] * (len(left) + len(right) - 1)
    for i, x in enumerate(left):
        for j, y in enumerate(right):
            out[i + j] += x*y
    return out


def translate(p, a):
    return [sum(c * comb(i, j) * a**(i-j)
                for i, c in enumerate(p) if i >= j) for j in range(len(p))]


def difference(p, q):
    return [(p[i] if i < len(p) else 0) - (q[i] if i < len(q) else 0)
            for i in range(max(len(p), len(q)))]


def positive_on_interval(p, a, b):
    # Substitute x=a+(b-a)y/(1+y) and multiply by (1+y)^n.
    n = len(p)-1
    local = translate(p, a)
    coefficients = [sum(local[i]*(b-a)**i*comb(n-i, j-i)
                        for i in range(j+1)) for j in range(n+1)]
    return all(x > 0 for x in coefficients)


def bernoulli_at(m, n):
    values = [F(1)]
    for k in range(1, n+1):
        values.append(m**k - sum(F(comb(k,j), k-j+1)*v
                                 for j, v in enumerate(values)))
    return values


def test_witness():
    m, k = 10, 5
    # P=(x-1)^2+4. Every conjugate pair has its projection inside the grid.
    P = [5, -2, 1]
    factor = [0]*(2*k+1) + multiply(P, P)
    grid = [1]
    for j in range(m):
        grid = multiply(grid, [-j, 1])
    grid2 = multiply(grid, grid)
    end2 = [m*m, -2*m, 1]
    Q = multiply(multiply(grid2, end2), factor)
    bracket = difference(multiply([1,2,1],translate(factor, 1)),
                         multiply(end2, factor))
    q = difference(translate(Q, 1), Q)
    assert multiply(bracket, grid2) == q
    assert all(positive_on_interval(bracket, i, i+1) for i in range(m))
    # Outside [0,m], the monotone quadratic factors prove the bracket signs.
    data = bernoulli_at(m, len(q))
    direct = sum(F(coeff)*data[i+1]/(i+1) for i, coeff in enumerate(q))
    primitive = -sum(F(coeff,i+1) for i, coeff in enumerate(Q))
    assert sum(coeff*m**i for i,coeff in enumerate(Q)) == 0
    assert direct == primitive < 0
    print(f"Grid m={m}: polynomial identity, ten positive Bernstein enclosures, "
          f"and the strictly negative exact moment all passed.")


def critical_constant_bracket():
    # arctanh(c)=sum c^(2j+1)/(2j+1). Bound the remaining positive series by a geometric tail.
    left, right = F(833556559,10**9), F(833556560,10**9)
    n = 70
    for c, upper_case in ((left, False), (right, True)):
        partial = sum(c**(2*j+2)/(2*j+1) for j in range(n))
        tail = c**(2*n+2)/((2*n+1)*(1-c*c))
        assert partial > 1 if upper_case else partial + tail < 1
    print("Certified 0.833556559 < c < 0.833556560 using rational series bounds.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled.")
    test_witness()
    critical_constant_bracket()
