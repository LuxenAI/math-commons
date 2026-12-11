"""Controls for symmetries of differences of singular-row color masks."""
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import runpy

base = runpy.run_path(str(Path(__file__).with_name("primitive-zero-colors59.py")))
mask, affine = base["mask"], base["affine"]
convolve, need = base["convolution"], base["need"]


def norm_degree(norm, p):
    full = (1 << p)-1
    # Reduce a cyclic binary mask modulo Phi_p by eliminating bit p-1.
    primitive = norm ^ full if norm >> (p-1) else norm
    stabilizer = []
    for s in range(1, p):
        dilated = affine(norm, s, 0, p)
        if dilated in (norm, norm ^ full):
            stabilizer.append(s)
    need(stabilizer == [1, p-1], "primitive norm multiplier stabilizer")
    value = primitive
    trace = 0
    for degree in range(1, p):
        trace ^= value
        value = base["field_product"](value, value, p)
        if value == primitive:
            need(degree == (p-1)//2, "primitive norm Frobenius degree")
            need(trace == 0, "primitive norm trace")
            return primitive
    raise ValueError("primitive norm has no Frobenius period")


def reflection_control():
    p = 11
    full = (1 << p)-1
    groups = defaultdict(list)
    for w in (3,4,7,8):
        for sites in combinations(range(p),w):
            m = mask(sites)
            norm = convolve(m,affine(m,-1,0,p),p)
            groups[min(norm, norm ^ full)].append(m)
            if w in (3,4):
                norm_degree(norm, p)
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
    fixture = (570831255185130367, 1118844439888000, 4510652678405120)
    need(all(base["reconstruct"](m, p, q) == fixture for m in fixture), "singular fixture")
    norms = {norm_degree(convolve(m, affine(m,-1,0,p), p), p) for m in fixture}
    need(len(norms) == 1, "common primitive norm of the three fixture colors")
    print("Period 59: checked all 59 centers and the degree-29 norm of the singular fixture")


if __name__ == "__main__":
    reflection_control()
    period_control()
