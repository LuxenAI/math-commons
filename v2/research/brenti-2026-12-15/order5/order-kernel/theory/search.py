"""Search for negative values of K_{m,a}(s) = det[M_{a+i}(s_l)], s ordered.
Float search, then exact confirmation at a rational point.
usage: search.py m a [trials] [seed]
"""
import sys, random, math
import numpy as np
from fractions import Fraction as F
from scipy.optimize import minimize
from bs import M_float, K_exact

def Kn(m, a, s):
    A = np.array([[M_float(a + i, x) for x in s] for i in range(m)])
    # normalise columns
    nrm = np.abs(A).max(axis=0)
    if np.any(nrm == 0):
        return 0.0
    A = A / nrm
    return float(np.linalg.det(A))

def run(m, a, trials=300, seed=1):
    rng = random.Random(seed)
    L = a + m - 1
    best = (1e9, None)
    for t in range(trials):
        mode = t % 3
        if mode == 0:
            s = sorted(rng.uniform(0, L) for _ in range(m))
        elif mode == 1:
            # near integers
            s = sorted(rng.randint(0, L - 1) + rng.choice([rng.uniform(0, 0.1), rng.uniform(0.9, 1.0), rng.random()]) for _ in range(m))
        else:
            # clustered near right edges
            s = sorted(min(L - 1e-3, max(1e-3, a + l - rng.uniform(0, 1.5))) for l in range(m))
        s = np.array(s)
        if len(set(s)) < m:
            continue
        def f(x):
            xs = np.sort(x)
            return Kn(m, a, xs)
        v0 = f(s)
        if v0 < best[0]:
            best = (v0, np.sort(s))
        try:
            r = minimize(f, s, method="Nelder-Mead", options={"xatol": 1e-9, "fatol": 1e-14, "maxiter": 2000})
            if r.fun < best[0]:
                best = (r.fun, np.sort(r.x))
        except Exception:
            pass
    return best

if __name__ == "__main__":
    m, a = int(sys.argv[1]), int(sys.argv[2])
    trials = int(sys.argv[3]) if len(sys.argv) > 3 else 300
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    v, s = run(m, a, trials, seed)
    out = f"m={m} a={a} min normalised K = {v:.3e}"
    if s is not None and v < 0:
        # exact confirmation at nearby rationals
        sr = [F(x).limit_denominator(10**6) for x in s]
        ke = K_exact(m, a, sr)
        out += f" at s={[float(x) for x in s]} exact K at rationalised point = {float(ke):.3e} (sign {'-' if ke<0 else '+/0'}) s_rat={[str(x) for x in sr]}"
    print(out, flush=True)
