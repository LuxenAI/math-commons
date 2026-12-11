"""Recover a length-53 or length-59 cyclotomic phase from signed split-prime valuations.

An output (h, b) is an exact certificate. A search miss makes no statement
about principality. Use verify(terms, h, b) to check a proposed certificate.
"""

from math import prod

from flint import fmpz_mat

from jacobi53 import evaluate, root as root53


def _data(terms, P):
    """Lift all nonprincipal roots for each rational prime and attach desired valuations."""
    if P not in (53, 59):
        raise ValueError("unsupported length")
    if P == 53:
        root = root53
    else:
        from characters59 import root
    orders = {}
    for q, j, t in terms:
        if not all(isinstance(x, int) for x in (q, j, t)) or not 1 <= j <= P//2:
            raise ValueError("expected integer q, j in 1..(P-1)/2 and integer valuation")
        d = orders.setdefault(q, [0]*P)
        d[j] += t
        d[P-j] -= t

    for q, d in sorted(orders.items()):
        z = root(q)
        m = max(d)
        if not m:
            continue
        # Hensel/Newton for X^P-1. One extra digit lets verify() test
        # exact equality, including at exponent 2m.
        precision = 1
        while precision < 2*m + 1:
            precision = min(2*precision, 2*m+1)
            mod = q**precision
            slope = P * pow(z, P-1, mod)
            z = (z - (pow(z, P, mod) - 1)*pow(slope, -1, mod)) % mod
        if z % q != root(q) or pow(z, P, mod) != 1:
            raise ArithmeticError("bad Hensel lift")
        # Largest exponent first at this prime. Ties are immaterial.
        yield q, m, sorted(((m+d[j], pow(z, j, mod)) for j in range(1, P)),
                           reverse=True)


def _lattice(data, h, P):
    """Triangular Newton interpolation basis, then multiply by 1-X."""
    modulus = h*h
    roots = [0]*(P-1)
    lead = [1]*(P-1)
    for q, m, pairs in data:
        mod = q**(2*m)
        other = modulus // mod
        idempotent = other * pow(other, -1, mod)
        for i, (valuation, z) in enumerate(pairs):
            roots[i] = (roots[i] + idempotent*z) % modulus
            lead[i] *= q**valuation

    # Entry i of roots combines the i-th root at each q. For row i, the
    # earlier roots vanish by construction. At all later roots the leading
    # multiplier supplies at least the required valuation. The triangular
    # determinant is the product of the local indices. Reducing nonleading
    # coefficients modulo h² preserves every constraint and the determinant.
    poly = [1]
    rows = []
    for a, z in zip(lead, roots):
        b = [(a*x+modulus//2) % modulus - modulus//2 for x in poly[:-1]] + [a]
        row = [x-y for x, y in zip(b+[0], [0]+b)]
        rows.append(row + [0]*(P-len(row)))
        poly = [(x-z*y) % modulus for x, y in zip([0]+poly, poly+[0])]
    return fmpz_mat(rows)


def _corr(v, lag):
    return sum(x*y for x, y in zip(v, v[lag:]+v[:lag]))


def _verify(data, h, b, P):
    if (not isinstance(h, int) or h != prod(q**m for q, m, _ in data)
            or len(b) != P or any(not isinstance(x, int) for x in b)
            or sum(b) != h or _corr(b, 0) != h*h
            or any(_corr(b, i) for i in range(1, P//2+1))):
        return False
    # b times its conjugate is h², so no other prime can occur.
    for q, _, pairs in data:
        for exponent, z in pairs:
            power = q**exponent
            value = evaluate(b, z, q*power)
            if not value or value % power:
                return False
    return True


def verify(terms, h, b, P=53):
    """Test the normalized cyclic norm identity and all local valuations."""
    return _verify(list(_data(terms, P)), h, b, P)


def _extract(reduced, data, h, P):
    target = h*h
    for row in reduced.tolist():
        v = list(map(int, row))
        if sum(v) or _corr(v, 0) != 2*target:
            continue
        # Seek v = (1-X^s)b in the cyclic group ring. Testing both
        # orientations is unnecessary since they differ by a signed shift.
        s = next((i for i in range(1, P//2+1) if _corr(v, i) == -target), None)
        if s is None:
            continue
        b = [0]*P
        for n in range(1, P):
            j = n*s % P
            b[j] = b[(j-s) % P] + v[j]
        if (sum(b) + h) % P == 0:
            b = [-x for x in b]
        offset, remainder = divmod(h - sum(b), P)
        if remainder:
            continue
        b = [x+offset for x in b]
        if _verify(data, h, b, P):
            return h, b
    return None


def phase(terms, P=53):
    """For records (q,j,t) with signed t at root(q)^j, return (h,b) or None.

    Repeated records add. The coefficient list b represents h*r up to a
    cyclic shift. Its sum h fixes the sign of a phase congruent to 1 at the ramified prime.
    """
    data = list(_data(terms, P))
    if not data:
        return 1, [1] + [0]*(P-1)
    h = prod(q**m for q, m, _ in data)
    lattice = _lattice(data, h, P)
    try:
        coarse = lattice.lll(delta=0.72, eta=0.83)
        answer = _extract(coarse, data, h, P)
        if answer is None:
            answer = _extract(coarse.lll(delta=0.90, eta=0.60), data, h, P)
        if answer is not None:
            return answer
    except (ArithmeticError, RuntimeError, ValueError):
        pass
    try:
        return _extract(lattice.lll(), data, h, P)
    except (ArithmeticError, RuntimeError, ValueError):
        return None
