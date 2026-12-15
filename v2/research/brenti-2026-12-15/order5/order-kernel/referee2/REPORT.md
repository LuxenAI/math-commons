# Referee report on MANUSCRIPT.md sha256 1c03926209b3b0b9cbb657f2461e3a9389cbf927570dcaad6e76b4b7258ec630 (workflow wf_941bce6b-750)

Verbatim structured return of a fresh referee agent that did not write the manuscript. Verdict: pass, with five minor defects. Same operator; this is not the different-owner review the project requires.

## verdict

pass

## sha256_reviewed

1c03926209b3b0b9cbb657f2461e3a9389cbf927570dcaad6e76b4b7258ec630

## defects

```json
[
 {
  "id": "D1",
  "severity": "minor",
  "text": "Section 3.2 (L4-TN), sections 3.7 and 7.2(1). The one external theorem the proof relies on, total nonnegativity of B-spline collocation matrices, is pinned only through secondary sources: Karlin 1968 Ch. 10 Thm 4.1, de Boor 1976, de Boor-DeVore 1985 Thm 2 and Floater 2022 Thm 2. No primary text was read and no page was confirmed. The cited statement is the classical one, and its hypotheses hold here: simple integer knots, order p>=2 (where M_p is continuous, so knot conventions do not matter), strictly increasing points, increasing integer indices, and the partition-of-unity normalisation, which equals the cardinal one on unit knots. I re-derived the reduction G=det[M_p(y_l-j)] with y_l=s_l+p-k-1 from (F3). My bounded exact check (referee2/round1/my_l4.py, 20,000 minors) agrees. So this is a bibliographic gap, not a mathematical one.",
  "repair": "Read a primary statement and cite it with theorem and page: de Boor, Indiana Univ. Math. J. 25 (1976), main theorem; de Boor, A Practical Guide to Splines, Ch. XIII; or Karlin 1968, Ch. 10. Alternatively, add a self-contained knot-insertion proof for integer knots."
 },
 {
  "id": "D2",
  "severity": "minor",
  "text": "Section 3.4, Lemma T and its Remarks. The lemma is called 'new' and the real-rootedness attribution is 'from memory'. I re-derived parts (a)-(d) and found them correct: the type-B Eulerian recurrence, the derivative identity for P_q, interlacing of the negative real roots, the bidiagonal Toeplitz factorisation, the finite Cauchy-Binet formula, and the strictly positive path S_t=R+min(t,h), which needs h<=p-1. The content is essentially classical, though. A finite sequence whose generating polynomial has only negative zeros has a totally nonnegative Toeplitz matrix (Aissen-Schoenberg-Whitney 1952; Edrei 1953). Real-rootedness of type-B Eulerian polynomials is due to Brenti (1994). This affects attribution only.",
  "repair": "Add these attributions and drop or qualify 'new'. Keep the self-contained proof."
 },
 {
  "id": "D3",
  "severity": "minor",
  "text": "Theorem 1, sections 0.2 and 1.4 onward. The symbol a_0 means both the first row index of the minor (as in the target statement) and the kernel offset a_0(m)=1,4,5,7. Section 1.4 discloses the clash, but section 0.2 uses a_0(m) right after Theorem 1 uses a_0 as a row index.",
  "repair": "Rename the kernel offset, for example ell_m or c_m, throughout sections 0.2-5."
 },
 {
  "id": "D4",
  "severity": "minor",
  "text": "Section 7.2(4), provenance. I confirmed that checker/manifest.json lists stale sha256 values for verify.py, VERIFIER.md, verify_out.txt, explore33.py and mutate_c7.py. I also confirmed that certifier/manifest.json is stale for README.md. All 55 hashes pinned in section 8 match the files (referee2/round1/hash_check_out.txt), so the mathematics is unaffected. Only mechanical provenance checking is.",
  "repair": "Regenerate the stale manifests in the operator's commit, or mark them superseded by the section 8 table."
 },
 {
  "id": "D5",
  "severity": "minor",
  "text": "Sections 0.2(3) and 4.6. The three checkers are said to be 'separately written', but all ran under one operator. Claims about how they were written (for example, that verify.py was written without reading the generator) cannot be checked from the files. I reduced the residual risk with a fourth implementation of my own. It shares no code with the others: pieces come from truncated powers, Bernstein data from direct substitution, the tree is parsed recursively, and minors are computed with wedge products on exact integers. It reproduces every count in the section 4.5 table and rejects all negative controls.",
  "repair": "Keep the caveat. Optionally cite referee2/round1/my_kcheck.py and its outputs as additional evidence for Theorem A."
 }
]
```

## status_boundary

PROVED, subject to the trust base below: for all naturals a_0<...<a_4 and b_0<...<b_4, det(E(a_i,b_j))>=0. This is exactly the bank target v2/bank/open/brenti-order5.json and the informal content of MC.Claim in v2/lean/brenti-order5/Statement.lean. I checked that the Lean E, with its Nat subtraction, equals the Eulerian numbers and that Laplace det is the ordinary determinant. The manuscript proves more: every minor of order <=5 is >=0, and it is >0 iff b_s<=a_s for all s (TP_5 with the exact sign pattern, including orders 3 and 4). RESTS ON: (i) One cited classical theorem, L4-TN (total nonnegativity of integer-knot B-spline collocation minors, p>=2), pinned only through secondary sources (D1). (ii) Exact computations: the Theorem A certificates for (m,a0) in {(2,1),(3,4),(4,5),(5,7)}, with 6 / 7,936 / 686,610 / 200,121,493 leaf minors. Today all of them were verified by certifier/check.py, checker/verify.py, checker-c/kcheck (C/GMP, run in a copy) and my independent referee2/round1/my_kcheck.py. S1 (17 staircase values of K) and S2 (37 values D_m(n,k), n<=a0-2) were recomputed exactly by me. (iii) Self-contained arguments, all of which I re-derived: L0-L3, R1, Lemmas 3.1, 3.2 and T, Lemma V, the leaf lemma, the cover lemma, the window argument, and C1-C3. Trust base: CPython integer/Fraction arithmetic, numpy object arrays, gcc/GMP and the hardware. NOT COVERED: no Lean proof of MC.Claim. Orders >=6 and Brenti's full conjecture are not covered, and the manuscript notes that no fixed a0 works for all orders. Brenti's conjecture and L4 were not read in primary sources (attribution only). The run's C4 computation (n+m-1<=600) and the theory draft's Theorem G are not used and were not reviewed. This referee pass ran in the same harness. It does not by itself meet the project rule requiring independent review by a different GitHub owner before acceptance on the shared ledger.

## details

All paths are relative to order-kernel/ (= /home/user/math-commons/v2/research/brenti-2026-12-15/order5/order-kernel).

RESTATEMENT. The manuscript claims a computer-assisted proof that every minor of order <=5 of the Eulerian triangle E(n,k) (E=0 for k>n) is >=0, and >0 exactly when the minor is admissible (b_s<=a_s). The proof has three parts. First, an integral representation turns contiguous minors into an integral of an order kernel K_{m,a0} times a B-spline collocation determinant G. Second, certified Bernstein-subdivision proofs give K>=0. Third, positivity at half-integer staircases gives strictness, and a Fekete-type reduction passes from contiguous minors to all minors.

TARGET MATCH. Theorem 1 contains the bank statement and the Lean Claim word for word: the indices are naturals, rows and columns are strictly increasing, the order is 5, and the conclusion is det>=0. Lean's E with Nat subtraction is the Eulerian recurrence: the coefficient n+1-k multiplies E n k=0 whenever it truncates. Laplace det is the usual determinant. Section 1.3 handles the conjecture's index conventions correctly. No quantifier or range differs.

CLAIMS CHECKED (re-derived in dependency order).
- L0: insertion argument and positivity.
- F1-F4: truncated powers, support, symmetry for q>=2, Cox-de Boor coefficient algebra.
- L1: recurrence, initial row and vanishing outside 0..N.
- L2: pointwise convolution and associativity.
- (2.1): p=n+2-a0>=1.
- L3: proof via the chamber decomposition, including the signs of the row permutation. It needs only bounded, compactly supported measurable functions, so p=1 and a0=1 are fine.
- R1: orientation K rows=orders, cols=points; G rows=points, cols=j.
- Section 3.1: G=det[M_p(y_l-j)] with y_l=s_l+p-k-1.
- L4-TN: hypotheses satisfied (D1).
- Lemma 3.1 (p=1): 0/1 staircase matrix.
- Lemma 3.2: memberships sigma=k+1/2 and sigma=k-n+a0-1/2 are in Sigma_{a0}; triangularity holds.
- Lemma T, parts (a)-(d): correct (D2).
- Theorem A: domain reduction to [0,D+1); top count C(D+m,m); cover lemma; multilinear expansion (4.1) with group antisymmetrisation; Bernstein minors via x=t/(1-t); Lemma V by Rolle and connectedness, plus the x_1=0 case; positive rescaling. The half-open convention is consistent with M_1=1_[0,1).
- Section 5.1: the window W(n,k)=Sigma_{a0} intersected with [k-n+a0-1/2, k+1/2] is nonempty iff n>=a0-1. Half-integer points give continuity of K and G. Integrand >0 on an open set inside the ordered region.
- Case (iii): K lower triangular with diagonal prod M_{a0+l}(1/2).
- S2 range: n<=2,3,5.
- C1: s rows supported on s-1 columns.
- C2: signs (-1)^{nu(x)+nu(y)} and (-1)^{m+pi+nu(x)}; Phi is an alternating trilinear form on a 2-dimensional quotient.
- C3: every admissibility claim and every dispersion decrease in Steps 1 and 2. The denominators [omega j|beta'] and [alpha'|omega j] are admissible of order m-1, hence >0.
- Theorem 1 from Theorem B, C3 and C1.
No blocking or major gap found.

RE-RUNS (nice, ulimit -v 4000000, at most 2 of my processes at once; outputs in referee2/round1/).
- The 55 hashes pinned in section 8 all match (hash_check_out.txt). MANUSCRIPT.md is unchanged after all runs.
- python3 -I -B certifier/check.py: cert (2,1), (3,4), (4,5) OK. (5,7) --part 0/2 and 1/2: leaves 1539+1529=3068, minors 100171918+99949575=200121493, max_level 1; 132 s and 128 s wall (run_check_*_out.txt).
- python3 -I -B checker/verify.py: VERIFIED, 61 s, including C8 (5,7): 3068 leaves, 200121493 minors, 455 all-zero leaves; negative controls C9a-e PASS (run_verify_out.txt).
- checker-c/run_all.sh, run in the copy referee2/round1/cc: all four certificates VERIFIED, zero minors 3/4302/387642/113713348; NEGCTL (a)-(e) rejected; sweep rejects 4/4, 17/17 and 18/18 (run_checkerc_run_all_out.txt).
- certifier/strict_check.py: ALL STRICT CHECKS PASSED (run_strict_check_out.txt).
- manuscript-aux/aux_checks.py: ALL AUX CHECKS PASSED, 53 s (run_aux_checks_out.txt).
- referee/ref_identity.py: 17/17 EQUAL (run_ref_identity_out.txt).
- referee/ref_identity5.py: 5/5 EQUAL (run_ref_identity5_out.txt).
- Not re-run: checker-c/full_xcheck_m5.sh, critic/l4_check.py, C4 and generator regeneration. None is load-bearing.

MY OWN EXACT CHECKS (referee2/round1/).
- my_kcheck.py, an independent fourth checker. Pieces come from truncated powers, Bernstein data from direct substitution with every vector checked at random rational points, the tree is parsed recursively, and minors are computed by a wedge recursion on Python ints. About 4 Fraction spot checks per leaf.
  - Counts match the section 4.5 table exactly for all four certificates: (5,7) has 3068 leaves, 200,121,493 minors, 113,713,348 zero, 455 all-zero, 18 splits and no negatives, 62 s per half (my_kcheck_*_out.txt, my_kcheck_m5_a7_total.txt).
  - Negative controls are rejected: all-leaf (3,3) has 5 negatives, (4,4) has 177, (5,6) has 1724, and leafified (5,7) top 286 has negatives (negctl_*.json, my_kcheck_negctl_*_out.txt).
- my_strict.py checks:
  - (F3), (F4) and L1 (N<40);
  - S1, all 17 values equal the table, minimum = prod M(1/2);
  - S2, all 37 values equal the table;
  - D_m(n,k)>0 for n+m-1<=90 (20,030 minors);
  - Lemma T determinants for p<=45 (5,175);
  - the window and case split with the literal G(s^sigma)>0;
  - zero-block counts 1/8/55/455;
  - the sharpness negatives of section 4.1.
  All pass in 3 s (my_strict_out.txt).
- my_c3.py checks:
  - C2 and its transpose in 19,250 exact instances;
  - 1,947 Step-1 and 1,917 Step-2 instances of the C3 induction on E, with admissibility, dispersion and signs as claimed;
  - Theorem 1 directly on all 2,255,643 minors of order <=5 with indices <=12: all >=0, positive exactly when admissible (my_c3_out.txt).
- my_r1.py: exact sympy integration of R1. 13 of 14 cases EQUAL, including p=1 and a0 different from a0(m), for example (3,3,4,2), where K_{3,3} takes negative values. The 14th case (4,5,6,3) was stopped for time, and m>=4 with p>=2 is covered by the re-runs above (my_r1_out.txt).
- my_l4.py: 20,000 random integer-knot collocation minors with p<=9 and m<=6 are all >=0, and positive exactly when the diagonal is positive (my_l4_out.txt).

Nothing under certifier/, checker/, theory/, referee/, critic/, hunter/, literature/ or v2/runs was modified, according to git status and the hash re-check.

