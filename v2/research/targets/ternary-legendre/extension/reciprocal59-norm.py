"""Independent characteristic-zero filters for the shortest reciprocal difference at 59."""
from collections import Counter
from fractions import Fraction
from math import gcd, isqrt
from pathlib import Path
from importlib.util import module_from_spec, spec_from_file_location
import argparse
import json

P, N, S = 59, 177, 1 << 24
POS = {1: 0, 10: 0, 16: 1, 19: 1, 24: 1, 29: 1, 6: 2}
COLOR = {**POS, **{P-j: -c % 3 for j,c in POS.items()}}
J = sorted(COLOR)
C = [COLOR[j] for j in J]
UNITS = [(1,0), (0,1), (-1,-1)]
NBOUND = 116**58
HERE = Path(__file__).resolve().parent


def need(v, why):
    if not v:
        raise ArithmeticError(why)


def signs(mask):
    return [1-2*((mask >> j) & 1) for j in range(len(J))]


def templates():
    rev = [J.index(-j % P) for j in J]
    for mask in range(1 << 14):
        s = signs(mask)
        if tuple(sum(e*UNITS[c][k] for e,c in zip(s,C)) for k in (0,1)) != (1,0):
            continue
        reflected = sum(((mask >> i) & 1) << j for j,i in enumerate(rev))
        # Use the lexicographically least SIGN list (minus precedes plus).
        if tuple(signs(reflected)) < tuple(s):
            continue
        yield mask, 1 + (mask != reflected)


def certified_cos():
    spec = spec_from_file_location("rational_angles", HERE / "even-windings53.py")
    angles = module_from_spec(spec)
    spec.loader.exec_module(angles)
    lo,hi = angles.pi_interval(40)
    cos = []
    for k in range(N):
        j = min(k,N-k)
        reflected = 4*j > N
        r = Fraction(N-2*j if reflected else 2*j,N)
        low = angles.taylor(r*hi,False,40)[0]
        high = angles.taylor(r*lo,False,40)[1]
        v = round(S*low)
        need(v == round(S*high), "rounding ambiguous")
        cos.append(-v if reflected else v)
    return cos


def spectral_table():
    cos = certified_cos()
    pairs = [(i,j) for j in range(14) for i in range(j)]
    return pairs, [[cos[(59*(C[i]-C[j])+3*k*(J[i]-J[j])) % N] for i,j in pairs]
                   for k in range(1,P)]


def classify_power(mask, tab):
    pairs, rows = tab
    s = signs(mask)
    coeff = [s[i]*s[j] for i,j in pairs]
    peaks = [14*S + 2*sum(a*b for a,b in zip(t,coeff)) for t in rows]
    # 91 rounded cosines, each used with signed coefficient two.
    need(all(abs(v-80*S) > 91 for v in peaks), "uncertified power boundary")
    return max(peaks) > 80*S


def split_moduli():
    x = 2_000_000_000 // N
    modprod = 1
    while modprod <= 2*NBOUND:
        x += 1
        q = x*N + 1
        if q%2 == 0 or any(q%i == 0 for i in range(3,isqrt(q)+1,2)):
            continue
        g = 2
        while True:
            a = pow(g,(q-1)//N,q)
            if a != 0 and pow(a,3,q) != 1 and pow(a,59,q) != 1:
                break
            g += 1
        need(pow(a,N,q)==1, "root order")
        yield q,a
        modprod *= q


def norm_tables():
    out = []
    for q,a in split_moduli():
        roots = [pow(a,j,q) for j in range(N)]
        rows = []
        for k in range(1,P):
            e = [(59*c+3*k*j)%N for j,c in zip(J,C)]
            rows.append(([roots[i] for i in e],[roots[-i] for i in e]))
        out.append((q,rows))
    return out


def signed_norm(mask, tables):
    s = signs(mask)
    n,m = 0,1
    for q,rows in tables:
        f = 1
        for a,b in rows:
            x = sum(t*y for t,y in zip(s,a))
            y = sum(t*v for t,v in zip(s,b))
            f = (f*(80-(x%q)*(y%q)))%q
        n += m * (((f-n)*pow(m,-1,q)) % q)
        m *= q
    if 2*n > m:
        n -= m
    need(m>2*NBOUND and abs(n)<=NBOUND, "CRT range")
    return n


def impossibility(n,u):
    return n > 0 and gcd(n,N)==1 and 1 < u <= n and n%u==0 and gcd(u,n//u)==1 and u%N!=1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dump", type=Path, help="write signed norms for optional separate resultant checks")
    args = parser.parse_args()
    data = json.loads((HERE/"reciprocal59-norm-divisors.json").read_text())
    divs = {int(k):int(v) for k,v in data["divisors"].items()}
    rows = dict(templates())
    need(len(rows)==576 and sum(rows.values())==1126 and set(divs)<=rows.keys(), "orientation coverage")
    tab, mods = spectral_table(), norm_tables()
    need(impossibility(353*1061,353) and not impossibility(5**116,5), "norm controls")
    counts,labeled,norms = Counter(),Counter(),{}
    for mask,w in sorted(rows.items()):
        spectral = classify_power(mask,tab)
        n = signed_norm(mask,mods)
        norms[mask] = str(n)
        if mask in divs:
            need(impossibility(n,divs[mask]) and not spectral,"invalid unitary divisor")
        if not spectral:
            need(n>0, "lost positivity")
        key = "power" if spectral else "unitary_divisor" if mask in divs else "unresolved_by_these_tests"
        counts[key] += 1
        labeled[key] += w
    ordered = lambda c: dict(sorted(c.items()))
    need(ordered(counts)==data["classes"] and ordered(labeled)==data["signs"], "changed classification")
    if args.dump:
        args.dump.write_text(json.dumps(norms,sort_keys=True)+"\n")
    print("classes",ordered(counts),"sign assignments",ordered(labeled))
    print("split moduli",len(mods),"CRT absolute bound",NBOUND)


if __name__ == "__main__":
    main()
