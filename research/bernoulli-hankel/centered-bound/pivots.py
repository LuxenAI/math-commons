"""Certify finite Bernoulli and sampling inequalities with outward-rounded ball pivots."""

from math import comb
from flint import arb, ctx, fmpq, fmpq_mat


def endpoint(d):
    a = (17 * (d + 1) + 24) // 25
    return a + (1 - a) % 2


def exact_moments(d, m, form):
    """Use z = 2x-a; the midpoint junction is b=a/2."""
    a = endpoint(d)
    k = (a + 1) // 2
    assert k <= m
    nodes = [2 * j - a for j in range(k, m)]
    powers = [1] * len(nodes)
    a_power = a
    out = []
    for n in range(2 * d + 1):
        right = fmpq(a_power, 2 * (n + 1))
        left = (-1)**n * right
        samples = sum(powers)
        if form == 'sampling':
            moment = 2 * left + 3 * samples - right
        elif form == 'bernoulli':
            correction = fmpq(1 - 2**n, n + 1) * fmpq.bernoulli(n + 1)
            moment = left + samples + correction
        else:
            raise ValueError(form)
        out.append(moment)
        powers = [power * node for power, node in zip(powers, nodes)]
        a_power *= a
    return out


def pivot_sign(moments, d):
    """Certify a negative pivot or a positive matrix. Abort on an ambiguous sign."""
    ctx.prec = (24 if d >= 900 else 16) * d + 192
    row = list(map(arb, moments))
    prev = [arb(0)] * (len(row) + 2)
    prev_norm, prev_ratio = arb(1), arb(0)
    for k in range(d + 1):
        norm = row[0]
        if not norm > 0:
            if norm < 0:
                return -1, k
            raise ArithmeticError(f"pivot interval includes zero at {k}, d={d}")
        if k == d:
            return 1, d
        ratio = row[1] / norm
        alpha, beta = ratio - prev_ratio, norm / prev_norm
        # row[j] is Q(p_k(z) z^(k+j)); the previous row starts at power k-1.
        following = [row[j+2] - alpha * row[j+1] - beta * prev[j+2]
                     for j in range(len(row)-2)]
        prev, row = row, following
        prev_norm, prev_ratio = norm, ratio


def small_crosscheck():
    for d, m in ((5, 6), (8, 6), (12, 13)):
        for form in ('sampling', 'bernoulli'):
            moments = exact_moments(d, m, form)
            # Independently form the ordinary x-moments, then expand (2x-a)^n.
            a = endpoint(d)
            b = fmpq(a, 2)
            k0 = (a + 1) // 2
            ordinary = []
            for n in range(2*d+1):
                if form == 'bernoulli':
                    moment = sum(comb(n+1, i) * m**(n+1-i) * fmpq.bernoulli(i)
                                 for i in range(n+2)) / (n+1)
                else:
                    moment = (3*b**(n+1) - a**(n+1)) / (n+1)
                    moment += 3*sum(j**n for j in range(k0, m))
                ordinary.append(moment)
            for n, answer in enumerate(moments):
                assert answer == sum(comb(n,j)*2**j*(-a)**(n-j)*ordinary[j]
                                     for j in range(n+1))
            direct = (1, d)
            for k in range(d+1):
                mat = fmpq_mat([[moments[i+j] for j in range(k+1)] for i in range(k+1)])
                det = mat.det()
                if det <= 0:
                    direct = (-1 if det < 0 else 0, k)
                    break
            assert pivot_sign(moments, d) == direct


def main():
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    small_crosscheck()
    for d in (32, 64, 128, 256, 512, 1024):
        assert pivot_sign(exact_moments(d, d+1, 'sampling'), d) == (1, d)
        print(f"sampling: d={d}, m={d+1}, all pivots positive", flush=True)
    assert pivot_sign(exact_moments(200, 194, 'sampling'), 200) == (-1, 194)
    assert pivot_sign(exact_moments(200, 194, 'bernoulli'), 200) == (1, 200)
    print("d=200, m=194: first negative sampling pivot at 194; Bernoulli form positive",
          flush=True)

    # Each test at (d,m) certifies the target for m-1 <= j <= d, by nesting and shift.
    degrees = list(range(17))
    while degrees[-1] < 220:
        degrees.append(min(220, 115 * (degrees[-1] + 1) // 100))
    degrees.extend([254, 293, 338, 389, 448, 516, 540, 622, 716, 768, 904, 1024])
    covered = -1
    for d in degrees:
        m = covered + 2
        assert pivot_sign(exact_moments(d, m, 'bernoulli'), d) == (1, d)
        print(f"Bernoulli: H_{d}({m}) positive; target covered through {d}", flush=True)
        covered = d
    assert covered == 1024


if __name__ == '__main__':
    main()
