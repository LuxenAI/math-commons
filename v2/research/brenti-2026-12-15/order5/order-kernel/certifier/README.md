# Order-kernel certificate: K_{m,a0} >= 0 for (m,a0) = (2,1), (3,4), (4,5), (5,7)

Directory: `order-kernel/certifier/`

## 1. What is certified

Notation. `M_q` is the cardinal B-spline of order q with knots 0..q, and `M_1 = 1_[0,1)`.
For integers m >= 1 and a >= 1, let `f(x) = (M_a(x), M_{a+1}(x), ..., M_{a+m-1}(x))^T` and

    K_{m,a}(s) = det[ M_{a+i}(s_l) ]_{0<=i,l<m} = det[f(s_0), ..., f(s_{m-1})].

**Theorem A (computer-assisted, exact arithmetic).** For (m,a) in {(2,1), (3,4), (4,5), (5,7)},
`K_{m,a}(s) >= 0` for every real `s_0 < s_1 < ... < s_{m-1}`.

**Theorem B (strictness and finite range, exact arithmetic plus classical theorems).** For
1 <= m <= 5 and all 0 <= k <= n,

    D_m(n,k) = det(E(n+i, k+j))_{0<=i,j<m} > 0.

Theorem B follows from Theorem A, the facts checked by `strict_check.py`, and three classical
results (section 4). With claim C3 of `v2/runs/brenti-order5/20261215-073521-c4e1/work/PROOF.md`
(the Fekete-type reduction), Theorem B gives the order-5 case of Brenti's Conjecture 2.12:
every minor of order <= 5 of the Eulerian triangle is >= 0. **I did not re-verify C3.** This
conclusion has had no independent review. A different owner should review it before anyone
relies on it.

Theorem B also covers the open claim C9 of that PROOF.md, all n with n+m-1 > 600, without the
N <= 600 computation C4. C4 remains an independent cross-check for small n.

## 2. Method (proof of Theorem A from the certificate)

**Domain reduction.** If some `s_l < 0` or `s_l >= a+m-1`, then column l of the matrix is zero
and K = 0. Otherwise every `s_l` lies in a unit cell `[c, c+1)` with `c in {0..D}` and `D = a+m-2`.
Because s is ordered, the cells form a nondecreasing tuple `c_0 <= ... <= c_{m-1}`. The
**top-level patterns** are all such tuples: `C(D+m, m)` of them, in
`itertools.combinations_with_replacement` order.

**Patterns and subdivision.** A pattern is a tuple of half-open dyadic intervals
`I_0 <= I_1 <= ... <= I_{m-1}`. Each interval is `(c,num,L) = [c+num/2^L, c+(num+1)/2^L)` and
lies inside one unit cell. Here `I <= J` means that I = J or that I lies entirely to the left of
J. The pattern region is `{s ordered : s_l in I_l}`. Equal consecutive intervals form a *group*.
Splitting the interval of a group of size r into its two halves gives r+1 child patterns: k
points in the left half and r-k in the right half, for k = r..0. Their regions cover the parent
region.

**Leaf test (sufficient condition).** On an interval I with local variable `t in [0,1)`, every
M_q is a single polynomial piece. Write `f = sum_{j=0}^{D} b^I_j B^D_j(t)`, where `B^D_j` are the
Bernstein polynomials and `b^I_j in Q^m`. For ordered s in the pattern region, multilinearity of
det gives `K(s) = sum det[b_{j_0},...,b_{j_{m-1}}] prod_l B_{j_l}(t_l)`. Inside each group,
terms with a repeated index vanish. Antisymmetrisation over the remaining indices gives

    K(s) = sum_J det[ b^{I_0}_{j_0}, ..., b^{I_{m-1}}_{j_{m-1}} ] * prod_groups det[ B^D_{j_k}(t_l) ]_{k,l in group},

where J runs over index tuples that are strictly increasing inside each group. For
`0 <= t_1 < ... < t_r <= 1` and `j_1 < ... < j_r`, the Bernstein collocation minor is >= 0. Proof:
for t < 1, `B^D_j(t) = C(D,j)(1-t)^D x^j` with `x = t/(1-t)` increasing, so the minor equals
`prod C(D,j_k) prod (1-t_l)^D` times a generalised Vandermonde `det[x_l^{j_k}] >= 0`. The case
t_r = 1 follows by continuity. Hence:

> If every such minor `det[b_J]` is >= 0, then K >= 0 on the whole pattern region.

At points on a dyadic or integer boundary the half-open convention selects the right-hand
piece. This matches `M_1 = 1_[0,1)` and is immaterial for a >= 2, where every M_q is
continuous. Each vector `b_j` may be replaced by a positive multiple with integer entries, so
all minors are integer determinants.

**Certificate.** For each top-level pattern, a subdivision tree whose leaves all pass the leaf
test. The leaves cover the domain, so Theorem A follows.

## 3. Files and certificate format

| file | role |
|---|---|
| `bbcore.py`, `gen.py` | Generator. Uses the truncated-power formula for B-spline pieces, a Taylor shift for Bernstein coefficients on subintervals, numpy object arrays of Python ints, and Laplace expansion along the last column. `python3 gen.py m a` writes `cert_m{m}_a{a}.json`. Splitting rule: split the coarsest interval of a failing pattern. |
| `check.py` | **Independent minimal checker.** Standard library only; imports nothing from the generator. It builds B-spline pieces by the Cox-de Boor recursion `M_{q+1}(x) = (x M_q(x) + (q+1-x) M_q(x-1))/q` and dyadic Bernstein coefficients by de Casteljau halving, and computes minors by Laplace expansion along the first column. It asserts that the number of minors at each leaf is `prod C(D+1, r_g)` and spot-checks 3 random minors per leaf by Fraction Gaussian elimination. Self-tests: it reproduces E(N,k) for N <= 10, and Bernstein forms agree with power forms at test points. `python3 check.py cert.json [--part P/NP]`. |
| `strict_check.py` | Exact checks S1 and S2 (section 4) and sanity checks T1 and T2. |
| `cert_m2_a1.json`, `cert_m3_a4.json`, `cert_m4_a5.json`, `cert_m5_a7.json` | Certificates. |
| `run_all.sh`, `run_all_out.txt` | Full reproduction (generate, check, strict checks, sha256) and its log. |
| `negctl.py`, `negctl_out.txt` | Negative controls on cases with known exact negatives. |
| `tamper.py`, `tamper_out.txt` | Tampered certificates are rejected. |
| `log_gen_m*_a*.txt`, `chk57_p*.txt` | Generator and checker logs. |
| `manifest.json` | sha256 of every file above. |

Certificate JSON:

* `m`, `a`, `D = a+m-2`.
* `tops`: the list of all nondecreasing cell tuples in `{0..D}^m`, in
  `combinations_with_replacement` order. The checker asserts that the list is exactly this.
* `tree[t]`: the preorder code list for top pattern t. `-1` marks a leaf. `l >= 0` means: split
  the interval at position l, together with its whole group of equal intervals. The children
  are visited in order k = r, r-1, ..., 0, where k is the number of points in the left half. The
  checker asserts that every code list is consumed exactly.
* `stats`: generator statistics. These are informational only; the checker does not read them.
  `stats.time` is wall time, so file hashes differ between runs. `tops` and `tree` are
  deterministic.

## 4. Strict positivity (Theorem B)

Fix m <= 5 and a0 = 1, 4, 5, 7 for m = 2, 3, 4, 5. (m = 1 is trivial: `D_1 = E(n,k) > 0`.)

*Range n >= a0-1.* Put p = n+2-a0 >= 1. Since `M_{a0+i} * M_p = M_{n+2+i}` and
`E(N,k) = (N+1)! M_{N+2}(k+1)`, the basic composition formula (Karlin, *Total Positivity*,
1968, Ch. 1) gives

    D_m(n,k) = prod_i (n+i+1)! * int_{s_0<...<s_{m-1}} K_{m,a0}(s) * Coll(s) ds,
    Coll(s) = det[ M_p(k+1+j-s_l) ]_{l,j} = det[ N_j(s_l) ],

with `N_j(x) = M_p(x - t_j)` and `t_j = k+1+j-p`. These are consecutive B-splines on the integer
knot sequence, so `Coll >= 0` on ordered s (Karlin 1968; de Boor, "Total positivity of the
spline collocation matrix", Indiana Univ. Math. J. 25, 1976). `K >= 0` by Theorem A. So the
integrand is >= 0.

Choose `sigma = min(k+1, a0) - 1/2` and `s*_l = sigma + l`. Then:

* `K(s*) > 0`: this is check **S1**. It verifies exactly that
  `K_{m,a0}(sigma, sigma+1, ..., sigma+m-1) > 0` for all `sigma in {1/2, 3/2, ..., a0-1/2}`.
* `Coll(s*) > 0` by Schoenberg-Whitney: `t_l < s*_l < t_{l+p}` holds because
  `k+1-p < sigma < k+1`. If `sigma = k+1/2`, this uses p >= 1. If `sigma = a0-1/2` with
  `k >= a0-1`, then `k+1-p = a0-1-(n-k) <= a0-1 < sigma`. For p = 1 the matrix is the identity.
  Check **T2** confirms exactly that Coll(s*) > 0 for all p <= 40. This is a sanity check, not
  part of the proof.
* Every `s*_l` is a half-integer, so K and Coll are polynomials near `s*`. Since `s*` is strictly
  ordered, the integrand is > 0 on an open set.

Hence `D_m(n,k) > 0` for every n >= a0-1 and 0 <= k <= n.

*Range n <= a0-2.* Check **S2** verifies `D_m(n,k) > 0` exactly for 0 <= k <= n <= 60. Only
n <= 5 is needed.

T1 confirms `E(N,k) = (N+1)! M_{N+2}(k+1)` for N <= 25.

## 5. Results and run times

Machine: shared 4-CPU box, `nice`, `ulimit -v 4000000`, at most 2 processes. Times are from
`run_all_out.txt`.

| (m,a0) | D | top patterns | leaves | max dyadic level | minors at leaves | generate | check |
|---|---|---|---|---|---|---|---|
| (2,1) | 1 | 3 | 3 | 0 | 6 | 0.2 s | 0.04 s |
| (3,4) | 5 | 56 | 65 | 2 | 7,936 | 0.2 s | 0.07 s |
| (4,5) | 7 | 330 | 375 | 2 | 686,610 | 0.4 s | 0.7 s |
| (5,7) | 10 | 3003 | 3068 | 1 | 200,121,493 | 94 s | 118 s wall (2 parts in parallel; 139 s in an earlier run) |

`strict_check.py`: 4 s. All checks pass ("OK" lines and "ALL STRICT CHECKS PASSED").

Only a few subdivisions were needed. For (5,7), 15 of the 3003 top patterns were refined, all
by one halving, giving 3068 leaves. At 455 leaves every minor is zero. 455 is also the number of
cell tuples with some `c_l >= a+l`, where K is identically 0 because the support forces it. The hunter's tiny "normalised margins" near x = 1 did not show up as small
Bernstein minors. They appear to come from the column normalisation, not from near-degeneracy
of the Bernstein net.

## 6. Controls

* `negctl.py`: for (3,3), (4,4), (5,5) and (5,6), all with exact negatives found by the hunter,
  the generator never closes. It hits the depth limit near the hunter's witnesses; for (5,6)
  this is near s = 3/2 in cell 1. The checker rejects an all-leaf certificate for each of them
  and reports a negative minor.
* `tamper.py`: three tampered certificates are rejected: a split replaced by a leaf, a dropped
  top pattern, and `a` changed to 6.

## 7. What is not covered

* m = 6 was not attempted. At a0 = 8 the top-level leaf test alone has 2.96e10 minors, about
  150 times the (5,7) total. That is several CPU-hours with this pure-Python code; it would
  need C/FLINT or float prefiltering. An order-6 conclusion would also need an r = 6 reduction.
* No Lean formalisation exists. The proof depends on the correctness of `check.py` and
  `strict_check.py` and of CPython integer and Fraction arithmetic. It also uses these
  classical results: the basic composition formula, total positivity of B-spline collocation
  matrices, Schoenberg-Whitney, and total positivity of the Bernstein basis (proved inline
  above).
* The final step to Brenti's order-5 claim uses C3 of the brenti-order5 PROOF.md, which I did
  not re-verify.
* No independent review yet. Per the project rules, acceptance needs a reviewer with a
  different GitHub owner.
