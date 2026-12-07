# PROBE, UNREVIEWED. Completeness-critic reimplementation (2026-12-07) of r3333_cyclic_search.c in different code.
# It uses the same search order and symmetry breaking, so it is a code-level, not a method-level, cross-check
# (node counts match exactly). Usage: python3 -I r3333_cyclic_recheck.py 43 44 42 45 51
# Independent check (different code from refuter's cyc.c): symmetric sum-free partition of Z_n\{0} into K classes.
# Colour class S (closed under negation) is triangle-free in the cyclic colouring iff no x,y in S with x+y in S (mod n).
import sys
def search(n, K):
    H = n // 2
    cls = [set() for _ in range(K)]   # residues (both signs) in each class
    col = [None] * (H + 1)
    nodes = 0
    def conflict(d, c):
        S = cls[c] | {d % n, (-d) % n}
        for x in (d % n, (-d) % n):
            for y in S:
                if (x + y) % n in S and (x + y) % n != 0:
                    return True
        return False
    def rec(d, used):
        nonlocal nodes
        nodes += 1
        if d > H:
            return True
        for c in range(min(K, used + 1)):
            if not conflict(d, c):
                cls[c].add(d % n); cls[c].add((-d) % n); col[d] = c
                if rec(d + 1, max(used, c + 1)):
                    return True
                cls[c].discard(d % n); cls[c].discard((-d) % n); col[d] = None
        return False
    r = rec(1, 0)
    return r, nodes, col[1:] if r else None
def check(n, word):
    import itertools
    c = lambda i, j: int(word[min((i - j) % n, (j - i) % n) - 1])
    return sum(1 for x, y, z in itertools.combinations(range(n), 3) if c(x, y) == c(y, z) == c(x, z))
if __name__ == "__main__":
    for n in map(int, sys.argv[1:]):
        r, nodes, col = search(n, 4)
        s = ''.join(map(str, col)) if r else ''
        print(n, 'found' if r else 'UNSAT', nodes, s, ('mono=%d' % check(n, s)) if r else '', flush=True)
