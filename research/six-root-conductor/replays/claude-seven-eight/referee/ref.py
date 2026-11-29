"""Independent exact arithmetic for sums of N-th roots of unity (standard exponents:
k stands for exp(2 pi i k / N)).  Does not import anything from the repository."""
from math import gcd
import cmath, math

def polymul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return out

def polydiv_exact(a, b):
    a = a[:]
    q = [0] * (len(a) - len(b) + 1)
    for i in range(len(a) - len(b), -1, -1):
        c = a[i + len(b) - 1] // b[-1]
        assert c * b[-1] == a[i + len(b) - 1]
        q[i] = c
        for j, y in enumerate(b):
            a[i + j] -= c * y
    assert not any(a)
    return q

_PHI = {}
def cyclotomic(n):
    if n not in _PHI:
        num = [-1] + [0] * (n - 1) + [1]
        for d in range(1, n):
            if n % d == 0:
                num = polydiv_exact(num, cyclotomic(d))
        _PHI[n] = num
    return _PHI[n]

def euler_phi(n):
    return sum(1 for i in range(1, n + 1) if gcd(i, n) == 1)

class Cyc:
    def __init__(self, N):
        self.N = N
        self.phi = cyclotomic(N)
        self.deg = len(self.phi) - 1
        # table[e] = x^e mod Phi_N
        tab = []
        v = [0] * self.deg
        v[0] = 1
        for e in range(N):
            tab.append(tuple(v))
            w = [0] + v
            top = w.pop()
            if top:
                for i in range(self.deg):
                    w[i] -= top * self.phi[i]
            v = w
        self.tab = tab
        self.units = [t for t in range(1, N + 1) if gcd(t, N) == 1]
        self.z = [cmath.exp(2j * math.pi * k / N) for k in range(N)]

    def vec(self, exps):
        acc = [0] * self.deg
        for e in exps:
            for i, c in enumerate(self.tab[e % self.N]):
                if c:
                    acc[i] += c
        return tuple(acc)

    def fsum(self, exps):
        return sum(self.z[e % self.N] for e in exps)

    def proj_syms(self, exps):
        """Exact list of (t, k) with t(S) = zeta_N^k * S; N must be even so that all
        roots of unity of Q(zeta_N) are N-th roots."""
        N = self.N
        assert N % 2 == 0
        S = self.fsum(exps)
        v0 = None
        out = []
        aS = abs(S)
        if aS < 1e-9:
            if not any(self.vec(exps)):
                return None
        for t in self.units:
            img = [(t * e) % N for e in exps]
            St = self.fsum(img)
            if abs(abs(St) - aS) > 1e-7:
                continue
            ang = cmath.phase(St / S) * N / (2 * math.pi)
            k = round(ang)
            if abs(ang - k) > 1e-5:
                continue
            k %= N
            if self.vec(img) == self.vec([(k + e) % N for e in exps]):
                out.append((t, k))
        return out

    def ratio_conductor(self, exps):
        g = self.N
        for e in exps:
            g = gcd(g, (e - exps[0]) % self.N)
        return self.N // g

    def pg_order(self, exps):
        """|PG(X)| computed in Gal(Q_M/Q), M the ratio conductor."""
        syms = self.proj_syms(exps)
        if syms is None:
            return None
        M = self.ratio_conductor(exps)
        num = len(syms) * euler_phi(M)
        den = len(self.units)
        assert num % den == 0, (exps, len(syms), M)
        return num // den, M

    def stabilizer(self, exps):
        a = self.vec(exps)
        return [t for t in self.units if self.vec([(t * e) % self.N for e in exps]) == a]

    def conductor_index(self, exps):
        H = set(self.stabilizer(exps))
        N = self.N
        divs = [d for d in range(1, N + 1) if N % d == 0]
        cond = None
        for d in divs:
            if all(t in H for t in self.units if (t - 1) % d == 0):
                cond = d
                break
        if cond % 4 == 2:
            cond //= 2
        return cond, len(H) * euler_phi(cond) // len(self.units), len(H)
