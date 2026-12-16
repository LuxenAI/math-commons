# Independent symbolic re-derivation of (star), (star-star) and the chain identities.
import sympy as sp
n, c, p, q, r, s = sp.symbols('n c p q r s')
m = n - c
j = n + 1 - c
# row n entries a_{c-2..c+1} = p,q,r,s ; extend with free symbols for a_{c-3}, a_{c+2} to be safe
a = {-2: p, -1: q, 0: r, 1: s}
# Recurrence e(N+1,k) = (k+1) e(N,k) + (N+2-k) e(N,k-1), offsets relative to c
def nxt(row, N, offs):
    out = {}
    for o in offs:
        k = c + o
        out[o] = sp.expand((k+1)*row[o] + (N+2-k)*row[o-1])
    return out
b = nxt(a, n, [-1, 0, 1])          # row n+1 at c-1, c, c+1
print('b_{c-1} =', sp.factor(b[-1] - (c*q + (m+3)*p)) == 0,
      'b_c =', sp.expand(b[0] - ((c+1)*r + (m+2)*q)) == 0,
      'b_{c+1} =', sp.expand(b[1] - ((c+2)*s + (m+1)*r)) == 0)
d = nxt(b, n+1, [0, 1])            # row n+2 at c, c+1
print('e(n+2,c) ok', sp.expand(d[0] - ((c+1)*b[0] + (m+3)*b[-1])) == 0,
      'e(n+2,c+1) ok', sp.expand(d[1] - ((c+2)*b[1] + (m+2)*b[0])) == 0)
A = a; B = b
F_c   = A[0]*B[1]  - A[1]*B[0]      # F(n,c)
F_cm1 = A[-1]*B[0] - A[0]*B[-1]     # F(n,c-1)
G_c   = A[0]*B[0]  - A[-1]*B[1]     # G(n,c)
G_cm1 = A[-1]*B[-1] - A[-2]*B[0]    # G(n,c-1)
H_c   = A[-1]*B[1] - A[1]*B[-1]     # H(n,c)
Hp_c  = A[0]*B[-1] - A[-2]*B[1]     # H'(n,c)
F1 = B[0]*d[1] - B[1]*d[0]          # F(n+1,c)
G1 = B[0]*d[0] - B[-1]*d[1]         # G(n+1,c)
star = 2*F_c + 2*(m+2)**2*F_cm1 + 2*(c**2+3*c+1)*F_c + 2*(c+1)*G_c + (c+2)*(2*m+5)*H_c + (m+3)*Hp_c
print('(star) diff =', sp.expand(2*F1 - star))
star2 = 2*(j**2+3*j+2)*G_cm1 + 2*(c+1)**2*G_c + 2*(j+1)*F_cm1 + (j+2)*(2*c+3)*Hp_c + (c+2)*H_c
print('(star-star) diff =', sp.expand(2*G1 - star2))
# chain identities with fully generic symbols
k = sp.symbols('k')
x = sp.symbols('a_m2 a_m1 a_0 a_p1 a_p2')
y = sp.symbols('b_m2 b_m1 b_0 b_p1 b_p2')
aa = dict(zip(range(-2,3), x)); bb = dict(zip(range(-2,3), y))
F = lambda o: aa[o]*bb[o+1] - aa[o+1]*bb[o]
G = lambda o: aa[o]*bb[o] - aa[o-1]*bb[o+1]
H = lambda o: aa[o-1]*bb[o+1] - aa[o+1]*bb[o-1]
Hp = lambda o: aa[o]*bb[o-1] - aa[o-2]*bb[o+1]
print('H chain diff', sp.expand(aa[0]*H(0) - (aa[-1]*F(0) + aa[1]*F(-1))))
print('H\' chain diff', sp.expand(aa[-1]*Hp(0) - (aa[0]*G(-1) + aa[-2]*G(0))))
# Does a single 2(F(n+1,c)-F(n,c)) expression match ANSWER.json's summary form?
summ = 2*(n-c+2)**2*F_cm1 + 2*(c**2+3*c+1)*F_c + 2*(c+1)*G_c + (c+2)*(2*n-2*c+5)*H_c + (n-c+3)*Hp_c
print('summary identity diff', sp.expand(2*(F1 - F_c) - summ))
