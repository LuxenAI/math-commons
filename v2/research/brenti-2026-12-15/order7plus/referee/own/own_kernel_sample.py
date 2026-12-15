"""Referee check 5 (sanity, not a proof step): exact values of K_{m,theta} at points of the open
region Omega°_{m,theta}, for (r,theta) in {(7,11),(8,13),(9,15)} and m <= r, with emphasis on the
regime of GLUING Lemma 4.6 (a cluster of n0 points just below theta and N non-integer points beyond).
Also checks Lemma S's identity K_{m,a}(s,t) = M_{a+m-1}(t) K_{m-1,a}(s) at the sampled points, and
that K_{7,10} takes a negative value at a cluster point (control: chain (7,10) must not certify).
"""
import os, random, sys
from fractions import Fraction as Fr
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spl import M, det_frac


def K(m, a, s):
    return det_frac([[M(a + i, x) for x in s] for i in range(m)])


def in_open_region(m, a, s):
    if not (0 < s[0] and all(s[l] < s[l + 1] for l in range(m - 1))):
        return False
    if not all(s[l] < a + l for l in range(m)):
        return False
    return all(not (x.denominator == 1 and a <= x <= a + m - 1) for x in s)


def random_point(rng, m, a, kind):
    while True:
        if kind == "uniform":
            den = rng.choice([7, 64, 1000])
            s = sorted(Fr(rng.randrange(1, (a + m - 1) * den), den) for _ in range(m))
        else:
            n0 = rng.randrange(1, m + 1)
            N = m - n0
            h = Fr(1, rng.choice([20, 100, 1000]))
            taus = sorted(rng.sample(range(1, 10 * n0 + 2), n0), reverse=True)
            low = [a - h * Fr(t, 10 * n0 + 2) for t in taus]
            beyond = []
            for r in range(1, N + 1):
                lo = max([Fr(a)] + beyond)
                hi = a + n0 + r - 1
                den = rng.choice([3, 7, 97])
                x = lo + Fr(rng.randrange(1, int((hi - lo) * den) + 1), den + 1) if hi > lo else None
                if x is None or x >= hi:
                    break
                beyond.append(x)
            s = low + beyond
            if len(s) != m:
                continue
        s = [Fr(x) for x in s]
        if in_open_region(m, a, s):
            return s


def main():
    rng = random.Random(20261215)
    fails = 0
    for (r, th) in ((7, 11), (8, 13), (9, 15)):
        cnt = 0
        mn = None
        for m in range(1, r + 1):
            nsamp = 30 if m < r else 120
            for kind in ("uniform", "cluster"):
                for _ in range(nsamp):
                    s = random_point(rng, m, th, kind)
                    v = K(m, th, s)
                    cnt += 1
                    if v <= 0:
                        fails += 1
                        print("  NONPOSITIVE K_{%d,%d} at %s" % (m, th, s))
                    # Lemma S identity: append t in (th+m-1, th+m) not an integer
                    t = th + m - 1 + Fr(rng.randrange(1, 97), 97)
                    if m + 1 <= r:
                        lhs = K(m + 1, th, s + [t])
                        if lhs != M(th + m, t) * v:
                            fails += 1
                            print("  LEMMA S IDENTITY FAILS at m=%d" % m)
        print("[%s] (%d,%d): K_{m,%d} > 0 at %d exact points of Omega° (m <= %d; uniform and cluster)"
              % ("PASS" if fails == 0 else "FAIL", r, th, th, cnt, r), flush=True)
    # control: K_{7,10} negative at a cluster point (the chain (7,10) fails, as it must)
    found = None
    for _ in range(3000):
        s = random_point(rng, 7, 10, "cluster")
        if K(7, 10, s) < 0:
            found = s
            break
    print("[%s] control: K_{7,10} < 0 found at %s" % ("PASS" if found else "INFO: none found", found))
    print("OWN KERNEL SAMPLE: %s (%d failures)" % ("ALL PASS" if fails == 0 else "FAILURES", fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
