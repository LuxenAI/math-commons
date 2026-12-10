"""Find a candidate for a length-53 Jacobi sum times a difference of roots.

The caller certifies q, checks the vanishing conditions, and computes the
character. Reduction here is a search heuristic. A miss proves nothing.
"""

from flint import fmpz_mat


def _basis(q, root):
    # H vanishes at the 26 prescribed roots. Its coefficients are lifted
    # to small signed integers. The leading coefficient stays equal to 1.
    h = [1]
    y = 1
    for _ in range(26):
        y = y * root % q
        h = [(a - y*b) % q for a, b in zip([0] + h, h + [0])]
    h = [x - q if 2*x > q else x for x in h]

    # Before multiplication by X-1 the rows span the polynomials of
    # degree <= 51 divisible by H modulo q, by monic division.
    rows = []
    for poly in ([q], h):
        delta = [a - b for a, b in zip([0] + poly, poly + [0])]
        for i in range(26):
            rows.append([0]*i + delta + [0]*(53 - i - len(delta)))
    return fmpz_mat(rows)


def _candidate(reduced, q):
    for row in reduced.tolist():
        v = list(map(int, row))
        if sum(v) == 0 and sum(x*x for x in v) == 2*q:
            return v
    return None


def short(q, root):
    """Return 53 integer coefficients of norm squared 2q, or None on a miss."""
    if q <= 53 or q % 53 != 1 or root % q == 1 or pow(root, 53, q) != 1:
        raise ValueError("expected a split prime and an element of order 53")
    basis = _basis(q, root)
    # Relax size reduction on the large entries, then refine only if
    # needed. The original basis is retained for ordinary LLL on a miss.
    try:
        coarse = basis.lll(delta=0.72, eta=0.83)
        v = _candidate(coarse, q)
        if v is None:
            v = _candidate(coarse.lll(delta=0.90, eta=0.60), q)
        if v is not None:
            return v
    except (ArithmeticError, RuntimeError, ValueError):
        pass
    try:
        return _candidate(basis.lll(), q)
    except (ArithmeticError, RuntimeError, ValueError):
        return None
