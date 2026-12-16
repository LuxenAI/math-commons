"""Consistency of Lemma E with known exact negatives: if K_{m,a}(s) < 0 at points s inside (0,a) with a >= m+1,
Lemma E forces ECT(m,a) to fail, i.e. some nested Wronskian W_k must be negative somewhere in (0,a).
Checked for K_{6,7} at s = (4/3,3/2,5/3,11/6,2,13/6) and K_{5,6} near the cluster 1.485 (spacing 1/100).
usage: python3 -I -B check_consistency.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sympy as sp
from mybs import piece, K, x
R = sp.Rational
def W(k, a, val):
    j = int(sp.floor(val))
    return sp.Matrix([[(piece(a + i, j).diff((x, r)) if r else piece(a + i, j)).eval(val) for r in range(k)]
                      for i in range(k)]).det()
s67 = [R(4, 3), R(3, 2), R(5, 3), R(11, 6), R(2), R(13, 6)]
k67 = K(6, 7, s67)
print("K_{6,7}(4/3,3/2,5/3,11/6,2,13/6) =", float(k67), "<0" if k67 < 0 else ">=0")
negs = [(k, v) for k in range(1, 7) for v in [R(t, 40) for t in range(1, 280)] if W(k, 7, v) < 0]
print("ECT(6,7) fails (Lemma E consistent):", bool(negs), "first negative W_k at", negs[:1])
s56 = [R(1485, 1000) + R(t, 100) for t in range(-2, 3)]
k56 = K(5, 6, s56)
print("K_{5,6}(cluster at 1.485, spacing 1/100) =", float(k56), "<0" if k56 < 0 else ">=0")
negs = [(k, v) for k in range(1, 6) for v in [R(t, 40) for t in range(1, 240)] if W(k, 6, v) < 0]
print("ECT(5,6) fails (Lemma E consistent):", bool(negs), "first negative W_k at", negs[:1])
