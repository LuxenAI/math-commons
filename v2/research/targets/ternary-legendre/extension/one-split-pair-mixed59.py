"""Build the mixed-edge census or check its per-geometry coverage and stage counts."""
from argparse import ArgumentParser
from fractions import Fraction
from math import comb, factorial, isqrt
from pathlib import Path
from runpy import run_path
import subprocess

HERE = Path(__file__).resolve().parent


def need(ok, why):
    if not ok:
        raise ArithmeticError(why)


def build(output):
    base = (HERE / "one-split-pair-mixed.cpp").read_text()
    delimiter = "int main(int argc,char**argv) {"
    need(base.count(delimiter) == 1, "common search entry point")
    src = base.split(delimiter)[0]
    for suffix in ("-last.inc", ".inc"):
        src += (HERE / ("one-split-pair-mixed59" + suffix)).read_text()
    subprocess.run(["c++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror",
                    "-x", "c++", "-", "-o", output], input=src, text=True, check=True)


def shape(p, k, masks, old):
    h, m = (p+1)//3, p//2
    full = (1 << p)-1
    j = (1-2*k) % p
    a, b, c = masks
    def members(x): return {i for i in range(p) if (x >> i) & 1}
    def reverse(s): return {(-i) % p for i in s}
    A, B, C = map(members, masks)
    need(all(0 <= x <= full for x in masks) and (len(A), len(B), len(C)) == (h,h-1,h), "mask masses")
    need(A == reverse(A) and not A.intersection({0,1,p-1}), "single split anchor")
    need(not B.intersection(C) and 0 in C and B - reverse(B) == {j} and C - reverse(C) == {k}, "double split")
    need(old["spectral"](p,k,j,A,B,C,old["grids"](False)[p]), "literal spectral")
    y = [0 if i in B else 1 if i in C else 2 for i in range(p)]
    yp = old["profile"](y)
    need(all(int((t-1)%p in A)-int((t+1)%p in A)+yp[t-1][1] == 0
             for t in range(1,m+1)), "literal winding")
    return A, yp


def check_words(p, masks, A, yp, old, planted=False):
    h,m = (p+1)//3,p//2
    full = (1<<p)-1
    a = masks[0]
    free = [(1<<i) | (1<<(p-i)) for i in range(2,m+1) if i not in A]
    bitcount = getattr(int, "bit_count", lambda x: bin(x).count("1"))
    def rotate(x,s): return ((x << s) & full) | (x >> (p-s))
    fixed = [yp[s-1][0] + bitcount(a & rotate(a,s)) for s in range(1,m+1)]
    def agreements(x):
        z = full ^ a ^ x
        return [fixed[s-1] + bitcount(x & rotate(x,s)) + bitcount(z & rotate(z,s))
                for s in range(1,m+1)]
    def syndrome(delta):
        need(all(v % 2 == 0 for v in delta), "even agreement change")
        return sum(((v//2) % 2) << i for i,v in enumerate(delta))
    totals = [0]*4
    for center in (0,1):
        baseline = 2 | center
        origin = agreements(baseline)
        singles = [agreements(baseline | v) for v in free]
        columns = [syndrome([a-b for a,b in zip(s,origin)]) for s in singles]
        for i, v in enumerate(free):
            for t in range(i):
                both = agreements(baseline | v | free[t])
                need(all((x-y-z+w) % 4 == 0 for x,y,z,w in zip(both,singles[i],singles[t],origin)),
                     "mixed second difference in literal agreements")
        nsel = ((h if center else h-1)-center-1)//2
        plant = baseline | sum(free[:nsel])
        target = agreements(plant) if planted else [2*h-2]*m
        rhs = syndrome([v-w for v,w in zip(target,origin)])
        value, x, selected = 0, baseline, 0
        found = recovered = False
        for i in range(1 << len(free)):
            if i:
                t = (i & -i).bit_length()-1
                value ^= columns[t]
                x ^= free[t]
                selected += 1 if x & free[t] else -1
            # Test every balanced physical row independently of its syndrome.
            if selected == nsel:
                z = full ^ a ^ x
                for lag in range(1,m+1):
                    actual = fixed[lag-1] + bitcount(x & rotate(x,lag)) + bitcount(z & rotate(z,lag))
                    if actual != target[lag-1]: break
                else:
                    need(value == rhs, "direct exact row lost by syndrome")
                    X = {t for t in range(p) if (x >> t) & 1}
                    xp = old["profile"]([0 if t in A else 1 if t in X else 2 for t in range(p)])
                    need(all(u+v == 0 and e+f == g for (e,u),(f,v),g in zip(xp,yp,target)), "literal exact")
                    totals[3] += 1
                    recovered |= x == plant
            if value == rhs:
                found = True
                totals[1] += 1
                totals[2] += int(selected == nsel)
        totals[0] += int(found)
        need(not planted or recovered,"lost planted exact solution")
    return totals


FOURIER_SCALE = 1 << 20


def certified_grid(p):
    # Alternating arctangent bounds with Machin's identity enclose pi.
    def atan(q):
        terms = [Fraction((-1)**i,(2*i+1)*q**(2*i+1)) for i in range(9)]
        return sum(terms[:8]), sum(terms)
    a,b = atan(5)
    c,d = atan(239)
    low,high = 16*a-4*d, 16*b-4*c
    need(3 < low < high < 4,"pi enclosure")
    values = []
    for j in range(3*p):
        centered = j if 2*j < 3*p else j-3*p
        x = Fraction(centered,3*p)*(low+high)
        err = (high-low) + Fraction(4**25,factorial(25))
        co = sum((-1)**(i//2)*x**i/factorial(i) for i in range(0,25,2))
        si = sum((-1)**((i-1)//2)*x**i/factorial(i) for i in range(1,25,2))
        out = []
        for mid in (co,si):
            t = round(FOURIER_SCALE*mid)
            need(abs(FOURIER_SCALE*mid-t)+FOURIER_SCALE*err < 1,"unit grid error")
            out.append(t)
        values.append(out)
    return values


def fourier_reason(p,masks,grid):
    a,b,c = masks
    h = (p+1)//3
    scale = FOURIER_SCALE
    cap = 2*(p+1)*scale**2
    digits = [0 if (b >> i) & 1 else 1 if (c >> i) & 1 else 2 for i in range(p)]
    powers = [0]*p
    for r in range(1,p):
        real = imag = 0
        for i,d in enumerate(digits):
            x,y = grid[(3*r*i+p*d) % (3*p)]
            real += x
            imag += y
        powers[r] = max(0,abs(real)-p)**2 + max(0,abs(imag)-p)**2
        if powers[r] > cap:
            return "second row",r
    for r in range(1,p//2+1):
        real = sum(grid[(3*r*i) % (3*p)][0] for i in range(p) if (a >> i) & 1)
        lower = 3*max(0,abs(real)-h)
        upper = isqrt(cap-powers[r])+isqrt(cap-powers[-r])+2
        if lower > upper:
            return "first anchor",r
    return "unresolved",0


def positive_fourier(old):
    x = [int(d) for d in "00202111221"]
    y = [int(d) for d in "02201121012"]
    need(all(e+f == 6 and u+v == 0 for (e,u),(f,v) in zip(old["profile"](x),old["profile"](y))),
         "period-11 exact positive control")
    def block(row,d): return sum(1 << i for i,c in enumerate(row) if c == d)
    w = block(x,0),block(y,0),block(y,1)
    need(fourier_reason(11,w,certified_grid(11)) == ("unresolved",0), "positive Fourier control")


def check(path, p, a, b, control, require_words, positive_control, fourier):
    old = run_path(str(HERE / "one-split-pair-mixed-check.py"))
    picked = {k for k in range(a, b + 1) if (1 - 2*k) % p not in (0, k, p-k)}
    m = p//2
    n = (p-5)//6
    expected = []
    for s in ((m-2)//2, m-2-(m-2)//2):
        expected.append(sum(comb(s, x)*comb(s-x, y) for x in range(n+1)
                            for y in range(n+1) if 0 <= s-x-y <= n))
    records = {}
    words = {}
    for line in Path(path).read_text().splitlines():
        fields = line.split()
        if fields and fields[0] == "candidate":
            data = list(map(int,fields[1:]))
            need(len(data) == 5 and data[0] == p and data[1] in picked, "survivor record")
            words.setdefault(data[1], []).append(tuple(data[2:]))
            continue
        if fields and fields[0] == "last":
            data = list(map(int, fields[1:]))
            need(len(data) == 8 and data[0] == p and data[1] == comb(m-3, n), "direct last")
            k = p-1
            stages = data[2:]
        else:
            data = list(map(int, fields))
            need(len(data) == 11 and data[0] == p and data[2:4] == expected, "join counts")
            need(data[4] >= data[5], "prefix candidates")
            k = data[1]
            stages = data[5:]
        need(k in picked and k not in records and min(stages) >= 0, "coverage")
        anchors, spectral, centers, binary, balanced, hits = stages
        need(anchors >= spectral and centers <= 2*spectral and binary >= centers and
             binary >= balanced >= hits and (centers != 0 or binary == 0), "stage counts")
        if p == 17:
            literal = old["small"](17, k, old["grids"](False)[17], False)
            need(stages == literal, "direct small search")
        records[k] = stages
    need(set(records) == picked, "missing stride")
    checked = 0
    reasons = {"second row":0, "first anchor":0, "unresolved":0}
    grid = certified_grid(p) if fourier else None
    for k, stages in records.items():
        if require_words or fourier or k in words:
            entries = words.get(k, [])
            need(len(set(entries)) == len(entries) == stages[1], "spectral survivor coverage")
            total = [0]*4
            for w in entries:
                A,yp = shape(p,k,w,old)
                if fourier:
                    why,r = fourier_reason(p,w,grid)
                    reasons[why] += 1
                if require_words or positive_control:
                    counts = check_words(p,w,A,yp,old)
                    total = [x+y for x,y in zip(total,counts)]
                    if positive_control and checked == 0:
                        need(check_words(p,w,A,yp,old,True)[3] >= 2, "planted centers")
                    checked += 1
            if require_words or positive_control:
                need(total == stages[2:], "literal completions against receipt")
    need(not positive_control or checked > 0, "no planted control ran")
    if control:
        other = {row[1]: row[5:] for row in (list(map(int, l.split()))
                 for l in Path(control).read_text().splitlines())}
        for k, stages in records.items():
            need(stages == other[k], "different join, same physical counts")
    totals = [sum(row[i] for row in records.values()) for i in range(6)]
    if p == 59 and (a,b) == (1,58):
        need(totals == [650661221,72,0,0,0,0], "complete physical counts at 59")
    if fourier:
        positive_fourier(old)
        if p == 59 and (a,b) == (1,58):
            need(list(reasons.values()) == [70,2,0], "certified Fourier exclusions")
        print("certified Fourier counts",reasons)
    h = (p+1)//3
    fillings = checked*2*comb(m-h//2-1, (h-2)//2)
    print("period", p, "range", a, b, "geometries", len(records), "physical stages", totals,
          "literal anchors", checked, "balanced fillings checked directly", fillings)


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("--build")
    ap.add_argument("--receipt")
    ap.add_argument("--period", type=int, choices=(17, 53, 59), default=59)
    ap.add_argument("--range", type=int, nargs=2)
    ap.add_argument("--control", help="original common-solver receipt to compare")
    ap.add_argument("--words", action="store_true", help="require a mask record for each spectral survivor")
    ap.add_argument("--positive-control", action="store_true", help="plant literal exact agreement profiles in the first anchor")
    ap.add_argument("--fourier",action="store_true",help="bound the row powers and first anchor using rational intervals")
    args = ap.parse_args()
    if args.build:
        build(args.build)
    if args.receipt:
        lo, hi = args.range or [1, args.period-1]
        need(1 <= lo <= hi < args.period, "interval")
        check(args.receipt, args.period, lo, hi, args.control, args.words, args.positive_control, args.fourier)
