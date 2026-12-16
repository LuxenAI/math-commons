pass

# Referee report on `order10plus/ADDENDUM.md` (Theorems T_10 to T_14 of Brenti's Conjecture 2.12)

- **File reviewed:** `order10plus/ADDENDUM.md`, sha256
  `c8f5d9eff81e09f08e6878a75cb97131a77da0bbc9db886d46c43270295f0589`, taken at the start and again at the end of this
  review (it also equals the row for `ADDENDUM.md` in `addendum/SHA256SUMS`). This verdict applies to that text only.
- **Referee:** an independent adversarial referee session. It wrote none of the reviewed files and did not read the
  certifier's code (`order10plus/*.py`), the blind verifier's code (`verify/verify.py`, beyond a grep that it only
  reads files) or the addendum's `addendum/assembly_checks.py` (beyond a grep for file writes). It ran under the same
  operator as every author, so it is **not** the review by a different GitHub owner that acceptance requires.
- **Verdict:** pass. Schema verdict `minor`: no blocking or major defect; one minor defect (an incomplete dependency
  list) and four nits (D1–D5, §4). Every claim of the assembly was re-derived, the blind verifier and the assembly
  checks were re-run, and the referee's own exact programs re-decided every finite input of the largest chain
  (14,26) in full: all 13 ECT items (every Bernstein leaf and knot), all 2,674,426 gate cells (every
  `digest_primary` reproduced), all 4,550 S2 and 364 S1 values. The same programs re-decided the chains (10,17) to
  (13,24) in full as well.

## 1. Target match

**Source.** The pinned quotations `../order5/order-kernel/literature/primary-quotes.md` (sha256 `f6969e72…d024b`,
recomputed; Brenti PDF sha256 `b2057e1d…861db10b` recorded there). I compared the four quoted paragraphs of ADDENDUM
§0.1 with that file programmatically, after whitespace normalisation: each occurs there verbatim (the TP definition;
"For n ∈ P and k ∈ N let A(n, k) …"; "Conjecture 2.12. The matrix A := (A(n + 1, k))_{n,k∈N} is totally positive.";
"It has been checked that (A(n + 1, k))_{0≤n,k≤44} is TP."). I did not see the PDF itself.

**Matrix.** Brenti: A(n,k) = number of permutations in S_n with k descents, the matrix (A(n+1,k))_{n,k∈N}. The
addendum's E(n,k) = A(n+1,k), descents counted from 0, E(n,0) = 1, E(n,k) = 0 for k > n, N = {0,1,2,…}: entry for
entry the same matrix, with no shift. (If N were read as {1,2,…}, Brenti's matrix would be a submatrix of E and the
statement here would still imply its order-≤ r case.) My check P0 recomputes E from a brute-force descent count
(n ≤ 7), the alternating-sum formula and the recurrence L0 (n ≤ 60).

**Statement.** Theorem T_r: for 1 ≤ ρ ≤ r and all integers 0 ≤ a_1 < … < a_ρ, 0 ≤ b_1 < … < b_ρ,
det(E(a_i,b_j)) ≥ 0, and > 0 iff b_s ≤ a_s for all s. "All the minors of A" are exactly the determinants of finite
square submatrices with sorted rows and columns, so T_r is precisely the order-≤ r part of "A is TP". It is a
**partial result**: it is not Conjecture 2.12, and the addendum says so (§0.1, §9) and claims no order ≥ 15. The
strict sign pattern is an extra, correctly labelled as not part of the conjecture. The remark about Brenti's 0..44
check (neither statement implies the other) is correct. The statement agrees with `../order7plus/STATEMENT.md` with
r ∈ {10..14}.

**Target match: yes, as an explicitly partial result (orders ≤ 10, …, ≤ 14).**

## 2. Re-derivation, in dependency order

### 2.1 Definitions (§1)

I checked §1 against GLUING §§1.1–1.5, ADDENDUM §1 and GLUING-AE §§1.2, 3: M_q, K_{m,θ} (rows = orders θ+i, columns
= points), G_{p,k}, Σ_θ, s^σ, Ω, Ω°, ECT(μ,b) (W_k = W(M_b,…,M_{b+k−1}) > 0 on (0,b), k ≤ μ, b ≥ μ+1),
H^{(μ,b)}_{n0−1} and D^{(μ,b)}_{n0} for 1 ≤ n0 ≤ μ−1, the cells C_c with c_r ≤ b+n0+r−2, (A_μ), (C_ae,μ), S1, S2.
All agree with the sources. The remark that ADDENDUM §1 defines H only for n0 ≥ 3 is correct.

### 2.2 The kernel (Theorem K^ae_r, §3)

- **Hypotheses of GLUING-AE Corollary 5.1.** (m,a) = (r,θ) with θ ≥ r+1 (17 ≥ 11, 19 ≥ 12, 22 ≥ 13, 24 ≥ 14,
  26 ≥ 15). Then b(μ) = θ+r−μ ≥ μ+1 for every μ ≤ r, which every stage of Theorem 4.1 needs (a ≥ m+1). The finite
  hypotheses are (A_μ) = ECT(μ, θ+r−μ), μ = 2..r, and (C_ae,μ), μ = 3..r, 2 ≤ n0 ≤ μ−1, i.e. C(r−1,2) items. These
  are exactly the items of the certificates (checked by my programs, §3.4).
- **Theorem 4.1 (G_ae), re-derived.** P(0): Ω^0 = {0 < s_0 < … < s_{m−1} < a} because Ω° excludes s_l = a; K > 0
  there by GLUING Corollary 3.2 (Lemma E with u_i = M_{a+i} ∈ C^{m−1}, a ≥ m+1) and (A). Induction P_ae(N−1) ⇒
  P_ae(N): the bad set B is a finite union of preimages of null Borel sets under the coordinate selections L2_c, L3_c,
  L4_c (I recounted the selected coordinates: m−1, m, m−1, all distinct), so B is null (M2) and E_1 is null (M3);
  E_2 ⊆ π_x^{−1}(Z_H) is null by Lemma 3.5, which needs (C_ae) for n0 ≥ 2 and (B_ae) for n0 = 1 (D_1 ⊆ Ω_{m−1,a+1}:
  the bounds a+r coincide). For s ∉ E_1 ∪ E_2, H(π_x s) > 0, GLUING Lemma 4.6 (which uses only a ≥ m+1 and x ∈ D)
  gives a cluster point j\* with f(j\*) > 0, continuity gives an open O ∋ j\*, and λ(B_s) = 0 gives j ∈ O ∖ B_s; then
  the descending pushes (4.1) give K(s) > 0 from K_1(T2_c), K(T3_c), K_1(T4_c) > 0 (generic) and K_1(T6_c) ≥ 0
  (Lemma 2.1, everywhere). The quantifier order (B, E_1, E_2 fixed before any choice) is right. Z_ν are Borel, ν ≤ m−1
  because s_0 < a, and Ω ∖ Ω° is null. I agree with both GLUING-AE referees, including r1-2 D1 (Lemma 4.4's hypothesis
  line should include (C_ae); Theorem 4.1 assumes it, so nothing here is affected).
- **Lemma 3.2** (H ≥ 0 on {a ≤ x_1 ≤ … ≤ x_N} from K_1 ≥ 0): the points a+hy_t, y_t = t−n−1, lie in (a−1,a) for
  0 < h < 1/n, V(y) = ∏k!, so the h^{C(n,2)} coefficient of K_1(a+hy, x) is H(x) (two-sided derivatives, k ≤ n0−2 ≤
  a−4). Correct.
- **Corollary 5.1(a)–(c).** (a) by induction, (B_ae) at stage μ being G_ae(μ−1, b(μ)+1) = G_ae(μ−1, b(μ−1)); (b) by
  Lemma 2.1 (b ≥ 2, M4, continuity); (c) the ≥ part by GLUING Lemma 2.3 (last-column expansion with
  s_{m−1} ∈ (max{s_{m−2}, a+m−2}, a+m−1)), the G_ae part by GLUING-AE Lemma 2.3. The addendum's statement that route
  W1 uses only the ≥ part, hence not GLUING-AE Lemma 2.3, is correct.
- **GLUING-AE Lemma 2.3 (S_ae)**, route W2: for s ∈ Ω_{m−1,a}, t ∈ (a+m−2, a+m−1): (s,t) ∈ Ω_{m,a},
  K_{m,a}(s,t) = M_{a+m−1}(t)·K_{m−1,a}(s) with M_{a+m−1}(t) > 0, so Z × I is null and λ(I) = 1 gives Z null. Correct;
  my check "S_ae identity" verifies the expansion exactly in 40 cases at θ = 17 and 26.

### 2.3 The change analysis (§2)

ADDENDUM §4.1 step 5 reads "K_{m,θ}(s\*) > 0 by section 3.2", and §3.2 derives this from G\*(m,θ), which for m < r
comes from Lemma S applied to G\*(r,θ). The a.e. chain gives only G_ae(r,θ), and a null set may contain s^σ. So the
addendum's diagnosis is right: step 5 loses its justification, and nothing else in ADDENDUM §§4–6 used G\*. I checked
the other steps of ADDENDUM §4.1 (1–4, 6), §4.2, §4.3, §5 and §6: none uses a pointwise strict value of K. Both
repairs are valid:
- **W1:** K_{m,θ}(s\*) is literally an S1 value, since σ ∈ Σ_θ and m ≤ r. Every (m,σ) of S1 is used (k = 0..θ−1).
  With K(s\*) > 0, G(s\*) > 0, K continuous (θ ≥ 2) and G continuous near s\* (half-integer arguments), the integrand is
  > c > 0 on a ball in the chamber and ≥ 0 elsewhere, so the integral is > 0.
- **W2:** GLUING-AE Proposition 7.2: s\* ∈ Ω_{m,θ} (0 < σ < θ), a ball B ⊆ Ω with G > 0, K > 0 a.e. on B by
  G_ae(m,θ), and M5. Correct.

The row-by-row audit tables of §2.2 and §2.3 are accurate: I checked every row's quantifiers against the cited
statement (GLUING Lemmas 2.1–2.3, 3.1–3.3, 4.4–4.6; GLUING-AE M1–M5, Lemmas 2.1, 2.3, 3.2–3.5, 4.2–4.4, Theorem 4.1,
Corollary 5.1, Proposition 7.2; MS L0–L3, R1, (3.1), Lemma 3.2(i), Lemma T, C1–C3; L4-PROOF Theorem and Remark 6.4).
No step uses a bound on m or a particular θ beyond θ ≥ r+1, b ≥ 2 and a ≥ m+1. The instances (q ≤ 39 = θ_14+13,
m ≤ 14) are right. The only inaccuracy is the incompleteness D1 of the GLUING dependency list.

### 2.4 The window and G at s\* (§4.1 steps 1–4)

- R1 (MS §2.4): L1 (E(N,k) = (N+1)!M_{N+2}(k+1)), L2 and the Andréief identity L3 give
  D_m(n,k) = ∏(n+i+1)! ∫_{ordered} K_{m,θ} G_{p,k}, p = n+2−θ ≥ 1, for n ≥ θ−1. Hypotheses θ ≥ 1, m ≥ 1. Correct; L1 is
  recomputed in my check P1.
- G ≥ 0: L4-PROOF Remark 6.4 reverses rows and columns: y′_l = −s_{m−1−l}, j′_r = r−k−m, both increasing, so L4-TN
  applies for every p ≥ 1, every k, every m. Correct.
- Window: σ = min(k+1,θ)−1/2; if k ≤ θ−1, h = 0; if k ≥ θ, h = k−θ+1 ∈ [1, p−1] since k ≤ n. My check W verifies
  this for θ−1 ≤ n ≤ θ+200 for all five θ.
- (3.1): k+1+j−σ−l = h+1/2+j−l, so G(s^σ) = det[μ_{h+j−l}], μ_i = M_p(i+1/2). Lemma 3.2(i): h = 0 gives an upper
  triangular matrix with diagonal μ_0 > 0.
- Lemma T, re-derived: Σ μ_i z^i is a positive multiple of the type-B Eulerian polynomial P_p, which has p−1 simple
  negative roots (interlacing argument (c)); T_μ factors into p−1 upper-bidiagonal Toeplitz factors with entries
  (ρ_r, 1); all their minors are ≥ 0; the Cauchy–Binet term with S_t = R + min(t,h) uses h lower-unitriangular minors
  [S,S+1] (det 1) and p−1−h diagonal minors (det ρ^m > 0), so the determinant is > 0 for 0 ≤ h ≤ p−1. Correct. My
  checks: 1,875 Toeplitz determinants (p ≤ 25, m ≤ 14) > 0 for 0 ≤ h ≤ p−1 and = 0 at h = −1, p; 144 cases where
  G_{p,k}(s^σ) computed from the definition of G equals the Toeplitz form and is > 0.
- The remark of step 5′ (k ≥ θ): s\* = (θ−1/2, …); M_{θ+i}(θ+l−1/2) = 0 for i < l, so K is triangular with diagonal
  M_{θ+l}(1/2) = 2^{1−θ−l}/(θ+l−1)!. Correct; my S1 check confirms it for every r.

### 2.5 S2 and Proposition B_r (§4.2, §4.3)

S2 covers exactly 1 ≤ m ≤ r, 0 ≤ k ≤ n ≤ θ−2, which is the complement of the R1 range; the count is
r·θ(θ−1)/2. Together with §4.1 this is Proposition B_r. Correct.

### 2.6 C1–C3 (§5 = ADDENDUM §5)

Re-derived. C1: rows 1..s supported in s−1 columns. C2: Plücker relation on the quotient by the ω-rows (or columns).
C3(r): I rechecked every line of both tables (order, admissibility via monotone replacement, dispersion decrease, sign
needed); the right side is (≥ 0)(≥ 0) + (> 0)(> 0) > 0 and the multiplier is an admissible minor of order m−1, so
[α|β] > 0; dispersions are nonnegative integers and auxiliary indices are interior. No bound on m or r. Applied to
L = E by L0. The Corollary (≥ 0 everywhere, > 0 iff admissible) follows with C1. Correct.

### 2.7 The ECT piece criterion with dyadic subdivision (§3.3)

On [j, j+1], W_k equals a polynomial (derivative orders ≤ k−1 ≤ b−2 < smoothness of M_{b+i}), and W_k is continuous on
R (b ≥ μ+1). Nonnegative Bernstein coefficients with one positive give W_k > 0 on each open leaf; positivity at split
points and interior knots closes the gaps; the open leaves, split points and knots cover (0,b). Correct. The
certifier's leaf rule (a positive first coefficient at every left end in (0,b)) covers exactly the split points and
knots. The single subdivided piece is W_11 of ECT(11,19) on [3,4] with code `100` and split point 7/2; my program
finds the same tree independently and W_11(7/2) > 0 (this item is close to the threshold: W_11 of ECT(11,17) is
negative at 7/2 and of ECT(11,18) at 115/32, threshold witnesses recomputed).

### 2.8 The gate (§3.3)

(C_ae) for a cell asks that H not be identically zero on C_c; one exact value H(p) ≠ 0 at a point p ∈ C_c gives this
directly (see nit D2). The recipe points t_k = (k+1)⌊64/(g+1)⌋/64, k < g, are strictly increasing in (0,1) for
g ≤ 63 (here g ≤ 12), so p ∈ C_c ⊆ D (cross-group order automatic, x_r < c_r+1 ≤ b+n0+r−1). Completeness of the
cell enumeration matters: my enumeration is a fresh recursion over 𝒞, and each item's count equals the ballot number
C(2N+n0−1,N) − C(2N+n0−1,N−1) and the certificate's `cells`. Positivity of the computed values is a consistency check
(GLUING-AE Lemma 3.4 given the lower stage), as the addendum says.

## 3. Computations

All arithmetic in my programs is exact (Python int, Fraction, python-flint 0.9.0 fmpz/fmpq/fmpz_poly); no sign is
decided in floating point (floats appear only in two printed magnitudes of the ECT controls). At most two of my
processes ran at a time, under `nice -n 10`, beside the operator's census.

### 3.1 Manifests

`sha256sum -c SHA256SUMS` (105 rows) and `sha256sum -c addendum/SHA256SUMS` (141 rows, including `ADDENDUM.md` =
`c8f5d9ef…0589`): all OK. The recorded GLUING-AE, GLUING, ADDENDUM, STATEMENT, MS, L4-PROOF and primary-quotes hashes
equal the files.

### 3.2 Blind verifier, re-run

`verify/verify.py` sha256 `543d4cf3…f129` (= the pinned value). `run_resumable.sh` as given would skip every chain
(the pinned logs are complete and carry the current verify.py hash) and, if it ran, would overwrite the pinned
`verify/logs/verify_r{r}.txt`. So I ran its per-chain command `nice -n 10 python3 -I -B verify.py --chains R --jobs 1
--secondary` directly, lane A = r 14 and lane B = r 10..13, with output to `referee/logs/verify_r{r}.txt`
(`referee/run_verifier_lanes.sh`).

| r | log | checks | verdict | wall |
|---|---|---|---|---|
| 10 | `referee/logs/verify_r10.txt` | 32, 0 failed | VERIFIED, exit 0 | 21 s |
| 11 | `referee/logs/verify_r11.txt` | 32, 0 failed | VERIFIED, exit 0 | 54 s |
| 12 | `referee/logs/verify_r12.txt` | 32, 0 failed | VERIFIED, exit 0 | 192 s |
| 13 | `referee/logs/verify_r13.txt` | 32, 0 failed | VERIFIED, exit 0 | 794 s |
| 14 | `referee/logs/verify_r14.txt` | 32, 0 failed | VERIFIED, exit 0 | 3,755 s |

For each r, the 32 `[PASS]` lines are identical to those of the pinned `verify/logs/verify_r{r}.txt` once the
"(N s)" timings are removed. This includes C5 (exact H > 0 at every primary point), C7 (every `digest_primary`
reproduced), A2–A6 (every Bernstein leaf and knot), S1, S2, the controls N1–N3 and the 18 doctored certificates of
T1–T3.

### 3.3 Assembly checks, re-run

`nice -n 10 python3 -I -B addendum/assembly_checks.py` (sha256 `e8987b04…7d3f7`, pinned), log
`referee/logs/assembly_checks_rerun.log` (the pinned log was not touched).

Result: `checks: 85, failed: 0`, `ASSEMBLY CHECKS: ALL PASS`, exit 0, 1,251 s. The 85 `[PASS]` lines are
identical to the pinned `addendum/logs/assembly_checks.log` once timings are removed. They include H0–H5 (hashes, the
order7plus (10,17) certificate), the full own gate replay C2 for every chain, S1/S2, the window and Lemma T checks,
and the five exhaustive census rows of §8. After the run, `sha256sum -c addendum/SHA256SUMS` was still all OK.

### 3.4 The referee's own checks (written from the definitions)

| program (log in `referee/logs/`) | what it decides | result |
|---|---|---|
| `ref_s1s2.py` (`ref_s1s2.log`) | P0: E = descent count (n ≤ 7) = alternating sum = L0 (n ≤ 60). P1: L1 for N < 30. P2: truncated powers = Cox–de Boor. **S2**: every required D_m(n,k) of every chain recomputed from own E with flint `fmpz_mat.det`. **S1**: every K_{m,θ}(s^σ) recomputed by truncated powers and `fmpq_mat.det`; for r = 14 all 364 also by Cox–de Boor and Fraction elimination; triangular product at σ = θ−1/2. Margin θ−1 ≤ n ≤ θ+8. Window for θ−1 ≤ n ≤ θ+200. Lemma T; (3.1) | S2: 1,360 / 1,881 / 2,772 / 3,588 / 4,550 values, all > 0, all equal to the certificates. S1: 170 / 209 / 264 / 312 / 364 values, all > 0, all equal. Margin: 2,150 / 2,585 / 3,180 / 3,705 / 4,270 values > 0. ALL PASS |
| `ref_ect.py` (`ref_ect_r{10..14}.log`) | **every (A_μ) item of every chain**: own integer pieces (b+i−1)!M_{b+i}(j+t), Bareiss leading minors over Z[t] (exact divisions asserted), Bernstein signs via S\*(1+v), own dyadic bisection if a single leaf fails, interior-knot values from both sides, tree codes and leaf counts compared with the certificate; W_k at random rational points by an independent route (Cox–de Boor, derivative formula, Fraction elimination) | r = 14: 13 items, 104 Wronskians, 3,146 leaves, 3,042 knot values > 0 and equal, 88 direct values equal; every code equals the certificate. r = 10..13: 1,074 / 1,446 / 1,969 / 2,512 leaves, all pass; the only split is W_11 of ECT(11,19) on [3,4] at 7/2 (value > 0). ALL PASS |
| `ref_ect_controls.py` | the same functions reject ECT(6,7) and ECT(7,10) (W_6(57/32) < 0, W_7(9/4) < 0, two routes equal) and accept lower stages | pass |
| `ref_threshold.py` | every θ-rejection witness recomputed by the independent route; rejected θ′ = r+1..θ_r−1, all at stage μ = r | 6 / 7 / 9 / 10 / 11 witnesses, equal and < 0 |
| `ref_gate.py` (`ref_gate_r{10..14}.log`) | **every (C_ae,μ) cell of every chain**: own recursive enumeration of 𝒞 (count = ballot formula = certificate), own primary points, own H (truncated-power pieces in u with rows scaled by (q−1)!·64^{q−1}, two-sided derivative columns at b, flint det); **every `digest_primary` reproduced** (line format `c|u|64|num/den`); a Fraction route (Cox–de Boor, derivative formula, Gaussian elimination) on a sample | r = 14: 78 items, 2,674,426 cells, all H > 0, 78/78 digests equal, 809 Fraction-route cells equal (1,206 s). r = 10..13: 16,786 / 58,775 / 208,000 / 742,887 cells, all > 0, 36 / 45 / 55 / 66 digests equal. ALL PASS |
| `ref_gate_controls.py` | a negated derivative column gives H < 0, a duplicated one H = 0 (200 cells of H^(10,17)_2); a perturbed value changes a digest; the (6,7) chain's 10 gate items / 126 cells pass (GLUING-AE §4.7) | pass |
| `ref_misc.py` | sanity only: 300 G_{p,k} values at random ordered points, none < 0; the S_ae expansion identity (40 cases); K_{m,θ} > 0 at 90 random points of Ω; **direct census of every ρ×ρ minor of (E(a,b))_{0≤a,b≤ρ+3} for ρ = 8, 9, 10, 11** (orders the addendum's census does not enumerate at ρ = 8, 9), admissibility tested as b_s ≤ a_s | 245,025 / 511,225 / 1,002,001 / 1,863,225 minors: every admissible one > 0, every other one = 0 |
| `ref_census_counts.py` | the admissible counts of the addendum's census table by a prefix-count DP | all five equal (2,186,184 … 30,046,752) |

Script hashes are listed in §6.

## 4. Defects

**D1 (minor; §0.4 table, GLUING row, and §7 "Common to T_10–T_14", GLUING bullet).**
- *Problem.* The GLUING dependency list is "Lemmas 2.1, 2.2(a)(b), 2.3, 3.1, Corollary 3.2, Lemma 3.3, §4.1, Lemmas
  4.1, 4.4–4.6, as listed in GLUING-AE §4.1". GLUING-AE also reuses, outside its §4.1 list, the identity instance and
  the membership table in the proof of GLUING Lemma 4.2 (GLUING-AE Lemma 4.2: "the part of the proof of GLUING
  Lemma 4.2 that precedes 'So:'") and the proofs of GLUING Lemma 4.3(a)–(c) (GLUING-AE Lemma 4.3). So the list of what
  T_10–T_14 rest on is incomplete.
- *Effect.* None on the proof: I checked that those parts use no positivity hypothesis (the table rows are memberships
  through GLUING Lemma 4.1; Lemma 4.3(b), (c) use only 4.3(a) and Lemma 4.1), and they lie in the reviewed GLUING.
- *Repair.* Add "Lemma 4.2 (identity (3.1) instance and membership table, without its conclusion), Lemma 4.3(a)–(c)
  (proofs)" to both lists, and drop "as listed in GLUING-AE §4.1" or say "as used by GLUING-AE §§4.1–4.2".

**D2 (nit; §3.3, "The (C_ae) gate", first sentences).** "This is (C_ae) for that cell, and it uses only Lemma 3.3(c)."
A value H(p) ≠ 0 at p ∈ C_c contradicts "H ≡ 0 on C_c" directly; Lemma 3.3(c) (with M1) is what Lemma 3.5 needs to turn
(C_ae) into a null zero set. Repair: "This is (C_ae) for that cell, by definition; Lemma 3.3(c) and M1 then give the
null zero set used in Lemma 3.5."

**D3 (nit; §3.3, "The certificates record …").** The ECT certificates record flags (`knot_equal: true`,
`knot_sign: 1`, `bernstein_ok`), codes and degrees, not the one-sided knot values and not the Bernstein
coefficients. Every checker must recompute them (the blind verifier and this review did). Repair: "record that the
one-sided values at each interior knot are equal and positive (flags; the values are recomputed by each checker)".

**D4 (nit; §6 step 1).** "GLUING-AE Lemma 2.3 gives G_ae(m,θ) for every m ≤ r" is stated without "(route W2 only)",
while §2.1, §3.2 and §7 say route W1 avoids GLUING-AE Lemma 2.3. Not wrong, but the dependency split is blurred there.
Repair: add "(needed on route W2 only)".

**D5 (nit; §0.1, "Source").** The Brenti PDF hash is abbreviated "b2057e1d…db10", but the recorded hash in
`primary-quotes.md` ends "…61db10b" (64 hex digits). The other abbreviations in the file are prefix…suffix; this one
drops the last digit. Nothing depends on it (the quotations file itself is pinned by its full hash in §10). Repair:
"b2057e1d…db10b".

No blocking or major defect was found. I looked specifically for: a strict pointwise value of K used anywhere other
than §4.1 step 5 (none); a hidden bound on m or θ in the reused general-r steps (none); a mismatch between the
certified item lists and Corollary 5.1 (none: item lists, b(μ) and n0 ranges checked programmatically); incomplete
cell enumeration (none: own enumeration = ballot number = certificate, every digest reproduced); a gap between the
dyadic criterion and the certifier's leaf rule (none); a recipe point outside its cell (none); S1 values at a
different offset than R1 needs (none: K_{m,θ} with the top offset θ, all m ≤ r).

## 5. Status boundary (what this review did not establish)

- **Same operator.** This review is not review by a different GitHub owner. With it, every input of T_10–T_14 has been
  checked only under one operator.
- **Inherited proofs.** I re-derived the steps the addendum uses (§2), including GLUING-AE Theorem 4.1 at the level of
  its proof, but I relied on GLUING Lemmas 3.1/Corollary 3.2 (Lemma E), 3.3 (Plücker), 4.4 (confluent expansion),
  4.5 (S-identity) and 4.6 (cluster) and on L4-PROOF's proof of L4-TN as reviewed inputs: I read their statements and
  checked their hypotheses at every use, and did not re-prove them line by line.
- **GLUING-AE** still begins "unreviewed draft"; its two referee reports (same operator) found only minor defects,
  unrepaired. T_10–T_14 stand or fall with its Theorem 4.1 and Corollary 5.1 (and, on route W2, Lemma 2.3 and
  Proposition 7.2).
- **Computations.** My programs re-decide every finite input of all five chains, but they depend on CPython and
  python-flint 0.9.0 (fmpz_mat/fmpq_mat det, fmpz_poly arithmetic); the S1 values of r = 14 and a sample of gate cells
  and Wronskian values were also confirmed by pure-Fraction routes. My gate evaluator uses the same row scaling and
  point recipe that the certificate documents (necessarily, to reproduce its digests), so it is independent in code,
  not in method. I did not re-run the certifier, its second routes, `audit_certs.py`, `crosscheck.py` or
  `../order7plus/check_chain.py`.
- **Not claimed by the addendum, not established here:** any order r ≥ 15, the full Conjecture 2.12, G\*(m,θ) for
  r ≥ 10, necessity of (C_ae).
- **No Lean formalisation** exists of any statement here.
- **Census.** The censuses (the addendum's and mine) are finite sanity checks, not proofs.

## 6. Files

All under `order10plus/referee/`. Nothing outside this directory was written; no input was edited; nothing was
committed or pushed.

| file | sha256 |
|---|---|
| `ref_s1s2.py` | `9f48b6ab42524ff234c9d503eea21152b79a8f0ab82e9d3e0fa414834f143d4e` |
| `ref_ect.py` | `ad286d9b7d6fcc9dbcbfefbd887c62020f677925e8479b27a54413895946e5a4` |
| `ref_ect_controls.py` | `3f28ab551a609e3ddc672a9ed996d7a3366722b81c86f55b2f39e7c3c54230f3` |
| `ref_threshold.py` | `bda96722add472419064d1984c46f1aee351c1ef1e6440092e08b11a4e81a0f3` |
| `ref_gate.py` | `13c296ac8f09811bf442addbd56fe02a957e62068673acc5dc81d059a598bdbf` |
| `ref_gate_controls.py` | `1904a31dae4050b6a6ab8e355d4482b8ffee47fd7d1f42a83bddec2899734839` |
| `ref_misc.py` | `473866c34699d69211d574d7bb39affc0bda24e038bc72dc9fddd3bdebbabc29` |
| `ref_census_counts.py` | `f1b1dbb267c7e95c44913517708ed4a8bef75736b5391dbb38fb84e4fcc359e8` |
| `run_verifier_lanes.sh` | `1158eb89f3ba6390dc94d38c58f6267f6224188120f3c3400ce860486f71ddaf` |
| `run_ref_checks.sh` | `f3f12b7da4dd4eef4646635762d54850c392a4d5dea1f709e1162861d498833e` |
| `run_ref_gate_big.sh` | `40c54eb413f36db0a6eaeaa6c334c7814dd390dde9819eee503b67694f75d351` |
| `logs/verify_r10.txt` | `f06cce37a5de381aedc37ede11d73021e5e5a304b330b94de08d33716c42ae85` |
| `logs/verify_r11.txt` | `dc9da0d7e6b4d6e1222dfb23832a5eab32ed1ac878944d16bfce8623c91fea33` |
| `logs/verify_r12.txt` | `9fee062e2de4ab1adbb92e8795ca0a9dcabdded29981f1c07306c1f88a101ef8` |
| `logs/verify_r13.txt` | `3ff3457e89d7c18a7275e4693a0b1356bce429157f3c035602d1d16874e678e4` |
| `logs/verify_r14.txt` | `2a825074faa7a4dbdb12ff4e54e0251549baaa848153ef146064ebce851d656d` |
| `logs/assembly_checks_rerun.log` | `f30064eefb3c2bdcc1af2d4820d7ae74945757ea356a691f8ba368dac5905144` |
| `logs/ref_s1s2.log` | `0628e2a81741ccff87de41c51d5670bc3902a7ec3842d2d0440af95dd4b04e7d` |
| `logs/ref_threshold.log` | `3b5e769b126354ad1d913c223de5a869b7063620218c120b2d23f22367301937` |
| `logs/ref_ect_controls.log` | `5fc15fde4add5cd2d9586dd34877a29afe24eb8abbbcf4d870e8f7d05e2c9640` |
| `logs/ref_ect_r10.log` | `8d94442b89887e37ac155c79dae046cdfc0e5b22b07955cd4a3d2bca2db0735d` |
| `logs/ref_ect_r11.log` | `2f506c7a99c4967089c697d793f3d2fddf5bc7e0521a451f592af38fffefed86` |
| `logs/ref_ect_r12.log` | `abc1029c77c8c4c687933c5a846d6a843fc02e5701dd5416bbe67b5c46d48bc5` |
| `logs/ref_ect_r13.log` | `683d200a6145a2c48e03583688aa440f65bf1a328cb93deb4b46a0d04483b426` |
| `logs/ref_ect_r14.log` | `8cfba82a1e27bc6cdf072bb4548b2386fe6ad99fca935ae7e5904863021935e3` |
| `logs/ref_gate_r10.log` | `5bfa72575e2185a4b08d50ec7a147e1972697af20195e40414b586da288c6eeb` |
| `logs/ref_gate_r11.log` | `4c6e653e6ff729fc4c1b8ab36f69bd5f8ae61a028a9ce35566ec3716707a4a1d` |
| `logs/ref_gate_r12.log` | `70f40b6d748e0564d40823265a7ca176a89a132f7e51b8de4d42767541fa9777` |
| `logs/ref_gate_r13.log` | `a5d2af4701333515ddf18ecb37ab5e063af4631e845937c1152b86311fd31b05` |
| `logs/ref_gate_r14.log` | `786b57edb24db18c47a5cdec0ae8ea4deddfe3c0757bd349126b16a5b2714a55` |
| `logs/ref_gate_controls.log` | `f93ade0fdf972d46583ba0bb733d0d2fb483d479202e0b6ac543a1a8a6abd5b4` |
| `logs/ref_misc.log` | `8760bebf9e1feb4acb7a83fe9a5dac20ebfd51bf9a2bc959b8a3d1e4f18bf238` |
| `logs/ref_census_counts.log` | `1cfc581670561ac72416377c4b98e8673525bef5ca49303a270ec401a4b7f67f` |

**Reproduction** (from `order10plus/referee/`, one or two processes):

    bash run_ref_checks.sh          # S1/S2, thresholds, all ECT items r = 10..14, controls, misc, gate r = 10..12 (about 6 min)
    bash run_ref_gate_big.sh        # full gate replay r = 13 and r = 14 (about 25 min)
    python3 -I -B ref_gate_controls.py; python3 -I -B ref_census_counts.py
    bash run_verifier_lanes.sh 14 & bash run_verifier_lanes.sh 10 11 12 13   # blind verifier, logs here (about 65 min)

Running these again overwrites the logs listed above; redirect to a scratch copy to keep them.

**Compute used.** Two verifier lanes (about 80 CPU-minutes), the assembly checks (21 min), and my own checks (about
30 CPU-minutes in all), never more than two of my processes at once, all under `nice -n 10`. No network use. No
background process of mine remains.
