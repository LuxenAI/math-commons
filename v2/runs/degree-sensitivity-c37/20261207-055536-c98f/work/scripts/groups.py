#!/usr/bin/env python3
"""Generators of the permutation groups used.  usage: groups.py NAME d  -> prints orbits.c input"""
import sys

def is_prime(p): return p > 1 and all(p % q for q in range(2, int(p ** .5) + 1))

def prim_root(p):
    for g in range(2, p):
        if all(pow(g, (p - 1) // q, p) != 1 for q in range(2, p) if (p - 1) % q == 0 and is_prime(q)):
            return g

def pl_maps(p, kind):
    """PSL(2,p) / PGL(2,p) on the projective line {0..p-1, inf=p}."""
    INF = p
    g = prim_root(p)
    def mob(a, b, c, dd):  # x -> (a x + b)/(c x + dd)
        im = []
        for x in range(p + 1):
            if x == INF:
                im.append(INF if c == 0 else a * pow(c, -1, p) % p)
            else:
                num = (a * x + b) % p; den = (c * x + dd) % p
                im.append(INF if den == 0 else num * pow(den, -1, p) % p)
        return im
    gens = [mob(1, 1, 0, 1), mob(g * g % p, 0, 0, 1), mob(0, p - 1, 1, 0)]
    if kind == "PGL": gens.append(mob(g, 0, 0, 1))
    return gens

def m24():
    p = 23; INF = 23
    gens = pl_maps(23, "PSL")
    Q = {x * x % p for x in range(1, p)}
    delta = []
    for x in range(p + 1):
        if x == INF: delta.append(INF)
        elif x == 0: delta.append(0)
        elif x in Q: delta.append(pow(x, 3, p) * pow(9, -1, p) % p)
        else: delta.append(9 * pow(x, 3, p) % p)
    gens.append(delta)
    return gens

def cyclic(n): return [[(i + 1) % n for i in range(n)]]
def dihedral(n): return [[(i + 1) % n for i in range(n)], [(-i) % n for i in range(n)]]
def agl1(p):
    g = prim_root(p)
    return [[(i + 1) % p for i in range(p)], [(g * i) % p for i in range(p)]]

def wreath(a, b):
    """S_a wr S_b on a*b points (b blocks of size a): point = blk*a + i"""
    n = a * b; gens = []
    def sw(x, y):
        im = list(range(n)); im[x], im[y] = y, x; return im
    if a > 1:
        gens.append(sw(0, 1))
        if a > 2:
            gens.append([(x // a) * a + ((x % a + 1) % a) if x < a else x for x in range(n)])
    if b > 1:
        gens.append([(x + a) % n for x in range(n)])
        gens.append([x + a if x < a else (x - a if x < 2 * a else x) for x in range(n)])
    return gens

def get(name):
    if name.startswith("PSL2_"): return pl_maps(int(name[5:]), "PSL")
    if name.startswith("PGL2_"): return pl_maps(int(name[5:]), "PGL")
    if name == "M24": return m24()
    if name.startswith("C_"): return cyclic(int(name[2:]))
    if name.startswith("D_"): return dihedral(int(name[2:]))
    if name.startswith("AGL1_"): return agl1(int(name[5:]))
    if name.startswith("Wr_"):
        a, b = map(int, name[3:].split("_")); return wreath(a, b)
    if name.startswith("Triv_"):
        n = int(name[5:]); return [list(range(n))]
    raise ValueError(name)

if __name__ == "__main__":
    gens = get(sys.argv[1]); d = int(sys.argv[2])
    n = len(gens[0])
    for g in gens: assert sorted(g) == list(range(n))
    if len(sys.argv) > 3: print(n, d, int(sys.argv[3]), len(gens))
    else: print(n, d, len(gens))
    for g in gens: print(*g)
