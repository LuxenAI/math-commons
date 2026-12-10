"""Certify the length-53 and length-59 spectral scans and a sharp positive control.

At a centered conjugate reflection the zero digit occupies the origin and
eight or nine pairs. Each other pair has digits 1 and 2 in either order. Negating
all orientations is conjugation, which interchanges opposite frequencies.
The driver uses a plus sign in the Fourier exponential.
"""

import argparse
from math import comb, isqrt
from pathlib import Path
import subprocess

SCALE = 1 << 45
FINE = 1 << 96


def polynomial(x, den, m):
    """den^m times 1 + sum_{j=1}^m 2 cos(j theta), x/den = 2 cos(theta)."""
    a, b = 2, x
    value = den + b
    for _ in range(2, m+1):
        a, b = b, x*b - den*den*a
        value = den*value + b
    return value


def intervals(m):
    # Locate all m roots with integer sign tests, then bisect without
    # using floating-point trigonometry. Order agrees with k=1,...,m.
    brackets = []
    for i in range(511, -513, -1):
        if polynomial(i, 256, m)*polynomial(i+1, 256, m) < 0:
            lo, hi = i*(FINE//256), (i+1)*(FINE//256)
            sign = polynomial(lo, FINE, m) > 0
            while hi-lo > 1:
                mid = (lo+hi)//2
                if (polynomial(mid, FINE, m) > 0) == sign:
                    lo = mid
                else:
                    hi = mid
            if polynomial(lo, FINE, m)*polynomial(hi, FINE, m) >= 0:
                raise ArithmeticError("uncertified cosine bracket")
            brackets.append((lo, hi))
    if len(brackets) != m:
        raise ArithmeticError("missing cosine root")
    return [(2*FINE, 2*FINE)] + brackets + brackets[::-1]


def weights(p=53):
    m = (p-1)//2
    bounds = intervals(m)
    cos, sin = [], []
    for j in range(p):
        lo, hi = bounds[j]
        c = (2*SCALE*lo+FINE)//(2*FINE)
        if not (2*c-1)*FINE <= 2*SCALE*lo <= 2*SCALE*hi <= (2*c+1)*FINE:
            raise ArithmeticError("uncertified rounded cosine")
        cos.append(c)
        # (2 sqrt(3) sin theta)^2 = 6 - 3 (2 cos 2 theta).
        lo, hi = bounds[(2*j) % p]
        a, b = (6*FINE-3*hi)*SCALE**2, (6*FINE-3*lo)*SCALE**2
        s = isqrt(a//FINE)
        s += 4*a > (2*s+1)**2*FINE
        if not max(0, 2*s-1)**2*FINE <= 4*a <= 4*b <= (2*s+1)**2*FINE:
            raise ArithmeticError("uncertified rounded sine")
        sin.append(s if j <= m else -s)
    return cos, sin


def parameters(ceiling=108, p=53):
    pairs = {min(pow(2, j, p), p-pow(2, j, p)) for j in range((p-1)//2)}
    if pairs != set(range(1, (p+1)//2)):
        raise ArithmeticError("incomplete unit orbit")
    cos, sin = weights(p)
    cap = isqrt(4 * ceiling * SCALE**2)
    return " ".join(map(str, [p, SCALE, cap, *cos, *sin])) + "\n"


def peak(word, p, tables):
    """Bracket the peak power times (2*SCALE)^2 in ordinary position order."""
    m, h = (p-1)//2, (p+1)//3
    if (len(word) != p or [word.count(c) for c in "012"] != [h-1, h, h]
            or any((int(word[j]) + int(word[-j])) % 3 for j in range(p))):
        raise ValueError("incorrect composition or reflection")
    cos, sin = tables
    amplitudes = []
    for k in range(1, p):
        c = SCALE
        s = 0
        for j in range(1, m+1):
            if word[j] == "0":
                c += cos[j*k % p]
            else:
                s += (1 if word[j] == "1" else -1) * sin[j*k % p]
        amplitudes.append((abs(3*c-s), k))
    error = (3*(h//2-1)+h+1)//2
    (top, position), (other, _) = sorted(amplitudes, reverse=True)[:2]
    return ((top-error)**2, (top+error)**2, position, top-other > 2*error)


# cap -> (anchored assignments after the zero bound, final survivors)
COVERAGE = {
    53: {108: (1562902528, 0), 114: (2051014656, 1)},
    59: {120: (28748283904, 0), 132: (48179445760, 16)},
}
# A word, a maximizing frequency, and the floor of 10^10 times its peak.
BEST = {
    53: ("00110111202112110002121020120102121000221221012220220", 13, 1136592963822),
    59: ("00220200101220221012021111201122012222101202110112020010110", 48, 1274008353504),
}


def verify_minimum(words, p, ceiling):
    word, frequency, floor = BEST[p]
    tables = weights(p)
    data = sorted((peak(w, p, tables), w) for w in words)
    (lo, hi, k, unique), winner = data[0]
    den = (2*SCALE)**2
    if (winner != word or k != frequency or not unique
            or not floor*den < lo*10**10 <= hi*10**10 < (floor+1)*den
            or any(a <= hi for (a, _, _, _), _ in data[1:])
            or any(b > ceiling*den for (_, b, _, _), _ in data)):
        raise ArithmeticError("minimum or relaxed-cap verification failed")
    print(f"{word}  peak at +{k} in "
          f"({floor//10**10}.{floor%10**10:010d}, "
          f"{(floor+1)//10**10}.{(floor+1)%10**10:010d})")


def run(binary, ceiling=108, p=53):
    result = subprocess.run([str(binary.resolve())], input=parameters(ceiling, p),
                            text=True, capture_output=True, check=True)
    length, sets, orbits, total, first, survivors, boundary = map(int, result.stderr.split())
    m, h = (p-1)//2, (p+1)//3
    if (length != p or sets != comb(m, h//2-1) or orbits != {53: 60115, 59: 345345}[p]
            or total != orbits*2**(h-1) or (first, survivors) != COVERAGE[p][ceiling]
            or boundary):
        raise ArithmeticError("invalid coverage or unresolved rounding interval")
    words = result.stdout.splitlines()
    if survivors != len(words):
        raise ArithmeticError("incomplete survivor list")
    print(f"p={p} cap={ceiling} zero sets={sets} orbits={orbits} anchored={total} "
          f"after zero test={first} survivors={survivors} uncertain={boundary}", flush=True)
    if words:
        verify_minimum(words, p, ceiling)
    return words


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    parser.add_argument("--length", type=int, choices=(53, 59), default=53)
    parser.add_argument("--ceiling", type=int, help="run one cap instead of both")
    parser.add_argument("--words", type=Path,
                        help="save exponent words at the selected cap (default pair cap)")
    args = parser.parse_args()
    caps = COVERAGE[args.length]
    if args.ceiling is not None and args.ceiling not in caps:
        parser.error(f"choose a ceiling in {list(caps)} for length {args.length}")
    selected = args.ceiling or min(caps)
    for cap in ([selected] if args.ceiling else caps):
        rows = run(args.binary, cap, args.length)
        if args.words and cap == selected:
            with args.words.open("x") as dest:
                for word in rows:
                    print(word, file=dest)
