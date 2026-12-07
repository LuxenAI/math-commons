#!/usr/bin/env python3
"""Exhaustive search, local encoding: a variable f(S) for every S subset [n];
deg f <= d  <=>  every (d+1)-dimensional subcube has alternating sum 0.
f(empty)=0, f({i})=1.
usage: full_search2.py n d [timelimit] [workers]
"""
import sys, itertools, time
from ortools.sat.python import cp_model

n = int(sys.argv[1]); d = int(sys.argv[2])
tl = float(sys.argv[3]) if len(sys.argv) > 3 else 3600
workers = int(sys.argv[4]) if len(sys.argv) > 4 else 4
m = cp_model.CpModel()
f = [m.NewBoolVar(f"f{S}") for S in range(1 << n)]
m.Add(f[0] == 0)
for i in range(n): m.Add(f[1 << i] == 1)
full = (1 << n) - 1
cnt = 0
for T in itertools.combinations(range(n), d + 1):
    Tm = sum(1 << i for i in T)
    rest = full ^ Tm
    subs = []
    for k in range(d + 2):
        for U in itertools.combinations(T, k):
            subs.append((sum(1 << i for i in U), (-1) ** k))
    B = rest
    while True:
        m.Add(sum(sg * f[B | U] for U, sg in subs) == 0)
        cnt += 1
        if B == 0: break
        B = (B - 1) & rest
solver = cp_model.CpSolver()
solver.parameters.max_time_in_seconds = tl
solver.parameters.num_workers = workers
t = time.time()
st = solver.Solve(m)
print(f"n={n} d={d} cons={cnt} status={solver.StatusName(st)} time={time.time()-t:.1f}s")
if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
    print("ones:", [S for S in range(1 << n) if solver.Value(f[S])])
