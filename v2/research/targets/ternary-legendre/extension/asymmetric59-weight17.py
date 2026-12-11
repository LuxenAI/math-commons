"""Rebuild the 26 asymmetric weight-17 frontiers from the period-59 code catalog."""
from argparse import ArgumentParser
from functools import cache
from hashlib import sha256
from math import gcd, isqrt, prod
from pathlib import Path
import json
import runpy

HERE = Path(__file__).resolve().parent
CATALOG = "2b1016895adee80624f1f65b4a472ff717756e15dc47e76da4ea46226a660fdf"
SWEEP = runpy.run_path(str(HERE/"asymmetric59-sweep.py"))
L = SWEEP["L"]
require = SWEEP["need"]


def canonical(data):
    return (json.dumps(data,sort_keys=True,separators=(",",":"))+"\n").encode()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def catalog(path):
    require(__debug__ and digest(path)==CATALOG, "regenerate the unmodified --orbit59 catalog")
    extension = runpy.run_path(str(HERE/"primitive-zero-extension59.py"))
    extension["catalog"](path,extension["totals"]())
    masks = []
    for line in path.read_text().splitlines():
        if line.startswith("orbit "):
            r = {k:int(v) for k,v in (t.split("=") for t in line.split()[1:])}
            if r["weight"] == 17 and r["reciprocal"] == 0:
                require(r["size"] == 10266, "unexpected orbit stabilizer")
                masks.append((r["a"],r["b"]))
    require(len(masks) == len(set(masks)) == 26, "asymmetric orbit count")
    projected = runpy.run_path(str(HERE/"primitive-zero-extended18.py"))
    classes = projected["recover"]()
    projected["check_catalog"](path,classes)
    require(sorted(masks) == sorted(k for k,v in classes.items() if v == (17,10266)),
            "unexpected weight-17 inputs")
    return sorted(masks)


@cache
def sieve():
    # Only a way to discover witnesses. Every rejection is checked by division.
    qs = [354*i-1 for i in range(1,10001)]
    primes = [q for q in qs if all(q%d for d in range(3,isqrt(q)+1,2))]
    return primes, prod(primes)


def divisor(n):
    require(n > 0, "nonpositive norm")
    u = n
    for q in (3,59):
        while u % q == 0:
            u //= q
    if u % 177 != 1:
        return u
    primes, product = sieve()
    candidates = gcd(product,u)
    if candidates == 1:
        return None
    for q in primes:
        if candidates % q:
            continue
        candidates //= q
        d = 1
        while u % q == 0:
            d *= q
            u //= q
        if d % 177 != 1:
            return d
        if candidates == 1:
            break
    return None


def layout_check(field,mask):
    layout = L["Layout"](field,mask)
    require(len(layout.support) == 17 and len(layout.columns) == 84, "weight")
    supported = [field.evaluate(L["planes"]([c if i==j else -1 for i in range(59)]),1)
                 for j,c in enumerate(layout.m) if c >= 0]
    require(L["LinearMap"](supported).reduce(layout.half)[1] != 0, "possible zero norm source")
    require(len(layout.system.kernel) <= 8, "cyclic kernel capacity")
    return layout


def screen(arith,field,index,mask):
    layout = layout_check(field,mask)
    sites,colors = arith["support"](*mask)
    masks,signs = arith["orientations"](colors)
    negs = list(map(int,masks))
    expected = [n for n in range(0,1 << 17,2) if tuple(SWEEP["legal_deficits"](layout,n))]
    require(negs == expected and len(negs) == 7592, "orientation coverage")
    peaks = arith["power_witnesses"](sites,colors,signs)
    norms = arith["integer_norms"](sites,colors,signs)
    require(len(peaks) == len(norms) == len(negs), "screen length")
    kept = []
    records = sha256()
    power = units = tasks = 0
    for neg, k, n in zip(negs,peaks,norms):
        d = None
        if k:
            power += 1
        else:
            d = divisor(n)
            if d is None:
                kept.append(neg)
                tasks += len(tuple(SWEEP["legal_deficits"](layout,neg)))
            else:
                require(1 < d <= n and n % d == 0 and gcd(d,n//d) == gcd(d,177) == 1
                        and d % 177 != 1, "invalid divisor")
                units += 1
        records.update(canonical([neg,int(k),n,d]))
    require(power + units + len(kept) == len(negs) and len(kept) == tasks, "orientation accounting")
    return dict(index=index,planes=list(mask),rank=len(layout.system.pivots),orientations=len(negs),
                power=power,divisors=units,remaining=len(kept),tasks=tasks,
                records_sha256=records.hexdigest(),signs=kept)


def summary(front):
    keys = ("orientations","power","divisors","remaining","tasks")
    totals = {k:sum(r[k] for r in front) for k in keys}
    return dict(catalog_sha256=CATALOG,frontier_sha256=sha256(canonical(front)).hexdigest(),
                totals=totals,orbits=[{k:v for k,v in r.items() if k != "signs"} for r in front])


def rebuild(path,work):
    arith = runpy.run_path(str(HERE/"asymmetric59-norm.py"))
    masks = catalog(path)
    field = L["Field"](59)
    front = []
    for i,mask in enumerate(masks):
        entry = screen(arith,field,i,mask)
        front.append(entry)
        print(i, {k:entry[k] for k in ("rank","orientations","power","divisors","tasks")},flush=True)
    result = summary(front)
    work.mkdir(parents=True, exist_ok=True)
    for name,data in (("frontier.json",front),("screen.json",result)):
        path = work/name
        if path.exists():
            require(path.read_bytes() == canonical(data), "changed frontier or receipt")
        else:
            tmp = path.with_suffix(".tmp")
            tmp.write_bytes(canonical(data))
            tmp.replace(path)
    print(result["totals"],result["frontier_sha256"],flush=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("catalog",type=Path)
    parser.add_argument("work",type=Path)
    args = parser.parse_args()
    rebuild(args.catalog,args.work)
