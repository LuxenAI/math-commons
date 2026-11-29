from fractions import Fraction as F
from math import comb


def g(j):
    return F(comb(2*j,j),4**j)


def eval_polys(x, limit):
    # Extract the Taylor coefficients of exp(2*x*arctan z)/sqrt(1+z*z).
    exp = [F(1)]
    for n in range(1, limit+1):
        exp.append(2*x/n*sum((-1)**j*exp[n-1-2*j] for j in range((n+1)//2)))
    return [sum((-1)**j*g(j)*exp[k-2*j] for j in range(1+k//2)) for k in range(limit+1)]


for x in map(F, ['-5/7', '0', '7/128', '14/9']):
    p = eval_polys(x, 62)
    u, v = F(1), F(0)
    for j in range(31):
        h = 1/((2*j+1)*g(j))
        v += 2*x*g(j)**2*u
        assert p[2*j+1] == (-1)**j * h * v
        u -= 2*x*h*h*v
        assert p[2*j+2] == (-1)**(j+1)*g(j+1)*u

# E[t²F(z)F(s)] = (1+z²)(1+s²)/(2(1-zs)^3) - 1/(4(1-zs)).
# This follows by differentiating the secant moment-generating function.
def cross(i, j):
    k, l = 2*i, 2*j
    val = -F(k==l,4)
    for a in (0,2):
        for b in (0,2):
            if k-a == l-b and k-a >= 0:
                val += F(comb(k-a+2,2),2)
    return val


H = [F(0)]
for j in range(1,33):
    H.append(H[-1]+F(1,j))
for n in range(32):
    L = H[n+1]
    b = [(L-H[j])/L for j in range(n+2)]
    coef = [b[j]*(-1)**j*g(j) for j in range(n+1)]
    norm = sum(c*c for c in coef)
    tnorm = sum(c*d*cross(i,j) for i,c in enumerate(coef) for j,d in enumerate(coef) if abs(i-j)<=1)
    tnorm_form = sum(((2*j+1)*g(j)/(2*L*(j+1)))**2 for j in range(n+1))
    value = sum(b[j]*g(j)**2 for j in range(n+1))
    assert tnorm == tnorm_form
    assert b[n+1]==0 and value>=L/8 and norm <= L and tnorm <= 1/L

print('Real shear pair agrees with independent generating-function expansion through j=30 at four rational x.')
print('All exact taper norms agree with the double generating function for 0<=n<=31, including the endpoint.')
