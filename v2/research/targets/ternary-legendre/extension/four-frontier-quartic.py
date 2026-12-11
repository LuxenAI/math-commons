"""Recover the biquadratic projection of an integral four-edit spectral factor."""
import json, runpy
from pathlib import Path
from math import prod, isqrt
root = Path(__file__).resolve().parent
nlib = runpy.run_path(str(root / 'four-frontier-norm.py'))
need = nlib['need']

def relative(p, sites, e):
    """Reconstruct twice the coordinates of the real quadratic group norm."""
    d = p if p % 4 == 1 else 3 * p
    (tables, _) = nlib['split'](p)
    half = (p - 1) // 2
    maxval = 2 * (4 * (p + 1) // 3) ** half
    s = t = 0
    m = 1
    for (q, w) in tables:
        h = [1, 1]
        g = 0
        for j in range(1, p):
            c = pow(j, half, p) != 1
            g += (1 - 2 * c) * w[3 * j]
            z = [(3 * j * i + p * v) % (3 * p) for (i, v) in zip(sites, e)]
            a = sum(((-1) ** v * w[k] for (v, k) in zip(e, z)))
            b = sum(((-1) ** v * w[-k] for (v, k) in zip(e, z)))
            h[c] = h[c] * (4 * (p + 1) // 3 - a * b) % q
        R = g if d == p else (1 + 2 * w[p]) * g
        need(R ** 2 % q == d % q, 'Gauss orientation')
        sr = (h[0] + h[1]) % q
        tr = (h[0] - h[1]) * pow(R, -1, q) % q
        s += m * ((sr - s) * pow(m, -1, q) % q)
        t += m * ((tr - t) * pow(m, -1, q) % q)
        m *= q
        if m > 2 * maxval:
            break
    need(m > 2 * maxval, 'CRT bound')
    s = s if 2 * s <= m else s - m
    t = t if 2 * t <= m else t - m
    return (s, t)

def ep(a, b):
    (x, y) = a
    (u, v) = b
    return (x * u - y * v, x * v + y * u - y * v)

def ewp(x, k):
    v = (1, 0)
    while k:
        if k % 2:
            v = ep(v, x)
        x = ep(x, x)
        k //= 2
    return v

def e_candidates(p, sites, key, fs):
    """Return the exact Eisenstein generators passing the rational residue conditions."""
    states = {ewp((0, -1), i) for i in range(6)}
    (pp, tw, th) = nlib['projection_targets'](p, sites, key)
    for (q, e) in fs.items():
        if q % 3 == 2:
            if e % 2:
                return []
            terms = [(q ** (e // 2), 0)]
        elif q == 3:
            terms = [ewp((1, -1), e)]
        else:
            (a, b) = nlib['eisenstein_generator'](q)
            order = 1 if q == p else next((j for j in range(1, p) if pow(q, j, p) == 1))
            terms = [ep(ewp((a, b), i), ewp((a - b, -b), e - i)) for i in range(0, e + 1, order) if (e - i) % order == 0]
        states = {ep(v, z) for v in states for z in terms}
    return [(2 * a - b, b) for (a, b) in states if (a % p, b % p) in pp and a % 2 + 2 * (b % 2) == tw and ((a + b) % 3 == th)]
from itertools import product

def gamma_lifts(p, n, T, M, b):
    """Recover all integral generators with these three exact quadratic projections."""
    (U, v) = T
    (m, f) = M
    (y, g) = b
    d = -3 * p if p % 4 == 1 else -p
    D = p if p % 4 == 1 else 3 * p
    c = -3 if p % 4 == 1 else 1
    (val, rem) = divmod(m * y * U + c * D * f * g * v, 2 * n)
    if rem:
        return
    rs = []
    for (s, rad) in ((m + y + U, 1), (m - y - U, -3), (-m + y - U, d), (-m - y + U, D)):
        (x, remainder) = divmod(val + 2 * s, rad)
        if remainder or x < 0 or isqrt(x) ** 2 != x:
            return
        r = isqrt(x)
        rs.append((r, -r) if r else (0,))

    def mult(x, y):
        (a, b, h, k) = x
        (A, B, H, K) = y
        return (a * A - 3 * b * B + d * h * H + D * k * K, a * B + b * A + d // c * (h * K + k * H), a * H + h * A - 3 // c * (b * K + k * B), a * K + k * A + c * (b * H + h * B))
    for z in product(*rs):
        (a, b, h, k) = z
        if mult(z, (a, b, -h, -k)) != (8 * m, 8 * f, 0, 0):
            continue
        if mult(z, (a, -b, h, -k)) != (8 * y, 0, 8 * g, 0):
            continue
        if mult(z, (a, -b, -h, k)) != (8 * U, 0, 0, 8 * v):
            continue
        (h, k) = (k, h) if p % 4 == 1 else (h, k)
        coeff = (a + b - h - k, 2 * (b - k), 2 * (h + k), 4 * k)
        if all((x % 4 == 0 for x in coeff)):
            yield tuple((x // 4 for x in coeff))

def small_ring(p, sites, key):
    """Compute the required generator residues at two and at the conductor prime."""
    from functools import partial
    prod2 = partial(nlib['binary_cyclic_product'], p=p)

    def binary_mul(x, y):
        (a, b) = x
        (c, d) = y
        cross = prod2(b, d)
        return (prod2(a, c) ^ cross, prod2(a, d) ^ prod2(b, c) ^ cross)
    squares = {j * j % p for j in range(1, p)}
    target = (1, 0)
    tau = prod2(1, 1 ^ sum((1 << x for x in squares)))
    for j in squares:
        alpha = [0, 0]
        for (site, x) in zip(sites, key):
            for i in (0, 1):
                if x % 3 + 1 & 1 << i:
                    alpha[i] ^= 1 << j * site % p
        target = binary_mul(target, alpha)
    h = (p + 1) // 3
    (x, y) = zip(*(nlib['short']['ARROWS'][i] for i in key))
    pp = set()
    roots = [nlib['power']((0, 1), i, p) for i in range(3)]
    den = nlib['power']((1, -1), p * p - 2, p)
    for u in range(3):
        c = [h - (i == u) - x.count(i) for i in range(3)]
        sizes = [c[i] + y.count(i) for i in range(3)]
        if min(c) < 0 or sorted(sizes) != [h - 1, h, h]:
            continue
        v = sizes.index(h - 1)
        r = nlib['mul'](tuple((-a - b for (a, b) in zip(roots[u], roots[v]))), den, p)
        pp.add(nlib['power'](r, (p - 1) // 2, p))
    return (tau, target, pp)

def gamma_residues(p, element, local):
    (tau, target, pp) = local
    (a, b, c, d) = element
    val2 = (a % 2 ^ (tau if c % 2 else 0), b % 2 ^ (tau if d % 2 else 0))
    valp = ((a + c * pow(2, -1, p)) % p, (b + d * pow(2, -1, p)) % p)
    return val2 == target and valp in pp

def examine(p, shape, phase, factors):
    sites = nlib['short']['positions'](shape)
    changes = tuple(map(int, phase))
    n = prod((q ** e for (q, e) in factors.items()))
    T = relative(p, sites, changes)
    D = p if p % 4 == 1 else 3 * p
    need(T[0] > 0 and T[0] ** 2 - D * T[1] ** 2 == 4 * n, 'relative norm mismatch')
    M = e_candidates(p, sites, changes, factors)
    B = {(2 * a + b, b) for (a, b) in nlib['oriented_vectors'](p, sites, changes, factors)}
    residue = small_ring(p, sites, changes)
    lifts = {g for m in M for b in B for g in gamma_lifts(p, n, T, m, b)}
    return [len(M), len(B), len(lifts), sum((gamma_residues(p, g, residue) for g in lifts))]

def controls():
    """Derive three projections independently in the omega, tau product basis."""
    from flint import fmpz
    from random import Random
    rng = Random(906829)
    count = 0
    for p in (5, 11, 53, 59):
        q = p if p % 4 == 1 else -p

        def tau(x):
            (a, b, c, d) = x
            return (a + c, b + d, -c, -d)

        def omega(x):
            (a, b, c, d) = x
            return (a - b, -b, c - d, -d)

        def multiply(x, y):
            v = ep(x[:2], y[:2])
            w = ep(x[2:], y[2:])
            u = ep(x[:2], y[2:])
            s = ep(x[2:], y[:2])
            return (v[0] + (q - 1) // 4 * w[0], v[1] + (q - 1) // 4 * w[1], u[0] + s[0] + w[0], u[1] + s[1] + w[1])

        def basis(x):
            (a, b, c, d) = x
            return (4 * a - 2 * b + 2 * c - d, 2 * b + d, 2 * c - d, d)
        for _ in range(48):
            element = tuple((rng.randint(-8, 8) for j in range(4)))
            if not any(element):
                continue
            m = basis(multiply(element, tau(element)))
            b = basis(multiply(element, omega(tau(element)) if p % 4 == 1 else omega(element)))
            t = basis(multiply(element, omega(element) if p % 4 == 1 else omega(tau(element))))
            M = (m[0] // 2, m[1] // 2)
            B = (b[0] // 2, b[3 if p % 4 == 1 else 2] // 2)
            T = (t[0] // 2, t[2 if p % 4 == 1 else 3] // 2)
            n = (M[0] ** 2 + 3 * M[1] ** 2) // 4
            got = set(gamma_lifts(p, n, T, M, B))
            need(got == {element, tuple((-v for v in element))}, 'quartic generator recovery')
            count += 1
    actual = 0
    for shape in nlib['short']['SHAPES']:
        for key in nlib['short']['templates'](5, shape):
            words = nlib['short']['brute'](5, shape, key)[1]
            if not words:
                continue
            sites = nlib['short']['positions'](shape)
            n = nlib['crt_norm'](5, sites, key)
            fs = {int(q): int(e) for (q, e) in fmpz(n).factor()}
            need(examine(5, shape, nlib['short']['packed_key'](key), fs)[-1] > 0, 'rejected genuine pair')
            actual += len(words)
    print(count, 'independent quartic generators recovered up to sign;', actual, 'genuine pairs pass')
if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--controls', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.controls:
        controls()
    if args.check:
        old = json.loads((root / 'four-frontier-norm.json').read_text())
        receipt = json.loads((root / 'four-frontier-quartic.json').read_text())
        for p in (53, 59):
            got = []
            for (shape, k, provided) in old[str(p)]['complete_pass']:
                fs = {int(q): e for (q, e) in provided}
                got.append([shape, k, *examine(p, shape, k, fs)])
            need(got == receipt[str(p)], 'quartic receipt mismatch')
            print(p, len(got), 'complete candidates,', sum((r[-1] == 0 for r in got)), 'excluded')
