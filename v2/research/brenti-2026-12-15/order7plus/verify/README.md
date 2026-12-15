# Blind exact verification of the order-7/8/9 chain certificates

Paths in this file are relative to this directory (`order7plus/verify`).

## Verdict

**VERIFIED.** For (m, a0) = (7,11), (8,13) and (9,15), every hypothesis of Corollary 5.1 holds,
recomputed independently by exact arithmetic. The certificates agree with that recomputation item
by item and cell by cell.

- **Command.** `python3 -I -B verify.py`
- **Result.** 89 checks run, 0 failed, `VERIFIED`, exit 0, wall time 1098 s on two shared cores.
- **Log.** `logs/verify_run.log`
- **Exact throughout.** No floating point enters the verdict:
  - Python int/Fraction for the B-splines, the ECT items and 43 of the 46 (C) items;
  - GMP integers in `census.c --exact` for every (C) item, including the three largest.
- **Rejected inputs.** The control chains (7,10) and (6,7) and every tampered certificate copy are
  rejected (section 4).

The status boundary is in section 5. In short:
- Corollary 5.1 itself is taken as given.
- The census of the largest item, H^(9,15)_2 (3.39·10^10 leaf minors), rests on my C/GMP program. It
  agrees cell by cell with the certificate's own census (an independent program by the certifier).
- This verification ran inside the same workflow as the certification. Acceptance on a shared ledger
  still needs review by a different GitHub owner.

## 1. What was checked

The claim is that the hypotheses of Corollary 5.1 of `../../gluing/GLUING.md` hold along the chains
for (m, a0) = (7,11), (8,13) and (9,15). With b(μ) = a0 + m − μ, those hypotheses are:

- **(A_μ)**, μ = 2..m: ECT(μ, b(μ)). That is, W_k = W(M_b, …, M_{b+k−1}) > 0 on (0,b) for k = 1..μ.
- **(C_μ)**, μ = 4..m, 3 ≤ n0 ≤ μ−1: H^{(μ,b)}_{n0−1} > 0 on D^{(μ,b)}_{n0}.

Here
- M_1 = 1_[0,1) and M_{q+1}(x) = ∫_{x−1}^{x} M_q;
- H^{(μ,b)}_{n0−1}(x) = det[U_1(b), …, U_1^{(n0−2)}(b), U_1(x_1), …, U_1(x_N)], with
  U_1 = (M_{b+1}, …, M_{b+μ−1}) and N = μ − n0;
- D^{(μ,b)}_{n0} = {b < x_1 < … < x_N, x_r ∉ Z, x_r < b+n0+r−1}.

Corollary 5.1 itself is taken as given. The checklist is `VERIFIER.md`, written before any code.

**Read:**
- GLUING.md: §1 (definitions), the statement of Theorem 4.0 and the statement of Corollary 5.1;
- the certificate JSON files in `../certs`;
- `../README.md`, for the certificate formats;
- `../SHA256SUMS`.

`../README.md` also describes the certifier's methods. I read it, so this verifier was not blind to
that description.

**Not opened:**
- any code in `..` (`*.py`, `leafc.c`), in `../../order5/order-kernel` or in `../../order6-kernel`;
- the logs in `../logs`.

## 2. Method

Everything is derived from the definitions with exact integer and Fraction arithmetic.

### 2.1 B-spline pieces (K0)

- The pieces of M_q on [k, k+1] are obtained by exact integration of the recursion
  M_{q+1}(x) = ∫_{x−1}^{x} M_q, for q ≤ 23.
- They equal the truncated-power formula (q−1)! M_q(x) = Σ_i (−1)^i C(q,i)(x−i)_+^{q−1}, piece by
  piece.
- Further checks:
  - support on [0,q];
  - positivity at the midpoints of the pieces;
  - the partition of unity at sample points;
  - C^{q−2} smoothness at every knot.

### 2.2 (A): ECT

For each unit piece [j, j+1] ⊂ [0, b]:

1. Form the μ×μ matrix [d^r/dt^r (b+i−1)! M_{b+i}(j+t)].
2. Run fraction-free Bareiss elimination over Z[t]. It returns all leading principal minors
   ∏_{i<k}(b+i−1)! · W_k(j+t) at once.
3. Prove W_k > 0 on the open piece from exact Bernstein coefficients: all ≥ 0 and some > 0. Exact
   dyadic subdivision is available but was never needed.
4. Prove W_k(j) > 0 at every interior knot j = 1..b−1. The two adjacent pieces must agree there.
5. Spot-check the piece values at three points per Wronskian against a direct Fraction determinant
   built from truncated-power derivatives.

W_k is continuous on R, since M_{b+i} ∈ C^{b+i−2} ⊆ C^{μ−1}. So steps 3 and 4 together give
W_k > 0 on (0, b).

### 2.3 (C): leaf lemma

Fix a cell c = (c_1 ≤ … ≤ c_N) with b ≤ c_1 and c_r ≤ b+n0+r−2, and put t_r = x_r − c_r ∈ (0,1).

**Cells cover D.** For x ∈ D, the integers c_r = ⌊x_r⌋ satisfy these constraints, so D is the
disjoint union of the open cells.

**Expansion.** On [c, c+1], U_1(c+t) = Σ_{j=0}^{d} β^c_j B^d_j(t). Here d = b+μ−2 is at least every
piece degree, and β^c_j ∈ Q^{μ−1} is the Bernstein coefficient vector. Expanding H multilinearly
gives

  H(x) = Σ_J det[F | β_J] · ∏_groups det[B^d_{J_s}(t_r)]_{r,s∈group}.

- Each **group** is a maximal run of coordinates with the same c_r.
- J runs over the index tuples that increase strictly inside each group.
- Within a group, the antisymmetry of the determinant collapses the permutations of the indices into a
  determinant of Bernstein values.

**Weights.** Put u = t/(1−t). Then

  det[B^d_{J_s}(t_r)] = ∏ C(d, J_s) · ∏ (1−t_r)^d · det[u_r^{J_s}].

The last factor is a generalized Vandermonde determinant. It is > 0 for 0 < u_1 < … < u_s and
J_1 < … < J_s. Points of a cell have strictly increasing t inside each group, so every weight is
> 0 on the open cell.

**Conclusion.** If every leaf minor det[F | β_J] is ≥ 0 and some leaf minor is > 0, then H > 0 on
the whole cell.

**Scalings.** The census uses scaled integer data. The scalings are positive, so they do not change
any sign:
- every row is multiplied by (q−1)!, in F and in every β;
- every β column is multiplied by d! and then divided by its positive gcd.

### 2.4 (C): the census, by two independent engines

- **Python, full route** (`HermiteItem.census_python`).
  - Computes det[F | β_J] by progressive exterior-algebra expansion in exact integers. There is no
    projection.
  - A prefix whose wedge is exactly zero is counted as zero, together with all its completions.
  - Runs on every item with at most `--pylimit` leaf minors (default 4·10^8).
- **C, projected route** (`census.c --exact`, GMP, no floating point).
  - Uses my own L with L F = 0. The **projection lemma** gives det[F|V] = κ · det(LV) for all V.
    Proof: both sides are alternating N-forms that vanish when a column of V lies in span F.
    ker L = span F, and on R^n/span F such forms are a 1-dimensional space.
  - κ is computed exactly from three test matrices (the ratio must be constant), and its sign is
    absorbed into L.
  - Prunes exactly in two cases: the prefix repeats a column, or the exact prefix wedge is zero.
  - Every other leaf minor is computed exactly.
  - The double-filter mode of `census.c` (`--filter`) is not used for the verdict.

Where both engines run, they must agree **cell by cell** on (total, zero, pos, neg). Every cell
must have neg = 0 and pos > 0.

### 2.5 Comparison with the certificates (K1, K2e, K3f, K3g)

The certificate is rejected unless all of the following hold:
- **Items.** The target, the stages and the exact item lists are those of Corollary 5.1.
- **ECT records.** For every Wronskian piece: degree, Bernstein split code, leaf counts, mid sign,
  knot sign and knot continuity.
- **(C) data.** `F` equals my derivative matrix. `tops` equals my cells of D. Every tree is a single
  leaf. The minor and zero-minor totals match.
- **Projection data.** The certificate's `G` and `kappa_sign` are checked on test matrices: G·F = 0,
  and sign det[F|V] = kappa_sign · sign det(GV).
- **Census files.** Every per-cell (minors, zero, pos, neg) in `leafc_m7_a11_{P,F}.json`,
  `leafc_m8_a13_{P,F}.json` and `leafc_m9_a15_F.json` equals mine.

## 3. Results

| target | (A) items | Wronskians / Bernstein leaves | (C) items | leaf minors (all items) | largest (C) item | engines |
|---|---|---|---|---|---|---|
| (7,11) | 6, all pass | 27 / 347 (one leaf per piece) | 10, all pass | 3,656,394 | H^(7,11)_2: 90 cells, 3,403,179 minors, 2,001,829 zero, 0 negative | Python and C agree on all 10 |
| (8,13) | 7, all pass | 35 / 532 | 15, all pass | 328,200,627 | H^(8,13)_2: 297 cells, 307,644,012 minors, 187,769,539 zero, 0 negative | Python and C agree on all 15 |
| (9,15) | 8, all pass | 44 / 772 | 21, all pass | 35,897,324,911 | H^(9,15)_2: 1001 cells, 33,854,410,079 minors, 21,189,035,910 zero, 0 negative, ≥ 720 positive per cell | Python and C agree on 18; C only (pure GMP) in `verify.py` on H^(9,15)_2, H^(9,15)_3, H^(8,16)_2; the last two are also run in Python by `extra_pycheck.py` |

**(A) items.**
- Every Wronskian piece was certified by its degree-k(b−1) Bernstein coefficients at level 0, with no
  subdivision.
- Every interior knot value is > 0, and the two adjacent pieces agree there.
- The spot checks against direct Fraction determinants all agree.

**(C) items.**
- In every item, F is two-sided and has full rank n0−1.
- Every cell has 0 negative leaf minors and at least N! positive ones. That minimum is exactly N! in
  every item, which suggests a determinantal identity; it is not used.

**Agreement with the certificates.**
- The three chain certificates match the corollary's item lists and my recomputation in every
  recorded field (K1, K2e, K3a–b, K3f–g).
- Every per-cell (minors, zero, pos, neg) in `leafc_m7_a11_{P,F}.json`, `leafc_m8_a13_{P,F}.json`
  and `leafc_m9_a15_F.json` equals mine. For H^(9,15)_2 this covers 1001 cells.
- The certificate's projection data `G` satisfies G·F = 0, with the claimed sign convention. In
  every item I printed during development, my own L coincided with `G`. This is expected, since both
  use the canonical [−F_Q F_P^{−1} | I] with gcd-reduced rows. For that reason the projection-free
  Python route matters as an independent check.

**Additional logs** (not part of the verdict):
- `logs/verify_run_prelim.log`: an earlier full run with identical check lines. Before the final run,
  only cosmetic edits were made, plus moving the temporary directory into this directory.
- `logs/dev_filter_mode_m9_a15.log`: a development run of `census.c` in its double-filter mode on all
  21 (C) items of (9,15). It took 347 s for H^(9,15)_2. Its per-cell counts equal the certificate's
  and those of the exact run.
- `logs/extra_pycheck.log`: the projection-free Python census of the two N = 5 items of (9,15), see
  section 5.

## 4. Negative controls

| control | expected | observed |
|---|---|---|
| K4a chain (7,10) | rejected | ECT(7,10) fails: W_7(9/4) < 0, confirmed by a direct Fraction determinant |
| K4b chain (6,7) | rejected | ECT(6,7) fails: W_6(7/4) < 0, confirmed the same way. The certifier's README cites 57/32; both are negative points. |
| K4c tampered copies of `chain_m7_a11.json` | each rejected; the untampered copy is accepted | rejected: a cell removed, an `F` entry changed, an ECT item removed, a zero count changed, `n0` changed, a split code changed, the target changed |
| K4c tampered `leafc_m7_a11_F.json` | rejected | rejected: one per-cell zero count changed |
| K4d one F column negated in H^(6,12)_2 | both engines reject | 38,576 negative minors in Python and in C |
| K4e one Bernstein column negated (a local defect) | both engines reject, with identical counts | 2,022 negative minors in Python and in C |

These controls show three things:
- the independent recomputation rejects chains with a false hypothesis;
- the certificate comparison rejects altered data;
- both census engines detect global and local sign defects.

## 5. Trust base and gaps

**What the verdict rests on:**
1. **GLUING.md Corollary 5.1 and Theorem G.** The definitions and statements were used as written.
   Their proofs were not re-checked here.
2. **The Python 3 interpreter.** It does the integer and Fraction arithmetic for K0–K2 and for the
   (C) census of 43 items.
3. **gcc and GMP**, through `census.c --exact`. This is integer arithmetic only, with no floating
   point. In the default run, the three items above the Python limit rest on it:
   - H^(9,15)_2 (N = 6, 3.39·10^10 minors);
   - H^(9,15)_3 (N = 5, 1.34·10^9 minors);
   - H^(8,16)_2 (N = 5, 6.24·10^8 minors).

   The two N = 5 items were also confirmed in Python (see the extra cross-check below).
4. **Three standard lemmas**, proved in section 2:
   - the Bernstein positivity criterion;
   - the leaf lemma, via positivity of generalized Vandermonde determinants;
   - the projection lemma.

**Evidence for `census.c`.** Section 3 has the run results. In addition:
- It agrees cell by cell with the projection-free Python census on 43 items, 410,065,186 minors in
  total.
- It agrees cell by cell with the certifier's census files on all 46 items, including H^(9,15)_2.
  Those files come from the certifier's `leafc.c`, which I neither wrote nor read. For (9,15) they
  come from its full route with fixed F columns.
- It detects the global and local defects of K4d and K4e.

**Extra cross-check** (`extra_pycheck.py`, outside the default run; log `logs/extra_pycheck.log`):
- **Result.** `EXTRA CROSS-CHECK OK`.
- **What it ran.** The projection-free Python census on the two N = 5 items:
  - H^(8,16)_2: 297 cells, 623,937,951 minors, 651 s;
  - H^(9,15)_3: 572 cells, 1,340,768,716 minors, 1683 s.
- **Agreement.** Both agree cell by cell with `census.c --exact` and with `leafc_m9_a15_F.json`.
  Both have 0 negative minors and at least 120 positive minors per cell.
- **Consequence.** Counting this run, every (C) item except H^(9,15)_2 has been decided by two
  independent exact programs of mine.

**Gaps and limits:**
- **H^(9,15)_2 has no second independent program of my own.** Its census was run only by
  `census.c --exact` (and by the same program in filter mode). The only other program that agrees
  with it is the certifier's.
- **Same author for verifier and helper.** `verify.py` and `census.c` were written by the same
  verifier session. The Python full route and the C projected route share only the Bernstein column
  data and the cell enumeration. Both of those are also checked against the certificate.
- **Out of scope:**
  - S1/S2 (`strict_r*.json`);
  - the TP_7/TP_8/TP_9 consequence and its other dependencies;
  - the partial (10,17) run;
  - the correctness of Corollary 5.1.
- **Independent review.** This is a single-operator verification. Under the repository's procedure,
  acceptance needs review by a different GitHub owner.
- **Manifest.** No manifest existed for these certificates. `manifest.json` was created here with
  `verifier.path = "verify.py"` and `verifier.command = ["python3", "-I", "-B", "verify.py"]`.
  `run_id` is null because none was supplied. No certificate data was modified.

## 6. Reproduction

```
python3 -I -B verify.py              # default: <= 2 census.c processes, Python census up to 4e8 minors
python3 -I -B extra_pycheck.py       # optional: Python census of the two N = 5 items of (9,15)
```

`verify.py` compiles `census.c` with gcc and GMP into a temporary directory inside this directory and
removes it afterwards. Use `nice` and `ulimit -v 4000000` on shared machines.
