"""Combine the referee's census logs and compare item totals with the chain certificates' stats."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
L = os.path.join(HERE, "logs")
pat = re.compile(r"^\[(PASS|FAIL)\] \((\d+),(\d+)\) H\^\((\d+),(\d+)\)_(\d+) n0=(\d+) N=(\d+): (?:sample of )?(\d+) cells, minors (\d+), zero (\d+), pos (\d+), neg (\d+), min pos/cell (\d+); per-cell vs certificate census (.*) \(")
items = {}
for fn in ("own_census_all_but_top9.log", "own_census_top9_part0.log", "own_census_top9_part1.log"):
    for ln in open(os.path.join(L, fn)):
        mm = pat.match(ln)
        if not mm:
            continue
        g = mm.groups()
        key = tuple(map(int, g[1:3])) + tuple(map(int, g[3:5])) + (int(g[6]),)
        rec = items.setdefault(key, {"cells": 0, "minors": 0, "zero": 0, "pos": 0, "neg": 0, "minpos": None, "status": [], "cmp": []})
        for k, v in zip(("cells", "minors", "zero", "pos", "neg"), map(int, g[8:13])):
            rec[k] += v
        rec["minpos"] = int(g[13]) if rec["minpos"] is None else min(rec["minpos"], int(g[13]))
        rec["status"].append(g[0])
        rec["cmp"].append(g[14])
chains = {(7, 11): "chain_m7_a11.json", (8, 13): "chain_m8_a13.json", (9, 15): "chain_m9_a15_leafc.json"}
fails = 0
for t, fn in chains.items():
    c = json.load(open(os.path.join(HERE, "..", "..", "certs", fn)))
    cert = {(it["mu"], it["b"], it["n0"]): it["stats"] for it in c["items"] if it["item"] == "C"}
    mine = {k[2:]: v for k, v in items.items() if k[:2] == t}
    tot = 0
    for key in sorted(cert):
        r = mine.get(key)
        ok = (r is not None and all(s == "PASS" for s in r["status"]) and r["neg"] == 0 and r["minpos"] > 0
              and r["minors"] == cert[key]["minors"] and r["zero"] == cert[key]["zero_minors"]
              and all("DISAGREE" not in x for x in r["cmp"]))
        fails += 0 if ok else 1
        tot += r["minors"] if r else 0
        print("[%s] chain %s item H^(%d,%d)_%d: cells %d minors %d zero %d neg %d min pos/cell %d; certificate stats minors %d zero %d; per-cell census files: %s"
              % ("PASS" if ok else "FAIL", t, key[0], key[1], key[2] - 1, r["cells"], r["minors"], r["zero"], r["neg"], r["minpos"],
                 cert[key]["minors"], cert[key]["zero_minors"], "; ".join(sorted(set(r["cmp"])))))
    print("    chain %s: %d (C) items, %d leaf minors in total, items match Corollary 5.1 list: %s"
          % (t, len(cert), tot, sorted(cert) == sorted((mu, t[1] + t[0] - mu, n0) for mu in range(4, t[0] + 1) for n0 in range(3, mu))))
print("COMBINED OWN CENSUS: %s (%d failures)" % ("ALL PASS" if fails == 0 else "FAILURES", fails))
sys.exit(1 if fails else 0)
