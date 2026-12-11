"""Find every binary digit indicator with one certified common phase."""

from flint import fmpz_mat

from phase import phase, verify


def shifts(P):
    return [pow(2, i, P) for i in range(P//2)]


def linear_system(h, b):
    """Return exact pivot formulas in the free bits and the weight."""
    P = len(b)
    size = P//2+1
    rows = [[h*(i == j)-b[(i+j) % P] for j in range(P)] for i in range(P)]
    rows.append([1]*P)
    matrix = fmpz_mat(rows)
    aug = fmpz_mat([r+[int(i == P)] for i, r in enumerate(rows)])
    reduced, den, rank = aug.rref()
    den = int(den)
    if rank != size or not den:
        raise ArithmeticError("unexpected rank")
    reduced = [list(map(int, row)) for row in reduced.tolist()[:rank]]
    pivot = [next(i for i, t in enumerate(row) if t) for row in reduced]
    free = sorted(set(range(P))-set(pivot))
    if len(free) != size-1:
        raise ArithmeticError("inconsistent system")
    coeff = [[0]*size for _ in range(P)]
    for i, j in enumerate(free):
        coeff[j][i] = den
    for j, row in zip(pivot, reduced):
        coeff[j] = [-row[k] for k in free]+[row[-1]]
    # Verify a full affine parametrization, independent of the RREF algorithm.
    check = [[0]*size for _ in range(P+1)]
    check[-1][-1] = den
    if matrix*fmpz_mat(coeff) != fmpz_mat(check):
        raise ArithmeticError("bad pivot equations")
    return den, free, [(j, coeff[j]) for j in pivot]


def sums(items):
    ans = [0]
    for x in items:
        ans += [y+x for y in ans]
    return ans


def indicators(system, weight):
    """Join two groups of free bits, filtering one pivot at a time."""
    den, free, equations = system
    # Test diverse sums early. The order affects runtime only.
    order = sorted(equations, key=lambda r: len(set(r[1][:-1])), reverse=True)
    n = len(free)
    cut = (n+1)//2
    pool = dict.fromkeys(range(1 << cut), (1 << (1 << (n-cut)))-1)
    for _, row in order:
        table = {}
        for i, x in enumerate(sums(row[cut:n])):
            table[x] = table.get(x, 0) | (1 << i)
        left = sums(row[:cut])
        remaining = {}
        for i, mask in pool.items():
            need = -weight*row[n]-left[i]
            hit = mask & (table.get(need, 0) | table.get(need+den, 0))
            if hit:
                remaining[i] = hit
        pool = remaining
        if not pool:
            return []
    # Use the exact same pivot equations to unpack the full masks.
    maps = [(j, sums(row[:cut]), sums(row[cut:n]), weight*row[n])
            for j, row in equations]
    bits = [1 << j for j in free]
    lower, upper = sums(bits[:cut]), sums(bits[cut:])
    results = []
    for i, mask in pool.items():
        while mask:
            bit = mask & -mask
            j = bit.bit_length()-1
            mask ^= bit
            out = lower[i] | upper[j]
            for pos, a, b, extra in maps:
                y = a[i]+b[j]+extra
                if y == den:
                    out |= 1 << pos
                elif y:
                    raise ArithmeticError("inconsistent bit join")
            if out.bit_count() != weight:
                raise ArithmeticError("wrong weight")
            results.append(out)
    return results


def matches(mask, s, P=53):
    return (mask & ((mask >> s) | (mask << (P-s)))).bit_count()


def partitions(zeros, ones, expected=None, P=53):
    """Unordered final two classes, with optional target match counts."""
    SHIFTS = shifts(P)
    ALL = (1 << P)-1
    avoid = [0]*P
    for i, o in enumerate(ones):
        for j in range(P):
            if o >> j & 1:
                avoid[j] |= 1 << i
    full = (1 << len(ones))-1
    legal = set(ones)
    for z in zeros:
        pool = full
        for j in range(P):
            if z >> j & 1:
                pool &= ~avoid[j]
        if expected is not None:
            want = [t-matches(z, s, P) for s, t in zip(SHIFTS, expected)]
        while pool:
            bit = pool & -pool
            pool ^= bit
            o = ones[bit.bit_length()-1]
            t = ALL ^ z ^ o
            if t < o:
                continue
            if t not in legal:
                raise ArithmeticError("complement missing from the exact join")
            if expected is None or all(matches(o, s, P)+matches(t, s, P) == target
                                       for s, target in zip(SHIFTS, want)):
                yield z, o, t


def digits(masks, P=53):
    return "".join(str(next(j for j, v in enumerate(masks) if v >> i & 1))
                   for i in range(P))


def verify_word(masks, profile, P=53):
    SHIFTS = shifts(P)
    h = (P+1)//3
    if len(profile) != len(SHIFTS):
        raise ValueError("incomplete profile")
    word = list(map(int, digits(masks, P)))
    if [word.count(j) for j in range(3)] != [h-1, h, h]:
        raise ArithmeticError("wrong composition")
    for s, d in zip(SHIFTS, profile):
        for t in (s, P-s):
            counts = [0]*3
            for j in range(P):
                counts[(word[j]-word[(j+t) % P]) % 3] += 1
            if counts != [h-1-2*d, h+d, h+d]:
                raise ArithmeticError("direct verification failed")
    return digits(masks, P)


def compatible(terms, P=53):
    result = phase(terms, P)
    if result is None:
        return None
    h, b = result
    if not verify(terms, h, b, P):
        raise ArithmeticError("unverified phase")
    system = linear_system(h, b)
    zeros = indicators(system, (P-2)//3)
    ones = indicators(system, (P+1)//3) if zeros else []
    return zeros, ones
