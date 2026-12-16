#!/usr/bin/env python3
"""Extra cross-check, not part of verify.py's default run (about 35 minutes of one core).

Runs the pure-Python full-route census (no projection, no C) on the two N = 5 (C) items of the (9,15)
chain, H^(8,16)_2 and H^(9,15)_3. It compares them cell by cell with census.c --exact and with
../certs/leafc_m9_a15_F.json. After this run, the only (C) item of the three chains whose census rests
on census.c alone is the top item H^(9,15)_2 (N = 6).

Usage (from this directory):  python3 -I -B extra_pycheck.py
"""
import json
import os
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ns = {"__file__": os.path.join(HERE, "verify.py"), "__name__": "verify_lib"}
with open(os.path.join(HERE, "verify.py")) as f:
    exec(compile(f.read(), os.path.join(HERE, "verify.py"), "exec"), ns)


def main():
    spl = ns["Splines"](23)
    work = tempfile.mkdtemp(prefix=".extra_work_", dir=HERE)   # removed at the end
    ok_all = True
    try:
        ns["CHELPER"] = ns["CHelper"](work)
        cen = json.load(open(os.path.join(ns["CERTS"], "leafc_m9_a15_F.json")))
        for key in [(8, 16, 3), (9, 15, 4)]:
            h = ns["HermiteItem"](spl, *key)
            L, P, ks = h.projection()
            t0 = time.time()
            res = ns["run_c_jobs"]([(key, h, L, list(range(len(h.cells))),
                                     os.path.join(work, "x%d_%d_%d" % key))], 1)
            per = {}
            for r, _ in res[key]:
                per.update(r)
            tc = time.time() - t0
            t0 = time.time()
            py = [h.census_python(cell) for cell in h.cells]
            tp = time.time() - t0
            ci = [x for x in cen["items"] if (x["mu"], x["b"], x["n0"]) == key][0]
            agree_c = all((p["total"], p["zero"], p["pos"], p["neg"]) ==
                          (per[i]["total"], per[i]["zero"], per[i]["pos"], per[i]["neg"])
                          for i, p in enumerate(py))
            agree_cert = all((p["total"], p["zero"], p["pos"], p["neg"]) ==
                             (lr["minors"], lr["zero"], lr["pos"], lr["neg"])
                             for p, lr in zip(py, ci["leaf_results"]))
            neg = sum(p["neg"] for p in py)
            minpos = min(p["pos"] for p in py)
            tot = sum(p["total"] for p in py)
            ok = agree_c and agree_cert and neg == 0 and minpos > 0
            ok_all = ok_all and ok
            print("[%s] H^(%d,%d)_%d: Python full route %d cells, %d minors, %d negative, min positive "
                  "per cell %d; agrees with census.c --exact: %s; agrees with leafc_m9_a15_F.json: %s "
                  "(Python %.0f s, C %.0f s)"
                  % ("PASS" if ok else "FAIL", key[0], key[1], key[2] - 1, len(h.cells), tot, neg,
                     minpos, agree_c, agree_cert, tp, tc), flush=True)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    print("EXTRA CROSS-CHECK OK" if ok_all else "EXTRA CROSS-CHECK FAILED")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
