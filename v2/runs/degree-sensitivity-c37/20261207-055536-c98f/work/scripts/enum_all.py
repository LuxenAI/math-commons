#!/usr/bin/env python3
"""Enumerate ALL G-invariant Boolean functions f with deg f <= d and f(empty)=0
(the other half are complements).  Levels 0..d orbit values are the unknowns
(level 0 fixed to 0).  Rows: every orbit of sets of size > d (file must have full L=n).
usage: enum_all.py orbitsfile outfile
Output: one line per solution: list of low orbit ids with value 1."""
import sys
from ortools.sat.python import cp_model
fn, outf = sys.argv[1], sys.argv[2]
low = []; high = []
for line in open(fn):
    t = line.split()
    if t[0] == "L": low.append((int(t[1]), int(t[2]), int(t[3]), int(t[4])))
    else:
        terms = list(map(int, t[5:])); high.append(list(zip(terms[0::2], terms[1::2])))
m = cp_model.CpModel()
x = {}
for oid, k, rep, ol in low:
    x[oid] = m.NewBoolVar(f"o{oid}")
    if k == 0: m.Add(x[oid] == 0)
for terms in high:
    b = m.NewBoolVar("")
    m.Add(sum(c * x[o] for o, c in terms) == b)

class CB(cp_model.CpSolverSolutionCallback):
    def __init__(s): super().__init__(); s.sols = []
    def on_solution_callback(s):
        s.sols.append([o for o in x if s.Value(x[o])])
solver = cp_model.CpSolver()
solver.parameters.enumerate_all_solutions = True
solver.parameters.num_workers = 1
cb = CB()
st = solver.Solve(m, cb)
print(fn, solver.StatusName(st), "solutions:", len(cb.sols))
with open(outf, "w") as F:
    for s in cb.sols: F.write(" ".join(map(str, s)) + "\n")
