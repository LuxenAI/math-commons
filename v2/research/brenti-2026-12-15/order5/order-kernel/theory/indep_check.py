# Independent check: sympy piecewise via explicit truncated-power formula, sympy det.
import sympy as sp
def M(q, x):
    x = sp.Rational(x)
    if x < 0 or x >= q: return sp.Integer(0)
    return sum((-1)**i * sp.binomial(q, i) * (x - i)**(q - 1) for i in range(0, int(sp.floor(x)) + 1)) / sp.factorial(q - 1)
def K(m, a, s):
    return sp.Matrix(m, m, lambda i, l: M(a + i, s[l])).det()
h = sp.Rational(1, 1000)
cases = [(3,3,1,[-1,1,2]), (4,4,2,[-2,-1,1,2]), (4,4,2,[-1,1,2,3]), (5,5,1,[-2,-1,1,2,3]), (5,5,3,[-2,-1,1,2,3]),
         (6,5,2,[-3,-2,-1,1,2,3]), (6,5,4,[-3,-2,-1,1,2,3])]
for m,a,j,t in cases:
    s = [j + h*x for x in t]
    v = K(m,a,s)
    print(m, a, j, t, sp.N(v, 6), "NEG" if v < 0 else "nonneg")
