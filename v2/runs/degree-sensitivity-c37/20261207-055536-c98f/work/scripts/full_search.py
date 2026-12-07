#!/usr/bin/env python3
"""Exhaustive (no symmetry assumption) search with CP-SAT.

Decide whether there is a Boolean function P on {0,1}^n of degree <= d with
P(0)=0 and P(e_i)=1 for all i.

Variables: x_U in {0,1} for 2 <= |U| <= d  (P(U) on low levels).
P(empty)=0, P({i})=1.  For |S| > d the degree-d extension is
  P(S) = sum_{U subset S, |U|<=d} (-1)^{d-|U|} C(|S|-|U|-1, d-|U|) P(U)
and we require P(S) in {0,1}.
usage: full_search.py n d [timelimit] [workers]
"""
import sys, itertools, math, time
from ortools.sat.python import cp_model

n = int(sys.argv[1]); d = int(sys.argv[2])
tl = float(sys.argv[3]) if len(sys.argv) > 3 else 3600
workers = int(sys.argv[4]) if len(sys.argv) > 4 else 4
symbreak = int(sys.argv[5]) if len(sys.argv) > 5 else 0

m = cp_model.CpModel()
var = {}
for k in range(2, d + 1):
    for U in itertools.combinations(range(n), k):
        mask = sum(1 << i for i in U)
        var[mask] = m.NewBoolVar(f"x{mask}")

def val(mask):
    c = bin(mask).count("1")
    if c == 0: return 0
    if c == 1: return 1
    return var[mask]

def submasks_upto(mask, d):
    bits = [i for i in range(n) if mask >> i & 1]
    for k in range(0, d + 1):
        for U in itertools.combinations(bits, k):
            yield sum(1 << i for i in U), k

ncons = 0
for S in range(1 << n):
    s = bin(S).count("1")
    if s <= d: continue
    expr = []
    const = 0
    for U, u in submasks_upto(S, d):
        coef = (-1) ** (d - u) * math.comb(s - u - 1, d - u)
        v = val(U)
        if isinstance(v, int): const += coef * v
        else: expr.append(coef * v)
    b = m.NewBoolVar(f"b{S}")
    m.Add(sum(expr) + const == b)
    ncons += 1

if symbreak:
    # P(U) for 2-sets: WLOG by S_n symmetry can't fix much; optional lex hint
    pass

solver = cp_model.CpSolver()
solver.parameters.max_time_in_seconds = tl
solver.parameters.num_workers = workers
solver.parameters.symmetry_level = 4 if symbreak else 2
t = time.time()
st = solver.Solve(m)
print(f"n={n} d={d} vars={len(var)} cons={ncons} status={solver.StatusName(st)} time={time.time()-t:.1f}s")
if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
    sol = {U: solver.Value(v) for U, v in var.items()}
    print("SOLUTION low levels:", sorted(U for U, v in sol.items() if v))
