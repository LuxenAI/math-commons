"""Deficient-mask distances two and four for rows singular at one common primitive factor."""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations, permutations
import json
from math import comb
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
FIELD = runpy.run_path(str(HERE/"primitive-zero-colors59.py"))
need, mask, conv = FIELD["need"], FIELD["mask"], FIELD["convolution"]


def rotate(a, j, p):
    j %= p
    return ((a << j) & ((1 << p)-1)) | (a >> (p-j))


def reverse(a, p):
    return mask(-j % p for j in range(p) if a >> j & 1)


def canonical(sites, p):
    # Send each ordered pair of distinct sites to 0,1, and take the least tuple.
    return min(tuple(sorted((j-x)*pow(y-x,-1,p) % p for j in sites))
               for x,y in permutations(sites,2))


def orbits(p, k):
    reps = sorted({canonical((0,1,*others), p) for others in combinations(range(2,p),k-2)})
    total = 0
    result = []
    for s in reps:
        actual = set(s)
        # A stabilizer element is determined by the images of 0 and 1.
        stabilizer = sum({(x+(y-x)*j) % p for j in s} == actual for x,y in permutations(s,2))
        size = p*(p-1)//stabilizer
        total += size
        result.append((s,size))
    need(total == comb(p,k), "incomplete affine census")
    return result


def affine_solve(columns, target):
    """Return a particular physical mask and a basis for the homogeneous system."""
    pivots, lifts, kernel = {}, {}, []
    for v, x in columns:
        while v:
            j = v.bit_length()-1
            if j not in pivots:
                pivots[j], lifts[j] = v, x
                break
            v ^= pivots[j]
            x ^= lifts[j]
        else:
            kernel.append(x)
    x = 0
    while target:
        j = target.bit_length()-1
        if j not in pivots:
            return None, kernel
        target ^= pivots[j]
        x ^= lifts[j]
    return x, kernel


class Difference:
    def __init__(self, p, sites):
        self.p = p
        self.j = (1 << p)-1
        self.q = mask({i*i % p for i in range(1,p)})
        self.n = self.j ^ 1 ^ self.q
        self.d = mask(sites)
        self.e = conv(self.q,self.d,p)
        self.f = conv(self.n,self.d,p)
        need(self.d ^ self.e ^ self.f == 0, "inconsistent color differences")

    def restriction(self, a, qa, na):
        d,e = self.d,self.e
        return (a & e & ~d) | (qa & d & ~e) | (na & d & e)

    def trace_fiber(self):
        p,d,e,f = self.p,self.d,self.e,self.f
        def symmetric(t,i):
            return rotate(t,i,p) ^ rotate(t,-i,p)
        columns = [(self.restriction(symmetric(d,i),symmetric(e,i),symmetric(f,i)),symmetric(d,i))
                   for i in range(1,p//2+1)]
        a0 = self.j ^ e
        rhs = d ^ self.restriction(a0, self.j ^ f, self.j ^ d)
        a, basis = affine_solve(columns,rhs)
        return (None if a is None else a^a0), basis

    def direct_equations(self, a):
        p,d = self.p,self.d
        hom = conv(a,reverse(d,p),p) ^ conv(d,reverse(a,p),p)
        local = self.restriction(a,conv(self.q,a,p),conv(self.n,a,p))
        return hom | ((a.bit_count() % 2) << p) | (local << (p+1))

    def direct_target(self):
        p,d = self.p,self.d
        return conv(d,reverse(d,p),p) | (1 << p) | (d << (p+1))

    def colors(self, a):
        return (a,self.j ^ conv(self.q,a,self.p),self.j ^ conv(self.n,a,self.p))


def enumerate_fiber(a, basis):
    for i in range(1 << len(basis)):
        if i:
            a ^= basis[(i & -i).bit_length()-1]
        yield a


def directed(x, y, lag, p):
    same = plus = 0
    for row in (x,y):
        for c in range(3):
            old = rotate(row[c],lag,p)
            same += (row[c] & old).bit_count()
            plus += (row[(c+1)%3] & old).bit_count()
    return (same,plus,2*p-same-plus)


def analyze(diff, sites, size, small_rows):
    p,h = diff.p,(diff.p+1)//3
    a,basis = diff.trace_fiber()
    independent, direct_basis = affine_solve([(diff.direct_equations(1 << i),1 << i) for i in range(p)],
                                             diff.direct_target())
    need((a is None) == (independent is None) and len(basis) == len(direct_basis),
         "trace and direct ranks disagree")
    if a is not None:
        need(diff.direct_equations(a) == diff.direct_target() and
             all(diff.direct_equations(v) == 0 for v in basis), "trace lift failed original equations")
    if p == 11:
        expected = {m for m in range(1 << p) if diff.direct_equations(m) == diff.direct_target()}
        observed = set() if a is None else set(enumerate_fiber(a,basis))
        need(observed == expected, "literal subset control")
    reflected = any(rotate(reverse(diff.d,p),i,p) == diff.d for i in range(p))
    counts = [0]*5
    passed = [0]*(p-1)
    balanced = set()
    pairs = []
    if a is not None:
        f = diff.j ^ conv(diff.q,a,p)
        images = [conv(diff.q,v,p) for v in basis]
        for i in range(1 << len(basis)):
            if i:
                k = (i & -i).bit_length()-1
                a ^= basis[k]
                f ^= images[k]
            g = diff.j ^ a ^ f
            b = a ^ diff.d
            y1,y2 = f ^ diff.e,g ^ diff.f
            counts[0] += 1
            if a.bit_count() != h-1 or b.bit_count() != h-1:
                continue
            counts[1] += 1
            if a&f or b&y1:  # the three masks XOR to J in each row
                continue
            counts[2] += 1
            if any(word.bit_count() != h for word in (f,g,y1,y2)):
                continue
            counts[3] += 1
            balanced.add(a)
            x,y = (a,f,g),(b,y1,y2)
            need(x == diff.colors(a) and y == diff.colors(b), "physical reconstruction")
            if any(rotate(reverse(a,p),k,p) == b for k in range(p)):
                counts[4] += 1
            for lag in range(1,p):
                if directed(x,y,lag,p) != (2*h-2,2*h,2*h):
                    break
                passed[lag-1] += 1
            else:
                pairs.append([list(x),list(y)])
    if p == 11:
        # small_rows was obtained from direct field evaluation of the ternary words.
        literal = {m for m in small_rows if m^diff.d in small_rows and
                   conv(m,reverse(m,p),p) == conv(m^diff.d,reverse(m^diff.d,p),p)}
        need(balanced == literal, "balanced common-place row control")
    return {"delta":list(sites),"orbit_size":size,"reflected":reflected,"consistent":a is not None,
            "nullity":len(basis),"counts":counts,"lag_survivors":passed,"pairs":pairs}


def controls():
    p = 11
    diff = Difference(p,(0,1))
    # At our chosen root Q evaluates to the letter w. Here its polynomial has degree below 10.
    w = diff.q
    need(FIELD["field_product"](w,w,p) == (w ^ 1), "control alphabet")
    success = {}
    for ac in combinations(range(p),3):
        a = mask(ac)
        for fc in combinations(set(range(p))-set(ac),4):
            f = mask(fc)
            color = a,f,diff.j ^ a ^ f
            if FIELD["evaluate"](color,(1,w,w ^ 1),p) == 0:
                need(a not in success and color == diff.colors(a), "control orientation or uniqueness")
                success[a] = color
    need(len(success) == 55, "small singular census")
    # Independent known exact pair exercises all directed lags of the same counter.
    words = ("00211012122","20022121011")
    rows = [tuple(mask(j for j,x in enumerate(word) if x == str(c)) for c in range(3)) for word in words]
    need(all(directed(*rows,j,p) == (6,8,8) for j in range(1,p)), "positive exact pair")
    for k in (2,4):
        result = [analyze(Difference(11,s),s,size,success) for s,size in orbits(11,k)]
        need(sum(r["counts"][3] for r in result) == 2 and not any(r["pairs"] for r in result),
             "balanced small controls")
    print("p=11: 55 singular rows, all odd masks checked for each delta; positive exact lag control")


def main():
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write",type=Path)
    mode.add_argument("--verify",type=Path)
    args = parser.parse_args()
    controls()
    out = {"schema":1,"p":59,"rows":[]}
    for k in (2,4):
        rows = [analyze(Difference(59,s),s,size,None) for s,size in orbits(59,k)]
        out["rows"].extend(rows)
        counts = list(map(sum,zip(*(r["counts"] for r in rows))))
        passed = list(map(sum,zip(*(r["lag_survivors"] for r in rows))))
        labeled = [sum(r["orbit_size"]*r["counts"][j] for r in rows) for j in range(5)]
        dims = Counter(r["nullity"] for r in rows if r["consistent"])
        print(k,len(rows),"orbits;",sum(r["reflected"] for r in rows),"reflected; consistent dimensions",dict(sorted(dims.items())))
        print("counts",counts,"labeled",labeled,"lags 1,2,all",passed[0],passed[1],passed[-1])
        need(len(rows) == (1 if k==2 else 140) and counts[3:] == ([4,4] if k==2 else [138,138])
             and passed[1] == 0, "deficient-mask census")
    if args.write:
        with args.write.open("x") as f:
            json.dump(out,f,separators=(",",":"))
            f.write("\n")
    if args.verify:
        need(json.loads(args.verify.read_bytes()) == out, "receipt mismatch")


if __name__ == "__main__":
    main()
