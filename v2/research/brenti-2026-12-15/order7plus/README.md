# Exact certificates for the G-chains of Corollary 5.1 at orders 7, 8, 9 (and a partial run at order 10)

All paths below are relative to this directory. Nothing outside it was written.

## 0. Result

The question is whether Corollary 5.1 of `../gluing/GLUING.md` applies at the Wronskian thresholds
w(m) = 11, 13, 15, 17 for m = 7, 8, 9, 10. The sha256 of that file is `e14a5f2a…b3b9`, and its review
`../gluing/review2/REPORT.md` gave the verdict `correct`. The corollary applies when every hypothesis
along the chain

  (m, a0) ← (m−1, a0+1) ← … ← (2, a0+m−2),   stage μ has b(μ) = a0 + m − μ,

holds. Those hypotheses are:

- **(A_μ)** ECT(μ, b(μ)) for μ = 2..m, which is m(m+1)/2 − 1 one-variable statements W_k > 0 on (0, b(μ)).
- **(C_μ)** H^{(μ,b(μ))}_{n0−1} > 0 on D^{(μ,b(μ))}_{n0} for μ = 4..m and 3 ≤ n0 ≤ μ−1. There are
  C(m−2, 2) of these Hermite statements, in N = μ − n0 variables.

Every hypothesis was decided by exact arithmetic. In this table, "checker" means an independent re-check
that shares no code with the certifier (section 3).

| target (m,a0) | outcome | (A) items | (C) items | largest (C) item | S1 / S2 | certificate(s) |
|---|---|---|---|---|---|---|
| (7,11) | **certified** | 6 ECT (27 Wronskians), checker OK | 10, checker OK; leafc routes P and F agree | H^(7,11)_2, N=4: 90 cells, 3,403,179 leaf minors | pass (r=7, θ=11) | `certs/chain_m7_a11.json`, `certs/strict_r7_t11.json` |
| (8,13) | **certified** | 7 ECT (35 Wronskians), checker OK | 15, checker OK; leafc routes P and F agree | H^(8,13)_2, N=5: 297 cells, 307,644,012 leaf minors | pass (r=8, θ=13) | `certs/chain_m8_a13.json`, `certs/strict_r8_t13.json` |
| (9,15) | **certified** (the (C) items rest on `leafc.c`, see 3.3) | 8 ECT (44 Wronskians), checker OK | 21, by leafc route P; independent route F agrees on every count | H^(9,15)_2, N=6: 1001 cells, 33,854,410,079 leaf minors | pass (r=9, θ=15) | `certs/chain_m9_a15_leafc.json`, `certs/leafc_m9_a15_F.json`, `certs/strict_r9_t15.json` |
| (10,17) | **not certified** (partial) | all 9 ECT (54 Wronskians) pass; checker OK | 27 of 28 pass (leafc route P); route F agrees on the 25 with N ≤ 5; H^(10,17)_2 not attempted | H^(10,17)_2, N=7: 4.4·10^12 leaf minors, **not attempted** | not run | `certs/chain_m10_a17_leafc.json`, `certs/leafc_m10_a17_F_Nle5.json`, `certs/leafc_m10_a17_P_part10-4.json`, `certs/leafc_m10_a17_P_part9-3.json` |

Every certified chain passed at the top level, with no subdivision anywhere:
- **ECT items.** Every unit piece of every Wronskian was a single Bernstein leaf. The leaf count of
  ECT(μ,b) is exactly μ·b.
- **(C) items.** Every top cell was a single leaf.

Pipeline validation (section 4):
- **Reproduced chains.** (5,7) and (6,8) are certified, and the checker accepts both.
- **Rejected controls.** (6,7), (7,10) and (8,12) are rejected. In each case the top ECT item fails at an
  exact rational point:
  - W_6 of ECT(6,7) < 0 at x = 57/32;
  - W_7 of ECT(7,10) < 0 at x = 9/4;
  - W_8 of ECT(8,12) < 0 at x = 165/64.

  A correct pipeline must reject all three:
  - K_{6,7} and K_{7,10} have recorded exact negative values
    (`../order5/order-kernel/hunter/witnesses_final.json`), and Corollary 5.1 would otherwise give K ≥ 0.
  - 12 is below the Wronskian threshold w(8) = 13, so ECT(8,12) fails.
- **Negative controls.** Synthetic negative controls of the (C) machinery and of both checkers behave as
  they should.

**Consequence (conditional on the dependency lists of section 6).** Brenti's matrix E(n,k) = A(n+1,k) is
TP_9 with the exact sign pattern:

  for r ≤ 9, 0 ≤ a_1 < … < a_r and 0 ≤ b_1 < … < b_r, det(E(a_i,b_j)) ≥ 0, with > 0 iff b_s ≤ a_s for
  every s.

This is TP_7 from (7,11), TP_8 from (8,13) and TP_9 from (9,15). Nothing here has been reviewed by a
different owner (section 9).

## 1. Statements certified (definitions as in GLUING.md §1)

- M_q is the cardinal B-spline of order q, supported on [0,q] and positive on (0,q).
- Ω_{μ,b}, Ω°_{μ,b} and G\*(μ,b) are as in GLUING §1.3.
- **ECT(μ,b)** (GLUING Definition 1.4, b ≥ μ+1): W_k = W(M_b, …, M_{b+k−1}) > 0 on (0,b) for k = 1..μ.
- **(C) item (μ,b,n0)** (GLUING §1.5): H^{(μ,b)}_{n0−1}(x) = det[U_1(b), U_1′(b), …, U_1^{(n0−2)}(b),
  U_1(x_1), …, U_1(x_N)] > 0 on D_{n0} = {b < x_1 < … < x_N, x_r ∉ Z, x_r < b+n0+r−1}. Here
  U_1 = (M_{b+1}, …, M_{b+μ−1}) and N = μ − n0.

`chain.py` builds the item list from Corollary 5.1. `check_chain.py` rebuilds it separately and asserts
that the certificate's item list is exactly the corollary's list. It also asserts b(μ) ≥ μ+1 at every
stage.

## 2. Methods (certifier)

### 2.1 (A): ECT by Bernstein subdivision and Sturm (`ect.py`, `core.py`)

For each k and each unit piece [j, j+1] of (0,b), W_k is a polynomial. It is multiplied by
∏(b+i−1)! > 0 so that its coefficients are integers. `core.wronsk_piece` takes the derivatives of the
integer piece polynomials (q−1)! M_q(j+t). An item passes only if both of the following methods pass on
every piece.

- **Bernstein.**
  - Each piece is subdivided dyadically, and the scaled integer Bernstein coefficients are computed
    exactly.
  - A leaf [l, r) is accepted when every coefficient is ≥ 0 and some coefficient is > 0, which gives
    W > 0 on (l, r).
  - If l is an interior point of (0,b), the first coefficient must also be > 0. That coefficient is
    W(l), and W_k is continuous because b ≥ μ+1.
  - The leaves of all pieces partition (0,b), so W_k > 0 on (0,b).
  - The certificate stores each piece's preorder split code (`'1'` = split, `'0'` = leaf).
- **Sturm.**
  - Roots at the endpoints t = 0 and t = 1 are divided out.
  - A primitive integer Sturm sequence then counts the distinct roots in (0,1); the count must be 0.
  - The sign at t = 1/2 must be > 0.
  - At each interior knot, the values from both adjacent pieces must be equal and > 0.
- **Failures.** A failing item is reported with an exact rational point and value. That value is
  recomputed by `core.wronsk_exact`, an independent truncated-power evaluation.

### 2.2 (C): projection to an N×N kernel and the strict leaf lemma (`hermite.py`)

The soundness argument is in the docstring of `hermite.py`. In outline:

1. **Row scaling.** Row i is multiplied by (b+i)! > 0, so every piece of every entry is an integer
   polynomial.
2. **Projection.**
   - F̃ is the integer (μ−1)×(n0−1) matrix of derivative columns at b. These are two-sided derivatives;
     the left and right pieces are compared exactly.
   - F̃ has full column rank. Choose pivot rows P and let Q be the other rows. For every V,

       det[F̃ | V] = sgn(P,Q) · det F̃_P · det(L V),   with L = [I_Q | −F̃_Q F̃_P^{-1}].

   - The rows of L are scaled by positive integers to give an integer matrix G. Its first row is negated
     when sgn(P,Q) · det F̃_P < 0.
   - Hence sign H(x) = sign det[g(x_1), …, g(x_N)], where g = G · Ũ_1. This is an N-variable kernel
     determinant.
3. **Cells.** D_{n0} is the disjoint union of the open cells ∏(c_r, c_r+1), where
   b ≤ c_1 ≤ … ≤ c_N and c_r ≤ b+n0+r−2, intersected with the ordered set. On each cell every g_i is a
   single polynomial.
4. **Strict leaf test** (MANUSCRIPT §4.3–4.4, with Lemma V, applied to g).
   - Groups are runs of coordinates that lie in the same interval. Bernstein vectors b_j have degree
     d = b+μ−2.
   - A leaf passes when (i) every minor det[b_{j_1}, …, b_{j_N}] with indices increasing inside each group
     is ≥ 0, and (ii) some minor is > 0 whose first index is 0 in every group whose interval has a
     non-integer left end.
   - Then H > 0 on the part of D inside the leaf. A point of D has t_1 > 0 in every group whose left end
     is an integer, since x_r ∉ Z. Only t_1 can be 0, and only at a non-integer left end, where the
     minors allowed in (ii) keep a positive weight. Every other term is ≥ 0.
   - The certificate stores the cells and a preorder split tree per cell. In every run here the tree is a
     single leaf.

### 2.3 The exact sign census in C (`leafc.c`), used for (9,15) and (10,17)

The Python census enumerates all leaf minors. That is too slow for N = 6, where the top (9,15) item
alone has 3.4·10^10 minors. `leafc.c` decides the sign of each minor exactly:

1. **Long-double filter.** Each minor is computed in long double (64-bit significand) by progressive
   Laplace expansion, together with the same expansion on absolute values, A.
   - Inputs are scaled by exact powers of two and truncated, with relative error ≤ 2^-63.
   - The sign is accepted when |D| > 4 · (ε_n + γ′_n) · (1 + 2Σγ_k) · A. This is the standard
     Higham-style bound with a safety factor of 4.
   - Every nonzero scaled input must be ≥ 2^-1200, which rules out underflow.
2. **Exact zeros.** A = 0 implies that the minor is exactly 0, because every Leibniz term vanishes.
3. **Exact fallback.** Every other minor is recomputed exactly by GMP fraction-free Bareiss.
4. **Exact pruning.** When the GMP wedge F ∧ b_{j_1} of the fixed columns with the first variable column is
   exactly 0, the whole subtree of minors is counted as zero, by Laplace expansion.

`leafc` reports (total, zero, neg, pos, pos_masked, fallback, fallback_zero, pruned). Hermite route P
(`run_leafc.py … P`, and `chain.py --engine leafc`) feeds it the projected N×N problem with no fixed
columns. A top cell passes when neg = 0 and pos_masked > 0.

## 3. Independent checks

### 3.1 `check_chain.py` (exact Python, no shared code)

It re-derives everything from the definitions and replays the certificate:
- Piece polynomials, from Cox–de Boor over Q[t].
- Wronskians, by Bareiss elimination over Q[t].
- Bernstein coefficients, by Fraction Taylor shifts.
- For (C), the full route: no projection. The certifier's G is never used. Every (μ−1)×(μ−1) leaf minor
  det[F | b_{j_1} … b_{j_N}] is computed column by column in the exterior algebra.

It checks the following:
- the item list is exactly Corollary 5.1's list;
- the certificate's cells are exactly D's cells;
- every split tree replays;
- every census total equals the recorded one.

Malformed or doctored certificates are rejected.

Results:

| run | result | log |
|---|---|---|
| (5,7), (6,8), (7,11), (8,13) | **ALL ITEMS VERIFIED** | `logs/check_chain_m*.log` |
| (9,15), ECT items | all 8 verified | `logs/check_chain_m9_a15_ect.log` |
| (9,15), (C) items | not run in Python; too large for this checker | — |
| (10,17), ECT items | all 9 verified | `logs/check_chain_m10_a17_ect.log` |

### 3.2 Route F with leafc (`run_leafc.py m a0 F`)

The Python checker's full-route data are fed to `leafc` with the n0−1 derivative columns as fixed
columns. This route has no projection and no G, and it uses different integer inputs.

The full and projected minors differ only by positive factors, so the totals and zero counts of the two
routes must coincide exactly. `compare_routes.py` checks this per item and per top cell.

| target | routes compared | result | log |
|---|---|---|---|
| (5,7), (6,8), (7,11), (8,13) | Python certifier, leafc P, leafc F | COMPARE: CONSISTENT | `logs/compare_routes_m{5_a7,6_a8,7_a11,8_a13}.log` |
| (9,15) | leafc P (in the chain certificate) and leafc F | COMPARE: CONSISTENT for all 21 items | `logs/compare_routes_m9_a15.log` |
| (10,17), partial | leafc P and leafc F, for the 25 items with N ≤ 5 | COMPARE: CONSISTENT for all 25 items; the two N = 6 items exist in route P only | `logs/compare_routes_m10_a17.log` |

For (9,15) the two runs agree on every per-cell census. For example, H^(9,15)_2 has 33,854,410,079 minors,
21,189,035,910 of them exactly zero, 0 negative, and pos_masked > 0 in all 1001 cells.

### 3.3 What the (9,15) certificate rests on

The (C) items of (9,15) were not replayed by exact Python, which would take hours to days. They rest on:
- the rounding analysis and implementation of `leafc.c`;
- the compiler and the x87 long-double arithmetic: gcc 13.3.0 `-O2`, no fast-math;
- GMP 6.3.0.

Route F is an independent input route through the same C program, not an independent program.
`leafc.c` was validated against the exact Python census on every (C) item of (5,7), (6,8), (7,11) and
(8,13). That is 34 items and 331,899,433 minors, with identical totals and zero counts. It was also
validated on the negative controls of section 4.

The ECT items of (9,15) are exact Python and were replayed by `check_chain.py`. Each (C) item was also
sampled at 40 exact rational points of D, all with H > 0. This sampling is not a proof step.

## 4. Validation and controls

| run | expected | observed | evidence |
|---|---|---|---|
| chain (5,7) | certified (GLUING Theorem 6.1) | certified; checker OK | `logs/chain_m5_a7.log`, `logs/check_chain_m5_a7.log` |
| chain (6,8) | certified (K_{6,8} ≥ 0 is Theorem A6 of the order-6 addendum) | certified; checker OK | `logs/chain_m6_a8.log`, `logs/check_chain_m6_a8.log` |
| chain (6,7) | must fail (K_{6,7} < 0 is known) | fails: ECT(6,7), W_6 < 0 at 57/32 | `logs/chain_m6_a7.log` |
| chain (7,10) | must fail (K_{7,10} < 0 is known) | fails: ECT(7,10), W_7 < 0 at 9/4 | `logs/chain_m7_a10.log` |
| chain (8,12) | must fail (a = 12 < w(8) = 13) | fails: ECT(8,12), W_8 < 0 at 165/64 | `logs/chain_m8_a12.log` |
| `test_controls.py` | every control rejected | CONTROLS: ALL BEHAVE (13 controls) | `logs/test_controls.log` |
| `sanity_K.py` | recorded negatives of K with m ≥ 6 recomputed as < 0; K > 0 at 300 exact Ω° points per certified target | SANITY: OK. All 17 recorded negatives, K_{6,a} for a ≤ 7 and K_{7,a} for a ≤ 10, are recomputed as < 0 and equal the recorded values; K > 0 at all 3×300 points | `logs/sanity_K.log` |

In each of the three failing chains, every lower stage and every Hermite item passes. Only the top ECT
fails. This matches GLUING §5: (A) fails at the top stage in every known negative case with a ≥ m+1.

`test_controls.py` runs the following controls:
- **E1.** ECT(6,7), (7,10), (8,12) and (5,6) are rejected, each with an exact negative point.
- **H1.** A (C) item whose G row is flipped is rejected.
- **H2.** A synthetic sign-changing kernel is rejected, and the exact value at the reported point is −1.
- **C1a/b.** leafc reports negative minors for both of the H1/H2 inputs.
- **K1a/b.** `check_chain.py` rejects a doctored ECT(6,7) certificate, both with the pass flag flipped and
  with all pieces claimed as single leaves.
- **K2a/b.** `check_chain.py` rejects a (C) certificate with a missing cell, and one with a truncated
  tree.
- **K3.** The checker's census sees the negative minors when one F column is negated.

No genuine Hermite item failed in any chain run here (μ ≤ 10, b ≥ μ+1), including the three rejected
control chains. So the (C) rejection path is exercised only by the synthetic controls.

## 5. S1, S2 and the window (`strict.py`)

`strict.py r θ` computes the following exactly, for every m ≤ r:

- **S2.** D_m(n,k) = det(E(n+i, k+j))_{i,j<m} > 0 for 0 ≤ k ≤ n ≤ θ−2. This is the range R1 does not
  cover. As a margin, the check continues up to n ≤ θ+8.
  - E is built from the recurrence L0 and checked against a brute-force descent count for n ≤ 7.
  - Determinants use flint `fmpz_mat.det` and a separate pure-Python fraction-free Bareiss, which must
    agree.
- **S1.** K_{m,θ}(σ, σ+1, …, σ+m−1) > 0 for σ ∈ Σ_θ = {1/2, …, θ−1/2}.
  - Values are computed by the truncated-power evaluator `core.M_exact` and by Cox–de Boor
    (`core.M_exact_cdb`), which must agree.
  - The value at σ = θ−1/2 must equal the triangular product ∏_l M_{θ+l}(1/2) ("S1-tri" of ADDENDUM
    §3.1).
- **Window.** For θ−1 ≤ n ≤ θ+300 the index facts of ADDENDUM §3.1 are checked: σ = min(k+1,θ) − 1/2
  lies in Σ_θ and 0 ≤ h ≤ p−1. This is only a guard against index slips; the argument is general.

| r | θ | S2 range checked | minors | S2 | S1 | window | file |
|---|---|---|---|---|---|---|---|
| 7 | 11 | n ≤ 19 (required n ≤ 9) | 1,470 | all > 0 | all > 0, last = diagonal product | ok | `certs/strict_r7_t11.json` |
| 8 | 13 | n ≤ 21 (required n ≤ 11) | 2,024 | all > 0 | all > 0, last = diagonal product | ok | `certs/strict_r8_t13.json` |
| 9 | 15 | n ≤ 23 (required n ≤ 13) | 2,700 | all > 0 | all > 0, last = diagonal product | ok | `certs/strict_r9_t15.json` |

The S2 values in the required range are stored in full in each JSON file (`S2_required_values`), and so
are the S1 values. S1 is also implied by G\*(m,θ): every staircase σ+l lies in Ω°_{m,θ}, and G\*(r,θ)
implies G\*(m,θ) for m ≤ r. (Append s_{m−1} ∈ (max(s_{m−2}, θ+m−2), θ+m−1); the last column then has the
single nonzero entry M_{θ+m−1}(s_{m−1}) > 0.) It is recomputed here anyway, and the dependency lists below
use the exact recomputation.

## 6. What TP_r depends on

The proof of TP_r (r = 7, 8, 9) with θ := a0 = w(r) follows the order-6 addendum (ADDENDUM §§0–3 and §7),
with its (6,8) certificate replaced by Corollary 5.1 at (r, θ). That replacement is the only change.

1. **K_{m,θ} ≥ 0 on ordered s for every m ≤ r.** This comes from Corollary 5.1 of
   `../gluing/GLUING.md` (sha256 `e14a5f2a931165c6a4796d4a52f471495572ecad288bf89300eb1c48d032b3b9`;
   review `../gluing/review2/REPORT.md`, verdict `correct`). The last bullet of the corollary gives the
   order-m statements through Lemma 2.3; ADDENDUM §3.3 closure (i) gives them too. The corollary's
   inputs are this directory's certificates for (A_μ) and (C_μ), μ = 2..r:
   - r = 7: `certs/chain_m7_a11.json`
     - checked by `check_chain.py`;
     - cross-checked by leafc routes P/F, `certs/leafc_m7_a11_{P,F}.json`.
   - r = 8: `certs/chain_m8_a13.json`
     - checked by `check_chain.py`;
     - cross-checked by `certs/leafc_m8_a13_{P,F}.json`.
   - r = 9: `certs/chain_m9_a15_leafc.json`
     - ECT items checked by `check_chain.py`;
     - (C) items by `leafc.c` route P, with route F `certs/leafc_m9_a15_F.json` agreeing; see 3.3.
     - **The C program is an additional trusted component at r = 9.**
2. **R1 and L0–L3.** These are MANUSCRIPT §2 (`../order5/order-kernel/MANUSCRIPT.md`, sha256
   `ad652fdc…711b`), stated for every θ ≥ 1 and m ≥ 1. They give
   D_m(n,k) = ∏(n+i+1)! ∫_{s ordered} K_{m,θ}(s) G_{p,k}(s) ds for n ≥ θ−1, with p = n+2−θ.
3. **L4-TN.** G_{p,k} ≥ 0 on ordered s. This is the Theorem and Remark 6.4 of
   `../order5/order-kernel/supplement/L4-PROOF.md` (sha256 `1b01e161…2b86`), with MANUSCRIPT Lemma 3.1
   for p = 1.
4. **Strictness of G at the staircase.** MANUSCRIPT (3.1), Lemma 3.2(i) and Lemma T, all general in m.
5. **The window argument and continuity.** ADDENDUM §3.1 (`../order6-kernel/ADDENDUM.md`, sha256
   `9bf4add4…8e21`), which holds for every a0 and never uses m. It gives D_m(n,k) > 0 for n ≥ θ−1, given
   item 6.
6. **S1** at (m, θ) for every m ≤ r: `certs/strict_r{r}_t{θ}.json` (θ = 11, 13, 15).
7. **S2:** D_m(n,k) > 0 for 0 ≤ k ≤ n ≤ θ−2 and every m ≤ r, in the same files.
8. **C1–C3.** MANUSCRIPT §6, which holds for every r; ADDENDUM §5 gives the general-r derivation.
   Strict positivity of every D_m(n,k) with m ≤ r and 0 ≤ k ≤ n implies that every admissible minor of
   order ≤ r is > 0 (C3). Every inadmissible minor is 0 (C1). Together these give TP_r with the exact
   sign pattern.

Items 2–5 and 8 are the m-independent steps tabulated in ADDENDUM §2. Their review status is the one
recorded there (referee3, same operator). Items 1, 6 and 7 are the only order-dependent inputs. Since
TP_9 contains TP_7 and TP_8, the (9,15) result subsumes the other two. The separate lists matter because
r = 7 and r = 8 do not depend on `leafc.c`.

Not used: the order-5 Theorem B, the order-6 certificate `cert_m6_a8.json`, the Schoenberg–Whitney
theorem, and Mao's Theorem 2.5 as a citation. C3 is proved in MANUSCRIPT §6.3.

## 7. (10,17): partial run and cost

The (10,17) chain has 9 ECT items (54 Wronskians) and C(8,2) = 28 (C) items. `cost_estimate.py` gives the
exact number of leaf minors per (C) item at the top level. The counts that matter:

| item | N | cells | leaf minors | status |
|---|---|---|---|---|
| H^(10,17)_2 | 7 | 3,432 | 4,406,872,868,736 | **not attempted** |
| H^(10,17)_3 | 6 | 2,002 | 161,932,336,384 | passes (leafc route P, two cell-parity halves); route F not run |
| H^(9,18)_2 | 6 | 1,001 | 71,249,416,238 | passes (leafc route P, two cell-parity halves); route F not run |
| H^(10,17)_4, H^(9,18)_3, H^(8,19)_2 | 5 | 1,001 / 572 / 297 | 4.76·10^9 / 2.49·10^9 / 1.16·10^9 | certified (leafc route P); route F agrees |
| the other 22 items | ≤ 4 | | ≤ 1.2·10^8 each | certified (leafc route P); route F agrees |

What was done:
- **ECT.** All 9 items, ECT(2,25), …, ECT(10,17), pass by Bernstein and Sturm, with one leaf per piece.
  `check_chain.py --ect-only` re-verifies them: `logs/check_chain_m10_a17_ect.log`.
- **(C), N ≤ 5.** All 25 of these items pass in `certs/chain_m10_a17_leafc.json`. The independent route F,
  `certs/leafc_m10_a17_F_Nle5.json`, agrees on every per-cell census
  (`logs/compare_routes_m10_a17.log`).
- **(C), N = 6.** Both items pass by leafc route P. Each was run as two cell-parity halves in parallel
  (`run_leafc.py … --cells i/2`), and `merge_cells.py` joined the halves after checking that they partition
  the cells of D:
  - `certs/leafc_m10_a17_P_part10-4.json` covers H^(10,17)_3. It has 161,932,336,384 minors, of which
    92,982,515,696 are exactly zero and 0 are negative, with pos_masked > 0 in all 2,002 cells. The run
    took about 46 min per half.
  - `certs/leafc_m10_a17_P_part9-3.json` covers H^(9,18)_2. It has 71,249,416,238 minors, of which
    44,594,340,616 are exactly zero and 0 are negative, with pos_masked > 0 in all 1,001 cells. The run
    took about 20 min per half.

  The minor totals equal the `cost_estimate.py` counts. Route F was not run for these two items, since it
  would take about 1.6 times as long.

What was not done: H^(10,17)_2. leafc decides about 3·10^7 minors per second per core here, so this item
needs about 1.4·10^5 core-seconds, roughly 40 core-hours or 20 hours on two cores. That is far beyond
this run's 3-hour budget on two shared cores. Because of it, **(10,17) is not certified**, and nothing here supports TP_10.

The cost of the top item grows by a factor of about 100 to 130 per order:
- N = 4: 3.4·10^6 at (7,11);
- N = 5: 3.1·10^8 at (8,13);
- N = 6: 3.4·10^10 at (9,15);
- N = 7: 4.4·10^12 at (10,17).

Order 10 by this method therefore needs one of the following:
- a census that avoids enumerating all leaf minors, for example a sharper sufficient condition than the
  full leaf lemma, or a factorisation through the confluent structure of section 8;
- about 20 hours on two cores with the present program.

S1 and S2 for r = 10 (θ = 17) were not run, because the order-10 kernel is not certified.

## 8. A remark (not used, not reviewed)

No (C) item ever needed subdivision. Every top cell passed with all leaf minors ≥ 0. A heuristic
explanation is as follows. The confluent limit of K_{μ−1,b+1} at a cluster of n0−1 points just below b
produces the derivative columns of H, by GLUING Lemma 4.4 and the cluster analysis of §4.6. This suggests
that (C) with ≥ in place of > is already a consequence of (B) on the closure of D, and that the
computation only has to certify strictness.

This explanation has not been written out or checked. Nothing above uses it.

## 9. Status boundary

- **Same operator.** Everything here was produced by one operator's sessions. That includes the
  "independent" checker, which shares no code with the certifier but has the same author. Nothing has
  been reviewed by a different GitHub owner, and nothing was committed or pushed.
- **No formal verification.** There is no Lean formalisation. The certificates are exact computations;
  the (C) items of (9,15) and (10,17) additionally use a rigorously bounded floating-point filter
  (section 3.3).
- **What is proved, conditionally.** The TP_7/TP_8/TP_9 consequence is conditional on items 2–5 and 8 of
  section 6, as reviewed elsewhere, and on the correctness of the programs here.
- **Orders ≥ 10.** These are not claimed. Section 7 says what is missing for (10,17).

## 10. Files

| file | role |
|---|---|
| `core.py` | exact B-spline pieces, evaluators (truncated power, Cox–de Boor), Wronskian pieces, Bernstein transform, Sturm |
| `ect.py` | (A) certifier: Bernstein + Sturm per piece |
| `hermite.py` | (C) certifier: projection, cells, strict leaf lemma, Python census |
| `chain.py` | builds and runs the Corollary 5.1 item list; `--engine leafc`; `--skip mu,n0` |
| `leafc.c` | exact sign census of leaf minors (long-double filter with error bound, GMP fallback) |
| `run_leafc.py` | leafc routes P (projected) and F (full, checker data) per item; `--maxN K`, `--cells i/K` |
| `merge_cells.py` | joins the cell-parity parts of one item after checking that they partition D's cells |
| `cost_estimate.py` | exact leaf-minor counts per (C) item (feasibility) |
| `check_chain.py` | independent exact checker (item list, ECT replay, full-route (C) replay) |
| `compare_routes.py` | per-item, per-cell comparison of all census routes |
| `strict.py` | S1, S2, window |
| `test_controls.py` | negative controls |
| `sanity_K.py` | known negatives of K, and random exact positivity samples (not a proof step) |
| `run_all.sh` | full reproduction |
| `certs/*.json` | certificates (deterministic: sorted keys, no timings) |
| `logs/*.log` | run logs (the only place timings appear) |
| `SHA256SUMS` | sha256 of every file above |

## 11. Reproduction and environment

```
sh run_all.sh        # from this directory; about 2.5 h of wall time on two cores (see its header)
sha256sum -c SHA256SUMS
```

Runs used the following environment, with `nice`, `ulimit -v 4000000` and at most two processes at a
time:
- Python 3.13.18, python-flint 0.9.0, numpy 2.5.3;
- gcc 13.3.0, GMP 6.3.0;
- Linux x86-64;
- repository HEAD `1612482ff2d841a9088d339fb1ff276482c781e7`.

Approximate single-core wall times:

| run | time |
|---|---|
| (7,11) chain | 4 s |
| (8,13) chain | 115 s |
| (9,15) chain (leafc) | 1330 s, of which 1147 s is H^(9,15)_2 |
| (9,15) route F | 1901 s |
| `strict.py` | a few minutes per r |

Provenance of the long runs:
- The (9,15) runs, `chain.py 9 15 --engine leafc` and `run_leafc.py 9 15 F`, were made before the
  following options and changes were added:
  - the `--skip` option of `chain.py`;
  - the `--maxN` and `--cells` options of `run_leafc.py`;
  - the memoisation of the Cox–de Boor evaluator in `core.py`;
  - the summary lines of `check_chain.py`.

  None of these changes affects those invocations. The (9,15) certificates were not regenerated, because
  that takes about 55 min.
- Every cheaper run was repeated with the final code. The Python chain certificates are deterministic:
  re-running `chain.py 5 7` and `chain.py 7 11` reproduced them byte for byte.

Inputs read, not modified:

| file | sha256 |
|---|---|
| `../gluing/GLUING.md` | `e14a5f2a931165c6a4796d4a52f471495572ecad288bf89300eb1c48d032b3b9` |
| `../gluing/review2/REPORT.md` | `317755d85ef98cbaf75468776f4cdd1cc98d09ef99a868cd8d94bfe16544dafc` |
| `../order5/order-kernel/MANUSCRIPT.md` | `ad652fdc3ade1e36be56c47a6134b8ad6bd8ccdd2153585ae822634663cc711b` |
| `../order5/order-kernel/supplement/L4-PROOF.md` | `1b01e161d911935d7399b53fb4d211041190b7704dee9d144950fe62bc8f2b86` |
| `../order6-kernel/ADDENDUM.md` | `9bf4add451af5cf996de45e2aa7b59db09ffea06d1166a155c0f24a1a62b8e21` |
| `../order5/order-kernel/hunter/witnesses_final.json` (used by `sanity_K.py`) | `376565bd237ff2174516a403a8be6d406acc097d84cff13143645bf069c3070a` |
