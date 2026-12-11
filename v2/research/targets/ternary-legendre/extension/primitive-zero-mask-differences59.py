"""Controls for symmetries of differences of singular-row color masks."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import runpy

base = runpy.run_path(str(Path(__file__).with_name("primitive-zero-colors59.py")))
mask, affine = base["mask"], base["affine"]
convolve, need = base["convolution"], base["need"]


def reflection_control():
    p = 11
    full = (1 << p)-1
    groups = defaultdict(list)
    for w in (3,4,7,8):
        for sites in combinations(range(p),w):
            m = mask(sites)
            norm = convolve(m,affine(m,-1,0,p),p)
            groups[min(norm, norm ^ full)].append(m)
    reflected = defaultdict(list)
    for d in range(1,full):
        for t in range(p):
            if affine(d,-1,t,p) == d:
                reflected[d].append(t)
    counts = Counter()
    for group in groups.values():
        for m,n in combinations(group,2):
            for t in reflected.get(m ^ n, ()):
                image = affine(m,-1,t,p)
                need(n in (image, full ^ image), "reflected difference without mask relation")
                counts["reflection" if n == image else "complement"] += 1
    need(counts["reflection"] and counts["complement"], "both outcomes of the lemma")
    print("Period 11 reflected differences by outcome:", dict(sorted(counts.items())))


def period_control():
    p = 59
    full = (1 << p)-1
    q = mask({i*i % p for i in range(1,p)})
    n = full ^ 1 ^ q
    for d in (q,n,q ^ 1,n ^ 1):
        need(sum(affine(d,s,0,p) == d for s in range(1,p)) == 29,
             "order-29 stabilizer")
        companions = [convolve(u,d,p) for u in (q,n)]
        need(sum(c in (1,full ^ 1) for c in companions) == 1,
             "expected singleton primitive component")
        for t in range(p):
            translated = affine(d,1,t,p)
            need(any(convolve(u,translated,p) in (1 << t, full ^ (1 << t))
                     for u in (q,n)), "translated exceptional difference")
    print("Period 59: checked both sizes and all 59 centers of each order-29 case")


if __name__ == "__main__":
    reflection_control()
    period_control()
