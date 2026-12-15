# Referee report on ADDENDUM.md sha256 128a0022bd6aebd35a7e49a9bb356d7726c0b0211e154451031930162ff30156 (workflow wf_8f63387d-a4e)

Verbatim structured return of the referee agent. Verdict: pass, with four minor defects. Same operator, so this is not the different-owner review the project requires.

## verdict

pass

## sha256_reviewed

128a0022bd6aebd35a7e49a9bb356d7726c0b0211e154451031930162ff30156

## defects

```json
[
 {
  "id": "D1",
  "severity": "minor",
  "text": "ADDENDUM.md section 0 item 2, the section 2 rows L4 (TN) and L4 (SW), and section 8 ('The Schoenberg-Whitney citation'). Two classical results carry the window step for every p >= 2: total nonnegativity of the B-spline collocation matrix, and Schoenberg-Whitney positivity. Both are cited by chapter or from memory, with no theorem number. Their hypotheses do hold: simple integer knots t_j = k+1+j-p, increasing points, and t_l < s*_l < t_{l+p} (equivalently 0 < c < p, which I re-derived). The exact checks cover only p <= 62 (addendum) and p <= 100 (referee). Larger n depend on the citation alone.",
  "repair": "Pin the statements. Cite C. de Boor, 'Total positivity of the spline collocation matrix', Indiana Univ. Math. J. 25 (1976) 541-551, main theorem (TN, and a minor is positive iff its diagonal entries are positive), and I.J. Schoenberg and A. Whitney, Trans. AMS 74 (1953) 246-259. Alternatively cite de Boor, A Practical Guide to Splines, ch. XIII (Schoenberg-Whitney theorem). Check the theorem numbers against the sources, and say that only the 'if' direction is used."
 },
 {
  "id": "D2",
  "severity": "minor",
  "text": "ADDENDUM.md section 0 item 2 says that positivity of the Bernstein collocation minors is 'proved inline in ../order5/order-kernel/certifier/README.md, section 2'. That README reduces det[B^D_{j_k}(t_l)] to prod C(D,j_k) prod (1-t_l)^D det[x_l^{j_k}] with x = t/(1-t). It then only asserts that the generalised Vandermonde det[x_l^{j_k}] is >= 0, with no proof or citation. The fact is classical and true, but 'proved inline' overstates what the README contains.",
  "repair": "Add a citation (Gantmacher-Krein, Oscillation Matrices and Kernels, ch. II; or Karlin 1968, ch. 1-2) or a short proof. For 0 < x_1 < ... < x_r, Descartes' rule of signs shows that sum_k c_k x^{j_k} has at most r-1 positive zeros, so the determinant never vanishes. Deforming the exponents linearly to 0..r-1 keeps them strictly increasing, and gives the ordinary Vandermonde, which is > 0. The case x_1 = 0 (t = 0) then follows by continuity."
 },
 {
  "id": "D3",
  "severity": "minor",
  "text": "ADDENDUM.md sections 0 item 1, 6 and 10. The evidence for Theorem A6 is cited as check6 (written in the generator's own session) and kcheck6 (adapted in the addendum's own session). The blind checker in verify/ is explicitly excluded ('neither reads nor uses it'), although it gives the strongest independence: it was written without opening the generator or checker code, and it exhaustively verified the same certificate with identical sign counts. This does not affect correctness, because all three exact checkers accept the certificate, but the addendum understates its evidence.",
  "repair": "Cite verify/ as a third exact check: verify.py sha256 cdb4b1b3..., kcheck.c 6fe0f087..., result VERIFIED, 12,532,847,715 positive and 17,082,475,815 zero minors. Also cite this referee's re-runs under referee/."
 },
 {
  "id": "D4",
  "severity": "minor",
  "text": "Target. The addendum states Theorem 6 in self-contained form but cites no pinned target. STATEMENT.md#exact-statement (order5/order-kernel/literature/STATEMENT.md) pins only the order-5 campaign target, and no order-6 statement file exists. The convention E(n,k) = A(n+1,k) (permutations of n+1 letters with k descents) is used implicitly through PROOF-DRAFT section 1.",
  "repair": "Add one sentence. Theorem 6 at r = 5 is exactly the STATEMENT.md target, r = 6 is the TP_6 extension, and E is the STATEMENT's E(n,k) = A(n+1,k). Pin an order-6 statement if the campaign is to record order 6 as a target."
 }
]
```

## status_boundary

I recommend accepting the addendum's Theorem 6 as a computer-assisted result, with no blocking or major defects. Theorem 6: for r <= 6, every r x r minor det(E(a_i,b_j)) of the Eulerian triangle (E(n,k) = A(n+1,k), nonnegative strictly increasing indices) is >= 0, and it is > 0 iff b_s <= a_s for all s. This covers the order-5 STATEMENT target exactly (r = 5) and extends it to order 6. It does not resolve Brenti's conjecture for orders >= 7.

What it rests on:
- Theorem A6, K_{6,8} >= 0. This follows from cert_m6_a8.json (sha256 8af0bc51...748e), checked exhaustively by three exact checkers. I re-ran two of them: verify/ printed VERIFIED in 292 s, and kcheck6 printed VERIFIED with logs identical to the addendum's. My own Python checker covered 7.05% of the minors (2,088,899,189) and found no negative.
- The classical theorems: total nonnegativity of B-spline collocation matrices, the 'if' direction of Schoenberg-Whitney (window positivity is checked exactly only for p <= 100), and positivity of the generalised Vandermonde.
- gcc 13.3, GMP and CPython 3.13.

Everything else I re-derived by hand: R1, L1-L3, the leaf lemma, domain reduction and cover, closure (i), the window, and C1-C3 for r = 6.

Not covered: there is no Lean formalisation. This review was done by an agent inside the same workflow. Acceptance on the shared ledger still needs a reviewer under a different GitHub owner.

## details

pass

Reviewed file: /home/user/math-commons/v2/research/brenti-2026-12-15/order6-kernel/ADDENDUM.md, sha256 128a0022bd6aebd35a7e49a9bb356d7726c0b0211e154451031930162ff30156. I hashed it before and after the review, and it is unchanged.

The dependency hashes in section 10 match the files on disk. `sha256sum -c` passes on all 59 entries of addendum/SHA256SUMS and on the top-level SHA256SUMS. The table in section 10 equals addendum/SHA256SUMS. Every file in the directory except verify/ is listed.

Evidence boundary:
- **Not opened:** attempts/, ledgers, chats, the order5 referee/, referee2/ and critic/ directories, the generator code (gen6.py, bern.py, minors.c) and the check6 internals.
- **Read:** ADDENDUM.md, order6 README.md, PROOF-DRAFT.md, certifier/README.md, run PROOF.md and PROBLEM.md, STATEMENT.md, the addendum's scripts and logs, the kcheck6 diff, and verify/README.md, VERIFIER.md and manifest.json. I did not read verify's code.
- **Disclosure:** I read window6.py, brute6.py, part of c3_check6.py and the top of strict_check6.py before writing my scripts. My scripts use different algorithms: convolution-defined spline pieces, a Laplace-recursion minor table, and wedge-product enumeration of leaf minors.

## Target match

STATEMENT.md#exact-statement (order5/order-kernel/literature/STATEMENT.md) states: for all integers 0 <= a_0 < ... < a_4 and 0 <= b_0 < ... < b_4, det(E(a_i,b_j)) >= 0, where E(n,k) = A(n+1,k) is the number of permutations of n+1 letters with k descents.

The addendum's Theorem 6 states: for r <= 6, 0 <= a_1 < ... < a_r and 0 <= b_1 < ... < b_r, det >= 0, and det > 0 iff b_s <= a_s for all s.

- The E is the same (PROOF-DRAFT section 1 and PROBLEM.md recurrence).
- The domain and quantifiers are the same: nonnegative, strictly increasing integer indices.
- The result kind is a theorem, computer-assisted.
- r = 5 is word for word the target. r <= 4 and r = 6 are extra, and the strictness clause is extra.
- No case is excluded. Columns beyond the diagonal are handled by C1.
- The addendum does not claim the full conjecture.

## Claims checked (dependency order)

1. **L1**, E(N,k) = (N+1)! M_{N+2}(k+1). Cox-de Boor at x = k+1, times N!, gives the Eulerian recurrence. The initial row is M_2(k+1) = delta_{k0}. Exact check for N <= 30 (mine). OK.
2. **L2 and L3 (Andreief).** The integrand is bounded with compact support, so Fubini applies. Splitting into the m! chambers, the sorting sign turns the sum into det[f_i(s_l)]. No continuity is needed. L2 was checked at entry level by window6, and its re-run is identical to its log. OK.
3. **R1.** (8+i) + p = n+2+i, with p = n-6 >= 1 iff n >= 7. OK.
4. **L4 (TN).** M_p(k+1+j-s) = M_p(s - t_j) with t_j = k+1+j-p: consecutive integer-knot B-splines at increasing points. For p = 1 each row has at most one 1, in a nondecreasing column, so G is in {0,1}. OK.
5. **L4 (SW)** for p >= 2, with the hypotheses verified. Citation precision is D1.
6. **Leaf lemma.** Multilinearity and antisymmetrisation within groups give sum_J det[b_J] prod_g det[B_{J_g}(t_g)]. The Bernstein minor equals a positive factor times a generalised Vandermonde in t/(1-t), so it is >= 0 (D2). Positive column scalings preserve signs. D = 12 equals deg M_13. I checked the identity exactly at 12 leaves, including subdivided leaves and two-group leaves (orientation across groups). OK.
7. **Domain and cover.** K = 0 if some s_l < 0 or s_l >= 13. There are 18,564 tops. The children k = r..0 of a split partition the parent. My parser consumes every code list exactly, finds 18,734 leaves and 29,615,323,530 minors, and confirms the cover with a 64-point-per-cell grid count on the 26 subdivided tops. OK.
8. **Theorem A6** (section 6), established by the independent checks listed below.
9. **Closure (i).** For s_{m-1} in (a+m-2, a+m-1), only M_{a+m-1} is nonzero in the last column. Exact spot check K_6 = M_13(s_5) K_5. OK.
10. **Window.** For k <= 7: c = 1/2. For k >= 8: c = k - 13/2 lies in (0, p) iff k < n + 1/2. So 0 < c < p, sigma is in {1/2, ..., 15/2}, and the diagonal entry M_p(c) is > 0. Since c is a half-integer, K*G is continuous and positive near the strictly ordered point s*. OK.
11. **S1 and S2.** All 48 values S1(m,8), m <= 6, are recomputed exactly and positive. The 8 values for m = 6 equal the log, and S1-tri holds. D_m(n,k) > 0 for m <= 6, 0 <= k <= n <= 6, and the 28 values for m = 6 equal the log. OK.
12. **C1 to C3 at r = 6.**
    - C1 is a Frobenius-Konig zero block.
    - C2: every term carries the sign (-1)^{m+p} sigma(i) sigma(j) sigma(l), which reduces it to the 2x2 Plucker relation on R^m/span W.
    - C3: in Steps 1 and 2 I re-derived every admissibility by monotone replacement. Every denominator is an admissible minor of order m-1, so it is > 0. The right-hand side is (>=0)(>=0) + (>0)(>0). The dispersions strictly decrease. OK.
13. **Assembly (section 7).** OK.
14. **Stated counts.** All match: 14,322; 14,490; 1,337,128; 6,664,162; 14,168,987; 12,532,847,715 + 17,082,475,815 = 29,615,323,530; 29,704,438; -24660 at (0,0,0,0,1,1).

## Defects

D1 to D4 are all minor, as listed in the defects field. There are no blocking or major defects.

## Independent checks

All scripts and logs are in /home/user/math-commons/v2/research/brenti-2026-12-15/order6-kernel/referee/ (hashes in referee/SHA256SUMS). Every run used nice, `ulimit -v 4000000` and at most 2 processes.

- **Independent verifier re-run** (copy in referee/verify_rerun/, so the original logs are untouched), `python3 -I -B verify/verify.py`: VERIFIED, exit 0, 292 s. All 29,615,323,530 minors are >= 0, with 0 negative. Its log is identical to verify/logs/verify_run.txt apart from timing lines.
- **kcheck6 re-run** (referee/logs/kcheck6_rerun_part{0,1}.txt). The source regenerated by make_kcheck6.py is byte-identical to kcheck6.c (sha256 f6fa2625...). Both parts print VERIFIED, and the logs are identical to addendum/logs apart from dates and wall time.
- **Generator S1/S2 script and addendum scripts re-run.** strict_check6.py, window6.py, c3_check6.py 12 and brute6.py 13 each exit 0 with output identical to the logged output.
- **My brute force** (ref_brute.py, minors built by Laplace recursion). Every minor of order <= 6 of (E(a,b)) for 0 <= a,b <= 12 is > 0 if admissible and = 0 otherwise: 5,200,299 minors, with 736,164 admissible minors of order 6. Indices 0..14 also pass: 36,149,534 minors.
- **My strict checks** (ref_strict.py):
  - E by recurrence, by permutation count and by the alternating sum;
  - L1 for N <= 30;
  - convolution pieces equal truncated powers;
  - S1 for m <= 6;
  - window and G(s*) > 0 for p <= 100 (34,500 cases);
  - S2 for n <= 6;
  - closure spot check.
- **My leaf checker** (ref_leaf.py; own Bernstein data and exact wedge enumeration):
  - all 196 leaves of the 26 subdivided tops: 35,173,502 minors, all >= 0;
  - the 18 one-group leaves: 20,586 positive and 10,302 zero, which equals verify's P5;
  - 1,252 distinct random tops: 2,053,725,687 minors, all >= 0. In total I covered 7.05% of all minors.
  - Negative control: every one of the 26 subdivided tops fails when treated as a single leaf.
  - Leaf identity exact at 12 leaves.
- **Sanity samples** (ref_ksample.py):
  - K_{6,8} >= 0 at 5,461 random and clustered rational points;
  - the K_{6,7} witness value in README section 1 is reproduced exactly (negative).

## Status boundary

See the status_boundary field. In short: this is a pass for Theorem 6 (TP_6 of the Eulerian triangle, with strictness exactly on admissible minors) as a computer-assisted proof. It rests on classical citations (D1, D2) and trusted toolchains, it is not formalised in Lean, and the review was not done by a different GitHub owner.

