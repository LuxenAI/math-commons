# Independent verifier for the order-kernel certificates

Verifier: `verify.py` in this directory (Python 3 standard library, integers and
`fractions.Fraction` only; no floats, no `math`, no numpy).

Certificate under test: `order-kernel/certifier/cert_m{m}_a{a}.json`
for (m,a) in {(2,1), (3,4), (4,5), (5,7)}. Only the JSON data and the format section of the
certifier's README were read. The certifier's generator and checker code (`gen.py`, `bbcore.py`,
`check.py`, `strict_check.py`, ...) were not opened.

There is no `STATEMENT.md` for this task. The checklist below is derived from the task
statement (definitions of `E`, `M_q`, `D_m`, `K_{m,a0}`) and from the certifier's claimed
summary.

## Target

For each claimed pair (m,a):

```math
K_{m,a}(s)=\det\bigl[M_{a+i}(s_l)\bigr]_{0\le i,l<m}\ \ge 0
\quad\text{for all real } s_0<s_1<\dots<s_{m-1},
```

where `M_q(x) = (1/(q-1)!) sum_{t=0}^{q} (-1)^t C(q,t) (x-t)_+^{q-1}` and `(y)_+^0 = [y >= 0]`,
so that `M_1 = 1_[0,1)`.

## Checklist

**C0. Conventions (exact self-tests).**
- (a) The truncated-power `M_q` satisfies the recurrence
  `M_q(x) = (x M_{q-1}(x) + (q-x) M_{q-1}(x-1))/(q-1)` at rational test points, for 2 <= q <= 13.
- (b) `E(N,k) = (N+1)! M_{N+2}(k+1)` for N <= 12. Here `E` comes from the recurrence in the
  statement, and the first rows are checked against (1),(1,1),(1,4,1),(1,11,11,1).
- (c) Support `[0,q]` and symmetry `M_q(x) = M_q(q-x)` at test points.

**C1. Header.** `m` and `a` equal the claimed pair, and `D = a+m-2`.

**C2. Domain reduction (proof).** Since `supp M_q = [0,q]`, `M_q(q) = 0` for q >= 2 and
`M_1(1) = 0`, every `M_{a+i}` (i < m) vanishes outside `[0, a+m-1) = [0, D+1)`. So K = 0 when
some `s_l` lies outside `[0, D+1)`. Inside that range each `s_l` lies in exactly one half-open
cell `[c, c+1)` with `0 <= c <= D`. Ordered s gives nondecreasing cell tuples.

**C3. Top-level coverage.** `tops` equals the list of all nondecreasing tuples in `{0..D}^m`,
generated independently. There are no duplicates or omissions, the order is the documented
one, and the count is `C(D+m, m)`. `len(tree) == len(tops)`.

**C4. Tree well-formedness.** Each code list is parsed in preorder as documented: `-1` is a
leaf, and `l >= 0` splits the interval at position l together with its maximal run of equal
intervals (size r), giving children k = r, r-1, ..., 0, with the first k positions of the run
in the left half. Every code must be an integer in `{-1, 0..m-1}`, and every list must be
consumed exactly. At every node, consecutive intervals must be equal or strictly separated
(right end of `I_l` <= left end of `I_{l+1}`).

**C5. Subdivision covers the region (proof).** For a run of r ordered points in a half-open
interval `I = I_L ∪ I_R`, exactly one k in 0..r puts the first k points in `I_L` and the rest in
`I_R`. Positions outside the run are unchanged. So the children's regions partition the parent
region, and by induction the leaves partition each top region.

**C6. Polynomial on each leaf interval is really M_q.** For each dyadic interval
`I = [c + num/2^L, c + (num+1)/2^L)` used by a leaf, with local `t in [0,1)`, take the piece of
`M_q` on cell c from the truncated-power formula (`t <= min(c,q)` terms). Substitute
`x = c + (num+t)/2^L`, convert to degree-D Bernstein coefficients
`b_j = sum_{k<=j} C(j,k)/C(D,k) a_k`, and use D >= q-1 for every q <= a+m-1. Cross-check: for
every interval, `sum_j b_j B_j(t)` equals the directly evaluated truncated-power `M_q` at several
rational t in [0,1).

**C7. Leaf identity and divided-out factors (proof plus numeric spot check).** On a leaf with
groups `g` (runs of equal intervals, sizes `r_g`):

```math
K(s)=\sum_{J}\det[b_{J}]\prod_{g}\det\bigl[B^D_{j}(t_l)\bigr]_{j\in J_g,\ l\in g},
```

where `J_g` runs over strictly increasing r_g-subsets of `{0..D}`. The factors divided out are:
- (a) the Bernstein collocation minors. For `0 <= t_1 < ... < t_r < 1` and
  `j_1 < ... < j_r`, each minor equals `prod C(D,j_k) prod (1-t_l)^D` times the generalised
  Vandermonde `det[x_l^{j_k}]` with `x = t/(1-t)`, `0 <= x_1 < ... < x_r`, so it is >= 0. If
  `x_1 = 0`, expand along that row.
- (b) a positive integer scaling of the Bernstein vectors on each interval. The determinant
  scales by `prod_g L_g^{r_g} > 0`.

The verifier checks the identity exactly at rational points in sampled leaf regions, comparing
it with K evaluated directly from the truncated-power formula.

**C8. Leaf test.** For every leaf, every minor `det[b_J] >= 0`. The number of minors examined
equals `prod_g C(D+1, r_g)`.

**E0/E1. Enumerator cross-check.** The production leaf test (exterior-product recursion with
unrolled inner loops) must agree exactly with a plain `itertools.product(combinations)` plus
Bareiss determinant method. The comparison covers count, minimum, sum and number of zeros, on
random patterns (E0), on every leaf of (2,1), (3,4) and (4,5), and on 12 random leaves of
(5,7) (E1).

**R (sanity, not proof).** K >= 0 at 300 random rational ordered points per case, by direct
evaluation.

**C9. Negative controls (in memory; each must be rejected).**
- (a) In each nontrivial certificate, a split node is replaced by a leaf.
- (b) A top pattern is dropped.
- (c) The header `a` is changed.
- (d) A code list is truncated, or an extra code is added.
- (e) Known-bad kernel (3,3): an exact rational point with K_{3,3} < 0 is found by direct
  evaluation, and the all-leaf certificate for (3,3) is rejected by the same leaf test.

**Supplementary (strictness chain; not part of the certificate data).**
- S1: `K_{m,a0}(sigma, sigma+1, ..., sigma+m-1) > 0` for `sigma = 1/2, 3/2, ..., a0-1/2`.
- S2: `D_m(n,k) > 0` for `0 <= k <= n <= max(a0-2, 30)`, computed exactly with Eulerian
  numbers.
- S3 (sanity): `det[M_p(delta + l - j)]_{l,j<m} > 0` for half-integer `delta in (0,p)` and
  p <= 20. This is the Schoenberg-Whitney positivity of the collocation factor at `s*`.

**Not checked here (cited or out of scope).** The basic composition / continuous Cauchy-Binet
formula, total positivity of B-spline collocation matrices (Karlin 1968; de Boor 1976),
Schoenberg-Whitney, positivity of generalised Vandermonde determinants, and claim C3 of the
order-5 PROOF.md.

## Run

Command, run from this directory: `python3 -I -B verify.py` (under `nice` and
`ulimit -v 4000000`, with 2 worker processes; about 56 s wall). Output: `verify_out.txt`.
It prints `VERIFIED` with exit 0, and the per-case verdicts are (2,1) pass, (3,4) pass,
(4,5) pass and (5,7) pass. The four certificate files' sha256 values match the certifier's
manifest. The auxiliary scripts are `explore33.py` (exact search that located the (3,3)
witness used in C9e) and `mutate_c7.py` (shows that C7 fails on corrupted Bernstein data).
