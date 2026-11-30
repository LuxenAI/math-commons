"""Exact polynomial root isolation independent of the inertia proof (SymPy 1.14)."""

from sympy import Matrix, Poly, QQ, Rational, Symbol, bernoulli

m = Symbol("m")
previous = []
for d in range(6):
    moments = [bernoulli(j + 1, m) / (j + 1) for j in range(2 * d + 1)]
    matrix = Matrix(d + 1, d + 1, lambda i, j: moments[i + j])
    determinant = Poly(matrix.det(method="domain-ge"), m, domain=QQ)
    assert determinant.degree() == (d + 1) ** 2
    assert determinant.compose(Poly(1 - m, m, domain=QQ)) == (-1) ** (d + 1) * determinant
    isolated = determinant.intervals(eps=Rational(1, 4096))
    assert len(isolated) == d + 1
    assert all(multiplicity % 2 == 1 for _, multiplicity in isolated)
    boxes = [interval for interval, _ in isolated]
    # Disjoint enclosures certify the inequalities for these exact examples.
    assert all(right + 1 <= left for (_, right), (left, _) in zip(boxes, boxes[1:]))
    assert all(boxes[j][1] <= lo <= hi <= boxes[j + 1][0]
               for j, (lo, hi) in enumerate(previous))
    signs = [determinant.eval(k) for k in range(-d, d + 2)]
    assert all(signs)
    bins = [k for k, (a, b) in enumerate(zip(signs, signs[1:]), start=-d) if a * b < 0]
    assert len(bins) == len(boxes)
    assert all(k < lo <= hi < k + 1 for k, (lo, hi) in zip(bins, boxes))
    assert (determinant.eval(Rational(1, 2)) == 0) == (d % 2 == 0)
    if d == 2:
        assert bins == [-2, 0, 2]
    print(f"d={d}: {len(boxes)} real zeros, unit intervals starting at {bins}")
    previous = boxes
