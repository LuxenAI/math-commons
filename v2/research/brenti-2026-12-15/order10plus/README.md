Status: unverified, computer-assisted, same operator, no Lean, not reviewed by a different GitHub owner. Nothing
was committed or pushed by the certifier (the operator commits).

# Finite inputs of the a.e. chain and of the TP_r assembly, r = 10..14 (validated at r = 7, 8, 9)

Directory `order10plus/`. Paths are relative to this directory. Dates: 2026-12-15/16 (UTC). Nothing outside this
directory was written.

**Two sessions.** The certifier ran in a first session that was cut off by a container restart at about 23:50 UTC on
2026-12-15 (all processes killed). A second session of the same operator resumed it from the surviving files: it read
every script, re-ran the validation (r = 7, 8, 9, the negative controls) and the full pipeline for r = 10, 11, re-ran
the r = 12 replay (the run in flight at the restart; its log was incomplete), re-ran the threshold search, the ECT
certifier and S1/S2 for r = 12, 13, 14 and the r = 12 gate to check determinism, added the certificate audit
`audit_certs.py` (§2.6), and finished this README, `run_all.sh` and `SHA256SUMS`. Every certificate of the first
session was reproduced byte for byte where it was re-run (§3). No certificate changed.

## 0. Result

**The theorem whose finite inputs are certified.** `../gluing-ae/GLUING-AE.md` (sha256 `fe475b76…11e5a`, "GLUING-AE",
reviewed input), Theorem 7.3: let r ≥ 1 and θ ≥ r+1, and put b(μ) = θ + r − μ. If

- **(A_μ)** ECT(μ, b(μ)) holds for μ = 2..r,
- **(C_ae,μ)** for μ = 3..r, every 2 ≤ n0 ≤ μ−1 and every cell C_c of D^{(μ,b(μ))}_{n0}, H^{(μ,b(μ))}_{n0−1} is not
  identically zero on C_c, and
- **S2(r,θ)** D_m(n,k) > 0 for 1 ≤ m ≤ r and 0 ≤ k ≤ n ≤ θ−2,

then every minor of E (E(n,k) = A(n+1,k), Brenti's matrix with no index shift) of order ≤ r is ≥ 0, and it is > 0 if
and only if it is admissible (b_s ≤ a_s for every s).

**What was computed.** Every finite input above, by exact integer/rational arithmetic, for the chains below. Each
input class was decided by one program and re-decided by a second exact route (section 2).

| r | θ | θ′ < θ rejected (exact W_k(x) < 0) | (A_μ): items / Wronskians / Bernstein leaves (splits) | (A) second route | (C_ae,μ): items / cells | exact H at one point per cell | (C) replay | S2 values (all > 0) | S2 margin (all > 0) | S1 cross-check (all > 0) | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 7 | 11 | 8–10 | 6 / 27 / 347 (0) | verified | 15 / 422 | 422 > 0, 0 zero, 0 negative; secondary 422 > 0 | replayed (bareiss) | 385 | n ≤ 19: 1,085 | 77 | **all certified** |
| 8 | 13 | 9–12 | 7 / 35 / 532 (0) | verified | 21 / 1,422 | 1,422 > 0, 0 zero, 0 negative; secondary 1,422 > 0 | replayed (bareiss) | 624 | n ≤ 21: 1,400 | 104 | **all certified** |
| 9 | 15 | 10–14 | 8 / 44 / 772 (0) | verified | 28 / 4,853 | 4,853 > 0, 0 zero, 0 negative; secondary 4,853 > 0 | replayed (bareiss) | 945 | n ≤ 23: 1,755 | 135 | **all certified** |
| 10 | 17 | 11–16 | 9 / 54 / 1,074 (0) | verified | 36 / 16,786 | 16,786 > 0, 0 zero, 0 negative; secondary 16,786 > 0 | replayed (bareiss) | 1,360 | n ≤ 25: 2,150 | 170 | **all certified** |
| 11 | 19 | 12–18 | 10 / 65 / 1,446 (1) | verified | 45 / 58,775 | 58,775 > 0, 0 zero, 0 negative; secondary 58,775 > 0 | replayed (bareiss) | 1,881 | n ≤ 27: 2,585 | 209 | **all certified** |
| 12 | 22 | 13–21 | 11 / 77 / 1,969 (0) | verified | 55 / 208,000 | 208,000 > 0, 0 zero, 0 negative; secondary 208,000 > 0 | replayed (bareiss) | 2,772 | n ≤ 30: 3,180 | 264 | **all certified** |
| 13 | 24 | 14–23 | 12 / 90 / 2,512 (0) | verified | 66 / 742,887 | 742,887 > 0, 0 zero, 0 negative; secondary 742,887 > 0 | replayed (bareiss) | 3,588 | n ≤ 32: 3,705 | 312 | **all certified** |
| 14 | 26 | 15–25 | 13 / 104 / 3,146 (0) | verified | 78 / 2,674,426 | 2,674,426 > 0, 0 zero, 0 negative; secondary not computed | replayed (bareiss; 2 parts; gate run without secondary points) | 4,550 | n ≤ 34: 4,270 | 364 | **all certified** |

"verdict" = every finite input of GLUING-AE Theorem 7.3 for (r,θ) is certified by the programs here
(`certs/summary.json`, field `all_finite_inputs_of_theorem_7_3_certified`; `logs/summarize.log`). The certificate
audit (§2.6, `logs/audit_certs.log`) finds every certificate complete, in canonical form and consistent with this table.
r = 7, 8, 9 (θ = 11, 13, 15) are the validation runs required before extending (section 3); r = 10 uses θ = 17 and
re-verifies the ECT items of `../order7plus/certs/chain_m10_a17_leafc.json` with `../order7plus/check_chain.py`.

**Thresholds.** For each r the chosen θ is the smallest θ ≥ r+1 for which every ECT(μ, θ+r−μ), μ = 2..r, holds: every
smaller θ′ ≥ r+1 is rejected by an exact rational point x and an exact value W_k(x) < 0 of a Wronskian of ECT(r, θ′),
recomputed by an independent evaluator (`certs/threshold_r{r}.json`) and by a third route (§2.6), and θ itself is
certified. The thresholds are

  θ(7..14) = 11, 13, 15, 17, 19, **22**, 24, 26.

The pattern θ = 2r−3 of r = 7..11 breaks at r = 12 (ECT(12,21) fails: W_12(255/64) < 0). Every rejection is at the
top stage μ = r, with x in [141/64, 299/64] ⊂ (2, 5); often by a Wronskian W_k with k < r, which is then the failure
of ECT(k, θ′) already (e.g. ECT(14,15) fails through W_10(101/32) < 0, the witness of ECT(10,15)).

**No negative value anywhere.** No cell of any (C_ae) item at any r had a zero or a negative value of H at its
primary point, so no fallback point was needed, and for r ≤ 13 every secondary point (one more per cell) was also
> 0 (r = 14: secondary points not computed). A negative value would have contradicted GLUING-AE Lemma 3.2 and would
have been reported as a failure of the inputs.

**Conditional consequence (candidate; not claimed).** If GLUING-AE Theorem 7.3 and the r-independent results it rests
on (section 4) are correct, and the computations here are correct, then E is TP_r with the exact sign pattern for every
r ≤ 14: for ρ ≤ 14 and integers 0 ≤ a_1 < … < a_ρ, 0 ≤ b_1 < … < b_ρ, det(E(a_i,b_j)) ≥ 0, with > 0 iff
b_s ≤ a_s for every s. This is not claimed here as established: everything was produced by one operator's sessions,
nothing has been reviewed by a different GitHub owner, and there is no formalisation (section 7).

## 1. Statements certified (definitions)

As in GLUING §1 and ADDENDUM §1 (`../order7plus/ADDENDUM.md`, sha256 `5276a8cb…128b`).

- M_1 = 1_{[0,1)}, M_{q+1}(x) = ∫_{x−1}^{x} M_q; (q−1)! M_q(x) = Σ_{ν=0}^{q} (−1)^ν C(q,ν) (x−ν)_+^{q−1}.
- **ECT(μ,b)**, b ≥ μ+1: W_k := W(M_b, …, M_{b+k−1}) = det[M_{b+i}^{(r)}]_{r,i<k} > 0 on (0,b) for k = 1..μ.
- **H^{(μ,b)}_{n0−1}(x)** = det[U_1(b), U_1′(b), …, U_1^{(n0−2)}(b), U_1(x_1), …, U_1(x_N)], U_1 = (M_{b+1}, …, M_{b+μ−1}),
  N = μ − n0 (two-sided derivatives at b). **D^{(μ,b)}_{n0}** = {b < x_1 < … < x_N : x_r ∉ Z, x_r < b + n0 + r − 1}.
- **Cells** (GLUING-AE Lemma 3.3): c ∈ Z^N with b ≤ c_1 ≤ … ≤ c_N and c_r ≤ b + n0 + r − 2;
  C_c = {c_r < x_r < c_r + 1, x_r < x_{r+1} when c_r = c_{r+1}}, a product of open simplices, one per group of equal
  c_r; the C_c are exactly the connected components of D. On the closure of C_c, H equals the polynomial Ĥ_c built
  from the pieces of U_1 on [c_r, c_r+1] (Lemma 3.3(c)). By Lemma 3.4, one exact value H(p) ≠ 0 at a point p ∈ C_c
  certifies (C_ae) for that cell.
- **Chain items.** (A_μ) for μ = 2..r: r(r+1)/2 − 1 Wronskians. (C_ae,μ) for μ = 3..r, n0 = 2..μ−1: C(r−1,2) items.
- **S2(r,θ)** as above, with D_m(n,k) = det(E(n+i, k+j))_{i,j<m}; r·θ(θ−1)/2 values.
- **S1(r,θ)** (cross-check only; GLUING-AE Proposition 7.2 removes it from the inputs): K_{m,θ}(s^σ) > 0 for m ≤ r and
  σ ∈ Σ_θ = {1/2, …, θ−1/2}, s^σ = (σ, …, σ+m−1). These are exactly the staircase points s\* = s^σ,
  σ = min(k+1,θ) − 1/2, of the window argument of ADDENDUM §4.1 (every σ ∈ Σ_θ occurs); r·θ values.

## 2. Methods

All arithmetic is exact (Python int / `fractions.Fraction`, python-flint `fmpz`, `fmpq`, `fmpz_poly`, `fmpz_mat`,
`fmpq_mat`). No floating point is used anywhere, in particular not to decide a sign.

### 2.1 Choice of θ (`threshold.py`)

For θ = r+1, r+2, … the stages μ = r, r−1, …, 2 are sampled on the grid x = j + i/64 of (0, b(μ)), using the exact
piece polynomials of §2.2 evaluated in `fmpq`. At the first sampled W_k(x) ≤ 0 the value is recomputed by the
independent evaluator `ectc.W_indep` (Cox–de Boor values, the derivative formula
M_q^{(r)}(x) = Σ_ν (−1)^ν C(r,ν) M_{q−r}(x−ν), Fraction Gaussian elimination), which must confirm it; θ is then
rejected — this is an exact proof that ECT(μ, b(μ)) fails. The first θ with no sampled failure in any stage is the
candidate, and it is then certified (§2.2). Sampling is not a positivity proof; it only proposes θ.

### 2.2 (A_μ): ECT certificates (`ectc.py`, `chain_ect.py`) and second route (`verify_ect.py`)

**Certifier.** For each piece [j, j+1] of (0,b), with t = x − j, the integer polynomials
S_k(t) = ∏_{i<k}(b+i−1)! · W_k(j+t), k = 1..μ, are the leading principal minors of the μ×μ matrix
[d^r/dt^r ((b+i−1)! M_{b+i}(j+t))]_{r,i}, computed for all k at once by fraction-free Bareiss elimination over Z[t]
without pivoting (every division checked exact; if a pivot vanished identically, Laplace expansion would be used
instead — either way the minors are exact). Each S_k is certified on [0,1) by integer Bernstein coefficients
(degree n = deg S_k, coefficient reversal and one Taylor shift) on a dyadic tree: a leaf [l, r) is accepted iff all
coefficients are ≥ 0 and one is > 0 (so S_k > 0 on (l, r)), and, when x = j + l is a point of (0,b), the first
coefficient — a positive multiple of W_k(j+l) — is > 0. At every interior knot x = j the exact values from the two
adjacent pieces must be equal and > 0 (W_k is continuous because b ≥ μ+1). The leaves of all pieces partition (0,b),
so W_k > 0 on (0,b). The Bareiss leading minors equal Laplace expansion on every piece of ECT(7,11) and ECT(8,13)
(check X5, §2.6), and the resulting degrees and split codes equal those of `../order7plus` (cross-check X1, §2.5).

**Second route.** `verify_ect.py` imports `../order7plus/check_chain.py` unchanged (sha256 `5434ee0c…a372`) and runs its
`check_ect` on every item. That checker rebuilds the pieces by Cox–de Boor over Q[t], each W_k separately by Bareiss
over Q[t], the Bernstein coefficients by Fraction Taylor expansion, and replays the stored split codes, requiring a
positive first coefficient at every interior left end. It shares no code with `ectc.py`/`bsp.py`. The wrapper also
asserts that the item list is exactly ECT(μ, θ+r−μ), μ = 2..r, and that the knot records are equal and > 0.

**Subdivision.** Only one piece of one Wronskian needed a split: W_11 of ECT(11,19) on [3,4] (split once at 7/2).
No other piece of any Wronskian of the chains r = 7..14 needed a split (`A.splits` in `certs/summary.json`):
every other piece was certified by the Bernstein coefficients on the whole piece [0,1).

**r = 10.** As prescribed, the ECT items of `../order7plus/certs/chain_m10_a17_leafc.json` (sha256 `46579e6a…18eb`)
were re-verified with `../order7plus/check_chain.py --ect-only`: "ALL ECT ITEMS VERIFIED", 9/9
(`logs/r10_check_chain_ect_order7plus_cert.log`). Our own certificate `certs/ect_r10_t17.json` has the same degrees,
leaves and split codes (cross-check X1) and passes the second route.

### 2.3 (C_ae,μ): the gate (`cae.py`) and its independent replay (`cae_replay.py`)

**Gate.** For each item (μ, b, n0) of Corollary 5.1 (μ = 3..r, b = θ+r−μ, n0 = 2..μ−1) the cells are enumerated
recursively from the definition, in lexicographic order, and their number is checked against
C(2N+n0−1, N) − C(2N+n0−1, N−1). In each group (maximal run of equal c_r, size g, integer part c) the primary point is
x = c + t_k with t_k = (k+1)·⌊64/(g+1)⌋/64, k = 0..g−1, which lies in C_c (checked). H is evaluated exactly: row i
(order q = b+1+i) is scaled by (q−1)!·64^{q−1} > 0, so that the derivative columns are piece^{(k)}(0)·64^{q−1}
(two-sided: equal to the left piece's derivative at t = 1, checked for every row and k) and the point columns are
64^{q−1}·piece(q, c_r)(u_r/64), all integers; the determinant is flint `fmpz_mat.det`, and H(p) = det/∏ scales is
recorded as a reduced fraction in a per-item sha256 digest of the lines `c|u|W|H`, together with the counts of
positive, zero and negative values. The rule for an exact zero (not needed: none occurred) is up to 20 pseudo-random
fallback points with denominator 4096, recorded explicitly. A secondary point
t_k = ((k+1)·⌊1000/(g+1)⌋ + 3)/1024 is also evaluated in every cell for r ≤ 13, as a sanity check (H ≥ 0 is required
by GLUING-AE Lemma 3.2; it is not part of the gate).

**Replay.** `cae_replay.py` rebuilds the item list from Corollary 5.1, re-enumerates the cells differently
(`itertools.combinations_with_replacement` plus the bound filter), rebuilds the points from the stated rules, computes
the B-spline values by Cox–de Boor (no piece polynomials) and the derivative columns by the derivative formula, scales
the rows as above (every entry must come out an integer) and takes the determinant by pure-Python fraction-free
Bareiss. Every line `c|u|W|H` is recomputed; both digests (primary and secondary), all counts, and the cell count
formula must agree. The replay shares no evaluation code with the gate: the gate uses the truncated-power piece
polynomials of `bsp.piece`/`bsp.dpiece` and flint `fmpz_mat.det`; the replay uses `bsp.M_cdb`, `bsp.dM_cdb` and
`bsp.int_bareiss_det` (its `--det flint` option was not used for any recorded run). For r = 7..13 the gate evaluated
both points of every cell and the replay recomputed both. For r = 14 the gate was run without the secondary points
(`cae.py --no-secondary`, to fit the budget; the secondary points are a sanity check, not part of the gate), and the
replay (Bareiss, primary points) ran as two processes `--part 0/2` and `--part 1/2`, a deterministic split of the 78
items balanced by cell count (1,337,214 and 1,337,212 cells); `summarize.py` checks that the two parts' item sets
partition the items.

### 2.4 S2 and S1 (`s1s2.py`)

E is built from E(n,k) = (k+1)E(n−1,k) + (n+1−k)E(n−1,k−1) and checked against a brute-force descent count for n ≤ 7.
Every D_m(n,k) is computed by flint `fmpz_mat.det` and by pure-Python Bareiss, which must agree; all required values are
stored in the certificate. The margin covers θ−1 ≤ n ≤ θ+8 (all m ≤ r, 0 ≤ k ≤ n; this range overlaps the range
n ≥ θ−1 of ADDENDUM §4.1 and is not a proof step). S1 is computed by truncated powers with `fmpq_mat` and by
Cox–de Boor with Fraction elimination (must agree); at σ = θ−1/2 it must equal ∏_l M_{θ+l}(1/2). The window index
facts of ADDENDUM §4.1 step 3 are re-checked for θ−1 ≤ n ≤ θ+300 as a guard against index slips.

### 2.5 Controls (`controls.py`) and cross-checks (`crosscheck.py`, `sanity_minors.py`)

| control | expected | observed |
|---|---|---|
| ECT step on chain (6,7) | reject | rejected: ECT(6,7), W_6(57/32) < 0 exactly; lower items pass |
| ECT step on chain (7,10) | reject | rejected: ECT(7,10), W_7(9/4) < 0 exactly; lower items pass |
| ECT step on chain (8,12) | reject | rejected: ECT(8,12), W_8(165/64) < 0 exactly; lower items pass |
| ECT(5,6) | reject | rejected: W_5(95/64) < 0 exactly |
| gate on the (C_ae) items of chain (6,7) | pass (the chain fails through (A) only, GLUING-AE §8 G1c) | pass, 10 items, 126 cells |
| gate, duplicated derivative column (H ≡ 0), items H^(5,7)_1, H^(6,8)_2, H^(7,11)_3 | every cell unresolved | 14/14, 28/28, 48/48 unresolved |
| gate, negated derivative column, same items | negative values | 14, 28, 48 negative values |
| second ECT route on a doctored ECT(6,7) certificate (pass flag flipped) | reject | rejected by `check_ect` |
| second ECT route on a (6,8) certificate with a missing stage | reject | rejected (item list) |
| replay on a (7,11) gate certificate with one altered digest / one item removed | reject | rejected / rejected (item list) |

The witnesses 57/32, 9/4 and 165/64 are the ones recorded in `../order7plus/README.md` §4. The controls were run in
both sessions with the same result (`certs/controls.json` reproduced byte for byte; `logs/controls.log`).

Cross-checks (not proof steps; `logs/crosscheck.log`, `logs/sanity_minors.log`):
- **X1.** Our ECT certificates for (7,11), (8,13), (9,15), (10,17) have the same piece degrees, leaves and Bernstein
  split codes as the ECT items of `../order7plus/certs/chain_m7_a11.json`, `chain_m8_a13.json`,
  `chain_m9_a15_leafc.json`, `chain_m10_a17_leafc.json` (produced there by `ect.py` with Laplace expansion).
- **X2.** Our S2 and S1 values for r = 7, 8, 9 equal those of `../order7plus/certs/strict_r{7_t11,8_t13,9_t15}.json`.
- **X3.** Our gate evaluator, at the 23,483 rational points recorded by GLUING-AE for the chains (7,11), (8,13), (9,15),
  (10,17) (`../gluing-ae/checks/logs/cae_points_m5-9.json`, `cae_points_m10_a17.json`): every recorded point lies in its
  cell, every H > 0, and the recorded cell sets equal ours. This is an independent re-run of the (10,17) gate asked for
  in GLUING-AE §9, open issue 4, with a separate evaluator.
- **X4 (sanity of the conclusion, `sanity_minors.py 14 300 60 40`).** 300 deterministic pseudo-random minors of E for
  each order ρ ≤ 14 with rows ≤ 60 (2,438 admissible, 1,762 inadmissible) and all 12,054 contiguous D_m(n,k) with
  m ≤ 14, n ≤ 40, computed exactly by flint: every admissible minor is > 0, every inadmissible one is 0, every D_m(n,k)
  is > 0. Samples only; consistent with the conditional consequence of §0.

### 2.6 Certificate audit (`audit_certs.py`, resumed session)

Written when the certifier was resumed, to check that the surviving certificates are complete and say what this README
says (`logs/audit_certs.log`: "ALL CERTIFICATES COMPLETE AND CONSISTENT" for r = 7..14). For each chain:
- **form:** every certificate is canonical JSON (sorted keys, compact separators, trailing newline: re-serialising
  reproduces the file byte for byte) and has no timing field;
- **threshold:** the rejected θ′ are exactly r+1..θ−1, each with an exact W_k(x) ≤ 0 at the top stage, and every
  rejection value is recomputed by a third route — the primitives of `../order7plus/check_chain.py` (Cox–de Boor pieces
  over Q[t], Bareiss over Q[t]) — and is equal;
- **(A_μ):** item list ECT(μ, θ+r−μ), μ = 2..r; Wronskians k = 1..μ; pieces j = 0..b−1; every piece accepted, leaf
  counts equal to the codes, interior knots equal and > 0;
- **(C_ae,μ):** item list of Corollary 5.1; per item cells = formula = positive primary values, no zero, no negative,
  no fallback, nothing unresolved, digests present; secondary counts all positive where present;
- **S2/S1:** all r·θ(θ−1)/2 required values stored and > 0, and each recomputed by a third route — E from the explicit
  formula A(n,k) = Σ_{j≤k} (−1)^j C(n+1,j)(k+1−j)^n and Fraction Gaussian elimination — and equal; all r·θ S1 values
  stored and > 0;
- **X5:** `bsp.bareiss_leading_minors` equals `bsp.laplace_det` for every k on every piece of ECT(7,11) and ECT(8,13);
  `certs/controls.json` records all 14 controls as rejected.

## 3. Validation and determinism

**Validation.** The pipeline was run first on (7,11), (8,13), (9,15), then on (10,17); all inputs pass (table of §0),
the thresholds come out as θ = 11, 13, 15, 17 (the Wronskian thresholds used by ADDENDUM and GLUING-AE), and the
cross-checks X1–X3 agree with the earlier, separately written programs. The ECT step rejects the controls (6,7), (7,10)
and (8,12) at the known exact points (§2.5). After the restart the resumed session re-ran all of this (`run_chain.sh`
for r = 7, 8, 9, 10, 11, `controls.py`, the r = 10 `check_chain.py` step, `crosscheck.py`, `sanity_minors.py`) with
the same results; the current logs for these steps are from that re-run.

**Determinism.** Certificates contain no timings and are written with sorted keys. In the resumed session the
following re-runs reproduced the first session's certificates byte for byte: all certificates of r = 7..11
(threshold, ECT, gate, S1/S2) and `certs/controls.json`; for r = 12, 13, 14 the threshold search and S1/S2 (in place) and
`chain_ect.py` (written to a scratch file and compared with `cmp`); for r = 12 the gate `cae.py 12 22` (scratch file,
`cmp`). The r = 13 and r = 14 gates were not re-run (8 and 14 minutes); their content is reproduced line by line by the
replay (every `c|u|W|H` line rebuilt by a different evaluator and the digests compared), and `cae.py` has no source of
nondeterminism (the fallback generator is seeded by the item and cell and was never used). `certs/summary.json` was
regenerated and is unchanged.

## 4. Dependencies of the conditional consequence, per r

For every r below, T_r (§0) follows from GLUING-AE Theorem 7.3 and the inputs listed. The r-independent part is the
same for all r.

**r-independent (reviewed elsewhere, same operator; not re-derived here):**
- GLUING-AE (sha256 `fe475b76…11e5a`): Theorem 4.1, Corollary 5.1, Lemmas 2.1, 2.3, 3.2–3.5, Proposition 7.2,
  Theorem 7.1, Theorem 7.3. Reviewed input of this task (`../gluing-ae/review-r1-1/REPORT.md`, verdict "correct";
  `review-r1-2/REPORT.md`, verdict "minor"; both same-operator sessions).
- `../gluing/GLUING.md` (sha256 `e14a5f2a…b3b9`): Lemmas 2.1, 2.2(a)(b), 2.3, 3.1, Corollary 3.2, Lemma 3.3, §4.1,
  Lemmas 4.1, 4.4–4.6, as used by GLUING-AE §4.1.
- `../order7plus/ADDENDUM.md` (sha256 `5276a8cb…128b`): §2 (general-m and general-θ audit of the r-independent steps),
  §4.1 steps 1–4, §5 (C1–C3 at general r).
- `../order5/order-kernel/MANUSCRIPT.md` (sha256 `ad652fdc…711b`): L0–L3, R1, Lemma 3.1, (3.1), Lemma 3.2(i), Lemma T,
  C1–C3.
- `../order5/order-kernel/supplement/L4-PROOF.md` (sha256 `1b01e161…2b86`): the Theorem and Remark 6.4.
- θ ≥ r+1 holds for every chain below.

**Order-dependent inputs (this directory):**

| r | θ | (A_μ), μ = 2..r | (C_ae,μ), μ = 3..r | S2(r,θ) |
|---|---|---|---|---|
| 7 | 11 | `certs/ect_r7_t11.json` (`ectc.py`); second route `verify_ect.py` | `certs/cae_r7_t11.json` (`cae.py`); replay `cae_replay.py` | `certs/s1s2_r7_t11.json` (`s1s2.py`) |
| 8 | 13 | `certs/ect_r8_t13.json` (`ectc.py`); second route `verify_ect.py` | `certs/cae_r8_t13.json` (`cae.py`); replay `cae_replay.py` | `certs/s1s2_r8_t13.json` (`s1s2.py`) |
| 9 | 15 | `certs/ect_r9_t15.json` (`ectc.py`); second route `verify_ect.py` | `certs/cae_r9_t15.json` (`cae.py`); replay `cae_replay.py` | `certs/s1s2_r9_t15.json` (`s1s2.py`) |
| 10 | 17 | `certs/ect_r10_t17.json` (`ectc.py`); second route `verify_ect.py`; also the order7plus certificate re-verified by `check_chain.py` | `certs/cae_r10_t17.json` (`cae.py`); replay `cae_replay.py` | `certs/s1s2_r10_t17.json` (`s1s2.py`) |
| 11 | 19 | `certs/ect_r11_t19.json` (`ectc.py`); second route `verify_ect.py` | `certs/cae_r11_t19.json` (`cae.py`); replay `cae_replay.py` | `certs/s1s2_r11_t19.json` (`s1s2.py`) |
| 12 | 22 | `certs/ect_r12_t22.json` (`ectc.py`); second route `verify_ect.py` | `certs/cae_r12_t22.json` (`cae.py`); replay `cae_replay.py` | `certs/s1s2_r12_t22.json` (`s1s2.py`) |
| 13 | 24 | `certs/ect_r13_t24.json` (`ectc.py`); second route `verify_ect.py` | `certs/cae_r13_t24.json` (`cae.py`); replay `cae_replay.py` | `certs/s1s2_r13_t24.json` (`s1s2.py`) |
| 14 | 26 | `certs/ect_r14_t26.json` (`ectc.py`); second route `verify_ect.py` | `certs/cae_r14_t26.json` (`cae.py`, primary points only); replay `cae_replay.py` (2 parts) | `certs/s1s2_r14_t26.json` (`s1s2.py`) |

For (A_μ) and (C_ae,μ) the certificate was produced by the first program named and re-decided by the second. S2 is
decided inside `s1s2.py` by two determinant routes (flint and pure-Python Bareiss) that must agree, and re-derived by
`audit_certs.py` from the explicit Eulerian formula (§2.6); for r = 7, 8, 9 its values equal those of `../order7plus`
(X2). The minimality of θ (not an input of Theorem 7.3, only the choice of the chain) rests on the exact rejection
values in `certs/threshold_r{r}.json`, each computed by two evaluators in `threshold.py` and by a third in
`audit_certs.py`. The logs are `logs/threshold_r{r}.log` and `logs/{ect,verify_ect,cae,cae_replay,s1s2}_r{r}_t{θ}.log`
(r = 14: `cae_replay_r14_t26_part{0,1}of2.log`). `certs/summary.json` records the sha256 of every certificate and the
per-r verdict. Software trusted: Python 3.13.18, python-flint 0.9.0 (FLINT), numpy 2.5.3 (only inside
`check_chain.py`).

Not used on this route: the Hermite census, Lemma H, `leafc.c` and `verify/census.c` of `../order7plus`; Lemma S and
S1 as inputs; the strict census of H^(10,17)_2.

## 5. Costs

Single-process wall times on the shared machine (4 cores, three of them busy with a nice-19 background census; at most
two of these processes ran at a time), from the line `[wall time … s]` at the end of each current log.

| r | θ | threshold | ECT certify | ECT 2nd route | gate | replay | S1/S2 | total |
|---|---|---|---|---|---|---|---|---|
| 7 | 11 | < 1 s | < 1 s | 2 s | < 1 s | < 1 s | < 1 s | 2 s |
| 8 | 13 | 1 s | < 1 s | 5 s | < 1 s | 1 s | < 1 s | 7 s |
| 9 | 15 | 2 s | < 1 s | 13 s | < 1 s | 1 s | 1 s | 17 s |
| 10 | 17 | 5 s | 2 s | 30 s | 2 s | 7 s | 1 s | 47 s |
| 11 | 19 | 12 s | 5 s | 70 s | 13 s | 44 s | 1 s | 2.4 min |
| 12 | 22 | 32 s | 18 s | 4.0 min | 89 s | 4.9 min | 2 s | 11.2 min |
| 13 | 24 | 72 s | 37 s | 8.4 min | 8.2 min | 37.4 min | 2 s | 55.9 min |
| 14 | 26 | 2.5 min | 73 s | 16.4 min | 13.9 min | 34.3 min + 34.7 min | 4 s | 103.0 min |

Origin of these logs: the first session produced the ECT certifier, ECT second-route and gate logs of r = 12, 13, 14
and the replay logs of r = 13, 14; the resumed session produced all logs of r ≤ 11, the threshold and S1/S2 logs of
r = 12, 13, 14, and the r = 12 replay log. For r ≤ 13 the gate and the replay evaluate two points per cell; for
r = 14 one (§2.3), and the r = 14 replay is the sum of its two parts. Other steps: `../order7plus/check_chain.py` on
the order7plus (10,17) certificate 30 s; controls 1 s; cross-checks X1–X3 9 s; X4 1 s; audit 13 s; summary < 1 s.
The current logs sum to 10,474 s ≈ 2.9 h.

**Compute used.** First session (as recorded in its own draft of this README, not re-measured): 10,691 s of recorded
runs plus about 50 min of development runs, about 3.8 h of process time (elapsed about 2 h 45 min, up to two
processes at a time); in addition the r = 12 replay that was in flight at the restart (about 2 min, killed). Resumed
session: r = 12 replay 291 s; validation and r = 10, 11 re-runs 249 s; determinism re-runs for r = 12..14 429 s;
cross-checks, audit and summary about 30 s; about 17 min of process time in all (elapsed 23:53–00:07 UTC). Total
about 4.1 h of process time, at the task's budget of about 4 h, so no further order was started.

**Cost growth per order.** The gate's cell count grows by about 3.6× (58,775; 208,000; 742,887; 2,674,426; 9,694,830;
35,357,654 for r = 11..16) and each cell's determinant gains one row; the ECT second route (`check_chain.py`, rational
arithmetic) is the costliest ECT step and grows by about 2–2.6× per order (30 s, 70 s, 240 s, 501 s, 985 s for
r = 10..14).

## 6. What was not done

- **r ≥ 15: not attempted.** Neither the threshold search nor any certificate was run for r = 15. The (C_ae) items of
  order 15 have 9,694,830 cells (91 items; 7,020,404 cells of the μ = 15 items need 14×14 determinants). Estimate
  from the measured rates (per cell, the primary-only Bareiss replay took 0.85, 1.20 and 1.68 ms for 11×11, 12×12
  and 13×13 determinants, about ×1.4 per order; the flint gate 0.33 ms for 13×13): gate (primary points) about 1 h,
  replay about 5.7 h, ECT second route about 35 min, threshold search about 7 min; about 7.5 h on one core for the
  chain. This exceeds both the 1-hour limit for a further order and the 2-hour per-step limit (the replay), and the
  total budget was used by r ≤ 14, so the extension stopped at r = 14. Only θ(15) ≥ 26 is known: ECT(15,b) contains
  the conditions of ECT(14,b), which fail for 16 ≤ b ≤ 25 by the r = 14 rejection witnesses (all at the top stage).
  The pattern 22, 24, 26 suggests θ(15) = 28; this was not computed.
- **Secondary points at r = 14.** The gate and the replay of r = 14 evaluated only the primary point of each cell (one
  exact H > 0 per cell is what GLUING-AE Lemma 3.4 needs). The second sample point per cell, a sanity check of
  H ≥ 0 (GLUING-AE Lemma 3.2), was computed for r ≤ 13 only.
- **Not re-run after the restart:** the r = 13 and r = 14 gates and replays and the ECT second route of r = 12..14
  (about 2.6 h together). Their logs are complete ("ALL ITEMS PASS", "ALL ITEMS REPLAYED", "ALL ECT ITEMS VERIFIED"),
  the replays were produced by the current `cae_replay.py` (identified by its final-line format "… of … items"), and the
  certificates they checked are unchanged (byte-identical to the operator's snapshot commit `7114c65` and, where re-run,
  reproduced). The replay logs do not record the certificate's sha256; the link is the file name plus the per-item
  digests, which a different certificate would not match.
- **Lost runs.** First session: two background runs were cut off by a 30-minute limit of the session's process launcher
  and re-run from scratch (a first r = 14 gate with secondary points, about 27 min, no certificate written; the first
  r = 13 replay, about 11 min), and the r = 14 replay part 1/2 was started twice by mistake (both copies stopped after
  about 20 s, the log deleted, one copy re-run). The container restart at about 23:50 UTC killed a second r = 12
  replay about 2 min in (judging from the log times, the first session was re-running the r ≤ 12 replays with the final
  `cae_replay.py`: the r = 7..11 replay logs had been rewritten at 23:48); its partial log was replaced when the resumed
  session re-ran the r = 12 replay in full. Nothing these lost runs produced is used.
- **No Sturm-sequence route** for the ECT pieces (the second method of `../order7plus/ect.py`); the second ECT route is
  `check_chain.py` instead.
- **Not used and not re-run:** the Hermite census, Lemma H and the strict census of H^(10,17)_2 (nothing here
  depends on it), Lemma S, and S1 as an input (computed as a cross-check only).
- **No proof review.** The r-independent theorems (GLUING-AE and the results it rests on, section 4) were taken as
  reviewed inputs and were not re-derived. No referee from a different GitHub owner has looked at anything here.
- **No Lean** formalisation of any statement.
- **No commit or push** by the certifier.

## 7. Status boundary

- **Same operator.** Every program and run here comes from two sessions of one operator (the first cut off by a
  container restart, the second resuming it). The "second routes" are independent programs in the sense of sharing no
  evaluation code (§2.2, §2.3, §2.6), not independent people. `check_chain.py` was written in an earlier session of
  the same operator.
- **No review.** Nothing here has been reviewed by anyone, including a different GitHub owner. GLUING-AE and its inputs
  carry their own (same-operator) review status.
- **No Lean.** There is no formalisation of any statement here.
- **What is claimed.** Only the computational statements of §0: for each listed (r,θ), the programs here decide every
  finite input of GLUING-AE Theorem 7.3 as true, with the evidence in `certs/` and `logs/`. TP_r for r ≥ 10 is a
  conditional candidate, not a claim.
- **Git.** The certifier committed and pushed nothing. The operator committed snapshots `784e8d6` (work in progress)
  and `7114c65` (at the restart).

## 8. Files, provenance, reproduction

| file | role |
|---|---|
| `bsp.py` | exact primitives: B-spline pieces (truncated powers), Cox–de Boor and derivative-formula evaluators, Bareiss over Z[t] (leading minors), Laplace fallback, integer and Fraction determinants, integer and Fraction Bernstein coefficients |
| `ectc.py` | ECT certifier and exact sampler; independent Wronskian evaluator `W_indep` |
| `chain_ect.py` | (A_μ) for a chain → `certs/ect_r{r}_t{θ}.json` |
| `verify_ect.py` | second ECT route through `../order7plus/check_chain.check_ect` |
| `threshold.py` | θ search with exact rejection witnesses → `certs/threshold_r{r}.json` |
| `cae.py` | (C_ae) gate → `certs/cae_r{r}_t{θ}.json`; synthetic control modes |
| `cae_replay.py` | independent replay of a gate certificate |
| `s1s2.py` | S2 (+ margin), S1 cross-check, window guard → `certs/s1s2_r{r}_t{θ}.json` |
| `controls.py` | negative controls → `certs/controls.json` |
| `crosscheck.py` | cross-checks X1–X3 against `../order7plus` and `../gluing-ae` |
| `sanity_minors.py` | cross-check X4: sampled minors of E of order ≤ 14 (not a proof step) |
| `audit_certs.py` | certificate audit (§2.6): completeness, canonical form, third routes for threshold witnesses and S2, X5 |
| `summarize.py` | per-r verdicts and certificate hashes → `certs/summary.json` |
| `run_chain.sh` | the full pipeline for one chain |
| `run_all.sh` | full reproduction, ending with a comparison of certificates and code against `SHA256SUMS` |
| `SHA256SUMS` | sha256 of every code, certificate and log file (and of this README) |

**Provenance.** All code in this directory was written by this certifier task. The first session wrote every script
except `audit_certs.py`; the resumed session read them in full before re-running them, wrote `audit_certs.py`, and
changed only `run_all.sh` (audit step, final comparison with `SHA256SUMS`) and this README.
`../order7plus/check_chain.py` is imported unchanged by `verify_ect.py` and `audit_certs.py` (read in full before use;
`audit_certs.py` uses only its primitives `piece`, `pdiff`, `peval`, `bareiss_det`). The methods of
`bsp.py`/`ectc.py` (truncated-power pieces, integer Bernstein coefficients by reversal and Taylor shift, the dyadic tree
with preorder codes) follow `../order7plus/core.py` and `ect.py`, which were read but not imported or copied; the
certificate format of an ECT item is the one `check_ect` reads. Sturm sequences (the second method inside `ect.py`) are
not used. The gate and the replay follow the definitions of GLUING-AE; `../gluing-ae/checks/` was not imported (its
recorded points are only read by `crosscheck.py`).

**Reproduction.** `sh run_all.sh` (about 3 h on one core); it overwrites `certs/` and `logs/` and ends by checking the
certificates and the code against `SHA256SUMS` (log lines are excluded there because they contain wall times). One
chain: `sh run_chain.sh r θ [bareiss|flint]`. `SHA256SUMS` was written by
`sha256sum $(ls *.py *.sh README.md certs/*.json logs/*.log | sort) > SHA256SUMS`; check with `sha256sum -c SHA256SUMS`.
The repository's `.gitignore` excludes `*.log`, so the files in `logs/` (listed in `SHA256SUMS`) are not committed unless
added with `git add -f`.

**Environment.** Python 3.13.18, python-flint 0.9.0, numpy 2.5.3, Linux x86-64; runs under `nice` with
`ulimit -v 4000000`; repository HEAD `6793c5a3e647b000b603ff1744e133ee59563d81` when the first session started and
`7114c65c88ed56a4a58a1233f82c780b3aa05376` (operator's snapshot at the restart) when the resumed session started.

**Inputs read, not modified** (sha256 re-checked in the resumed session).

| file | sha256 |
|---|---|
| `../gluing-ae/GLUING-AE.md` | `fe475b76d66e39a76bb748d4e139fabbb011ab75a0998004df091007d5e11e5a` |
| `../gluing/GLUING.md` | `e14a5f2a931165c6a4796d4a52f471495572ecad288bf89300eb1c48d032b3b9` |
| `../order7plus/ADDENDUM.md` | `5276a8cb83244f4e772a5365ea1f3422898aaf9e62cf92fd55dfe5244d02128b` |
| `../order7plus/README.md` | `8dd188a4530e9f1441fa297e5c9869a4bc84ec77b124bb22214f9e8c13ed7cc8` |
| `../order5/order-kernel/MANUSCRIPT.md` | `ad652fdc3ade1e36be56c47a6134b8ad6bd8ccdd2153585ae822634663cc711b` |
| `../order5/order-kernel/supplement/L4-PROOF.md` | `1b01e161d911935d7399b53fb4d211041190b7704dee9d144950fe62bc8f2b86` |
| `../order7plus/check_chain.py` (imported) | `5434ee0c13a64fe5f5dc00c8db13550b43794a7ede90d7599c01f70da7fba372` |
| `../order7plus/core.py`, `ect.py` (read only) | `aee22757753b0ebe9f45a78c8373433f371c4624713de5fc8e1c4e9ab5ed94c4`, `99e16d1ad9abcb6c805c59752243c5c835dc12de17cdafa7a9d22d925e23e6e3` |
| `../order7plus/certs/chain_m10_a17_leafc.json` | `46579e6a9fe94f401780476e01c836376c6c6f61772382ba8ccbeaec904a18eb` |
| `../order7plus/certs/chain_m7_a11.json` | `4982271e4676f792a21998cfffa68d2c683db56d424d885f94fec515ae5cc10c` |
| `../order7plus/certs/chain_m8_a13.json` | `925be4af378e38e34d9e75d37f302be384aa0b0016fd42520a1481bb8ba59205` |
| `../order7plus/certs/chain_m9_a15_leafc.json` | `10ac0f41c0df159383703ddd003e732f1d9be99f6405ff88a18a0abb0a9a417a` |
| `../order7plus/certs/strict_r7_t11.json` | `0d876451491702f7d4906c8d0649eeb70a98901c5dee77cc215740e963546c3a` |
| `../order7plus/certs/strict_r8_t13.json` | `e54040b639da4a204851bede07950139c7991572e2bce704fd03f49366819bc5` |
| `../order7plus/certs/strict_r9_t15.json` | `1e2a109093db88499a959df0e9f651f93b82a6f03c2059656f2a8b6d986f28a6` |
| `../gluing-ae/checks/logs/cae_points_m5-9.json` | `2347176ac6775cc8bb9a3efa987fe2ec2beaa37585e7cf1d5af33fbcc36c4550` |
| `../gluing-ae/checks/logs/cae_points_m10_a17.json` | `1d9719884c4f41a48fd962215e6ea49e3fca3dd589e92c2d73d6b26686006615` |
