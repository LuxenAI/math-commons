"""Heuristic constants from a constrained equilibrium problem (no proof).

Model: scale by d.  A polynomial of degree d has zero-counting measure nu of mass 1 on
[0, mu], mu = m/d.  On the right part the zeros cannot be denser than the samples, so
nu = Lebesgue on a saturated interval [x*, mu]; on [0, x*] the measure is free.  With
omega the equilibrium measure of [0, x*] and Bal the balayage onto [0, x*],
    nu|[0, x*] = omega - Bal(Lebesgue on [x*, mu]),
whose density is
    f(x) = B(x) / (pi sqrt(x (x* - x))),
    B(x) = 1 - int_{x*}^{mu} sqrt(t (t - x*)) / (t - x) dt.
The density stays bounded at x* only if B(x*) = 0, that is
    I(x*, mu) := sqrt(mu (mu - x*)) + x* asinh(sqrt((mu - x*) / x*)) = 1.
For fixed mu the maximum of I over x* is mu / tanh(theta) at (mu - x*)/x* = sinh(theta)^2,
where theta tanh(theta) = 1.  So a solution exists exactly when mu >= c* := tanh(theta0).

Usage: python3 equilibrium.py [staircase output file]
"""
import math
import sys


def bisect(f, lo, hi, n=200):
    flo = f(lo)
    for _ in range(n):
        mid = (lo + hi) / 2
        if (f(mid) > 0) == (flo > 0):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def I(x, mu):
    return math.sqrt(mu * (mu - x)) + x * math.asinh(math.sqrt((mu - x) / x))


def B(x, xs, mu, n=20000):
    # substitute t = xs + s^2 to remove the square-root endpoint behaviour
    S = math.sqrt(mu - xs)
    h = S / n
    total = 0.0
    for i in range(n):
        s = (i + 0.5) * h
        t = xs + s * s
        total += math.sqrt(t) * s / (t - x) * 2 * s * h
    return 1 - total


def density(x, xs, mu):
    return B(x, xs, mu) / (math.pi * math.sqrt(x * (xs - x)))


def main():
    theta0 = bisect(lambda t: t * math.tanh(t) - 1, 1.0, 1.5)
    c = math.tanh(theta0)
    print(f"theta0 = {theta0:.12f} (theta tanh theta = 1)")
    print(f"c* = tanh(theta0) = 1/theta0 = {c:.12f};  c* artanh(c*) = {c * math.atanh(c):.12f}")
    print(f"at mu = c* the two solutions merge at x*/d = c*(1 - c*^2) = {c * (1 - c * c):.6f}")
    for mu in (1.0, 0.95, 0.9, 0.85, 0.84):
        xmax = mu / math.cosh(theta0) ** 2  # maximiser of I(., mu)
        xs = bisect(lambda x: I(x, mu) - 1, xmax, mu * (1 - 1e-12))
        grid = [xs * i / 400 for i in range(1, 400)]
        fmin, at = min((density(x, xs, mu), x) for x in grid)
        x1 = bisect(lambda x: density(x, xs, mu) - 1, 1e-6, at)
        print(f"mu = {mu:.2f}: saturation from x* = {xs:.4f}; density < 1 on ({x1:.4f}, {xs:.4f}); least density {fmin:.4f} at x = {at:.4f}")
    if len(sys.argv) > 1:
        rows = [line.split() for line in open(sys.argv[1]) if line.strip()]
        ms = {int(r[0]): int(r[1]) for r in rows}
        D = max(ms)
        dev = [ms[d] - c * d for d in range(1, D + 1)]
        print(f"exact data, 1 <= d <= {D}: m*(d) - c* d lies in [{min(dev):+.3f}, {max(dev):+.3f}]")
        for a in range(1, D + 1, 50):
            b = min(a + 49, D)
            xs_ = [ms[d] - c * d for d in range(a, b + 1)]
            print(f"  d in [{a}, {b}]: mean {sum(xs_) / len(xs_):+.3f}")


if __name__ == "__main__":
    main()
