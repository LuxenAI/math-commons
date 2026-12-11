"""Check signed phase divisors and reconstruct any affine-copy words at 53.

Supply a first-sieve stream and zero or more preexisting verified vector files.
A vector search failure or an unknown auxiliary field stops the computation.
"""
from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
from multiprocessing import Pool
from pathlib import Path

from binary import compatible, partitions, verify_word
from jacobi53 import CHI, ELL, MOD, P, certified, coefficient, controls, evaluate, generate
from singles53 import SPECIAL, special


def require(test, why):
    if not test:
        raise ArithmeticError(why)


def records(path):
    h = sha256()
    rows, patterns = [], 0
    previous = 0
    with path.open("rb") as src:
        for line in src:
            row = json.loads(line)
            if isinstance(row, dict):
                require(not src.read(), "trailing data")
                break
            index, d, terms = row
            require(index > previous and len(d) == 13 and terms, "invalid row")
            previous = index
            h.update(line)
            rows.append(row)
            patterns += len(terms)
        else:
            raise ValueError("absent first-sieve footer")
    require(row["counts"].get("survives", 0) == len(rows) and row["patterns"] == patterns
            and previous <= row["rows"] and sum(row["counts"].values()) == row["rows"]
            and h.hexdigest() == row["data"], "first-sieve coverage mismatch")
    return rows


@lru_cache(maxsize=1)
def alt():
    ell, z, base = 321305081, 321132859, 111988234
    require(certified(ell) and (ell-1)%(P*MOD)==0 and pow(z,P,ell)==1 and z!=1
            and pow(base,MOD,ell)==1 and base!=1, "bad extra auxiliary field")
    return ell, [(pow(z,j,ell), CHI[j]) for j in range(1,P)], {pow(base,i,ell):i for i in range(MOD)}


def alternate(v):
    ell, weights, logs = alt()
    return sum(w*logs[pow(evaluate(v,z,ell), (ell-1)//MOD, ell)] for z,w in weights) % MOD


def finish(args):
    controls()
    rows = records(args.input)
    need = [set(), set()]
    for index, d, options in rows:
        for terms in options:
            qs = {q for q, j, t in terms}
            mode = int(ELL in qs)
            if mode and alt()[0] in qs:
                raise ValueError("a third auxiliary field is required")
            need[mode].update(qs)
    allq = need[0] | need[1]
    values = {}
    def accept(q, v):
        if q == ELL:
            special()
            require(v == SPECIAL, "unexpected exceptional vector")
            c = None
        else:
            c = coefficient(q, v)
        item = (c, alternate(v) if q in need[1] else None)
        require(values.setdefault(q,item) == item, "conflicting vector")
    if ELL in allq:
        accept(ELL,SPECIAL)
    for path in args.vectors:
        with path.open() as src:
            for line in src:
                left, tail = line.split(maxsplit=1)
                q = int(left)
                if q in allq and q not in values:
                    accept(q, list(map(int, tail.split())))
    pending = sorted(allq-values.keys())
    print(len(allq), "required primes", len(values), "verified from files", len(pending), "missing", flush=True)
    if args.generate:
        with args.generate.open("x") as out, Pool(args.jobs) as pool:
            for i, line in enumerate(pool.imap(generate, pending, chunksize=8), 1):
                require(line is not None, f"no Jacobi vector at {pending[i-1]}")
                q, *v = map(int, line.split())
                require(q == pending[i-1], "changed prime order")
                accept(q,v)
                out.write(line)
                if i%1000 == 0 or i == len(pending):
                    out.flush()
                    print(i, "of", len(pending), "generated", flush=True)
    require(allq == values.keys(), "unverified prime coefficients")
    ch = sha256()
    for mode in (0,1):
        for q in sorted(need[mode]):
            ch.update(f"{mode} {q} {values[q][mode]}\n".encode("ascii"))
    stats = Counter()
    with args.output.open("x") as dst:
        for index, small, options in rows:
            d = small+[-x for x in small]
            for terms in options:
                mode = int(any(q==ELL for q,j,t in terms))
                stats["signed"] += 1
                if sum(CHI[j]*t*values[q][mode] for q,j,t in terms) % MOD:
                    continue
                stats["pass"] += 1
                masks = compatible(terms)
                require(masks is not None, ("could not certify phase",terms))
                hit = next(partitions(*masks, [17-2*x for x in d]),None)
                if not masks[0]:
                    why = "no 17"
                elif not masks[1]:
                    why = "no 18"
                elif hit is None:
                    why = "no partition"
                else:
                    why = "candidate"
                stats[why] += 1
                record = [index, small, terms, why]
                if hit is not None:
                    w = list(map(int,verify_word(hit,d)))
                    other = [w[23*i % P] for i in range(P)]
                    for s in range(1,P):
                        cnt = Counter((v[i]-v[(i+s)%P])%3 for v in (w,other) for i in range(P))
                        require(cnt=={0:34,1:36,2:36},"invalid paired candidate")
                    record.extend(["".join(map(str,w)), "".join(map(str,other))])
                print(json.dumps(record),file=dst,flush=True)
    print("coefficient SHA256", ch.hexdigest(), "statistics", dict(stats), flush=True)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--generate", type=Path)
    p.add_argument("--vectors", type=Path, nargs="+", default=[])
    p.add_argument("--jobs", type=int, default=1)
    finish(p.parse_args())
