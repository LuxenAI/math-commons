# Exact integer checks, independent of sympy and of the author's code.
import itertools, math
from functools import lru_cache

# 1. E exactly as Lean defines it (Nat with truncated subtraction).
@lru_cache(maxsize=None)
def E(n, k):
    if n == 0:
        return 1 if k == 0 else 0
    if k == 0:
        return E(n-1, 0)
    kk = k - 1; nn = n - 1
    return (kk + 2) * E(nn, kk + 1) + max(nn + 1 - kk, 0) * E(nn, kk)

# sanity: rows and permutation counts
print([[E(n,k) for k in range(n+1)] for n in range(4)])
for N in range(0, 8):
    cnt = [0]*(N+1)
    for perm in itertools.permutations(range(N+1)):
        cnt[sum(perm[i] > perm[i+1] for i in range(N))] += 1
    assert cnt == [E(N,k) for k in range(N+1)], N
    assert E(N, N+1) == 0 and E(N, N+5) == 0
# closed form A(N+1 letters, k descents) = sum_{i=0}^{k} (-1)^i C(N+2,i) (k+1-i)^{N+1}
for N in range(0, 70):
    for k in range(0, N+1):
        assert E(N,k) == sum((-1)**i * math.comb(N+2, i) * (k+1-i)**(N+1) for i in range(k+1)), (N,k)
print('E matches permutation counts (n<=7) and closed form (n<70)')

def e(n, k):
    return 0 if k < 0 else E(n, k)

# integer-coefficient recurrence for all integer k (C0)
for n in range(0, 70):
    for k in range(-5, n+8):
        assert e(n+1,k) == (k+1)*e(n,k) + (n+2-k)*e(n,k-1), (n,k)
print('C0 integer recurrence holds for n<70, -5<=k<=n+7')

F  = lambda n,k: e(n,k)*e(n+1,k+1) - e(n,k+1)*e(n+1,k)
G  = lambda n,k: e(n,k)*e(n+1,k) - e(n,k-1)*e(n+1,k+1)
H  = lambda n,k: e(n,k-1)*e(n+1,k+1) - e(n,k+1)*e(n+1,k-1)
Hp = lambda n,k: e(n,k)*e(n+1,k-1) - e(n,k-2)*e(n+1,k+1)
D  = lambda n,c: E(n,c)*E(n+1,c+1) - E(n,c+1)*E(n+1,c)   # Lean solid2

N = 60
for n in range(0, N+1):
    for k in range(-4, N+5):
        assert F(n,k) >= 0 and G(n,k) >= 0 and H(n,k) >= 0 and Hp(n,k) >= 0, (n,k)
    for c in range(0, N+1):
        assert E(n,c) <= E(n+1,c)
        assert D(n,c) <= D(n+1,c), (n,c)
        assert D(n,c) == F(n,c)
print('n,c<=60: F,G,H,H\' >= 0 (k in [-4,64]); E(n,c)<=E(n+1,c); D(n,c)<=D(n+1,c); D==F')

# boundary vanishing claims
for n in range(0, 40):
    for k in range(-6, n+10):
        if k < 0 or k > n+1:
            assert H(n,k) == 0, ('H', n, k)
            if k < 0 or k > n+1:
                assert F(n+1,k) == 0 and F(n,k) == 0 and G(n+1,k) == 0, ('FG', n, k)
        if k <= 0 or k > n+2:
            assert Hp(n,k) == 0, ('Hp', n, k)
        if k == n+1: assert H(n,k) == 0
        if k == n+2: assert Hp(n,k) == 0
print('boundary vanishing claims hold for n<40')
# where is D strictly increasing / equality?
eq = [(n,c) for n in range(0,30) for c in range(0,n+3) if D(n,c)==D(n+1,c)]
print('equality cases (n<30, c<=n+2):', eq[:20], len(eq))

# 2. Grid proof of (star),(star-star) as polynomial identities (deg<=3 in n,c; deg<=2 in p,q,r,s).
def check_grid():
    pts_nc = range(-3, 4)       # 7 points > degree 3
    pts_v = range(-2, 2)        # 4 points > degree 2
    for n_, c_ in itertools.product(pts_nc, repeat=2):
        for p, q, r, s in itertools.product(pts_v, repeat=4):
            m = n_ - c_; j = n_ + 1 - c_
            bm1 = c_*q + (n_+3-c_)*p
            b0 = (c_+1)*r + (n_+2-c_)*q
            b1 = (c_+2)*s + (n_+1-c_)*r
            d0 = (c_+1)*b0 + (n_+3-c_)*bm1
            d1 = (c_+2)*b1 + (n_+2-c_)*b0
            Fc = r*b1 - s*b0; Fcm1 = q*b0 - r*bm1; Gc = r*b0 - q*b1; Gcm1 = q*bm1 - p*b0
            Hc = q*b1 - s*bm1; Hpc = r*bm1 - p*b1
            F1 = b0*d1 - b1*d0; G1 = b0*d0 - bm1*d1
            assert 2*F1 == 2*Fc + 2*(m+2)**2*Fcm1 + 2*(c_*c_+3*c_+1)*Fc + 2*(c_+1)*Gc + (c_+2)*(2*m+5)*Hc + (m+3)*Hpc
            assert 2*G1 == 2*(j*j+3*j+2)*Gcm1 + 2*(c_+1)**2*Gc + 2*(j+1)*Fcm1 + (j+2)*(2*c_+3)*Hpc + (c_+2)*Hc
check_grid(); print('grid verification of (star),(star-star): OK')

# 3. coefficient sign analysis on the claimed range and just outside it
def coeffs(n_, c_):
    m = n_-c_; j = n_+1-c_
    return dict(star=[(m+2)**2, c_*c_+3*c_+1, c_+1, (c_+2)*(2*m+5), m+3],
                star2=[j*j+3*j+2, (c_+1)**2, j+1, (j+2)*(2*c_+3), c_+2])
for n_ in range(0, 80):
    for c_ in range(0, n_+2):
        cf = coeffs(n_, c_)
        assert all(x >= 0 for x in cf['star']) and all(x >= 0 for x in cf['star2']), (n_, c_)
print('all coefficients >= 0 for 0<=c<=n+1, n<80')
print('c=-1 star coeffs', coeffs(5,-1)['star'], '; c=n+2 star coeffs', coeffs(5,7)['star'], 'star2', coeffs(5,7)['star2'])
