"""Distances up to four between marked colors of two rows singular at the same factor."""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
import json
import runpy

HERE = Path(__file__).resolve().parent
BASE = runpy.run_path(str(HERE / "primitive-zero-close-colors59.py"))
FIELD = BASE["FIELD"]
need, mask, conv = BASE["need"], BASE["mask"], BASE["conv"]
reverse, rotate, solve = BASE["reverse"], BASE["rotate"], BASE["affine_solve"]


class Marked:
    def __init__(self, p, sites, x, e, y, b):
        self.p = p
        self.j = (1 << p)-1
        self.q = mask({t*t % p for t in range(1,p)})
        self.n = self.j ^ 1 ^ self.q
        self.d = mask(sites)
        self.x, self.e, self.y, self.b = x,e,y,b
        self.f = 1 ^ x ^ e
        self.c = 1 ^ y ^ b
        self.qd = conv(self.q,self.d,p)
        self.nd = conv(self.n,self.d,p)
        self.flip = self.qd ^ ((e ^ b)*self.j)
        need((self.d ^ self.flip) == (self.nd ^ ((self.f ^ self.c)*self.j)), "flip masks")
        self.local_rhs = self.local(0,e*self.j,self.f*self.j)

    def local(self, a, u, v):
        # Of the three membership bits, flag a set unflipped bit at each changed site.
        d,flip = self.d,self.flip
        return (a & flip & ~d) | (u & d & ~flip) | (v & d & flip)

    def trace(self):
        d,qd,nd,p = self.d,self.qd,self.nd,self.p
        a0 = qd ^ ((self.x ^ (d.bit_count() & 1))*self.j)
        rhs = self.local_rhs ^ self.local(a0,conv(self.q,a0,p),conv(self.n,a0,p))
        def sym(m,j):
            return rotate(m,j,p) ^ rotate(m,-j,p)
        cols = [(self.local(sym(d,j),sym(qd,j),sym(nd,j)),sym(d,j)) for j in range(1,p//2+1)]
        a,basis = solve(cols,rhs)
        return (None if a is None else a^a0),basis

    def direct(self, a):
        p,d = self.p,self.d
        norm = conv(a,reverse(d,p),p) ^ conv(d,reverse(a,p),p)
        return norm | ((a.bit_count() & 1) << p) | (self.local(a,conv(self.q,a,p),conv(self.n,a,p)) << (p+1))

    def target(self):
        p,d = self.p,self.d
        norm = conv(d,reverse(d,p),p) ^ ((self.x ^ self.y)*self.j)
        return norm | (self.x << p) | (self.local_rhs << (p+1))


def variants(k):
    if k % 2:
        return [(1,1,0,e) for e in (0,1)]  # exchange rows to mark the deficient class first
    return [(0,e,0,f) for e in (0,1) for f in (0,1)]  # both marked majorities


def orbit_list(p,k):
    if k == 1:
        return [((0,),p)]
    return BASE["orbits"](p,k)


def balanced_rows(p):
    h = (p+1)//3
    j = (1 << p)-1
    q = mask({t*t % p for t in range(1,p)})
    letters = (1,q,q ^ 1)
    rows = {}
    for sites in combinations(range(p),h-1):
        a = mask(sites)
        for other in combinations(set(range(p))-set(sites),h):
            u = mask(other)
            row = (a,u,j ^ a ^ u)
            if FIELD["evaluate"](row,letters,p) == 0:
                for i in range(3):
                    rotated = row[i:] + row[:i]
                    m,f,_ = rotated
                    e = int(f != conv(q,m,p))
                    need(f == (conv(q,m,p) ^ (e*j)), "small orientation")
                    key = (m.bit_count()&1,e,m)
                    need(key not in rows,"duplicate marked row")
                    rows[key] = rotated
    need(len(rows)==165,"small marked row census")
    return rows


def analyze(case, sites, size, small_rows):
    p,j,d = case.p,case.j,case.d
    a,basis = case.trace()
    direct,other = solve([(case.direct(1 << t),1 << t) for t in range(p)],case.target())
    need((a is None) == (direct is None) and len(basis) == len(other),"independent ranks")
    if a is not None:
        need(case.direct(a) == case.target() and all(case.direct(v)==0 for v in basis),"affine fibre")
    if p == 11:
        direct_set = {m for m in range(1 << p) if case.direct(m) == case.target()}
        trace_set = set() if a is None else set(BASE["enumerate_fiber"](a,basis))
        need(direct_set == trace_set,"brute-force fibre")
    counts,passed = [0]*4,[0]*(p-1)
    h = (p+1)//3
    x,e,y,b = case.x,case.e,case.y,case.b
    sizes_x = (h-x,h-(x^e),h-(x^case.f))
    sizes_y = (h-y,h-(y^b),h-(y^case.c))
    small_seen = set()
    pairs = []
    reflected = any(rotate(reverse(d,p),t,p) == d for t in range(p))
    if a is not None:
        u = conv(case.q,a,p) ^ (e*j)
        images = [conv(case.q,v,p) for v in basis]
        counts[0] = 1 << len(basis)
        for i in range(counts[0]):
            if i:
                k = (i & -i).bit_length()-1
                a ^= basis[k]
                u ^= images[k]
            m = a ^ d
            if a.bit_count() != sizes_x[0] or m.bit_count() != sizes_y[0]:
                continue
            counts[1] += 1
            v = u ^ case.flip
            if a&u or m&v:  # the three masks XOR to J, hence these intersections detect all triples
                continue
            counts[2] += 1
            X,Y = (a,u,j^a^u),(m,v,j^m^v)
            if tuple(t.bit_count() for t in X) != sizes_x or tuple(t.bit_count() for t in Y) != sizes_y:
                continue
            counts[3] += 1
            if small_rows is not None:
                need(X == small_rows[x,e,a] and Y == small_rows[y,b,m],"literal partitions")
                small_seen.add(a)
            for shift in range(1,p):
                if BASE["directed"](X,Y,shift,p) != (2*h-2,2*h,2*h):
                    break
                passed[shift-1] += 1
            else:
                pairs.append([X,Y])
    if small_rows is not None:
        expected = {m for xx,ee,m in small_rows if (xx,ee)==(x,e) and (y,b,m^d) in small_rows
                    and conv(m,reverse(m,p),p) ^ conv(m^d,reverse(m^d,p),p) == ((x^y)*j)}
        need(small_seen == expected,"literal balanced fibre")
    return dict(delta=sites,orbit=size,corrections=[e,b],reflected=reflected,consistent=direct is not None,
                nullity=len(basis),counts=counts,lags=passed,pairs=pairs)


def census(p, small_rows):
    result = []
    for k in range(1,5):
        reps = orbit_list(p,k)
        need(sum(size for _,size in reps)==comb(p,k),"orbit coverage")
        rows = [analyze(Marked(p,s,*v),s,size,small_rows) for s,size in reps for v in variants(k)]
        counts = list(map(sum,zip(*(r["counts"] for r in rows))))
        lags = list(map(sum,zip(*(r["lags"] for r in rows))))
        dims = Counter(r["nullity"] for r in rows if r["consistent"])
        print(p,k,len(reps),len(rows),sorted(dims.items()),counts,lags[:4],lags[-1],flush=True)
        result.extend(rows)
    return result


def main():
    cli = ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--write",type=Path)
    mode.add_argument("--verify",type=Path)
    args = cli.parse_args()
    small = census(11,balanced_rows(11))
    for k,target in enumerate((0,2,4,12),1):
        need(sum(r["counts"][-1] for r in small if len(r["delta"]) == k) == target,"small census")
    need(not any(r["pairs"] for r in small),"small exact control")
    # 59-bit coordinates do not guarantee a literal physical exact pair. Exercise all lags on a known pair.
    words = ("00211012122","20022121011")
    fixture = [tuple(mask(t for t,z in enumerate(word) if z == str(c)) for c in range(3)) for word in words]
    need(all(BASE["directed"](*fixture,t,11) == (6,8,8) for t in range(1,11)),"positive pair")
    result = {"schema":1,"p":59,"rows":census(59,None)}
    for k,target in enumerate((0,4,0,386),1):
        rows = [r for r in result["rows"] if len(r["delta"]) == k]
        need(sum(r["counts"][-1] for r in rows) == target,"marked census")
        need(all(r["reflected"] or not r["counts"][-1] for r in rows),"balanced nonreflected difference")
    need(not any(r["pairs"] for r in result["rows"]),"exact lag control")
    encoded = (json.dumps(result,separators=(",",":"))+"\n").encode()
    if args.write:
        with args.write.open("xb") as stream:
            stream.write(encoded)
    if args.verify:
        need(args.verify.read_bytes()==encoded,"receipt mismatch")


if __name__ == "__main__":
    main()
