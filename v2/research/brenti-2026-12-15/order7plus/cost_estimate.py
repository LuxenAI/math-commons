r"""Exact number of leaf minors of every (C) item of a chain at the top level (no subdivision):

    sum over the cells (c_1 <= ... <= c_N) of D  of  prod over groups g of  C(d+1, r_g),

where d = b + mu - 2 is the piece degree (d+1 Bernstein vectors per group) and r_g the group sizes.  This is the
work measure of the leafc census (before exact pruning), used to decide what is feasible.  Pure combinatorics.

Usage: python3 -I -B cost_estimate.py m a0
"""
import sys
from math import comb


def cells(mu, b, n0):
    N = mu - n0
    out = []

    def rec(prefix):
        r = len(prefix) + 1
        if r > N:
            out.append(tuple(prefix))
            return
        lo = prefix[-1] if prefix else b
        for c in range(lo, b + n0 + r - 1):      # c_r <= b + n0 + r - 2
            rec(prefix + [c])
    rec([])
    return out


def minors(mu, b, n0):
    d = b + mu - 2
    tot = 0
    cs = cells(mu, b, n0)
    for cell in cs:
        prod = 1
        for c in sorted(set(cell)):
            prod *= comb(d + 1, cell.count(c))
        tot += prod
    return len(cs), tot


if __name__ == '__main__':
    m, a0 = int(sys.argv[1]), int(sys.argv[2])
    for mu in range(m, 3, -1):
        b = a0 + m - mu
        for n0 in range(3, mu):
            nc, tot = minors(mu, b, n0)
            print(f'H^({mu},{b})_{n0 - 1} N={mu - n0}: cells {nc}, leaf minors {tot:,}')
