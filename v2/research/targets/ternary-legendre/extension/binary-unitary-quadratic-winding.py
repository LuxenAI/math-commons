"""Project the mod-four lag and composition tests onto a small physical-kernel prefix."""
from argparse import ArgumentParser
from collections import defaultdict
from functools import reduce
from itertools import combinations
from operator import xor
from pathlib import Path
import runpy


CHECK = runpy.run_path(str(Path(__file__).resolve().parent/"binary-unitary-quartic-completion53.py"))
need, bits, rotate = CHECK["require"], CHECK["bits"], CHECK["rotate"]


def parity_image(mask, support, p):
    return reduce(xor, (rotate(mask, i, p) for i in range(p) if support >> i & 1), 0)


def indices(mask):
    while mask:
        i = (mask & -mask).bit_length()-1
        yield i
        mask &= mask-1


def normal(x, pivots):
    for i in sorted(pivots, reverse=True):
        if x >> i & 1:
            x ^= pivots[i]
    return x


def linear_solutions(columns, target):
    pivots, lifts, nulls = {}, {}, []
    for j,x in enumerate(columns):
        lift = 1 << j
        while x:
            i = x.bit_length()-1
            if i not in pivots:
                pivots[i], lifts[i] = x, lift
                break
            x ^= pivots[i]
            lift ^= lifts[i]
        else:
            nulls.append(lift)
    start = 0
    while target:
        i = target.bit_length()-1
        if i not in pivots:
            return []
        target ^= pivots[i]
        start ^= lifts[i]
    solutions = [start]
    for v in nulls:
        solutions += [x ^ v for x in solutions]
    return solutions


class Screen:
    def __init__(self, p, support, a):
        self.p, self.h, self.half = p, (p+1)//3, p//2
        self.full, self.s, self.a = (1 << p)-1, support, a
        self.b = parity_image(a, support, p)
        need(p % 3 == 2 and a.bit_count() == self.b.bit_count() == self.h-1, "deficient weights")
        need(support.bit_count() % 4 == 1 and
             all((support & rotate(support, j, p)).bit_count() % 2 == 0 for j in range(1,p)), "binary unit")
        self.free = [j for j in range(p) if not a >> j & 1][1:]  # exchange of majority labels
        columns = [(j,rotate(support,j,p) & self.b) for j in self.free]
        _, self.fs = CHECK["kernel"](columns)
        self.gs = [parity_image(f,support,p) for f in self.fs]
        self.target = (self.h % 4) << self.half

    def signature(self, f, g):
        sig = (f.bit_count() % 4) << self.half
        for j in range(1,self.half+1):
            pos = (f & rotate(self.a,j,self.p)).bit_count() + (g & rotate(self.b,j,self.p)).bit_count()
            neg = (self.a & rotate(f,j,self.p)).bit_count() + (self.b & rotate(g,j,self.p)).bit_count()
            need((pos | neg) & 1 == 0, "cross overlaps must be even")
            sig |= ((pos-neg)//2 & 1) << (j-1)
        return sig

    def project(self, k):
        d = len(self.fs)
        h = d-k
        need(0 < k <= d, "suffix size")
        linear = list(map(self.signature,self.fs,self.gs))
        cross = [[0]*d for _ in range(d)]
        for i,j in combinations(range(d),2):
            cross[j][i] = cross[i][j] = self.signature(self.fs[i]^self.fs[j],self.gs[i]^self.gs[j]) ^ linear[i] ^ linear[j]
        # Eliminate unknown pair products of suffix bits. This span and the
        # strictly quadratic portion of each suffix contribution do not depend on the prefix.
        pivots = {}
        for i,j in combinations(range(h,d),2):
            v = normal(cross[i][j],pivots)
            if v:
                pivots[v.bit_length()-1] = v
        tail = [reduce(xor,(cross[h+i][h+j] for i,j in combinations(indices(v),2)),0) for v in range(1 << k)]
        prefixes = candidates = 0
        roots = set()
        for pre in range(1 << h):
            chosen = list(indices(pre))
            target = reduce(xor,(linear[i] for i in chosen),self.target)
            target ^= reduce(xor,(cross[i][j] for i,j in combinations(chosen,2)),0)
            cols = [reduce(xor,(cross[i][j] for i in chosen),linear[j]) for j in range(h,d)]
            suffixes = linear_solutions([normal(x,pivots) for x in cols],normal(target,pivots))
            prefixes += bool(suffixes)
            candidates += len(suffixes)
            for v in suffixes:
                if reduce(xor,(cols[j] for j in indices(v)),tail[v]) != target:
                    continue
                z = pre | (v << h)
                f = reduce(xor,(self.fs[i] for i in indices(z)),0)
                g = reduce(xor,(self.gs[i] for i in indices(z)),0)
                need(self.signature(f,g) == self.target, "quadratic evaluation mismatch")
                roots.add((f,g))
        return (d,1 << h,len(pivots),prefixes,candidates), roots

    def directed(self, f, g, j):
        x = (self.a,f,self.full^self.a^f)
        y = (self.b,g,self.full^self.b^g)
        mx,nx = CHECK["directed"](x,j,self.p)
        my,ny = CHECK["directed"](y,j,self.p)
        return mx+my,nx+ny,2*self.p-mx-my-nx-ny

    def direct(self):
        # No quadratic polynomials or kernel basis: join two powersets on their
        # output intersections with B, then compare integer agreements modulo four.
        def subsets(part):
            imgs = [rotate(self.s,j,self.p) for j in part]
            f = g = 0
            for n in range(1 << len(part)):
                if n:
                    i = (n & -n).bit_length()-1
                    f ^= 1 << part[i]
                    g ^= imgs[i]
                yield f,g
        m = len(self.free)//2
        left = defaultdict(list)
        for f,g in subsets(self.free[:m]):
            left[g & self.b].append((f,g))
        roots = set()
        physical = 0
        for fr,gr in subsets(self.free[m:]):
            for fl,gl in left.get(gr & self.b, ()):
                physical += 1
                f,g = fl|fr,gl^gr
                if f.bit_count() % 4 == self.h % 4 and all(
                    self.directed(f,g,j)[0] % 4 == (2*self.p) % 4 for j in range(1,self.half+1)
                ):
                    roots.add((f,g))
        return physical, roots

    def ternary(self, roots):
        balanced = modular = exact = 0
        words = set()
        for f,g in roots:
            if f.bit_count() != self.h or g.bit_count() != self.h:
                continue
            balanced += 1
            counts = [self.directed(f,g,j) for j in range(1,self.p)]
            if any((m-(2*self.h-2)) % 3 or (n-r) % 9 for m,n,r in counts):
                continue
            modular += 1
            if all(c == (2*self.h-2,2*self.h,2*self.h) for c in counts):
                exact += 1
                words.add((f,g))
        return (balanced,modular,exact),words


def check_example_masks(a,b):
    for mask,expected in ((a,5),(b,10)):
        sites = list(indices(mask))
        center = sum(sites)*pow(17,-1,53) % 53
        need(sum((i-center)**2 for i in sites) % 53 == expected, "centered moment")
        centered = rotate(mask,(-center) % 53,53)
        stabilizers = [m for m in range(1,53) if bits(i*m % 53 for i in indices(centered)) == centered]
        need(stabilizers == [1], "unexpected site symmetry")
    h = {pow(i,4,53) for i in range(1,53)}
    need(h & {(i+1) % 53 for i in h} & {(i+5) % 53 for i in h} == {47}, "triple control")



def run(p, s, a, k, direct):
    test = Screen(p,s,a)
    stats, roots = test.project(k)
    if direct:
        n, reference = test.direct()
        need(n == 1 << stats[0] and roots == reference, "independent physical subset join")
    counts, words = test.ternary(roots)
    print(p,"A",a,"B",test.b,"dimension/prefixes/tail rank/possible prefixes/candidate suffixes",*stats,
          "quadratic roots",len(roots),"balanced/modular/exact",*counts)
    return stats, roots, words


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--direct",action="store_true",help="independent powerset comparison on both periods")
    args = parser.parse_args()
    small = run(11,bits({i*i%11 for i in range(1,11)}),bits([0,1,5]),2,args.direct)
    need(small[2] == {(344,1696)}, "period-11 positive control")
    h = bits({pow(i,4,53) for i in range(1,53)})
    a = 4013857496834052
    b = parity_image(a,h,53)
    need(b == 95344251847200, "period-53 output mask")
    check_example_masks(a,b)
    large = run(53,h,a,6,args.direct)
    need(large[0] == (19,8192,15,137,139) and not large[1], "period-53 mask exclusion")
