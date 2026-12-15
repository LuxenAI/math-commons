# B-spline kernel route (R1) for Brenti's order-5 conjecture: draft by the theorist

Status: **draft, author-checked only**. Nothing here has had independent review. All paths are under
`order-kernel/theory/`.

## 0. Verdict

1. **The reduction chain is proved.** It covers the B-spline representation, convolution, Cauchy–Binet,
   collocation total nonnegativity and the strictness regions, with complete arguments in §2. The only
   citations are classical theorems on B-spline collocation matrices (§2, L4).
2. **The operator's kernel data is partly wrong.**
   - K_{m,a} has exact rational negatives for (4,4), (5,5), (6,5) and (7,5), (7,6), …, (7,10).
     The operator reported none for these.
   - Among the operator's "clean" cases only (3,4) survives, and it is now proved (§7).
   - The negatives are of size h^{m(m-1)/2} at clustered points. Floating-point searches miss them.
3. **"K_{m,a} ≥ 0 for all m and all a ≥ a0" is false for every fixed a0.**
   - The Wronskian necessary condition (§4.2) fails for a < w(m), with w(m) = 4, 5, 7, 8, 11, 13, 15, 17
     for m = 3, …, 10. This is roughly 2m − 3.
   - Any structural all-orders argument must therefore let a0 grow with m.
   - I have no proof for all orders.
4. **New structural result: the gluing theorem G\* (§5).**
   - Positivity of K_{m,a} on the open polytope Ω° reduces to three things:
     - one-variable ECT (nested-Wronskian) certificates for (m,a), (m−1,a+1), …;
     - the analogous statement for (m−1, a+1);
     - "boundary Hermite determinants" in at most m − 3 variables.
   - The proof uses the transposed three-term Plücker identity and a cluster limit at the knot a.
   - The exact certificates prove **K_{3,4} ≥ 0, K_{4,5} ≥ 0 and K_{5,7} ≥ 0**.
   - All three are sharp: K_{3,3}, K_{4,4} and K_{5,6} have exact negatives.
5. **Consequence (computer-assisted, draft).**
   - Route R1 with a0 = 7 gives D_m(n,k) ≥ 0 for all n ≥ 6 and m ≤ 5. Strictness holds outside a finite
     set, and that set is checked exactly.
   - Together with the order-5 run's C3 (Fekete reduction, which I re-checked), this gives Brenti's
     order-5 claim: every minor of order ≤ 5 of the Eulerian triangle is ≥ 0, and > 0 iff admissible.
   - This would close C9 of the order-5 run. It does not use the n ≤ 600 computation (C4); exact data for
     n ≤ 20 suffices.
   - Order 4 also has a lighter separate proof with a0 = 5.
   - **This needs independent review before anyone relies on it.**

## 1. Notation

- **Eulerian numbers.** E(n,k) counts permutations of n+1 letters with k descents. So E(n,k) > 0 for
  0 ≤ k ≤ n, and E(n,k) = 0 otherwise. The recurrence is E(n,k) = (k+1)E(n−1,k) + (n−k+1)E(n−1,k−1),
  with E(0,0) = 1.
- **Cardinal B-splines.** M_1 = 1_{[0,1)} and M_{q+1} = M_q * M_1. M_q is supported on [0,q], positive on
  (0,q), lies in C^{q−2} for q ≥ 2, and is a polynomial of degree q − 1 on each [j, j+1].
- **Contiguous minors.** D_m(n,k) = det(E(n+i, k+j))_{0≤i,j<m}.
- **Kernel.** K_{m,a}(s) = det[M_{a+i}(s_l)]_{i,l=0}^{m−1}. Rows are functions, columns are points, and
  the points are always ordered s_0 < … < s_{m−1}.
- **Positivity region.** Ω_{m,a} = {0 < s_0 < … < s_{m−1} : s_l < a + l for all l}, a convex set.
  Ω°_{m,a} is Ω_{m,a} with the finitely many hyperplanes {s_l = a + t}, 0 ≤ t ≤ m−1, removed. It is open
  and dense in Ω.
- **The function systems.** U = (M_a, …, M_{a+m−1}) and U_1 = (M_{a+1}, …, M_{a+m−1}).
- **ECT(m,a)** means: the nested Wronskians satisfy W_k := W(M_a, …, M_{a+k−1}) > 0 on the open interval
  (0,a), for k = 1, …, m.
- **G\*(m,a)** means: K_{m,a} > 0 on Ω°_{m,a}.

## 2. The reduction chain (R1)

### L1. B-spline representation: E(N,k) = (N+1)! M_{N+2}(k+1) for all N ≥ 0 and all integers k

*Truncated powers.* Write

  M_q(x) = (1/(q−1)!) Σ_{i=0}^{q} (−1)^i C(q,i) (x−i)_+^{q−1},  with (y)_+^0 = 1_{[0,∞)}(y).

For q = 1 this is 1_{[0,1)}. Induction uses

  ∫_0^1 (x−t−i)_+^{q−2} dt/(q−2)! = [(x−i)_+^{q−1} − (x−i−1)_+^{q−1}]/(q−1)!

together with Pascal's rule.

*Cox–de Boor recurrence.* For q ≥ 2 and all real x:

  (q−1) M_q(x) = x M_{q−1}(x) + (q−x) M_{q−1}(x−1).

Insert the truncated-power form and shift the index in the second sum. The coefficient of
(−1)^i (x−i)_+^{q−2}/(q−2)! is

  x C(q−1,i) − (q−x) C(q−1,i−1) = x C(q,i) − q C(q−1,i−1) = (x−i) C(q,i),

using q C(q−1,i−1) = i C(q,i). Then (x−i)(x−i)_+^{q−2} = (x−i)_+^{q−1}, which gives (q−1)M_q. For q = 2
the identity also holds at the knots by the half-open convention.

*Identification.* Put F(N,k) := (N+1)! M_{N+2}(k+1). Cox–de Boor with q = N+2 at x = k+1, multiplied by
N!, gives

  F(N,k) = (k+1) F(N−1,k) + (N−k+1) F(N−1,k−1).

The initial row is F(0,k) = M_2(k+1) = δ_{k0}. Support gives F(N,k) = 0 for k < 0 or k > N. Hence F = E.

Cross-checks:
- The truncated-power form gives exactly GKP (6.38), the order-5 run's C6.
- `bs.py` checks the identity exactly for N < 12.

### L2. Convolution

M_a * M_b = M_{a+b} pointwise for a, b ≥ 1. This follows by induction from M_{q+1} = M_q * M_1 and
associativity. Both sides are everywhere-defined convolutions of bounded, compactly supported functions,
and they agree pointwise.

Fix a0 ≥ 1 and put p := n + 2 − a0 ≥ 1. Then

  E(n+i, k+j) = (n+i+1)! ∫ M_{a0+i}(s) M_p(k+1+j−s) ds.

### L3. Basic composition formula (Andréief; Karlin 1968, Ch. 1)

Let f_i and g_j (0 ≤ i, j < m) be bounded, measurable and compactly supported on R. Then

  det[∫ f_i g_j ds] = ∫_{s_0<…<s_{m−1}} det[f_i(s_l)] · det[g_j(s_l)] ds.

*Proof.* Expand the determinant over permutations. By Fubini (the integrand is bounded with compact
support), det[∫ f_i g_j] = ∫_{R^m} ∏_i f_i(s_i) · det[g_j(s_i)]_{i,j} ds. Split R^m into the m! ordering
chambers; the diagonals have measure zero. In each chamber, substitute the sorted variables. The
alternation of det[g_j(·)] turns the sum over chambers into det[f_i(s_l)]. ∎

There is no continuity hypothesis, so p = 1 (indicator functions) is allowed.

L1–L3 give, for a0 ≥ 1 and n ≥ a0 − 1:

  **D_m(n,k) = ∏_{i<m} (n+i+1)! · ∫_{s ordered} K_{m,a0}(s) · G_{p,k}(s) ds,**
  where G_{p,k}(s) := det[M_p(k+1+j−s_l)]_{l,j=0}^{m−1}.     (R1)

A midpoint-rule check (`identity_check.py`) agrees to relative error 1e−10 to 6e−8 on four
(m, n, k, a0) cases.

### L4. Collocation sign and strictness

By symmetry, M_p(x) = M_p(p−x). So M_p(k+1+j−s_l) = M_p(y_l − j) with y_l := s_l + p − k − 1. Then
G_{p,k}(s) = det[N_j(y_l)], where:
- the points y_0 < … < y_{m−1} are increasing;
- the B-splines N_j = M_p(· − j) have increasing knot sequences j, …, j+p.

This is a B-spline collocation matrix in standard orientation. Example: p = 2 with y = (0.5, 1.5) gives
det [[.5, 0], [.5, .5]] = 0.25 > 0.

- **(TN)** G ≥ 0. Sources: Karlin, *Total Positivity* I (1968), Ch. 10; C. de Boor, Indiana Univ. Math. J.
  25 (1976) 541–551.
- **(SW)** For p ≥ 2, G(s) > 0 iff every diagonal entry is positive, that is
  s_l ∈ (k+1+l−p, k+1+l) for all l. This is the Schoenberg–Whitney theorem: Trans. AMS 74 (1953); de Boor
  1976 for positivity together with TN.
  - **Caveat:** theorem numbers and exact wording are from memory and should be checked. Only the
    "if" direction is used.
- **p = 1** is elementary. Row l of [M_1(y_l − j)] is the unit vector at j = ⌊y_l⌋, or zero. Since ⌊y_l⌋
  is nondecreasing, a nonzero determinant forces ⌊y_l⌋ = l, so the matrix is the identity. Hence
  G ∈ {0, 1}, and G = 1 when y_l ∈ (l, l+1) for all l.

### L5. Zero block, the region Ω, and the closure lemma

- **Zero block.** Suppose s_l ≥ a + l for some l. Then the rows i ≤ l and the columns l' ≥ l of
  [M_{a+i}(s_{l'})] form a zero block of size (l+1) × (m−l). Hence K = 0. If s_0 ≤ 0, column 0 vanishes.
  So K_{m,a} = 0 off Ω_{m,a}. K is continuous for a ≥ 2. Therefore **G\*(m,a) implies K_{m,a} ≥ 0 on
  all ordered s.**
- **Closure lemma (i): K_{m,a} ≥ 0 implies K_{m−1,a} ≥ 0.** Take s_{m−1} ∈ (a+m−2, a+m−1). Only row m−1 is
  nonzero in the last column. So K_{m,a}(s) = M_{a+m−1}(s_{m−1}) · K_{m−1,a}(s_0..s_{m−2}), with a
  positive factor. If s_{m−2} ≥ a+m−2, then K_{m−1,a} = 0 anyway.
- **Closure lemma (ii): K_{m,a} ≥ 0 implies K_{m−1,a+1} ≥ 0.** Let s_0 → 0+. Then
  K_{m,a} = s_0^{a−1}/(a−1)! · K_{m−1,a+1}(s_1..) + O(s_0^a).

### Proposition R1

Let a0 ≥ 1 and m ≥ 1, and suppose K_{m,a0} ≥ 0 on ordered points. Then D_m(n,k) ≥ 0 for every n ≥ a0 − 1
and every k. Moreover D_m(n,k) > 0 in either of two regions:

- **(i) a0 − 1 ≤ k ≤ n.** Take s_l = c + l with c ∈ (a0−1, a0) ∩ (k+1−p, k+1). This interval is nonempty
  exactly when a0 − 1 ≤ k ≤ n and p ≥ 1.
  - K is triangular: M_{a0+i}(s_l) = 0 for i < l. Its diagonal M_{a0+l}(s_l) is positive, so K > 0.
  - SW gives G > 0.
- **(ii) n − k ≥ a0 + m − 2.** Take 1 − ε < s_0 < … < s_{m−1} < 1.
  - On [0,1], M_q(x) = x^{q−1}/(q−1)!. So K = ∏ s_l^{a0−1} V(s)/∏(a0+i−1)! > 0, where V is the
    Vandermonde determinant.
  - SW needs s_l > k+1+l−p, which holds since p ≥ k + m.

Both K and G are continuous at these points (for p = 1, G = 1 on an open set). So K·G > 0 on an open set,
and the integral in (R1) is positive.

The cases not covered are:
- n ≤ a0 − 2, where R1 does not apply;
- k ≤ a0 − 2 together with n − k ≤ a0 + m − 3, which forces n ≤ 2a0 + m − 5.

Both sets are finite.

**R2 (alternative, not needed).** Choose a0 adaptively, a' = max(a0, k+m), so that the SW points lie in
(0,a') where ECT gives K > 0. This needs K_{m,a} ≥ 0 for every a ≥ a0, which I have not proved. A rigorous
dominant-term bound (`neardiag.py`) separately shows D_m(n, n−d) > 0 for d ≤ m − 2 and m ≤ 5, for all n.
This is redundant here.

## 3. Re-check of the order-5 run's C1–C3

- **C1 is correct.** Inadmissibility b_s > a_s gives a zero block of rows 0..s and columns s..m−1.
- **C2 is correct.** It is the transposed three-term Plücker relation, proved in §5.2. It holds:
  - for i < j < l in any position relative to ω;
  - when *any* single row (or column) is deleted, not only the first or last.
  `plucker_check.py` found 0 failures in 300 exact random trials.
- **C3 is correct as an implication.** I re-checked:
  - the dispersion inductions (Step 1 on d(α), Step 2 on d(β));
  - admissibility of every term;
  - that each divisor is an admissible minor of order m − 1, hence strictly positive by the outer
    induction. This is the strictness the denominators need.
- **Defect.** The run's PROOF.md says the order-5 claim is "**equivalent**" to strict positivity of
  D_m(n,k), and C9 repeats this. Only "strict D_m ⇒ order-5 TN" follows from C1 + C3. The converse does
  not hold for general lower-triangular-supported matrices with positive lower triangle. Counterexample:
  L = [[1,0,0],[1,1,0],[1,1,1]] is TN, but its admissible minor with rows {1,2} and columns {0,1} is 0.
  For E both statements hold if this draft is right, but "equivalent by C1 and C3" is overstated. It
  should say "sufficient".

## 4. The kernel: what is true and what is false

### 4.1 Exact counterexamples

Source: `counterex.py`, output in `counterex.txt`. All values are exact Fractions. (3,3), (4,4), (5,5)
and (6,5) were rechecked independently with sympy (`indep_check.py`).

| (m,a) | K value | points |
|---|---|---|
| (3,1) | −1.40e−3 | (99/100, 3997/4000, 119/100) |
| (3,2) | −7.22e−5 | (911/2000, 3999/4000, 841/800) |
| (3,3) | −1.37e−11 | (1, 1001/1000, 501/500) |
| (4,3) | −3.51e−21 | cluster at 1.05, spacing 1/1000 |
| (4,4) | −3.81e−24 | cluster at 1.15, spacing 1/1000 |
| (5,4) | −1.89e−37 | cluster at 1.25 |
| (5,5) | −1.94e−40 | cluster at 1.35 |
| (5,6) | −1.37e−34 | cluster at 1.485, spacing 1/100 |
| (6,5) | −5.71e−60 | 10^{−6} together with the (5,6) cluster |
| (6,6) | −4.65e−62 | cluster at 1.5 |
| (6,7) | −6.08e−64 | cluster at 1.75 |
| (7,7) | −2.73e−77 | cluster at 2.625 |
| (7,10) | −3.67e−97 | cluster at 2.25 |
| (8,12) | −1.10e−132 | cluster at 2.5 |

**Consequences**

- (6,4) has negatives by closure (i) from (5,4).
- (7,5) has negatives by closure (i) from (6,5), and (7,6) from (6,6).
- (7,8) and (7,9) have negatives by §4.2 (the Wronskian is negative at x = 2).
- So the operator's lists are right for (3,2), (3,3), (4,3), (5,4), (6,4) and (3,4). They are **wrong** for
  (4,4), (5,5), (6,5) and (7,5..8).

**Exact random searches** (`exsearch.py`, log in `exsearch_log.txt`)
- They find negatives for (3,1), (3,2), (4,3) and (5,4).
- They find none for (3,4), (4,5), (5,7) and (5,8) (60k samples each), or for (6,8) and (7,11) (30k each).
- Float Nelder–Mead (`search.py`) found none even for (3,2). This is why the quick tests went wrong.

### 4.2 The Wronskian necessary condition and the thresholds w(m)

Put s_l = x + hτ_l inside one polynomial piece. Then

  K = h^{m(m−1)/2} V(τ) W(x)/∏_{r<m} r! + O(h^{m(m−1)/2+1}),

where W = W(M_a..M_{a+m−1}). So K_{m,a} ≥ 0 forces W ≥ 0 on every piece.

`wronsk3.py` computes W exactly (Fraction Newton interpolation, verified at two extra points) and analyses
its sign with Bernstein / de Casteljau. Outputs: `wronsk_table.txt` for m ≤ 8, `wronsk_m9_10.txt`, and
`wronsk_3to5.txt`.

| m | a with W < 0 somewhere | W ≥ 0 proved for | lower bound on a0(m) |
|---|---|---|---|
| 3 | 3 (also 1, 2 from §4.1) | 4..10 | 4 (exact; K_{3,4} ≥ 0 proved) |
| 4 | 4 | 5..11 | 5 (exact; K_{4,5} ≥ 0 proved) |
| 5 | 5, 6 (W(1.5) < 0 at a = 6) | 7..12 | 7 (exact; K_{5,7} ≥ 0 proved) |
| 6 | 6, 7 | 8..13 | 8 |
| 7 | 7..10 | 11..14 | 11 |
| 8 | 8..12 | 13..15 | 13 |
| 9 | 12..14 (smaller a by closure from m = 8) | 15..19 | 15 |
| 10 | 14..16 (smaller a by closure from m = 9) | 17..22 | 17 |

**Remarks on the thresholds**
- m = 1 and m = 2 are easy. K_{1,a} = M_a ≥ 0. K_{2,1} ≥ 0 by a three-case check: both points in [0,1),
  giving s_1 − s_0; one point in each piece, giving 2 − s_1; or first row zero. So a0(1) = a0(2) = 1.
- w(m) grows roughly like 2m − 3. **No fixed a0 works for all m.**

### 4.3 Why small a fails (heuristics only, not used in any proof)

1. **Factorisation.** span(M_a..M_{a+m−1}) = M_{a−1} * span(M_1..M_m). Neither factor is TP_m:
   - the kernel M_b(s−t) is not TP_3 for b = 1..5, with exact negatives in `pftest.py`;
   - the system M_1..M_m has knot discontinuities.
2. **Knot jumps.** The (a−1)-st derivative of M_a jumps by (−1)^j C(a,j)/(a−1)! at the knot j. When
   a ≤ m these jumps enter the Wronskian, which produces the W < 0 pockets near small knots.
3. **Gaussian limit.** As q → ∞, M_q(s) is approximately Gaussian. The kernel
   (q, s) ↦ exp(−6s²/q + 6s − 3q/2) is TP_∞ for s > 0. So large a should help, but non-uniformly in m.

## 5. ECT lemma and the gluing theorem

### 5.1 Lemma E (ECT implies strict positivity)

Let u_0..u_{m−1} ∈ C^{m−1}(I) on an open interval I, with W(u_0..u_{k−1}) > 0 on I for k = 1..m. Then
det[u_i(s_l)] > 0 for all s_0 < … < s_{m−1} in I.

*Proof (induction on m).* The case m = 1 is u_0 > 0. For the step:

1. Set w_i = u_i/u_0 and v_i = w_i' for i ≥ 1, so v_i ∈ C^{m−2}.
2. W(u_0..u_{k−1}) = u_0^k W(1, w_1, …) = u_0^k W(v_1..v_{k−1}). So the v-system satisfies the hypothesis
   with m − 1 functions.
3. Factor out ∏ u_0(s_l), then subtract column l−1 from column l for l = m−1 down to 1. This gives

   det[u_i(s_l)] = ∏ u_0(s_l) · ∫_{s_0}^{s_1} … ∫_{s_{m−2}}^{s_{m−1}} det[v_i(y_l)] dy.

4. The y_l lie in disjoint ordered intervals, so the integrand is positive by induction. ∎

**Application to B-splines.** For a ≥ m+1, every M_{a+i} lies in C^{m−1}, so ECT(m,a) implies K_{m,a} > 0
on (0,a)^m ordered. `ect_strict.py` certifies W_k > 0 on (0,a) for each unit piece:
- every leaf has exact Bernstein coefficients ≥ 0 and not all zero, which gives W_k > 0 on the open leaf;
- W_k > 0 holds exactly at every leaf endpoint inside (0,a).

### 5.2 Plücker identity

Let α be the full row set and α′ the row set with one row removed (here row 0). Let i < j < l be points
and ω a set of m − 2 further points. With columns always sorted:

  [α|ω i l]·[α′|ω j] = [α|ω i j]·[α′|ω l] + [α|ω j l]·[α′|ω i].

*Proof.* Put f(x,y) = det[ω, x, y] and g(z) = det_{α′}[ω, z], with the columns in this fixed order.

1. If the ω-columns are linearly dependent, all terms vanish.
2. Otherwise, f is an alternating 2-form and g a linear form, and both factor through the
   two-dimensional quotient Q = R^m/span(ω).
3. So Φ(x,y,z) = f(x,y)g(z) − f(x,z)g(y) + f(y,z)g(x) is an alternating 3-form on Q, hence Φ ≡ 0.
4. Sort the columns. Let π(t) be the number of elements of ω above t. Every term picks up the same sign
   (−1)^{π(i)+π(j)+π(l)}. ∎

### 5.3 Theorem G (gluing)

Let m ≥ 2 and a ≥ m+1, and assume:
- **(A)** ECT(m,a);
- **(B)** G\*(m−1, a+1) for U_1 = (M_{a+1}..M_{a+m−1}). G\*(1, ·) is trivial.
- **(C)** For every n_0 with 3 ≤ n_0 ≤ m−1, set N = m − n_0. The **boundary Hermite determinant**

  H_{n_0−1}(x_1..x_N) := det[U_1(a), U_1'(a), …, U_1^{(n_0−2)}(a), U_1(x_1), …, U_1(x_N)]

  is > 0 for all non-integer a < x_1 < … < x_N with x_r < a + n_0 + r − 1.
  - The derivatives exist and are continuous at a, because M_{a+1} ∈ C^{a−1} and n_0 − 2 ≤ a − 1.

Then G\*(m,a) holds. **Condition (C) with "≥" is also necessary for K_{m,a} ≥ 0** (Step 3 below).

*Proof.* Fix s ∈ Ω°_{m,a} and split it into:
- below-points q_0 < … < q_{n_0−1} in (0,a);
- beyond-points x_1 < … < x_N in (a, a+m−1).

Since s_0 < a, we have n_0 ≥ 1. The Ω condition reads x_r < a + n_0 + r − 1. Induct on N.

**Step 1 (N = 0).** Lemma E with (A).

**Step 2 (pushing).** Choose j ∈ (q_{n_0−1}, a) and apply §5.2 with i = q_0, l = x_1 and
ω = s \ {q_0, x_1}:

  K(s)·K_1(ω∪j) = K(s with x_1→j)·K_1(s \ q_0) + K(s′)·K_1(s \ x_1),

where s′ = (s \ q_0) ∪ {j}. In each configuration the beyond-point x_r keeps its Ω bound a + n_0 + r − 1.
- Index check for the U_1-system, where Ω_1 has bound a + 1 + index: x_r sits at index n_0 + r − 2.
- No point lies in {a, …, a+m−1}.

So:
- K_1(ω∪j) > 0 and K_1(s \ q_0) > 0 by (B);
- K(s with x_1 → j) > 0 by induction, since it has N − 1 beyond-points;
- K_1(s \ x_1) ≥ 0 by (B).

Hence **K(s) > 0 whenever K(s′) ≥ 0**. Here s′ has the same x's and its below-points are pushed right.

Repeat n_0 times with j_1 < j_2 < … < j_{n_0}, choosing j_c = a − hτ_c, where τ_1 > … > τ_{n_0} > 0 are
fixed and h is small. It remains to show K(a − hτ; x) > 0 for small h.

**Step 3 (cluster limit at a).**
1. Row 0 is M_a. It vanishes at the x's and equals (hτ_c)^{a−1}/(a−1)! exactly at a − hτ_c.
2. Expand along row 0. Each cofactor is det[U_1 at n_0 − 1 cluster points and at x].
3. Taylor-expand U_1 at a from the left; it is a polynomial on (a−1, a). By multilinearity the leading
   term is h^{(n_0−1)(n_0−2)/2} V(z_{≠c}) / ∏_{k<n_0−1} k! · H_{n_0−1}(x), where z = −τ is increasing.
   K is a polynomial in h, so

   K = h^e/((a−1)! ∏_{k≤n_0−2} k!) · S(τ) · H_{n_0−1}(x) + O(h^{e+1}),  with e = a − 1 + (n_0−1)(n_0−2)/2,

   S(τ) = Σ_c (−1)^{c−1} τ_c^{a−1} V(z_{≠c}) = det[τ^{a−1}; z^0; …; z^{n_0−2}].

4. Use τ^{a−1} = (−1)^{a−1} z^{a−1}, move the first row to the bottom, and apply
   det[z^0..z^{n−2}, z^{n−1+r}] = V(z)h_r(z) with h_r(−τ) = (−1)^r h_r(τ). This gives

   **S(τ) = V(z) · h_{a−n_0}(τ) > 0.**

   Here h_r is the complete homogeneous symmetric polynomial. It is positive at positive arguments, and
   a ≥ m ≥ n_0.
5. The formula was checked against exact K in `leadterm_check.py`: ratios 1.0007 to 1.002 at h = 1e−4
   for n_0 = 2, 3, 4. S > 0 was also checked numerically (`Scheck.py`).

**Step 4 (H > 0).**
- n_0 = 1: H_0(x) = K_{m−1,a+1}(x) with x_r < (a+1) + (r−1). This is positive by (B).
- n_0 = 2: H_1(x) = K_{m−1,a+1}(a, x_1, …), with a < a+1 a below-point of U_1. This is positive by (B).
- n_0 ≥ 3: (C).

So K(a − hτ; x) > 0 for small h, and Step 2 unwinds to K(s) > 0. ∎

**Necessity.** If H_{n_0−1}(x) < 0, Step 3 gives K < 0 at the cluster configuration.

**Further skeptical checks**
- `omega_strict.py`: 15936 exact configurations of type N ≥ 1 in Ω°_{5,7}, with K ≤ 0 in 0 cases.
- The exact random searches of §4.1.

## 6. Certificates

All are exact rational. Logs: `CERT_LOG_K57.txt` and `CERT_LOG_orders34.txt`.

| item | used for | primary script | independent check |
|---|---|---|---|
| ECT(5,7), ECT(4,8), ECT(3,9), ECT(2,10) | G\*(5,7) chain | `ect_strict.py` (Bernstein; no subdivision needed) | `indep_verify.py` (sympy Bernstein) VERIFIED; `indep_sturm.py` (Sturm) VERIFIED |
| H_3^{(5,7)}(x), x ∈ (7,11), 4 unit pieces | n_0 = 4 | `hermite_cert.py` | `indep_verify.py` VERIFIED |
| H_2^{(5,7)}(x_1,x_2), 9 cells (7<x_1<10, x_1<x_2<11) | n_0 = 3 | `hermite_cert.py` (tensor Bernstein; diagonal cells divided by x_2−x_1) | `indep_verify.py` VERIFIED |
| H_2^{(4,8)}(x), x ∈ (8,11) | G\*(4,8), n_0 = 3 | `hermite_cert.py` | `indep_verify.py` VERIFIED |
| ECT(3,4), ECT(2,5) | G\*(3,4) | `ect_strict.py` | Bernstein and Sturm VERIFIED |
| ECT(4,5), ECT(3,6), ECT(2,7); H_2^{(4,5)}(x), x ∈ (5,8) | G\*(4,5) | `ect_strict.py`, `hermite_cert.py` | Sturm VERIFIED for all three ECTs; Bernstein for all but ECT(4,5) (see note); H_2^{(4,5)} by Bernstein VERIFIED |
| D_m(n,k) > 0 for m ≤ 5, 0 ≤ k ≤ n ≤ 20 (1155 minors) | finite exceptions | `small_D.py` (Fraction determinants) | also C4 of the order-5 run (n+m−1 ≤ 600) |

Note on ECT(4,5): the sympy Bernstein check fails on piece 1 for k = 4 because that check does not
subdivide. The primary certificate does subdivide, and the Sturm check passes.

The H_1 certificates for (4,8), (4,5) and (4,6) were also run. They are redundant, since H_1 is covered by
(B). Additional ECT certificates: (3,5), (4,6), (5,8), and (5,a) for every 7 ≤ a ≤ 30.

## 7. Theorems (computer-assisted, draft)

**Theorem 1 (K_{5,7}).** K_{5,7} ≥ 0 on all ordered points. Hence K_{m,7} ≥ 0 for every m ≤ 5.

*Proof.* The chain G\*(2,10) → G\*(3,9) → G\*(4,8) → G\*(5,7) applies Theorem G:
- **G\*(2,10)** uses ECT(2,10).
- **G\*(3,9)** uses ECT(3,9) and G\*(2,10). Since N ≥ 1 forces n_0 ≤ 2, no (C) is needed.
- **G\*(4,8)** uses ECT(4,8), G\*(3,9) and H_2^{(4,8)}.
- **G\*(5,7)** uses ECT(5,7), G\*(4,8), H_3^{(5,7)} and H_2^{(5,7)}.

The condition a ≥ m+1 holds at each stage. Then apply L5 (density of Ω° and continuity) and closure (i). ∎

**Theorem 2 (order 5).** For all a_0 < … < a_4 and b_0 < … < b_4, det(E(a_i, b_j)) ≥ 0. Every minor of
order ≤ 5 is > 0 iff it is admissible.

*Proof.*
1. **n ≥ 6.** Proposition R1 with a0 = 7 and Theorem 1 give D_m(n,k) ≥ 0 for m ≤ 5. Strictness follows
   from region (i) (k ≥ 6) or region (ii) (n − k ≥ m + 5).
2. **Remaining cases.** These are n ≤ 5, and k ≤ 5 with n ≤ 14. `small_D.py` checks them exactly.
3. So D_m(n,k) > 0 for all 0 ≤ k ≤ n and m ≤ 5.
4. **Conclusion.** C3 with r = 5 applies to the infinite lower-triangular-supported matrix E, using
   E(n,k) > 0 for k ≤ n. It gives that every admissible minor of order ≤ 5 is positive. C1 gives that
   every inadmissible minor is 0. ∎

**Theorem 3 (order 4 via a0 = 5; order 3 via a0 = 4).** The same proof works with:
- order 4: K_{4,5} (chain ECT(4,5), G\*(3,6), G\*(2,7), H_2^{(4,5)}), exceptions n ≤ 9;
- order 3: K_{3,4} (chain ECT(3,4), G\*(2,5)), exceptions n ≤ 6.

Order 3 is Mao's theorem; this is an independent proof. Order 4 is implied by Theorem 2 anyway.

## 8. Comparison with the monotone-3 proof (`brenti-monotone-3/.../PROOF.md`)

- **Same skeleton.** Both proofs use:
  - E as B-spline values (their C1 cites GKP and Irwin–Hall; L1 here is a self-contained recurrence
    proof);
  - the basic composition formula (their C3 = L3);
  - collocation total nonnegativity (their C5 = L4).
- **Same kernel.** Their split is M_{n+3+i} = M_{4+i} * M_{n−1}, that is a0 = 4 for m = 3. The first term
  of their V is exactly K_{3,4}. This matches w(3) = 4: a0 = 4 is the smallest value for which a
  size-3 kernel can be nonnegative.
- **Difference in what is certified.**
  - Monotonicity needs a corrected kernel, V = K_{3,4} − (1/6)·det[t M_{3+i}(t)/(3+i)]. This is not a
    single collocation determinant. They certify it directly with a 3-D tensor Bernstein certificate on
    56 cells of [0,6]^3.
  - Here only plain nonnegativity is needed, but at size 5 with a0 = 7. A direct 5-D certificate on Ω_{5,7}
    would be far more expensive.
  - Theorem G reduces it to 1-D Wronskians and to Hermite boundary determinants in ≤ m − 3 = 2 variables.
  - Their V ≥ 0 implies S(n,c) ≥ 0, which is D_3 ≥ 0. So it is a second, independent proof of the
    order-3 contiguous case, consistent with Theorem 3.
- **Transfer.**
  - Monotone-type results at size 5 would need a corrected 5-variable kernel, which Theorem G does not
    handle as it stands.
  - Conversely, their success at a0 = 4 is not luck. It is forced by the Wronskian threshold.

## 9. Limitations and what needs independent review

1. **Self-checked only.** An independent reviewer (a different owner) should check, in order of risk:
   - (a) Theorem G Steps 2–3: the index bookkeeping, the sign of the leading term, and the claim that every
     configuration passed to (B) and to the induction lies in Ω°;
   - (b) the certificate scripts, especially the Laplace signs in `hermite_cert.py` and the
     diagonal-cell division;
   - (c) the SW citation in L4 (exact statement and source; only sufficiency is used);
   - (d) the C3 re-check.
2. **Literature.** I did not search whether G\*, or K_{m,a} ≥ 0 for large a, is known. Candidates are
   total positivity in the order variable q of M_q(s), and Karlin's work on spline kernels.
3. **No all-orders result.**
   - w(m) grows like 2m − 3.
   - Theorem G needs Hermite certificates in up to m − 3 variables.
   - ECT certificates are only available for finitely many (m, a).
   - **Order 6** would need ECT(6,8), G\*(5,9) and H certificates for (6,8), including a 3-variable H_2.
     These are not done. The 1-D and 2-D H certificates for (6,8) and (6,9) do pass.
4. **No Lean formalisation.** The argument uses real integrals and B-splines.
