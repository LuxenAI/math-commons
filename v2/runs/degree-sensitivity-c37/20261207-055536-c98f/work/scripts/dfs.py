#!/usr/bin/env python3
"""DFS with single-row propagation on an orbits file; writes a refutation tree.

Row r:  value_r(v) = const_r + sum_o C[r,o] v_o  must lie in {0,1}.
A row is 'dead' under a partial assignment if
   (interval) max over completions < 0 or min over completions > 1, or
   (gcd)      g = gcd of free coefficients >= 2 and fixed part mod g not in {0,1}
   (no free vars and value not in {0,1} is the special case of interval).
Literal (o=b) is forced by row r if row r is dead under assignment + (o = 1-b).
usage: dfs.py orbitsfile out.json [maxnodes]
"""
import sys, json, time
import numpy as np

fn = sys.argv[1]; out = sys.argv[2]
maxnodes = int(sys.argv[3]) if len(sys.argv) > 3 else 10**7
low = []; rowsraw = []
for line in open(fn):
    t = line.split()
    if t[0] == "L": low.append((int(t[1]), int(t[2]), int(t[3]), int(t[4])))
    else:
        terms = list(map(int, t[5:]))
        rowsraw.append((int(t[1]), int(t[2]), list(zip(terms[0::2], terms[1::2]))))
fixedval = {}
varids = []
for oid, k, rep, ol in low:
    if k == 0: fixedval[oid] = 0
    elif k == 1: fixedval[oid] = 1
    else: varids.append(oid)
vidx = {o: i for i, o in enumerate(varids)}
nv = len(varids); nr = len(rowsraw)
C = np.zeros((nr, nv), dtype=np.int64)
const = np.zeros(nr, dtype=np.int64)
for r, (S, s, terms) in enumerate(rowsraw):
    for o, c in terms:
        if o in fixedval: const[r] += c * fixedval[o]
        else: C[r, vidx[o]] += c
assert np.abs(C).max() < 2**40
print(f"vars={nv} rows={nr}", flush=True)

def dead_rows(a):
    """return boolean array of dead rows under assignment a (-1 free)."""
    fr = (a < 0)
    F = const + C[:, ~fr] @ a[~fr]
    Cf = C[:, fr]
    mn = F + np.where(Cf < 0, Cf, 0).sum(1)
    mx = F + np.where(Cf > 0, Cf, 0).sum(1)
    dead = (mx < 0) | (mn > 1)
    g = np.gcd.reduce(np.abs(Cf), axis=1) if Cf.shape[1] else np.zeros(nr, dtype=np.int64)
    gg = np.where(g >= 2, g, 1)
    rem = np.mod(F, gg)
    dead |= (g >= 2) & (rem != 0) & (rem != 1)
    return dead, F, mn, mx, g

def propagate(a):
    """unit propagation; returns (conflict_row or None, list of (var,val,row))."""
    forced = []
    while True:
        dead, F, mn, mx, g = dead_rows(a)
        if dead.any():
            return int(np.argmax(dead)), forced
        fr = np.where(a < 0)[0]
        if len(fr) == 0: return None, forced
        Cf = C[:, fr]
        mnc = mn[:, None]; mxc = mx[:, None]
        # interval forcing
        pos = Cf > 0; neg = Cf < 0
        f0 = (pos & (mnc + Cf > 1)) | (neg & (mxc + Cf < 0))      # v=1 impossible -> v=0
        f1 = (pos & (mxc - Cf < 0)) | (neg & (mnc - Cf > 1))      # v=0 impossible -> v=1
        newf = []
        if f0.any() or f1.any():
            done = set()
            for (rr, jj) in zip(*np.where(f0)):
                v = int(fr[jj])
                if v in done: continue
                done.add(v); newf.append((v, 0, int(rr)))
            for (rr, jj) in zip(*np.where(f1)):
                v = int(fr[jj])
                if v in done: continue
                done.add(v); newf.append((v, 1, int(rr)))
        else:
            # gcd forcing: setting v changes residue; test rows with g>=2 or where removing v raises gcd
            for jj in range(len(fr)):
                v = int(fr[jj])
                for b in (0, 1):
                    a2 = a.copy(); a2[v] = b
                    d2, *_ = dead_rows(a2)
                    if d2.any():
                        newf.append((v, 1 - b, int(np.argmax(d2)))); break
                if newf: break
        if not newf: return None, forced
        # apply one at a time (later ones might be inconsistent: re-check each)
        for v, b, rr in newf:
            if a[v] >= 0:
                continue
            a[v] = b; forced.append((v, b, rr))
            break  # re-propagate after each assignment for exact justification

nodes = 0
def solve(a):
    global nodes
    nodes += 1
    if nodes > maxnodes: raise RuntimeError("node limit")
    a = a.copy()
    conf, forced = propagate(a)
    node = {"forced": [[varids[v], b, r] for v, b, r in forced]}
    if conf is not None:
        node["conflict"] = conf; return node, None
    fr = np.where(a < 0)[0]
    if len(fr) == 0:
        return node, a
    # branch on var with largest total |coef| in rows having few free vars
    nfree = (C[:, fr] != 0).sum(1)
    w = (np.abs(C[:, fr]) > 0) / (nfree[:, None] + 1.0) ** 2
    v = int(fr[np.argmax(w.sum(0))])
    node["branch"] = varids[v]; node["children"] = []
    for b in (0, 1):
        a2 = a.copy(); a2[v] = b
        ch, sol = solve(a2)
        node["children"].append(ch)
        if sol is not None: return node, sol
    return node, None

t = time.time()
a0 = -np.ones(nv, dtype=np.int64)
tree, sol = solve(a0)
print(f"nodes={nodes} time={time.time()-t:.1f}s result={'SOLUTION' if sol is not None else 'INFEASIBLE'}")
if sol is not None:
    print("solution ones:", [low[varids[i]][2] for i in range(nv) if sol[i] == 1])
json.dump({"tree": tree, "rows": [rowsraw[r][0] for r in range(nr)]}, open(out, "w"))
