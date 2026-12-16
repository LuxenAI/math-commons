import sys
from fractions import Fraction as F
from bs import K_exact
m, a = int(sys.argv[1]), int(sys.argv[2]); x = F(sys.argv[3]); h = F(sys.argv[4])
s = [x + h * (l - F(m - 1, 2)) for l in range(m)]
v = K_exact(m, a, s)
print(f"K_{{{m},{a}}} at {x}+{h}*(l-(m-1)/2): {float(v):.6e}  {'NEGATIVE' if v < 0 else 'nonneg'}  exact={v}")
