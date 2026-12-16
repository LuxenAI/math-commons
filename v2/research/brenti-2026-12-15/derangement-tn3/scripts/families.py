"""Exact full column scans (every column triple that can give a nonzero minor, see rowscan.py)
for structured families of row triples. Usage: families.py FAMILY OUT.json"""
import sys, json, time
from dtab import table_rec
from rowscan import scan_rows

def fam_triples(name):
    T = []
    if name == "A":   # (a, a+1, a+L)
        for a in list(range(2, 13)) + [15, 20, 25, 30, 40, 50, 60]:
            for L in range(2, 151):
                T.append((a, a+1, a+L))
    elif name == "B1":  # (a, a+L, a+2L), small a, all L<=150
        for a in list(range(2, 11)):
            for L in range(1, 151):
                T.append((a, a+L, a+2*L))
    elif name == "B2":  # (a, a+L, a+2L), larger a
        for a in [15, 20, 30]:
            for L in list(range(1, 61)) + list(range(62, 151, 4)):
                T.append((a, a+L, a+2*L))
    elif name == "C":   # (a, c-1, c): far first row, adjacent last two
        for a in list(range(2, 13)) + [15, 20, 30, 40]:
            for L in range(2, 151):
                T.append((a, a+L, a+L+1))
    elif name == "E":   # consecutive rows far out
        for c in list(range(62, 121, 2)) + [140, 160, 180, 200]:
            T.append((c-2, c-1, c))
    elif name == "F":   # rows (a, a+L, a+L+M) mixed gaps
        for a in [2, 3, 5, 8, 13, 21]:
            for L in [1, 2, 3, 5, 8, 13, 21, 34, 55, 89]:
                for M in [1, 2, 3, 5, 8, 13, 21, 34, 55, 89]:
                    T.append((a, a+L, a+L+M))
    else:
        raise SystemExit("unknown family")
    return T

if __name__ == "__main__":
    name, out = sys.argv[1], sys.argv[2]
    T = fam_triples(name)
    H = max(c for _, _, c in T)
    D = table_rec(H)
    t0 = time.time()
    tot = neg = zer = 0
    negs = []
    rows = []
    gbest = (2.0, None)
    for (a, b, c) in T:
        n, ng, z, best, arg = scan_rows(D, a, b, c, negs)
        tot += n; neg += ng; zer += z
        rows.append([a, b, c, n, ng, z, best, arg])
        if best < gbest[0]:
            gbest = (best, [(a, b, c), arg])
    res = dict(family=name, row_triples=len(T), max_row=H, minors_evaluated=tot, negative=neg,
               nontrivial_zero=zer, global_min_rel=gbest[0], global_argmin=gbest[1],
               negatives=[[list(r), list(cc), str(v)] for r, cc, v in negs],
               seconds=round(time.time()-t0, 1), per_triple=rows)
    with open(out, "w") as f:
        json.dump(res, f)
    print(json.dumps({k: v for k, v in res.items() if k != "per_triple"}))
