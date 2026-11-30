"""Independent order-four replay using exact unions, centered finite differences, and explicit Muirhead transfers."""
import itertools
from collections import Counter
from functools import lru_cache
from math import factorial

# Coefficients of u_{i,j}(x), in increasing order of degree.
U = (
    ((1,),),
    ((1,1),(0,1)),
    ((1,4,1),(0,3,3),(0,0,2)),
    ((1,11,11,1),(0,7,22,7),(0,0,12,12),(0,0,0,6)),
)

# Each certificate item is (four columns, exponent donor, exponent recipient, mass).
# Entries encode exponent tuples as digit strings sorted in ascending order.
TRANSFERS = {
    4: [
        ("1234","0013","1111",840), ("1234","0022","1111",144),
        ("2345","0233","1133",72), ("2345","0234","1134",144),
        ("2345","0244","1144",72), ("2345","0344","1244",72),
        ("2345","1344","2244",72),
    ],
    5: [
        ("1234","00013","01111",480), ("1234","00022","01111",120),
        ("1234","00112","01111",840), ("1234","00014","11111",480),
        ("1234","00023","11111",720), ("1235","00023","11111",120),
        ("1235","00113","11111",600), ("1345","00223","11113",240),
        ("1345","00224","11114",240), ("1345","11334","22224",240),
        ("2345","01223","11123",600), ("2345","01224","11124",600),
        ("2345","01224","11133",600), ("2345","01234","11134",600),
        ("2345","02334","22224",600), ("2345","12334","22234",600),
    ],
}


def direct_values(arguments, columns):
    m = len(arguments)
    if -1 in arguments:
        # Every cover of the support selects this parameter at least once.
        return [0] * len(columns)
    masks = tuple(range(1 << m))
    support = (1 << m) - 1
    degrees = tuple(bin(mask).count("1") for mask in masks)
    width = m + 4

    @lru_cache(maxsize=None)
    def row(i, mask):
        polynomial = list(U[i][degrees[mask]])
        for j, parameter in enumerate(arguments):
            if mask & (1 << j):
                polynomial = [(1+parameter)*v for v in polynomial]
            else:
                polynomial = [a+parameter*b for a,b in zip(polynomial+[0],[0]+polynomial)]
        return polynomial + [0] * (width - len(polynomial))
    first = row(0,0)
    # Multilinearity in the last row combines all admissible third masks.
    result = [0] * len(columns)
    triples = list(itertools.combinations(range(width), 3))
    for a in masks:
        if degrees[a] > 1:
            continue
        second = row(1,a)
        pair = {(i,j): first[i]*second[j] - first[j]*second[i]
                for i,j in itertools.combinations(range(width),2)}
        for b in masks:
            if degrees[b] > 2 or degrees[support ^ (a|b)] > 3:
                continue
            tail = [row(3,c) for c in masks if degrees[c] <= 3 and (a|b|c)==support]
            if not tail:
                continue
            third = row(2,b)
            last = [sum(component) for component in zip(*tail)]
            triple = {(h,i,j): pair[h,i]*third[j]-pair[h,j]*third[i]+pair[i,j]*third[h]
                      for h,i,j in triples}
            for k,(a0,b0,c0,d0) in enumerate(columns):
                result[k] += (triple[a0,b0,c0]*last[d0] - triple[a0,b0,d0]*last[c0]
                              + triple[a0,c0,d0]*last[b0] - triple[b0,c0,d0]*last[a0])
    return result


def ordinary_coefficients(values):
    # Given a quartic sampled at -2,-1,0,1,2, recover its ordinary coefficients
    # from Newton forward differences based at -2. Return factorial(4)*coefficients.
    differences = []
    for i in range(5):
        differences.append(values[0])
        values = [v-u for u,v in zip(values,values[1:])]
    w0,w1,w2,w3,w4 = differences
    # 24*sum differences[j] * binomial(x+2,j), expanded.
    return (24*w0+48*w1+24*w2, 24*w1+36*w2+8*w3-2*w4,
            12*w2+12*w3-w4, 4*w3+2*w4, w4)


def reaches_by_balancing(start, target):
    # Each edge is the elementary Muirhead inequality proved in the manuscript.
    seen, stack = {start}, [start]
    while stack:
        word = stack.pop()
        if word == target:
            return True
        for i, j in itertools.combinations(range(len(word)), 2):
            if word[j] - word[i] < 2:
                continue
            child = list(word)
            child[i] += 1
            child[j] -= 1
            node = tuple(sorted(child))
            if node not in seen:
                seen.add(node)
                stack.append(node)
    return False


def replay(m):
    cols = list(itertools.combinations(range(m+4),4))
    points = range(-2,3)
    powers = range(5)
    table = {((),r): direct_values(r,cols) for r in itertools.combinations_with_replacement(points,m)}
    for h in range(m):
        new = {}
        for head in itertools.combinations_with_replacement(powers,h):
            for tail in itertools.combinations_with_replacement(points,m-h-1):
                samples = [table[head, tuple(sorted((x,)+tail))] for x in points]
                coeffs = list(zip(*(ordinary_coefficients(vals) for vals in zip(*samples))))
                for k in powers:
                    if not head or head[-1] <= k:
                        new[head+(k,),tail] = coeffs[k]
        table = new
    mass, nonzero, negative = {}, set(), 0
    for (alpha,_), vector in table.items():
        size = factorial(m)
        for frequency in Counter(alpha).values():
            size //= factorial(frequency)
        for cols_i,value in zip(cols,vector):
            assert value % (24**m) == 0
            value //= 24**m
            if value:
                nonzero.add(cols_i)
                assert cols_i[-1] <= 6
                mass[cols_i,alpha] = size*value
                negative += value < 0
    if m == 0:
        assert mass == {((0,1,2,3),()): 1}
    for column, donor, recipient, amount in TRANSFERS.get(m,[]):
        column, donor, recipient = (tuple(map(int,word)) for word in (column,donor,recipient))
        assert sum(donor) == sum(recipient)
        assert all(sum(donor[j:]) >= sum(recipient[j:]) for j in range(m))
        assert reaches_by_balancing(donor, recipient)
        assert 0 < amount <= mass[column,donor]
        mass[column,donor] -= amount
        mass[column,recipient] += amount
    assert all(value >= 0 for value in mass.values())
    return len(cols), len(nonzero), negative


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    for m in range(7):
        print("support, tested, nonzero, negative orbits:", m, *replay(m), flush=True)
