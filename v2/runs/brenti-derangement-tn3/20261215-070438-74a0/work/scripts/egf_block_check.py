#!/usr/bin/env python3
"""(1) Symbolic check that G=(1-y)/(e^{xy}-y e^x) solves (1-xy)G_x = xyG + y(1-y)G_y, G(0,y)=1.
   (2) Symbolic check that 1 - phi = (e^{xy}-y e^x)/(1-y), phi = sum_{b>=2} (y+...+y^{b-1}) x^b/b!.
   (3) Numerical check of the block recurrence d_h = sum_{b=2}^h C(h,b) (t+...+t^{b-1}) d_{h-b}
       against the three-term recurrence for h <= N."""
import sympy as sp, sys
x, y = sp.symbols('x y')
G = (1-y)/(sp.exp(x*y) - y*sp.exp(x))
pde = sp.simplify((1-x*y)*sp.diff(G, x) - x*y*G - y*(1-y)*sp.diff(G, y))
print("PDE residual:", pde, "  G(0,y) =", sp.simplify(G.subs(x, 0)))
# closed form of phi: sum_{b>=2} x^b/b! * (y - y^b)/(1-y)
phi = (y*(sp.exp(x)-1-x) - (sp.exp(x*y)-1-x*y))/(1-y)
print("1-phi - (e^{xy}-y e^x)/(1-y) =", sp.simplify(1-phi - (sp.exp(x*y)-y*sp.exp(x))/(1-y)))
N = int(sys.argv[1]) if len(sys.argv) > 1 else 60
from math import comb
d = [[0]*(N+2) for _ in range(N+1)]; d[0][0] = 1
for h in range(1, N):
    for j in range(1, N+1):
        d[h+1][j] = j*d[h][j] + (h+1-j)*d[h][j-1] + h*d[h-1][j-1]
for h in range(1, N+1):
    s = [0]*(N+2)
    for b in range(2, h+1):
        for j in range(N+1):
            if d[h-b][j]:
                for i in range(1, b):
                    if j+i <= N+1: s[j+i] += comb(h, b)*d[h-b][j]
    assert s == d[h], h
print(f"block recurrence agrees with the three-term recurrence for 1<=h<={N}")
