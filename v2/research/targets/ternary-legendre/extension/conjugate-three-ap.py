"""Audit three conjugated edits on a progression using integer transfer counts."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import lru_cache
from math import comb
from itertools import permutations, product
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
PATTERNS = ("001120", "001210", "010102", "012120")
PAIR = tuple(product(range(3), repeat=2))


def need(condition, message):
    if not condition:
        raise ValueError(message)


def orbits():
    orbits = []
    for w in PATTERNS:
        row, mate = w[:3], w[3:]
        images = set()
        for perm in permutations("012"):
            for x, y in ((row, mate), (mate, row)):
                for direction in (1, -1):
                    images.add("".join(perm[int(z)] for z in x[::direction] + y[::direction]))
        orbits.append(images)
    possibilities = {"".join(t) for t in product("012", repeat=6)
                     if all(t[i] != t[i+3] for i in range(3)) and len(set(t)) == 3
                     and max(abs(t[:3].count(d) - t[3:].count(d)) for d in "012") <= 1}
    need(len(possibilities) == sum(map(len, orbits)) and possibilities == set.union(*orbits),
         "label orbit enumeration")
    print("orientation orbits", list(map(len, orbits)))


def words(kind):
    a = tuple(map(int, PATTERNS[kind]))
    return a[:3], a[3:]


def counts(pair):
    return int(pair[0] == 0) + int(pair[1] == 0), int(pair[0] == 1) + int(pair[1] == 1)


def triple(word, s):
    digits = Counter((word[(i+s) % len(word)] - x) % 3 for i, x in enumerate(word))
    return tuple(digits[i] for i in range(3))


def direct(p, kind, frame):
    """Every exterior assignment, independently of any walk or binary linear algebra."""
    m, h = p//2, (p+1)//3
    a, b = words(kind)
    sigma = (0, 2, 1) if frame and kind == 3 else (0, 1, 2)
    groups = defaultdict(lambda: [False, 0, 0])
    plants = []
    total = unmasked = agreed = exact = 0
    for exterior in product(range(3), repeat=p-3):
        x = (a[1], a[2], *exterior, a[0])
        y = (b[1], b[2], *exterior, b[0])
        label = tuple(tuple(sorted((x[-j], sigma[x[j]]))) if x[-j] != sigma[x[j]] else ()
                      for j in range(2, m+1))
        flags = groups[label]
        profile = [(triple(x, s), triple(y, s)) for s in range(1, p)]
        winding = all(c[1]-c[2] == d[1]-d[2] for c, d in profile)
        flags[0] |= winding
        unmasked += winding
        if not all(sorted(w.count(i) for i in range(3)) == [h-1,h,h] for w in (x,y)):
            continue
        good = all(c[1]+d[2] == 2*h for c,d in profile)
        if winding:
            total += 1
            if not plants:
                plants.append("".join(map(str, x)))
            agreed += all(c[0]+d[0] == 2*h-2 for c,d in profile[:4])
            exact += good
        if all((c[1]+d[2]) % 2 == 0 for c,d in profile):
            flags[1] += 1
            flags[2] += good
    kept = [row for row in groups.values() if row[0]]
    return ((len(kept), sum(row[1] for row in kept), sum(row[2] for row in kept)),
            (unmasked, total, agreed, exact), plants)


class Wind:
    """Read the affected neighbors of the three edits at each lag independently."""
    def __init__(self, p, kind):
        self.p, self.m, self.h = p, p//2, (p+1)//3
        self.x, self.y = words(kind)
        self.target = [self.h - (self.x.count(i) < self.y.count(i)) for i in range(3)]
        self.fixed = [0]*(self.m+1)
        self.columns = [[[0]*9 for _ in range(self.m+1)] for _ in range(self.m+1)]
        value = (0, 1, -1)
        edits = {(i-1) % p:i for i in range(3)}
        for s in range(1,self.m+1):
            for t,i in edits.items():
                for sign in (-1,1):
                    v = (t+s*sign) % p
                    if v in edits:
                        if sign > 0:
                            j = edits[v]
                            self.fixed[s] += (value[(self.y[j]-self.y[i]) % 3] -
                                              value[(self.x[j]-self.x[i]) % 3])
                        continue
                    r = min(v, p-v)
                    need(2 <= r <= self.m and abs(r-s) <= 1, "winding bandwidth")
                    for j, pair in enumerate(PAIR):
                        d = pair[int(v == r)]
                        self.columns[s][r][j] += sign*(value[(d-self.y[i]) % 3] -
                                                         value[(d-self.x[i]) % 3])

    def valid(self, s, a, b, c):
        data = self.columns[s]
        return (self.fixed[s] + data[s-1][a] + data[s][b] +
                (data[s+1][c] if s < self.m else 0)) == 0

    def joins(self, cut, parts):
        need(3 <= cut <= self.m-2 and 1 <= parts <= 64, "join range")

        @lru_cache(None)
        def left(j, b, c):
            if j == 1:
                if self.valid(1,0,0,b) and self.valid(2,0,b,c):
                    return {(self.x.count(0),self.x.count(1)):1}
                return {}
            table = Counter()
            for a in range(9):
                if self.valid(j+1, a,b,c):
                    i,l = counts(PAIR[a])
                    for (u,v), n in left(j-1,a,b).items():
                        table[u+i,v+l] += n
            return table

        @lru_cache(None)
        def right(j, a, b):
            if j > self.m:
                return {(0,0):1} if self.valid(self.m,a,b,0) else {}
            table = Counter()
            for c in range(9):
                if self.valid(j-1,a,b,c):
                    i,l = counts(PAIR[c])
                    for (u,v), n in right(j+1,b,c).items():
                        table[u+i,v+l] += n
            return table

        idx = 0
        totals = [[0]*5 for _ in range(parts)]
        for a,b,c,d in product(range(9),repeat=4):
            if not (self.valid(cut,a,b,c) and self.valid(cut+1,b,c,d)):
                continue
            front = left(cut-2,a,b)
            back = right(cut+3,c,d)
            n, m = sum(front.values()), sum(back.values())
            needed = [self.target[j] - sum(PAIR[k].count(j) for k in (a,b,c,d)) for j in (0,1)]
            full = sum(num*back.get((needed[0]-u,needed[1]-v),0)
                       for (u,v),num in front.items())
            row = totals[idx % parts]
            for j, value in enumerate((1,n,m,n*m,full)):
                row[j] += value
            idx += 1
        return [[idx]+row for row in totals]

    def groups(self, frame):
        sigma = (0,2,1) if frame else (0,1,2)
        options = defaultdict(set)
        for i,(a,b) in enumerate(PAIR):
            key = () if a == sigma[b] else tuple(sorted((a,sigma[b])))
            options[key].add(i)
        current = {(frozenset([(0,0)]),0):1}
        for j in range(2,self.m+1):
            new = Counter()
            steps = {}
            for (state, k), n in current.items():
                if state not in steps:
                    targets = []
                    for label, pairs in options.items():
                        nxt = frozenset((b,c) for a,b in state for c in pairs if self.valid(j-1,a,b,c))
                        if nxt:
                            targets.append((nxt, int(bool(label))))
                    steps[state] = targets
                for nxt,bump in steps[state]:
                    new[nxt,k+bump] += n
            current = new
        result = [0]*self.m
        for (state,k),n in current.items():
            if any(self.valid(self.m,a,b,0) for a,b in state):
                result[k] += n
        return result


def run(binary, *args):
    rows = subprocess.run([str(binary.resolve()), *map(str,args)],capture_output=True,
                          text=True,check=True).stdout.splitlines()
    need(rows and all(line.startswith("hit ") for line in rows[:-1]), "unexpected native output")
    columns = rows[-1].split()
    triangle = columns[0] == "triangle"
    if columns[0] == "cut" or triangle:
        columns = columns[1:]
    result = list(map(int, columns))
    hits = sum(int(line.split()[-1]) if triangle else 1 for line in rows[:-1])
    need(hits == result[-1], "witness line count")
    return result


def controls(groups, join, tri):
    for p in (5,11):
        for kind in range(4):
            for frame in ([0,1] if kind == 3 else [0]):
                a,b,plants = direct(p,kind,frame)
                record = run(groups,p,kind,frame,0,p//2-1)
                need((record[5], *record[-2:]) == a, "literal group controls")
                need(sum(Wind(p,kind).groups(frame)) == a[0], "group DP")
                run(groups,p,kind,frame,0,p//2-1,"--planted")
                for x in plants:
                    run(groups,p,kind,frame,0,p//2-1,"--plant",x)
                if p == 11 and kind < 3:
                    native = run(join,p,kind,3,0,1)
                    need(tuple(native[-4:])==b, "literal four-lag controls")
                    for x in plants:
                        run(join,p,kind,3,0,1,x)
                if kind == 3 and frame:
                    native = run(tri,p,0,1,"--verify")
                    need((native[3],native[5],native[-1]) == (a[0],b[1],b[-1]), "triangle controls")
                print("literal",p,kind,frame,"groups",a,"winding and agreements",b)
    for kind in range(3):
        data = [run(join,17,kind,t,0,1) for t in range(3,7)]
        need(len({tuple(row[-4:]) for row in data}) == 1, "17 join position")
        for t,row in enumerate(data,3):
            need(Wind(17,kind).joins(t,1)[0] == row[5:11], "17 split DP")


def read_records(path):
    return [list(map(int,line.split())) for line in path.read_text().splitlines() if line.strip()]


def audit_joins(path, binary=None):
    rows = read_records(path)
    for p in (53,59):
        for kind in range(3):
            cut = 13 if p==53 else 15
            calculated = Wind(p,kind).joins(cut,16)
            totals = [0]*4
            for shard, expected in enumerate(calculated):
                record = rows.pop(0)
                need(len(record)==13 and record[:5]==[p,kind,cut,shard,16] and record[5:11]==expected,
                     "short-lag shard coverage")
                need(0 == record[-1] <= record[-2] <= record[-3], "join counts or exact witness")
                if binary:
                    need(run(binary,*record[:5])==record, "join regeneration")
                for i,n in enumerate(record[-4:]):
                    totals[i]+=n
            print("joins",p,kind,*totals)
    need(not rows, "extraneous join records")


def audit_groups(path, binary=None):
    rows = read_records(path)
    for p in (53,59):
        for kind,frame in [(0,0),(1,0),(2,0),(3,0),(3,1)]:
            expected = Wind(p,kind).groups(frame)
            last = 5
            if (kind,frame) in ((0,0),(3,1)):
                last = 25 if p == 53 else (18 if kind == 0 else 13)
            for q in range(last+1):
                row = rows.pop(0)
                need(len(row)==10 and row[:6]==[p,kind,frame,q,q,expected[q]], "group cover")
                need(0==row[-1]<=row[-2]<=row[-3] and row[6]<=min(row[5],row[7]), "groups")
                if binary:
                    need(run(binary,*row[:5])==row, "group regeneration")
            print("groups",p,kind,frame,"through q",last,"of",len(expected)-1)
    need(not rows,"extraneous group records")


def predicted(p, shard):
    m,h = p//2,(p+1)//3
    states = {(0,0,0):1}
    for i in range(m-2):
        new = Counter()
        for (prev,ones,runs),count in states.items():
            for link in ((0,1) if i>=5 else ((shard>>i)&1,)):
                new[link,ones+link,runs+(link and not prev)] += count
        states = new
    compatible = words = 0
    for (_,ones,runs),count in states.items():
        f = m-1-ones-runs
        z = h//2-1-runs
        if 0 <= z <= f:
            compatible += count
            words += count*comb(f,z)*2**(f-z+runs)
    return [sum(states.values()),compatible,words]


def audit_triangles(path, binary=None, resume=None, complete=False):
    rows = read_records(path)
    jobs = [(p,s,32) for p in (53,59) for s in range(32)]
    need(44<=len(rows)<=len(jobs),"triangle row count")
    totals = {p:[0]*3 for p in (53,59)}
    for k,job in enumerate(jobs):
        if k>=len(rows):
            if not resume:
                break
            row = run(resume,*job)
            need(row[-1]==0, "exact witness, rerun " + str(job))
            rows.append(row)
            temp=path.with_suffix(".new")
            temp.write_text("".join(" ".join(map(str,r))+"\n" for r in rows))
            temp.replace(path)
            print("saved",*row,flush=True)
        row = rows[k]
        p,s,_ = job
        need(len(row)==11 and tuple(row[:3])==job and row[3:6]==predicted(p,s), "link DP")
        need(0<=row[6]<=min(row[4],row[7]) and 0<=row[8]<=2*(p//2-1) and
             0==row[-1]<=row[-2]<=min(row[5],2*row[7]),"triangle counts")
        if binary:
            need(run(binary,*job)==row,"triangle regeneration")
        for i,n in enumerate((row[5],row[-2],row[-1])):
            totals[p][i]+=n
    for p,counts in totals.items():
        print("triangles",p,sum(r[0]==p for r in rows),"of 32",*counts)
    if len(rows)!=64:
        print("INCOMPLETE, next triangle job",jobs[len(rows)])
        need(not complete,"incomplete triangle coverage")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--controls",nargs=3,type=Path,metavar=("GROUPS","JOIN","TRI"))
    parser.add_argument("--joins",type=Path)
    parser.add_argument("--groups",type=Path)
    parser.add_argument("--triangles",type=Path)
    parser.add_argument("--require-complete",action="store_true")
    parser.add_argument("--resume",type=Path,metavar="TRI")
    parser.add_argument("--regenerate",type=Path)
    args=parser.parse_args()
    if args.resume or args.require_complete:
        need(args.triangles,"--triangles required")
    if args.regenerate:
        need(sum(bool(x) for x in (args.joins,args.groups,args.triangles))==1 and
             not args.resume, "regenerate one receipt at a time")
    orbits()
    if args.controls:
        controls(*args.controls)
    if args.joins:
        audit_joins(args.joins,args.regenerate)
    if args.groups:
        audit_groups(args.groups,args.regenerate)
    if args.triangles:
        audit_triangles(args.triangles,args.regenerate,args.resume,args.require_complete)
