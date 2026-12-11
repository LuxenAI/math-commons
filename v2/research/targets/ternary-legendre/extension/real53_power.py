"""Certify the Fourier ceiling and the minimum peak among supplied real words.

No floating-point comparisons are used. Give word files, or --word E F.
The catalog coverage receipt is separate. Only a complete coverage audit of the
input catalog can turn a minimum for supplied words into a family theorem.
"""
from argparse import ArgumentParser
from collections import Counter
from functools import lru_cache
from pathlib import Path
from runpy import run_path
import json

P = 53
M = 26
MASK = (1 << P) - 1
pop = getattr(int, "bit_count", lambda x: bin(x).count("1"))


def need(test, msg):
    if not test:
        raise ValueError(msg)


def rotate(x, k):
    return (x << k & MASK) | (x >> (P-k))


def coefficients(e, f):
    need(0 <= e <= MASK and 0 <= f <= MASK and not e & f, "mask range or overlap")
    g = MASK ^ e ^ f
    need((pop(e), pop(f), pop(g)) == (17, 18, 18), "word counts")
    d = []
    for s in range(1, M+1):
        u, v, w = (rotate(c, s) for c in (e, f, g))
        n0 = pop(e & u) + pop(f & v) + pop(g & w)
        n1 = pop(e & v) + pop(f & w) + pop(g & u)
        need(2*n1+n0 == P and n0 % 2 == 1, "nonreal word")
        d.append((n0-17)//2)
    need(sum(d) == 0, "lag sum")
    return tuple(d)


def fold(s):
    t = s % P
    return min(t, P-t)


# If v is the coefficient vector in the e_j basis after decimation,
# evaluating at the first primitive root gives the power at frequency k.
ACTIONS = tuple(tuple(fold(j*pow(k, P-2, P))-1 for j in range(1, M+1))
                for k in range(1, M+1))


def sign_polynomial(x, scale):
    a, b, value = 2, x, scale+x
    for j in range(2, M+1):
        a, b = b, x*b-scale*scale*a
        value = scale*value+b
    return (value > 0)-(value < 0)


@lru_cache(None)
def centers(bits):
    need(bits >= 9, "precision")
    if bits == 9:
        get = run_path(str(Path(__file__).with_name("reflect.py")))["parameters"]
        rounded = list(map(int, get(P).split()))[3:3+M]
        boxes = []
        for c in rounded:
            lo, hi = 2*c-1, 2*c+1
            sl = sign_polynomial(lo, 512)
            need(sl*sign_polynomial(hi, 512) == -1, "initial isolation")
            mid = (lo+hi)//2
            sm = sign_polynomial(mid, 512)
            need(sm, "unexpected rational root")
            boxes.append((mid if sm == sl else lo, sl))
        need(len(boxes) == M and all(boxes[j][0] > boxes[j+1][0]+1
                                     for j in range(M-1)), "root index")
        return tuple(boxes)
    before = centers(bits-1)
    result = []
    for low, sl in before:
        mid = 2*low+1
        sm = sign_polynomial(mid, 1 << bits)
        need(sm, "unexpected rational root")
        result.append((mid if sm == sl else 2*low, sl))
    return tuple(result)


@lru_cache(None)
def grid(bits):
    # e_j lies strictly inside ((c_j-1)/den,(c_j+1)/den).
    c = tuple(2*t+1 for t, unused in centers(bits))
    return tuple(tuple(c[fold(k*j)-1] for j in range(1, M+1)) for k in range(1, M+1))


def band(d, bits):
    den = 2 << bits
    vals = [sum(a*b for a,b in zip(d,row)) for row in grid(bits)]
    greatest = max(vals)
    mid = 54*den+3*greatest
    eps = 3*sum(map(abs, d))
    return (mid-eps, mid+eps, den), vals


def within(d, bound=108, bits=28):
    while True:
        (low, high, den), unused = band(d, bits)
        if low == high:
            return low < bound*den
        if low >= bound*den:
            return False
        if high <= bound*den:
            return True
        # d has sum zero, so its power can equal a rational value only
        # for d=0, when the power is exactly 54.
        bits += 12


def sig(d, k):
    return tuple(d[i] for i in ACTIONS[k-1])


def compare(d, other):
    if d == other:
        return 0
    bits = 28
    while True:
        (a, b, den), unused = band(d, bits)
        (c, e, den2), unused = band(other, bits)
        if b < c: return -1
        if e < a: return 1
        if any(sig(d, k) == other for k in range(1,M+1)):
            return 0
        # Equality at maxima would identify two coefficient vectors on the
        # Q-basis e_1,...,e_26 and hence the same orbit.
        bits += 12


def summary(d, bits=36):
    while True:
        (lo, hi, den), vals = band(d, bits)
        tol = 2*sum(map(abs,d))
        candidates = [k+1 for k,v in enumerate(vals) if v >= max(vals)-tol]
        if len({sig(d,k) for k in candidates}) == 1:
            return {"lo":lo,"hi":hi,"den":den,"frequencies_up_to_sign":candidates}
        bits += 12


def word_rows(paths):
    for path in paths:
        with path.open() as stream:
            for line in stream:
                t = line.split()
                if t and t[0] == "word":
                    need(len(t) >= 3, "word columns")
                    yield int(t[1]),int(t[2])


def check(e, f):
    d = coefficients(e, f)
    return {"E": e, "F": f, "d": d, "power": summary(d), "below_108": within(d)}


def census(paths):
    good, totals, seen = [], Counter(), set()
    best, best_words, best_band = None, [], None
    for e,f in word_rows(paths):
        key = (e, min(f,MASK^e^f))
        need(key not in seen, "duplicate unordered coloring")
        seen.add(key)
        d = coefficients(e,f)
        (lo,hi,den), unused = band(d, 28)
        eligible = True if hi < 108*den else False if lo > 108*den else within(d)
        totals["words"] += 1
        if eligible:
            totals["below_108"] += 1
            good.append({"E":e,"F":f,"d":d})
        order = -1 if best is None or hi < best_band[0] else (
            1 if lo > best_band[1] else compare(d,best))
        if order < 0:
            best,best_band,best_words = d,(lo,hi),[(e,f)]
        elif order == 0:
            best_words.append((e,f))
    return {"input_counts":dict(totals),"least_peak":None if best is None else summary(best),
            "attaining_words":sorted(best_words),"below_ceiling":sorted(good,key=lambda t:(t["E"],t["F"]))}


def controls():
    # Chebyshev roots and field-basis comparisons, including a rational tie.
    z = (0,)*M
    need(band(z,28)[0] == (54*(2<<28),54*(2<<28),2<<28), "constant spectrum")
    need(within(z) and not within(z,54) and not within(z,53), "strict ceiling")
    v = (1,-1)+(0,)*(M-2)
    need(compare(v,sig(v,9)) == 0 and compare(v,z) == 1, "Galois and strict controls")
    need(summary(z)["frequencies_up_to_sign"] == list(range(1,M+1)), "all rational ties")
    w = check(2886254533616982,4787898285562537)
    b = w["power"]
    need(w["below_108"] and 1051*b["den"] < 10*b["lo"] < 10*b["hi"] < 1052*b["den"],
         "known admissible spectrum")
    try: coefficients(1,2)
    except ValueError: pass
    else: raise ValueError("bad composition accepted")
    print("integer root isolation, orbit ordering and power witnesses passed")


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("files",nargs="*",type=Path)
    p.add_argument("--word",nargs=2,type=int,metavar=("E","F"))
    p.add_argument("--json",type=Path,help="write the exact data for these inputs")
    p.add_argument("--selftest",action="store_true")
    a = p.parse_args()
    if a.selftest: controls()
    if a.word: print(json.dumps(check(*a.word)))
    if a.files:
        data = census(a.files)
        if a.json: a.json.write_text(json.dumps(data,indent=2)+"\n",encoding="ascii")
        print(json.dumps({k:v for k,v in data.items() if k!="below_ceiling"}))
    if not a.selftest and not a.files and not a.word: p.error("supply files, --word or --selftest")
