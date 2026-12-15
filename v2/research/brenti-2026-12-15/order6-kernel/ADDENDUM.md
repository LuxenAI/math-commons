Status: unverified candidate, computer-assisted, no Lean formalisation, not reviewed by a different GitHub owner.

# Order-6 addendum to the order-5 kernel argument (Brenti's conjecture for the Eulerian triangle)

Directory: `order6-kernel/`. Every path below is relative to this directory. Date: 2026-12-15.

This addendum checks that the order-5 argument carries over to order 6 with `a0 = 8`, and it states
what the order-6 conclusion depends on. It adds no new certificate. New files are in `addendum/`
(scripts and logs); nothing outside this directory was edited.

## 0. Result

**Theorem 6 (conditional).** Let `r <= 6`, `0 <= a_1 < ... < a_r` and `0 <= b_1 < ... < b_r`. Then
`det(E(a_i, b_j))_{i,j<=r} >= 0`, and it is `> 0` if and only if `b_s <= a_s` for every s
("admissible").

This is conditional on three inputs:

1. **The certificate check.** Theorem A6 below follows from `cert_m6_a8.json` only if a correct
   checker accepts it. Two checkers accept it, and their minor-sign counts agree exactly (section 6):
   * `check6`, by the generator's author, re-run here;
   * `kcheck6`, the order-5 C/GMP checker adapted to m = 6 in this session. It uses exact integer
     arithmetic with no floating point.
2. **The cited classical theorems.**
   * Total nonnegativity of B-spline collocation matrices (Karlin, *Total Positivity* I, 1968,
     Ch. 10; de Boor, Indiana Univ. Math. J. 25, 1976).
   * The Schoenberg–Whitney theorem: only the "if" direction is used, together with total
     nonnegativity. Its exact theorem numbers are still from memory, as in
     `../order5/order-kernel/theory/PROOF-DRAFT.md` (L4).
   * The basic composition formula (Andréief). It is proved inline in PROOF-DRAFT L3, and I re-checked
     that proof for general m (section 2).
   * Positivity of the Bernstein collocation minors (generalised Vandermonde). It is proved inline in
     `../order5/order-kernel/certifier/README.md`, section 2.
3. **The Fekete-type reduction C3** of `../../../runs/brenti-order5/20261215-073521-c4e1/work/PROOF.md`,
   used with r = 6. Section 5 re-derives it for general r. That re-derivation is mine and has not been
   reviewed.

The exact finite computations are also used: S1, S2 and the window check. S1 and S2 for m = 6 were
each done twice, with two different implementations of `M_q` and of the determinants (section 4). S1 for
`(m, 8)` with m <= 5 and the window check were done once, in `addendum/window6.py`.

**The order-5 Theorem B is not needed.** Orders m <= 5 follow from the same (6,8) certificate by the
closure lemma (section 3.3). The order-5 Theorem B, which rests on the four order-5 certificates,
gives a second, independent route for m <= 5.

## 1. Inputs read

| file | used for |
|---|---|
| `../order5/order-kernel/theory/PROOF-DRAFT.md` | L1 (B-spline representation), L2 (convolution), L3 (composition formula), L4 (collocation sign and Schoenberg–Whitney), L5 (zero block and closure lemma), Proposition R1 |
| `../order5/order-kernel/certifier/README.md` | Theorem A (domain reduction, patterns, leaf lemma), section 4 (strictness window and finite range) |
| `../../../runs/brenti-order5/20261215-073521-c4e1/work/PROOF.md` | C1 (inadmissible minors vanish), C2 (three-term identity), C3 (reduction lemma) |
| `README.md`, `strict_check6.py`, `logs/strict_check6_out.txt`, `check6.py`, `logs/*` | Theorem A6, S1 and S2 for (6,8), and the certificate checks already done |
| `../order5/order-kernel/checker-c/kcheck.c`, `../order5/order-kernel/checker-c/README.md` | source of the adapted checker `addendum/kcheck6/` (section 6) |

## 2. Which steps depend on m

Only three kinds of item depend on the order:

* the kernel certificate (Theorem A6, for (6,8));
* the value checks S1 at `(m, 8)`;
* the finite checks S2 of `D_m(n,k)` for `n <= 6`.

Every other step of the order-5 argument holds verbatim for every m. The table gives the reason for
each step.

| step | statement | why it holds for every m |
|---|---|---|
| L1 | `E(N,k) = (N+1)! M_{N+2}(k+1)` for all `N >= 0` and all integers k | One-variable identity, proved by Cox–de Boor and the Eulerian recurrence. m does not occur. Re-checked exactly for `N <= 30` with truncated powers (`addendum/window6.py`, L1). |
| L2 | `M_a * M_b = M_{a+b}` for `a, b >= 1` | One-variable identity. m does not occur. Re-checked exactly at entry level for `a0 = 8`, `i <= 5`, `p <= 12` (`window6.py`, L2). |
| L3 | `det[int f_i g_j] = int_{s_0<...<s_{m-1}} det[f_i(s_l)] det[g_j(s_l)] ds` | The proof expands over S_m and splits R^m into the m! ordering chambers, using Fubini for bounded compactly supported functions. It uses nothing special about m. |
| R1 | `D_m(n,k) = prod_{i<m} (n+i+1)! int_{s ordered} K_{m,a0}(s) G_{p,k}(s) ds`, with `p = n+2-a0` | This is L1 for row i (N = n+i, any integer k+j), then L2 with `(a0+i) + p = n+2+i`, then L3 for m x m. It needs only `a0 >= 1` and `p >= 1`, that is `n >= a0-1`. |
| L4 (TN) | `G_{p,k}(s) = det[M_p(k+1+j-s_l)]_{l,j<m} >= 0` for ordered s | By symmetry `M_p(x) = M_p(p-x)` (a.e. for p = 1), G is the collocation determinant of the m consecutive integer-knot B-splines `N_j = M_p(. - t_j)`, `t_j = k+1+j-p`. The cited theorem holds for every number of B-splines and every increasing points. For p = 1 each row has at most one 1, in a nondecreasing column, so `G ∈ {0,1}` for every m. |
| L4 (SW) | `G > 0` if every diagonal entry `M_p(k+1+l-s_l)` is `> 0` (p >= 2) | This is Schoenberg–Whitney plus TN, for every size. For p = 1 the matrix is the identity when `s_l ∈ (k+l, k+l+1)`. |
| leaf lemma (Theorem A) | if every Bernstein minor `det[b_J]` at a leaf is `>= 0`, then `K >= 0` on the leaf region | Uses multilinearity, antisymmetrisation inside groups, and `det[B^D_{j_k}(t_l)] >= 0` (generalised Vandermonde). Valid for every m and D. |
| domain reduction, cover | K = 0 if some `s_l < 0` or `s_l >= a+m-1`, and the leaves partition each top region | Support of `M_q` and dyadic halving. Valid for every m. |
| closure (i) (PROOF-DRAFT L5) | `K_{m,a} >= 0` implies `K_{m-1,a} >= 0` | Last-column Laplace expansion. Valid for every m (section 3.3). |
| window | `sigma = min(k+1,a0) - 1/2` gives `k+1-p < sigma < k+1` for `n >= a0-1`, `0 <= k <= n` | The inequality does not involve m (section 3.1). Only S1 involves m. |
| C1, C2 | an inadmissible minor is 0; the three-term Plücker identity | Valid for every order m (section 5). |
| C3 | strict positivity of all `D_m(n,k)`, `m <= r`, implies that every admissible minor of order `<= r` is positive | Induction on the order. No step uses a bound on r (section 5). |

Two order-5 ingredients are **not** used at order 6:

* **The gluing theorem G\*** (PROOF-DRAFT §5, §7). It gave the theorist's separate proof of `K_{5,7} >= 0`
  from ECT and Hermite certificates. Order 6 uses only the Bernstein-subdivision certificate. PROOF-DRAFT
  §9.3 lists the G\* certificates for (6,8) as not done.
* **The strictness regions (i)/(ii) and the exceptional set of PROOF-DRAFT Theorem 2.** The certifier
  README's window argument covers all `n >= a0-1` at once and replaces them.

## 3. Strictness for m = 6 (and m <= 5) with a0 = 8

### 3.1 The window inequality, for every n >= a0 - 1 and 0 <= k <= n

Put `p = n + 2 - a0 >= 1`, `sigma = min(k+1, a0) - 1/2`, `s*_l = sigma + l` and `c = k + 1 - sigma`.
Then:

* **Case `k <= a0 - 1`.** Here `sigma = k + 1/2` and `c = 1/2`. Since `p >= 1`, `0 < c < p`.
* **Case `k >= a0`.** Here `sigma = a0 - 1/2` and `c = k - a0 + 3/2 > 0`. Also
  `c < p ⇔ k - a0 + 3/2 < n + 2 - a0 ⇔ k < n + 1/2`, which holds because `k <= n`.

So `0 < c < p` in both cases, that is **`k + 1 - p < sigma < k + 1`**. Since `k >= 0`, sigma lies in
`{1/2, 3/2, ..., a0 - 1/2}`, the set checked by S1. The argument holds for every integer `a0 >= 1` and
never uses m.

**Collocation diagonal.** The (l,l) entry of `[M_p(k+1+j-s*_l)]_{l,j<m}` is
`M_p(k+1+l-(sigma+l)) = M_p(c)`, the same for every l. `M_p > 0` on `(0,p)` (for p = 1, `M_1 = 1` on
`[0,1)` and c = 1/2). So **every diagonal entry is positive**. By L4 (SW) the collocation determinant is
`> 0` for p >= 2; for p = 1 it is the identity.

**Continuity.** c is a half-integer, so every entry `M_p(c + j - l)` has a non-integer argument and is
locally polynomial near `s*`. Every `M_{8+i}` is continuous. Hence `K_{m,8}(s) G_{p,k}(s) > 0` on a
neighbourhood of the strictly ordered point `s*`.

**Exact confirmation** (`addendum/window6.py`, log `addendum/logs/window6_out.txt`). For every m = 1..6,
every `a0 - 1 = 7 <= n <= a0 + 60 = 68` and every `0 <= k <= n` (14,322 cases), the script checks
exactly:

* `p >= 1`;
* `sigma ∈ {1/2, ..., 15/2}`;
* `k+1-p < sigma < k+1`;
* every diagonal entry `M_p(k+1+l-s*_l)` is `> 0`;
* the full m x m collocation determinant is `> 0`. This is a sanity check of TN + SW for `p <= 62`,
  not a proof step.

`M_q` is evaluated there by the truncated-power formula. `strict_check6.py`, `kexact.py` and `check6.py`
use the Cox–de Boor recursion instead.

### 3.2 D_6(n,k) > 0 for every 0 <= k <= n

* **`n >= 7`.**
  * R1 with `a0 = 8` gives `D_6(n,k) = prod (n+i+1)! int K_{6,8} G_{p,k}`.
  * The integrand is `>= 0` on ordered s, by Theorem A6 and L4 (TN).
  * It is `> 0` near `s*`, by S1 for (6,8) and section 3.1.
  * So `D_6(n,k) > 0`.
  * **S1 for (6,8)**: `K_{6,8}(sigma + l, l <= 5) > 0` for the 8 values of sigma. The values are in
    `logs/strict_check6_out.txt`; the smallest is `1/737359976432916945401117829876660625056202752000000000`,
    at sigma = 15/2. `window6.py` recomputes the 8 values with truncated powers and they agree exactly.
* **`n <= a0 - 2 = 6`.** R1 does not apply (p <= 0). **S2** checks the 28 values `D_6(n,k)`,
  `0 <= k <= n <= 6`, exactly: they are all `> 0` (`logs/strict_check6_out.txt`, from `strict_check6.py`).
  `window6.py` recomputes them by integer Bareiss elimination. They agree, and `D_6(n,k) > 0` also holds
  for `n <= 68` (2,415 values).

### 3.3 m <= 5 from the same certificate (closure)

**Closure (i)** (PROOF-DRAFT L5). Let `s_0 < ... < s_{m-2}`.

* If `s_{m-2} >= a + m - 2`, the last column of `[M_{a+i}(s_l)]_{i,l<m-1}` vanishes, so `K_{m-1,a} = 0`.
* Otherwise pick `s_{m-1} ∈ (a+m-2, a+m-1)`. In column m-1 of the m x m matrix, only
  `M_{a+m-1}(s_{m-1}) > 0` is nonzero. So `K_{m,a}(s) = M_{a+m-1}(s_{m-1}) K_{m-1,a}(s_0..s_{m-2})`, and
  `K_{m,a} >= 0` gives `K_{m-1,a} >= 0`.

Applied five times to Theorem A6, this gives `K_{m,8} >= 0` for every m <= 6. The argument of 3.1–3.2
then needs only S1 and S2 for each m <= 5. `window6.py` checks both exactly:

* S1 for `(m, 8)`, m = 1..5. The minimum over sigma is `2.66e-42` for m = 5, at sigma = 15/2.
* S2: `D_m(n,k) > 0` for `0 <= k <= n <= 68`, which includes the needed range `n <= 6`.

Hence **`D_m(n,k) > 0` for every `m <= 6` and every `0 <= k <= n`, using only the (6,8) certificate.**

The order-5 Theorem B (`../order5/order-kernel/certifier/README.md`, section 4) is a second route for
m <= 5. It uses the four order-5 certificates with a0 = 1, 4, 5, 7.

## 4. Two implementations of the exact checks

| quantity | first implementation | second implementation (this addendum) | agreement |
|---|---|---|---|
| `M_q` | Cox–de Boor pieces (`strict_check6.py`) | truncated powers (`addendum/window6.py`) | — |
| S1, (6,8) | 8 values > 0 | same 8 values, exact string match with the log | yes |
| S1, (m,8), m <= 5 | — | 40 values > 0 | — |
| S2, m = 6, n <= 6 | 28 values > 0 | same 28 values, exact match | yes |
| S2, m <= 6, n <= 68 | m = 6, n <= 60 (positivity only printed) | 14,490 values > 0 | both positive on the overlap |
| window | T2: p <= 40, m = 6 | m = 1..6, p <= 62, plus the inequality and the diagonal | both positive on the overlap |

At `sigma = a0 - 1/2` no computation is needed for S1, for any m. There `s*_l = a0 - 1/2 + l`, so
`M_{a0+i}(s*_l) = 0` for `l > i`. The matrix is triangular, with diagonal
`M_{a0+l}(a0+l-1/2) = 2^{-(a0+l-1)}/(a0+l-1)! > 0`. For (6,8) the product is the logged
`1/737359976432916945401117829876660625056202752000000000`; `addendum/logs/window6_out.txt` reports
the comparison as `S1-tri`.

## 5. C3 for general r, re-derived

**Setting.** `L = (L(n,k))_{n,k>=0}` with `L(n,k) = 0` for `k > n` and `L(n,k) > 0` for `0 <= k <= n`;
E satisfies this. `[α|β]` is the minor on sorted rows `α = (a_1<...<a_m)` and sorted columns
`β = (b_1<...<b_m)`. It is admissible iff `b_s <= a_s` for all s. The dispersion is
`d(x) = x_m - x_1 - (m-1)`.

The contiguous admissible minors are exactly the `D_m(n,k)` with `0 <= k <= n`: rows `n..n+m-1` and
columns `k..k+m-1` are admissible iff `k <= n`.

**C1 (any m).** Suppose `b_s > a_s`. Rows `a_1..a_s` vanish on columns `b_s..b_m`, giving an
`s x (m-s+1)` zero block with `s + (m-s+1) > m`, so the determinant is 0 (Frobenius–König).

**C2 (any m >= 2).**
`[ω i l|β][ω j|β'] = [ω i j|β][ω l|β'] + [ω j l|β][ω i|β']` for `i < j < l` outside ω, `|ω| = m-2`, and
β' = β minus one column. The transposed version deletes one row instead.

*Proof.* Put `F(u,v) = det(W; u; v)`, where W holds the ω rows restricted to β.

* All terms carry the same sorting sign `(-1)^{m+p} σ(i)σ(j)σ(l)`. A deleted column at position p is
  handled by Laplace expansion along the unit row `e_p`.
* After cancelling that sign, the identity is `F(u,w)F(v,z) = F(u,v)F(w,z) + F(v,w)F(u,z)`.
* If W is dependent, `F = 0`. Otherwise F is `c·det_2` on the 2-dimensional quotient `R^m/span W`, and
  the identity is the 2 x 2 Plücker relation.

m enters only as the length of the vectors.

**Monotone replacement.** If one element of a finite set of integers is replaced by a larger (smaller)
integer not in the set, the sorted sequence increases (decreases) elementwise. All admissibility claims
below follow from this.

**Lemma C3(r), for every r >= 1.** If `D_m(n,k) > 0` for all `m <= r` and `0 <= k <= n`, then every
admissible minor of order `<= r` is `> 0`.

*Proof.* Induction on the order m. For m = 1 the claim is `L(n,k) > 0`. Assume every admissible minor of
order m-1 is `> 0`; with C1, every minor of order m-1 is then `>= 0`.

**Step 1: consecutive β, induction on d(α).** The base case `d(α) = 0` is a `D_m(n,k)`. Now let
`d(α) > 0`. Take `j ∉ α` with `a_1 < j < a_m`, and set `i = a_1`, `l = a_m`, `ω = (a_2..a_{m-1})`,
`β' = (b_1..b_{m-1})`. The identity is

`[α|β]·[ω j|β'] = [ω i j|β]·[ω l|β'] + [ω j l|β]·[ω i|β']`.

| term | order | rows versus α | admissible? | sign used |
|---|---|---|---|---|
| **denominator** `[ω j|β']` | m-1 | `(a_1..a_{m-1})` with `a_1 → j > a_1`, so elementwise `>= (a_1..a_{m-1}) >= β'` | yes | `> 0` (outer hypothesis) |
| `[ω j l|β]` | m | α with `a_1 → j`, so `>= α >= β`; dispersion `< d(α)` | yes | `> 0` (inner hypothesis) |
| `[ω i|β']` | m-1 | `(a_1..a_{m-1}) >= β'` | yes | `> 0` (outer hypothesis) |
| `[ω i j|β]` | m | α with `a_m → j`; dispersion `< d(α)` | maybe | `>= 0` (C1 or inner hypothesis) |
| `[ω l|β']` | m-1 | `(a_2..a_m) >= β'` | yes | `>= 0` suffices |

**Step 2: arbitrary β, induction on d(β).** The base case `d(β) = 0` is Step 1. Now let `d(β) > 0`.
Take `j ∉ β` with `b_1 < j < b_m`, and set `i = b_1`, `l = b_m`, `ω = (b_2..b_{m-1})`,
`α' = (a_2..a_m)`. The transposed identity is

`[α|β]·[α'|ω j] = [α|ω i j]·[α'|ω l] + [α|ω j l]·[α'|ω i]`.

| term | order | columns | admissible? | sign used |
|---|---|---|---|---|
| **denominator** `[α'|ω j]` | m-1 | `(b_2..b_m)` with `b_m → j < b_m`, so elementwise `<= (b_2..b_m) <= α'` | yes | `> 0` (outer hypothesis) |
| `[α|ω i j]` | m | β with `b_m → j`, so `<= β <= α`; dispersion `< d(β)` | yes | `> 0` (inner hypothesis) |
| `[α'|ω l]` | m-1 | `(b_2..b_m) <= (a_2..a_m)` | yes | `> 0` (outer hypothesis) |
| `[α|ω j l]` | m | β with `b_1 → j`; dispersion `< d(β)` | maybe | `>= 0` (C1 or inner hypothesis) |
| `[α'|ω i]` | m-1 | `(b_1..b_{m-1}) <= (a_1..a_{m-1}) < α'` | yes | `>= 0` suffices |

In both steps the right-hand side is `(>= 0)(>= 0) + (> 0)(> 0) > 0`. **Every denominator is an
admissible minor of order m-1**, so it is `> 0` by the outer induction. Hence `[α|β] > 0`.

Dispersions are nonnegative integers, so both inner inductions terminate. Every auxiliary index lies
strictly between existing indices, so it is a valid index. No step uses a bound on m or r. ∎

With C1, Lemma C3(6) gives: every minor of order `<= 6` is `>= 0`, and it is `> 0` iff it is
admissible. I use only this direction. PROOF-DRAFT §3 already notes that the run's word "equivalent"
should read "sufficient".

**Mechanical checks** (`addendum/c3_check6.py`, log `addendum/logs/c3_check6_out.txt`).

* **(B) Bookkeeping, exhaustive.** For m = 2..6, every admissible pair of m-subsets of `{0..12}`
  (1,337,128 pairs), and *every* admissible choice of j (6,664,162 induction steps), the script checks:
  * the denominator is admissible of order m-1;
  * the two strictly-used factors are admissible;
  * both order-m factors have smaller dispersion;
  * the base cases are exactly the `D_m(n,k)`, `0 <= k <= n`.
* **(I) The identities, exactly.** For each m = 2..6, 1000 random Step-1 and 1000 random Step-2
  instances with indices `<= 40` are tested on E, with integer determinants:
  * the identity holds;
  * the sign pattern holds (denominator, strict factors and `[α|β]` are `> 0`; the rest are `>= 0`).
  
  The same identities are also checked on a random integer matrix, as a test of the general Plücker
  relation.
* **Brute force** (`addendum/brute6.py`, log `addendum/logs/brute6_out.txt`). This is a sanity check
  of the conclusion, the analogue of C10 of the order-5 run. Every minor of order 1..6 of
  `(E(a,b))_{0<=a,b<=13}` is computed, and each is `> 0` if admissible and `= 0` otherwise.
  Result: all 14,168,987 minors pass (88 s). At order 6 there are 2,147,145 admissible minors, all
  `> 0`, and 6,870,864 inadmissible minors, all `= 0`.

## 6. Theorem A6 (the certificate) and its checks

Theorem A6 states that `K_{6,8}(s) >= 0` for all real `s_0 < ... < s_5`. It holds if
`cert_m6_a8.json` (sha256 `8af0bc51...748e`) passes a correct checker.

| check | written by | arithmetic | coverage | result |
|---|---|---|---|---|
| `check6.py` + `check6.c` (`logs/check6_m6_a8_part*.txt`) | the generator's author, same session as the generator | float filter with a proven error bound, then multimodular (primes in `(2^61, 2^62)`) | all 18,734 leaves, all 29,615,323,530 minors | OK, 0 negative |
| same, **re-run in this session** (`addendum/logs/recheck6_out.txt`) | — | — | all | identical OK lines |
| `kcheck6` (`addendum/kcheck6/`, logs `addendum/logs/kcheck6_m6_a8_part{0,1}.txt`) | order-5 `checker-c/kcheck.c` (C + GMP, written from the definitions without reading any generator), adapted mechanically in this session | exact: 384-bit two's-complement ring with a run-time Hadamard bound (`<= 2^266`), every 997th minor recomputed by GMP Bareiss | all 18,734 leaves, all 29,615,323,530 minors; leaf identity at 2 points of 38 leaves | **VERIFIED**, 0 negative; 12,532,847,715 positive and 17,082,475,815 zero, 3060 all-zero leaves; 29,704,438 minors cross-checked by GMP |
| `../order5/order-kernel/certifier/check.py` (`logs/order5_checkpy_*`) | order-5 certifier, pure Python | Python integers | 4 of 97 parts (826 leaves, 4.1% of the minors); not re-run here | OK, counts equal to `check6.py` |

**The kcheck6 adaptation** (`addendum/kcheck6/make_kcheck6.py`; full diff in `addendum/kcheck6/kcheck6.diff`):

* `MAXM` 5 → 6;
* `ENTRY_BITS` 48 → 62;
* the 256-bit ring becomes a `64·NW`-bit ring (NW = 6), written as limb loops. The run-time Hadamard
  test becomes `maxnorm^(2m) < 2^(2(64·NW-1))`. The original 256-bit ring would have been too small:
  the bound is `2^266`.
* a `--part P/NP` option that splits only the leaf sweep and the identity test. The global checks run
  in full in every part: header, tops, tree parse, children, grid count, Bernstein data, scaling and
  bound.

The checks C0–C4 of `../order5/order-kernel/checker-c/README.md` are otherwise unchanged.

**Comparison with `check6`.** The two checkers share neither code nor arithmetic. Their sign counts agree
exactly in each part:

| part | kcheck6 positive | check6: float>0 + mod>0 | kcheck6 zero | check6: struct0 + mod0 |
|---|---|---|---|---|
| 0/2 | 6,262,908,181 | 6,261,061,170 + 1,847,011 = 6,262,908,181 | 8,532,604,109 | 8,433,674,335 + 98,929,774 = 8,532,604,109 |
| 1/2 | 6,269,939,534 | 6,267,758,329 + 2,181,205 = 6,269,939,534 | 8,549,871,706 | 8,450,329,644 + 99,542,062 = 8,549,871,706 |

Run details for `kcheck6`:

* about 16.5 minutes wall per part, two parts in parallel, 12:07–12:23 UTC;
* largest primitive Bernstein entry 45 bits;
* 27 distinct leaf intervals, each checked against direct evaluation and de Casteljau halving;
* tops, tree and grid count all pass.

Before the (6,8) run, `kcheck6` reproduced the original counts on `cert_m4_a5.json` (686,610 minors,
387,642 zero, 55 all-zero leaves, every minor cross-checked by GMP) and on `cert_m5_a7.json`
(200,121,493 minors, 113,713,348 zero, 455 all-zero leaves).

**Validation and negative controls** (`addendum/kcheck6/controls_kcheck6.sh`, log
`addendum/logs/kcheck6_controls_out.txt`). All of them behave as expected; the whole script takes 35 s.

* **(v) Positive validation.** All four order-5 certificates are `VERIFIED`. The counts equal those in
  `../order5/order-kernel/checker-c/README.md`. For example, (5,7) has 200,121,493 minors, 113,713,348
  zero and 455 all-zero leaves.
* **(a) All-leaf (6,7) certificate.** The 12,376 top patterns as leaves are `REJECTED` by C4.minors.
  The first negative minor is at top (0,0,0,0,1,1), with J = (8,9,10,11,6,7) and det = -24660.
* **(b) Every split node of `cert_m6_a8.json` turned into a leaf**, one at a time. All 41 copies are
  `REJECTED` by C4.minors, so no split in the certificate is redundant. The 41 split nodes lie in the 26
  subdivided tops listed in `README.md` §5.
* **(c) Structural corruptions** of `cert_m6_a8.json`, each `REJECTED` by the intended check:
  * last top removed: C1.tops;
  * first two tops swapped: C1.tops;
  * extra code in `tree[0]`: C2.tree.

## 7. Proof of Theorem 6 (assembly)

1. **Theorem A6** (certificate, section 6): `K_{6,8} >= 0` on ordered points.
2. **Closure (i)** (section 3.3): `K_{m,8} >= 0` for m = 1..6.
3. **R1 and L4 (TN)**, valid for every m (section 2): `D_m(n,k) >= 0` for every `n >= 7`.
4. **Window, S1 for (m,8), L4 (SW) and continuity** (sections 3.1–3.3): `D_m(n,k) > 0` for `n >= 7`,
   `0 <= k <= n`, m <= 6.
5. **S2** (sections 3.2–3.3): `D_m(n,k) > 0` for `0 <= k <= n <= 6`, m <= 6.
6. **Lemma C3(6) and C1** (section 5), applied to E (which satisfies `E(n,k) > 0` for `0 <= k <= n` and
   `E(n,k) = 0` for `k > n`): every minor of order `<= 6` is `>= 0`, and `> 0` iff admissible. ∎

## 8. Limits

* **No independent review.** All the work cited here comes from agents run by the same operator,
  including this addendum:
  * the generator and `check6` are by one agent in one session;
  * `kcheck.c` is by another agent;
  * the adaptation, the window and C3 scripts, and this text are mine.
  
  Acceptance needs a reviewer with a different GitHub owner.
* **No Lean formalisation.**
* **Trusted components.**
  * gcc 13.3, GMP 6.3, CPython 3.13 and numpy 2.5 (numpy is used by `check6.py` only).
  * The float error analysis of `check6.c`/`minors.c` is not needed for Theorem A6. `kcheck6` decides
    every leaf minor with exact 384-bit ring arithmetic under a checked Hadamard bound, with no floating
    point, and it passes.
  * The classical theorems listed in section 0.
* **The Schoenberg–Whitney citation** is not pinned to a theorem number. `window6.py` confirms the
  needed positivity exactly only for `p <= 62`; larger p relies on the theorem.
* **C3 was re-derived and mechanically spot-checked here**, but it has not been reviewed.
* **Shared design.** Both checkers implement the same leaf test, so an error in the leaf lemma itself
  would affect both. The lemma is proved in `../order5/order-kernel/certifier/README.md` §2 and is valid
  for every m (section 2). `kcheck6` also tests the leaf identity exactly at sample leaves (C3.identity).
* **Not re-run here:**
  * the generator (`gen6.py`);
  * the order-5 `check.py` on the other 93 parts of the (6,8) certificate;
  * the order-5 checkers on the order-5 certificates. Those certificates were only re-checked by
    `kcheck6`, as validation.

## 9. Reproduction (from this directory)

    python3 addendum/window6.py   > addendum/logs/window6_out.txt     # ~30 s
    python3 addendum/c3_check6.py 12 > addendum/logs/c3_check6_out.txt # ~70 s
    python3 addendum/brute6.py 13 > addendum/logs/brute6_out.txt      # ~90 s
    addendum/kcheck6/run_kcheck6.sh BUILD_DIR                          # ~17 min (2 parts); needs gcc, libgmp-dev
    addendum/kcheck6/controls_kcheck6.sh BUILD_DIR                     # ~35 s

To re-run `check6.py`, copy `check6.py` and `check6.c` to a scratch directory, build `libcheck6.so` there
with the command in `README.md` section 4, and run `python3 check6.py cert_m6_a8.json --part P/2`
for P = 0, 1. All runs used `nice`, `ulimit -v 4000000` and at most 2 processes.

Compute used for this addendum:

* about 25 minutes of wall time, with at most 2 of my processes at once (about 40 CPU-minutes);
* the largest item was `kcheck6` on (6,8): 2 x 16.5 min, 12:07–12:23 UTC;
* `check6.py` re-run: 2 x 2 min;
* everything else: under 2 minutes each.

There were no commits, no pushes and no network use.

## 10. SHA-256 of the files this addendum depends on

Every file in this directory is listed except three:

* this file;
* `addendum/SHA256SUMS`, which holds the same table in `sha256sum` format (run
  `sha256sum -c addendum/SHA256SUMS` from this directory);
* the directory `verify/`. Another worker created it during this session, between 12:14 and 12:27
  UTC. This addendum neither reads nor uses it.

Hashes were taken after all runs finished. The compiled binaries `libcheck6.so` and `kcheck6` were
built in a scratch directory and are not kept.

| file (relative to `order6-kernel/`) | sha256 | role |
|---|---|---|
| `../../../runs/brenti-order5/20261215-073521-c4e1/work/PROOF.md` | `08398ca271663e4a5b487ffa9a2d1167efcacd60d74df8d5dd12e4e150066145` | C1, C2, C3 (Fekete-type reduction), re-derived in section 5 |
| `../order5/order-kernel/theory/PROOF-DRAFT.md` | `de768012a54f6827887ed4c1d551a5cf02a6be65e950963bdbc58cd2aa93f85f` | L1-L5, Proposition R1, closure lemma (i) |
| `../order5/order-kernel/certifier/README.md` | `9007d74c61691806ba8d47d5a511d9961ae8abdde56862523cf3f418dd07506a` | Theorem A method, leaf lemma, strictness window (section 4) |
| `../order5/order-kernel/certifier/check.py` | `820cbf4362b0d0b19902b50bc56d83d77a7db6e368f43c1cdf134fe9d2dbddd1` | order-5 checker, run by the README author on 4/97 parts of the (6,8) certificate |
| `../order5/order-kernel/certifier/strict_check.py` | `4a6110819a49cea6b553f8fecab65ad1e89a4f0c8088904c6d58dfd385fde364` | order-5 S1/S2 (alternative route for m <= 5 only) |
| `../order5/order-kernel/certifier/strict_check_out.txt` | `9fed36928323cb1cd7cbbc4a759e8a3ed765829455c85aa714e40d378805a4c1` | its log |
| `../order5/order-kernel/certifier/cert_m2_a1.json` | `e39534b1e6c3ca302e214669451014b0fff5312ec14b63bcf7a56263998bcf0a` | order-5 certificate (alternative route; kcheck6 validation) |
| `../order5/order-kernel/certifier/cert_m3_a4.json` | `121cdf13ba50c884ff62f0fca7a1616643fb99383a0faf60b4c52b6ffdd8cbde` | order-5 certificate (alternative route; kcheck6 validation) |
| `../order5/order-kernel/certifier/cert_m4_a5.json` | `d013a5aff071fb8fc1700b5200fcbde583b7fcee8397bae09121e6b121add2cf` | order-5 certificate (alternative route; kcheck6 validation) |
| `../order5/order-kernel/certifier/cert_m5_a7.json` | `b884546eb8e1798c6376ba8236d8f1effef1c0746008fbba2991ac226b09e9ac` | order-5 certificate (alternative route; kcheck6 validation) |
| `../order5/order-kernel/checker-c/kcheck.c` | `a19d32a9fed3e3fce58d9c7e177aeca37c92e823745a249d5311bae88f155b7b` | source from which kcheck6.c is derived |
| `../order5/order-kernel/checker-c/README.md` | `d938e6f97e80a8a098e46c1aac25ecdc0803188d9ec31171f8124998295911a3` | checks C0-C6 of kcheck (unchanged in kcheck6) |
| `cert_m6_a8.json` | `8af0bc519faafbdd7e368386389293486bfd4c2bef7b05827c714607ed11748e` | **the certificate** (Theorem A6) |
| `cert_m6_a8.json.sha256` | `e4db579a0fbf545845e418517f0132ea6909c236c594e1339019ebcb22807cbc` | its recorded hash |
| `README.md` | `d0d9a0077a07488ca07d9250b69e382576f31f17f14ebff42a7291f66b4f8c99` | Theorem A6/B6 report |
| `SHA256SUMS` | `57b0d54aa14d6b412279d28d97830f3e6dbae84719741c7b20267454924dad59` | the author's checksums |
| `check6.py` | `939af9d3d02df5c437562157947ae6d8a10fa0d339b64d95299eb6bd9bc99fd2` | checker (generator author) |
| `check6.c` | `3a7254290cb1b5427655c0c8de033175acac59c1e58a959b0ae0b10ec197b177` | its C kernel |
| `strict_check6.py` | `f4ea90d0a5904f2c46b04faf3acb9c5d872d3f37526d1dc76fefca98face6940` | S1, S2, T1, T2 for (6,8) |
| `kexact.py` | `4956fc124f940660961749942d6774e324b53d780e13a186130fe5668a2f1a55` | exact K evaluation (controls) |
| `gen6.py` | `64cebca9ff1d69c7355a13dfd46318fc7a4806c019ac79111f0cb1080fbed8a9` | generator |
| `bern.py` | `71f80a85c1609a741a94b57ab82c72066fddebae1b7235737ab7cdaef0072075` | generator: Bernstein data |
| `minors.c` | `3e40b022c00a84bb813afc42744c0e34e9a0ddefc677039b74b7a6495aba4e2e` | generator kernel |
| `merge6.py` | `d743b25111907453d6fac288d29306fc12605a99035f6d82aa40c170dc8c9549` | merges generator parts |
| `controls6.py` | `312ccf26107781de6db83ecc202f2e9a6242b003736df7f2ec4fb6b02eeedd1d` | author's negative controls |
| `test_kernel.py` | `7f90e2fb6528541f336d860a1a8d2596f56ac9d2a896bcc51539b31e7a53e2dc` | author's kernel tests |
| `run_all6.sh` | `325e6c7cf8003cf1def7f3f4c3df946c1f8fef06bdb36e413b551b9b0b7b267f` | author's reproduction script |
| `parts/part_m6_a8_0of2.json` | `7d91e713ce080e74e27af5b4d20ec44692fb42352ee65d0ec2a5a97ad0e2a0eb` | generator output, part 0 |
| `parts/part_m6_a8_1of2.json` | `ca8231a2459ccf33b6da3b6478016ba1a2e7b4804fa866154ed79617e474c039` | generator output, part 1 |
| `logs/check6_m6_a8_part0.txt` | `0195f9f5dcdc2c06f0e38633cac6f5e3ab48b0a6ab9858b59faa64e52d69a6fe` | author's log |
| `logs/check6_m6_a8_part1.txt` | `9065c7b63b400455f95ee7cf529ebc94b00de2a84aae33d28c52e1e22561401e` | author's log |
| `logs/controls6_out.txt` | `013e4f643423ae7da94d6699093fc94e974a139b442ac5b7cfbda9270e05622f` | author's log |
| `logs/gen_m6_a8_part0.txt` | `c564ae24c05b1630dcad6b9ec91cac9158d5e1dd6d4b0c6e348c806720b28b30` | author's log |
| `logs/gen_m6_a8_part1.txt` | `e8a34ea4b35f3176475876ba596602e148189ae8071c5a5db7066b984b78c683` | author's log |
| `logs/merge_m6_a8.txt` | `66a48f1ccac359457a36bb67505a994b22d4ebfb4ee41287b902c024744ddbd7` | author's log |
| `logs/negctl_gen_m6_a7.txt` | `56f87a18f83bc8608ff1296215412cc61abbb0dcf19736baf6f52768ec5167fe` | author's log |
| `logs/order5_checkpy_m6_a8_part74of97.txt` | `7fec880698b57be28d299a7e8a168a454c7252716fad3cbf19a7e07e404664af` | author's log |
| `logs/order5_checkpy_m6_a8_part77of97.txt` | `255f16e68b94a3cf991b8032f35a9ba5bbb0d7044a690cf91412baa5b18b4654` | author's log |
| `logs/order5_checkpy_m6_a8_part78of97.txt` | `6035c69b2fe8ad846de92f89aecd50f408de971366a8ffec7a323c828844cf3c` | author's log |
| `logs/order5_checkpy_m6_a8_part84of97.txt` | `b049a6ee7d735b6d570e82ec17b3b1a9365bcb586de4b75e2d007a6e596543c6` | author's log |
| `logs/run_all6_out.txt` | `855f51cdcd8620935fc5d99424c1e2937fa9745f04e222910da096b43b0a4507` | author's log |
| `logs/strict_check6_out.txt` | `8b8c723cb6d98a7eb92f4a805114263840531d80dfba5e49dfc548b5468760cc` | author's log |
| `logs/test_kernel_out.txt` | `d253f9fb1ff4b5ea8ec99d56dfa9a0163684231c27d3beb02e1ced3cafae2f4b` | author's log |
| `addendum/window6.py` | `246da649ad356d6295b344c3427c343221fabc496fa8f0ac7c01f2e247ac9184` | L1, L2, window, S1 (m<=6), S1-tri, S2 (m<=6), second implementation |
| `addendum/logs/window6_out.txt` | `eefc5d876a275a74c7c74bd14cf4d6418a3dbbbe7239ffc03abb3ac444a1f3b4` | its log |
| `addendum/c3_check6.py` | `777e9e46e7304e7531a0f81f8381860e33bd1ca06c8bdaa8dc67e12c77628e7a` | C3 bookkeeping (exhaustive) and identities (random, exact) |
| `addendum/logs/c3_check6_out.txt` | `9a696342d6434d097714fbae3af77b835d44d09c522b0cfc5d66d41f5c264fd0` | its log |
| `addendum/brute6.py` | `58493ac2a22713ed96267be2da78acc2999106eb2a6cf8d10823bb7f8612de02` | brute force, all minors of order <= 6, indices 0..13 |
| `addendum/logs/brute6_out.txt` | `75712016dbd3b7697d56d0240e4d05837d97c67967009d82ebaaf40652ed65c1` | its log |
| `addendum/logs/recheck6_out.txt` | `caf50bfaec16ddcc8586f9222061ff5f69c3c8208f12a14dcf21e6e2e6c9f70d` | re-run of check6.py in this session |
| `addendum/kcheck6/make_kcheck6.py` | `2f9492d8daa05f9ebff61c004e518306d29e6019c832b31442a3d9d0790a7dbc` | derives kcheck6.c from kcheck.c |
| `addendum/kcheck6/kcheck6.c` | `f6fa26255853ef85b251ea11fc7fcc6b638678a90069d1e101f4367058a194db` | adapted exact checker (C + GMP) |
| `addendum/kcheck6/kcheck6.diff` | `a3b48c7ba8d3f533a08dbf09734168abd94cc78b957f03789458fb125587eb53` | diff kcheck.c -> kcheck6.c |
| `addendum/kcheck6/run_kcheck6.sh` | `aafb7a18817a24d6261b8702fc99cb60b3d8e25bd6fb8fe2d1fdd2bfa1a30dd8` | build and run kcheck6 on (6,8) |
| `addendum/logs/run_kcheck6_out.txt` | `67a3bda3dd45da903474f0a8cfeccaeb870a843646be3fe4be4e2d6b140007ff` | its log |
| `addendum/logs/kcheck6_m6_a8_part0.txt` | `702675811d98e217fd06a68e14ce52dbd73a90a77e8504462aa93d6fe388240c` | kcheck6 on (6,8), part 0/2: VERIFIED |
| `addendum/logs/kcheck6_m6_a8_part1.txt` | `d43747640ce7e5be15fcea688180966be11ecaa5ef26dc43cf1771eba075b011` | kcheck6 on (6,8), part 1/2: VERIFIED |
| `addendum/kcheck6/controls_kcheck6.sh` | `ce82e71b056ee4ee5a4af8a1a0ab81918cc1dedc6d857b4f93f3b113277dfb25` | kcheck6 validation and negative controls |
| `addendum/logs/kcheck6_controls_out.txt` | `b24287af3e8fb7ac54664f9914a882365b0ff493a3caefc1b158e5da70b43d76` | its log |
