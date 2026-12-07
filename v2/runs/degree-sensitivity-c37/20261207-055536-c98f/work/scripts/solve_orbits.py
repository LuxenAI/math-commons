#!/usr/bin/env python3
"""Read orbits.c output, decide existence of a G-invariant P with
deg<=d, P(0)=0, P(singletons)=1, P Boolean.   usage: solve_orbits.py file [tl] [workers]"""
import sys, time
from ortools.sat.python import cp_model

fn = sys.argv[1]
tl = float(sys.argv[2]) if len(sys.argv) > 2 else 3600
workers = int(sys.argv[3]) if len(sys.argv) > 3 else 4
low = []; high = []
for line in open(fn):
    t = line.split()
    if t[0] == "L": low.append((int(t[1]), int(t[2]), int(t[3]), int(t[4])))
    else:
        S, s, ol, k = map(int, t[1:5]); terms = list(map(int, t[5:]))
        high.append((S, s, ol, list(zip(terms[0::2], terms[1::2]))))
m = cp_model.CpModel()
x = {}
fixed = {}
for oid, k, rep, ol in low:
    if k == 0: fixed[oid] = 0
    elif k == 1: fixed[oid] = 1
    else: x[oid] = m.NewBoolVar(f"o{oid}")
for S, s, ol, terms in high:
    const = sum(c * fixed[o] for o, c in terms if o in fixed)
    expr = [c * x[o] for o, c in terms if o not in fixed]
    b = m.NewBoolVar("")
    m.Add(sum(expr) + const == b)
solver = cp_model.CpSolver()
solver.parameters.max_time_in_seconds = tl
solver.parameters.num_workers = workers
t = time.time(); st = solver.Solve(m)
print(f"{fn}: lowvars={len(x)} highcons={len(high)} status={solver.StatusName(st)} time={time.time()-t:.1f}s")
if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
    print("ones:", [rep for oid, k, rep, ol in low if (fixed.get(oid) if oid in fixed else solver.Value(x[oid]))])
