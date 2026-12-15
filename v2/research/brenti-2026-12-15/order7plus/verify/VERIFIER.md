# Verifier checklist (written before any verification code)

Target claim. The certificates in `../certs` claim that the hypotheses of Corollary 5.1 of
`../../gluing/GLUING.md` (the chain form of Theorem G) hold for (m, a0) = (7,11), (8,13) and (9,15).
This checklist comes from the definitions in GLUING.md §1, the statements of Theorem 4.0 and
Corollary 5.1, and the claim itself. It does not come from the generator code, which was not opened.

## Definitions used (GLUING §1)

- M_1 = 1_[0,1). M_{q+1}(x) = ∫_{x−1}^{x} M_q(t) dt.
- ECT(μ,b), defined for b ≥ μ+1: W_k := W(M_b, …, M_{b+k−1}) > 0 on the open interval (0,b) for
  k = 1..μ. Here W = det[u_i^{(r)}], with row r the derivative order and column i the function.
- U_1 = (M_{b+1}, …, M_{b+μ−1}). For 3 ≤ n0 ≤ μ−1 put N = μ − n0. Then
  H^{(μ,b)}_{n0−1}(x) = det[U_1(b), U_1'(b), …, U_1^{(n0−2)}(b), U_1(x_1), …, U_1(x_N)].
- D^{(μ,b)}_{n0} = { b < x_1 < … < x_N : x_r ∉ Z, x_r < b + n0 + r − 1 }.
- Chain: b(μ) = a0 + m − μ for μ = 1..m.
- (A_μ) is ECT(μ, b(μ)) for μ = 2..m.
- (C_μ) is H^{(μ,b(μ))}_{n0−1} > 0 on D^{(μ,b(μ))}_{n0} for 3 ≤ n0 ≤ μ−1. It is empty for μ ≤ 3.

## Checklist

### K0. Conventions

- K0a. Derive the piece polynomials of M_q on [k, k+1] exactly from the integral recursion, for
  q ≤ a0 + m − 1.
- K0b. Cross-check every piece against the independent truncated-power formula
  (q−1)! M_q(x) = Σ_i (−1)^i C(q,i) (x−i)_+^{q−1}.
- K0c. Cross-check support, positivity at midpoints and the partition of unity Σ_k M_q(x+k) = 1.
- K0d. Confirm M_q ∈ C^{q−2}: adjacent pieces agree to order q−2 at every knot. This makes the
  Wronskians and the derivative columns of H well defined (two-sided).

### K1. Item list, for each target

- K1a. The certificate's target equals (m, a0). Its stages equal b(μ) = a0 + m − μ, and every stage
  has b(μ) ≥ μ+1.
- K1b. The certificate's (A) items are exactly {ECT(μ, b(μ)) : μ = 2..m}. The Wronskian indices are
  k = 1..μ, which is m(m+1)/2 − 1 Wronskians in total.
- K1c. The certificate's (C) items are exactly {(μ, b(μ), n0) : 4 ≤ μ ≤ m, 3 ≤ n0 ≤ μ−1}, which is
  C(m−2, 2) items, each with N = μ − n0. No item is missing, extra or duplicated.
- K1d. Every item and the certificate as a whole claim `pass`.

### K2. (A) items, recomputed independently

For every μ, every k and every unit piece [j, j+1] with 0 ≤ j ≤ b−1:

- K2a. Form the W_k piece as an exact integer polynomial: Bareiss over Z[t] of the derivative matrix
  of the scaled pieces (q−1)! M_q(j+t). These positive column scalings do not change the sign.
- K2b. Spot-check W_k at rational points against a Fraction determinant built from the
  truncated-power values.
- K2c. Prove W_k > 0 on the open piece (j, j+1) from exact Bernstein coefficients on [0,1]. All
  coefficients must be ≥ 0 and some must be > 0. Exact dyadic subdivision is the fallback.
- K2d. Prove W_k(j) > 0 at every interior knot j = 1..b−1. The pieces on both sides must agree
  there, which the C^{μ−1} smoothness predicts. Together, K2c and K2d give W_k > 0 on (0,b).
- K2e. Compare with the certificate's per-piece records: piece count = b, degree, Bernstein code
  and leaf counts.

### K3. (C) items, recomputed independently

- K3a. Derivative columns F = [U_1^{(r)}(b)], r = 0..n0−2, computed from the pieces. Left and right
  derivatives must agree. F must have full column rank n0−1. F must equal the certificate's `F` (with
  rows scaled by (q−1)!).
- K3b. Cells. D is the disjoint union, over integer c with b ≤ c_1 ≤ … ≤ c_N and c_r ≤ b+n0+r−2, of
  the cells {x ordered : c_r < x_r < c_r + 1}. The enumerated cells must equal the certificate's
  `tops`, and every recorded tree must be a single leaf. If a tree is not a single leaf, it is
  replayed or flagged.
- K3c. Leaf lemma (proved in README.md, §Soundness). On a cell, split the coordinates into maximal
  runs (groups) that share an interval [c, c+1]. Let b^c_0..b^c_d be the degree-d Bernstein
  coefficient vectors of U_1 on [c, c+1], with d = b+μ−2. Then
  H(x) = Σ_J det[F | b_J] · Π_groups det[B_{J_s}(t_r)],
  where J runs over index tuples that increase strictly within each group. Every generalized Bernstein
  Vandermonde factor is > 0 at points of the open cell. So "every det[F | b_J] ≥ 0, and some > 0"
  implies H > 0 on the cell.
- K3d. Exact census of the leaf minors for every cell of every (C) item:
  - pure-Python full route det[F | b_J] (no projection) where it is feasible;
  - a C helper otherwise, with my own projection L (L F = 0, sign fixed exactly).
    - Planned: a double filter with a proven error bound and an exact GMP fallback.
    - Amended during coding: a pure-GMP mode (`--exact`) turned out to be fast enough, so it is the
      default and no floating point enters the verdict. The filter remains available as `--filter`.
  - The C helper must agree cell by cell with the Python census on every item where both run.
- K3e. Each cell has neg = 0 and pos > 0.
- K3f. My per-cell (total, zero, pos, neg) counts are compared with the certificate's census files,
  where they exist, and with the chain certificate's totals (`minors`, `zero_minors`).
- K3g. Consistency of the certificate's projection data `G` and `kappa_sign`: G·F = 0, rank N, and
  sign det[F|V] = kappa_sign · sign det(G V) on test matrices. This is extra; the census does not use
  `G`.

### K4. Negative controls (all must be rejected)

- K4a. Chain (7,10): ECT(7,10) must fail, with an exact rational point where some W_k < 0.
- K4b. Chain (6,7): ECT(6,7) must fail in the same way.
- K4c. Tampered in-memory copies of the (7,11) certificate must be rejected. The copies:
  - a cell removed from a (C) item;
  - a changed `F` entry;
  - an ECT item removed;
  - a changed census count;
  - a (C) item's `n0` changed.
- K4d. A census run with one F column negated must report negative minors and be rejected. This is
  run in both the Python census and the C helper.
- K4e. A local defect must also be caught. One Bernstein column of the same item is negated, so only
  the minors that use it change sign. Both engines must reject it with identical per-cell counts. This
  control was added while coding, before the full run.

### K5. Verdict

Print one line per check. Print VERIFIED and exit 0 only if every check in K0–K4 passes. Otherwise
print the failure and exit 1.

### Out of scope

- The S1/S2 files `strict_r*.json`.
- The partial (10,17) run.
- The TP_r consequence and its other dependencies, ADDENDUM items 2–5 and 8.
- The proof of Theorem G and Corollary 5.1 themselves. GLUING.md is taken as given.
